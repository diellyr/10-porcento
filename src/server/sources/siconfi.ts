import { closedPeriods } from "../core/datasets";
import { AppError } from "../core/errors";
import type {
  EntityCandidate, FetchContext, FetchResult, FetchUnit, IGovernmentSource,
} from "../core/interfaces";
import { UF_BY_CODE } from "../core/geo";
import { normalizeText, parseNumber, revenueLevel } from "../core/normalize";
import type { FactInput, SourceDefinition } from "../core/types";
import { getJson, healthUrl, pingSource } from "./http";

export const SICONFI_DEFINITION: SourceDefinition = {
  slug: "siconfi",
  name: "SICONFI",
  description: "Sistema de Informações Contábeis e Fiscais do Setor Público Brasileiro — dados fiscais e contábeis de União, estados, DF e municípios (DCA, RREO, RGF, MSC).",
  provider: "Tesouro Nacional",
  category: "fiscal",
  sourceType: "REST_API",
  baseUrl: "https://apidatalake.tesouro.gov.br/ords/siconfi/tt",
  documentationUrl: "https://apidatalake.tesouro.gov.br/docs/siconfi/",
  authType: "NONE",
  requiresAuth: false,
  priority: 10,
  rateLimitPerMinute: 120, // a API não publica limite; a primeira visita a um lugar custa 4 pedidos, e à lista de estados, 81
  cacheTtlMinutes: 1440,
  healthPath: "/entes?offset=0&limit=1",
};

interface OrdsPage<T> { items?: T[]; hasMore?: boolean; limit?: number; offset?: number; count?: number }

export interface SiconfiRow {
  exercicio?: number | string; cod_ibge?: number | string; anexo?: string; rotulo?: string; coluna?: string;
  cod_conta?: string; conta?: string; valor?: number | string | null; periodo?: number; periodicidade?: string;
}

const MAX_PAGES = 30;

/**
 * Resumo curto das linhas recebidas (só rótulos contábeis, sem valores nem dados pessoais) para diagnosticar mudanças de formato:
 * vai na mensagem do erro, que fica no log de requisições do painel admin.
 */
export function describeRows(rows: SiconfiRow[]): string {
  const uniq = (xs: Array<string | undefined>, n: number) => [...new Set(xs.map((x) => (x ?? "").trim()).filter(Boolean))].slice(0, n);
  const sample = rows.slice(0, 4).map((r) => `[${r.coluna ?? ""} | ${r.cod_conta ?? ""} | ${(r.conta ?? "").slice(0, 40)} | ${(r.rotulo ?? "").slice(0, 40)}]`);
  return `colunas={${uniq(rows.map((r) => r.coluna), 8).join("; ")}} rotulos={${uniq(rows.map((r) => r.rotulo), 5).join("; ")}} amostra=${sample.join(" ")}`.slice(0, 600);
}

/** Código SICONFI (id_ente) para um ente do nosso modelo. */
export const toIdEnte = (e: { type: string; code: string }) => (e.type === "COUNTRY" ? "1" : e.code);
/** Esfera pedida ao RGF. O Distrito Federal responde como estado ("E"); com "D" a API devolve lista vazia. */
export function esferaOf(e: { type: string; code: string }): "U" | "E" | "M" {
  if (e.type === "COUNTRY") return "U";
  return e.type === "STATE" ? "E" : "M";
}

async function fetchAll<T>(ctx: FetchContext, path: string, label: string): Promise<T[]> {
  const out: T[] = [];
  const sep = path.includes("?") ? "&" : "?";
  const limit = 5000;
  for (let page = 0, offset = 0; page < MAX_PAGES; page++) {
    const body = await getJson<OrdsPage<T>>(ctx.http, {
      url: `${ctx.source.baseUrl}${path}${sep}offset=${offset}&limit=${limit}`, label,
    });
    const items = body.items ?? [];
    out.push(...items);
    if (!body.hasMore || items.length === 0) return out;
    offset += items.length;
  }
  throw new AppError("BAD_RESPONSE", `${label}: paginação excedeu ${MAX_PAGES} páginas`);
}

/* ───────────── parsers (puros, testados com fixtures) ───────────── */

/** As mesmas poucas colunas e contas se repetem em milhares de linhas: normaliza cada texto uma vez só. */
function textoNormal() {
  const vistos = new Map<string, string>();
  return (s: string | null | undefined) => {
    const k = s ?? "";
    let v = vistos.get(k);
    if (v === undefined) vistos.set(k, (v = normalizeText(k)));
    return v;
  };
}

/**
 * Código de natureza da receita, com o prefixo da API ("RO1.1.0.0.00.0.0") ou sem.
 * Até 2017 os dois últimos grupos tinham dois dígitos; os níveis agregados saem sempre no formato atual, para o mesmo código
 * valer em todos os anos.
 */
export function revenueCodeInfo(raw: string | undefined): { code: string; level: number } | null {
  const m = raw?.match(/(\d(?:\.\d+){1,7})/);
  if (!m) return null;
  const groups = m[1]!.split("."), level = revenueLevel(m[1]!);
  if (level === 0) return null;
  const code = level <= 4 && groups.length === 7 ? `${groups.slice(0, 4).join(".")}.00.0.0` : m[1]!;
  return { code, level };
}

const nomeDaConta = (conta: string | undefined, codigo: string) => (conta ?? "").replace(/^\s*(?:R[OI]|D[OI])?\d(?:\.\d+)*\s*[-–]\s*/i, "").trim() || codigo;

function pickColumn(cols: Set<string>, exact: string[], fuzzy: (c: string) => boolean): string | null {
  for (const e of exact) if (cols.has(e)) return e;
  const f = [...cols].filter(fuzzy);
  return f.length === 1 ? f[0]! : null; // ambíguo ⇒ não chuta
}

/**
 * Receita por natureza (Anexo I-C). A API publica a receita BRUTA e, em colunas separadas, o que sai dela por lei: FUNDEB,
 * transferências constitucionais e outras deduções. O que fica para o ente gastar é a bruta menos as deduções — o mesmo
 * total do relatório bimestral (RREO, Anexo 01). Alguns anos trazem as deduções com sinal negativo (União 2025) e outros com
 * positivo (União 2021): quem decide o sinal é o total de cada coluna.
 */
export function parseDcaReceitas(rows: SiconfiRow[], unit: FetchUnit): { facts: FactInput[]; skipped: number } {
  const nome = textoNormal();
  const cols = new Set(rows.map((r) => nome(r.coluna)));
  const colRealized = pickColumn(cols, ["receitas brutas realizadas"], (c) => /realizad/.test(c) && !/deduc|liquid/.test(c));
  const colForecast = pickColumn(cols, ["previsao inicial da receita orcada"], (c) => /previsao inicial/.test(c));
  const deductions = new Set([...cols].filter((c) => /^(outras )?deducoes\b/.test(c)));

  type Line = { code: string; level: number; label: string; value: number };
  const gross = new Map<string, Line>(), forecast = new Map<string, Line>();
  const cuts: Array<Line & { col: string }> = [];
  let skipped = 0;
  for (const r of rows) {
    const col = nome(r.coluna);
    const info = revenueCodeInfo(r.cod_conta);
    const value = parseNumber(r.valor);
    const known = col === colRealized || col === colForecast || deductions.has(col);
    // só receitas correntes (1) e de capital (2): 7 e 8 são intraorçamentárias, e somá-las contaria o mesmo dinheiro duas vezes
    if (!known || !info || value === null || !/^[12]/.test(info.code) || info.level > 3) { skipped++; continue; }
    const line = { ...info, label: nomeDaConta(r.conta, info.code), value };
    if (deductions.has(col)) { cuts.push({ ...line, col }); continue; }
    const target = col === colRealized ? gross : forecast;
    if (target.has(info.code)) skipped++; // linha repetida não soma duas vezes
    else target.set(info.code, line);
  }
  if (colRealized) {
    const sign = new Map<string, 1 | -1>();
    for (const col of deductions) {
      const own = cuts.filter((c) => c.col === col), top = own.filter((c) => c.level === 1);
      sign.set(col, (top.length ? top : own).reduce((a, c) => a + c.value, 0) < 0 ? 1 : -1);
    }
    for (const c of cuts) {
      const line = gross.get(c.code) ?? { code: c.code, level: c.level, label: c.label, value: 0 };
      gross.set(c.code, { ...line, value: line.value + sign.get(c.col)! * c.value });
    }
  }
  const facts: FactInput[] = [];
  for (const [metric, lines, rec] of [["REVENUE_REALIZED", gross, "liquida"], ["REVENUE_FORECAST", forecast, "previsao"]] as const) {
    for (const l of lines.values()) {
      facts.push({
        entity_type: unit.entity.type, entity_code: unit.entity.code, metric,
        category_type: "REVENUE_SOURCE", category_code: l.code, category_label: l.label,
        period_type: "YEAR", period_year: unit.year, period_number: 0, value: l.value, unit: "BRL",
        source_dataset: "DCA-Anexo I-C", source_record_id: `${l.code}|${rec}`,
      });
    }
  }
  return { facts, skipped };
}

export function parseFunctionCode(raw: string | undefined): { type: "FUNCTION" | "SUBFUNCTION"; code: string } | null {
  const s = (raw ?? "").trim();
  let m = s.match(/^(?:FU)?(\d{2})$/i);
  if (m) return { type: "FUNCTION", code: m[1]! };
  m = s.match(/^(?:SF)?(\d{2})\.(\d{3})$/i);
  if (m) return { type: "SUBFUNCTION", code: `${m[1]}.${m[2]}` };
  return null;
}

/**
 * Código de função/subfunção de uma linha do Anexo I-E. Ordem de preferência:
 *  1) `cod_conta` ("FU10", "10", "10.301") — formato antigo/fixtures;
 *  2) prefixo do campo `conta` — formato real observado na API: cod_conta = "TotalDespesas" em todas as linhas e a função vem em
 *     `conta`: "01 - Legislativa" → FUNCTION "01"; "01.031 - Ação Legislativa" → SUBFUNCTION "01.031".
 */
export function parseFunctionFromConta(conta: string | undefined): { type: "FUNCTION" | "SUBFUNCTION"; code: string; label: string } | null {
  const s = (conta ?? "").trim();
  let m = s.match(/^(\d{2})\.(\d{3})\s*[-–]\s*(.+)$/);
  if (m) return { type: "SUBFUNCTION", code: `${m[1]}.${m[2]}`, label: m[3]!.trim() };
  m = s.match(/^(\d{2})\s*[-–]\s*(.+)$/);
  if (m) return { type: "FUNCTION", code: m[1]!, label: m[2]!.trim() };
  return null;
}

type Block = "EXCETO" | "INTRA" | null;
/** Linhas que não são função/subfunção: cabeçalhos de bloco (exceto intra / intra), totais e o resíduo "Demais Subfunções". */
const blockOfConta = (c: string): Block => (/^despesas? exceto intra/.test(c) ? "EXCETO" : /^despesas? intra/.test(c) ? "INTRA" : null);
const isTotalizer = (c: string) => /^(total|despesas? (exceto )?intra|despesas? correntes|despesas? de capital)/.test(c);
const isResidual = (c: string) => /^demais subfuncoes/.test(c);

export function parseDcaDespesasFuncao(rows: SiconfiRow[], unit: FetchUnit): { facts: FactInput[]; skipped: number } {
  const nome = textoNormal();
  const cols = new Set(rows.map((r) => nome(r.coluna)));
  const map = new Map<string, FactInput["metric"]>();
  const add = (metric: FactInput["metric"], exact: string, fuzzy: (c: string) => boolean) => {
    const c = pickColumn(cols, [exact], fuzzy);
    if (c) map.set(c, metric);
  };
  add("EXPENSE_COMMITTED", "despesas empenhadas", (c) => /empenhad/.test(c) && !/restos|inscri/.test(c));
  add("EXPENSE_LIQUIDATED", "despesas liquidadas", (c) => /liquidad/.test(c) && !/restos|inscri/.test(c));
  add("EXPENSE_PAID", "despesas pagas", (c) => /^despesas? pagas?$/.test(c));
  const facts: FactInput[] = [];
  const seen = new Set<string>(); // (coluna, função): uma linha por bloco consolidado — repetição não soma duas vezes
  const block = new Map<string, Block>(); // bloco corrente por coluna, na ordem em que a API devolve as linhas
  let skipped = 0;
  for (const r of rows) {
    const col = nome(r.coluna);
    const conta = (r.conta ?? "").trim(), contaNormal = nome(conta);

    // totalizadores e cabeçalhos de bloco: nunca viram fato; os cabeçalhos só dizem em que bloco estamos
    const header = blockOfConta(contaNormal);
    if (header) block.set(col, header);
    if (header || isTotalizer(contaNormal)) { skipped++; continue; }
    // "Demais Subfunções" é resíduo sem código próprio: já está dentro do total da função; guardá-lo geraria dupla contagem
    if (isResidual(contaNormal)) { skipped++; continue; }

    const metric = map.get(col);
    const fromCod = parseFunctionCode(r.cod_conta);
    const fromConta = fromCod ? null : parseFunctionFromConta(conta);
    const cat = fromCod ?? fromConta;
    const value = parseNumber(r.valor);
    // formato antigo informa o bloco no rótulo; o real, nas linhas-cabeçalho
    const rot = nome(r.rotulo);
    const intraByLabel = rot.includes("intra") && !rot.includes("exceto");
    const intra = intraByLabel || block.get(col) === "INTRA"; // intraorçamentária fica à parte: somar com o bloco "exceto intra" duplicaria o consolidado
    if (!metric || !cat || value === null || intra) { skipped++; continue; }
    const key = `${col}|${cat.type}|${cat.code}`;
    if (seen.has(key)) { skipped++; continue; }
    seen.add(key);
    facts.push({
      entity_type: unit.entity.type, entity_code: unit.entity.code, metric,
      category_type: cat.type, category_code: cat.code,
      category_label: fromConta ? fromConta.label : (conta.replace(/^\s*(FU|SF)?[\d.]+\s*[-–]?\s*/i, "").trim() || cat.code),
      period_type: "YEAR", period_year: unit.year, period_number: 0, value, unit: "BRL",
      source_dataset: "DCA-Anexo I-E", source_record_id: `${cat.type === "FUNCTION" ? "FU" : "SF"}${cat.code}|${col}`,
    });
  }
  return { facts, skipped };
}

/**
 * Natureza da despesa (Anexo I-D): "DO3.1.00.00.00.00" é o grupo 3.1 inteiro e "DI3.1.91.00.00.00" a parte paga a outro órgão do
 * próprio ente (modalidade 91, intraorçamentária). Aceita os prefixos da API (DO, DI), o antigo (ND) e o código puro.
 */
export function parseExpenseNature(raw: string | undefined): { group: string; intra: boolean } | null {
  const m = (raw ?? "").trim().match(/^(?:ND|DO|DI)?([34])\.([1-6])(?:\.(\d{2})((?:\.\d{2})*))?$/i);
  if (!m || /[1-9]/.test(m[4] ?? "")) return null; // só o grupo ou a modalidade, sem elemento
  if (m[3] === undefined || m[3] === "00") return { group: `${m[1]}.${m[2]}`, intra: false };
  return m[3] === "91" ? { group: `${m[1]}.${m[2]}`, intra: true } : null;
}

/** Grupo de natureza da despesa: "3.1" Pessoal, "3.2" Juros, "3.3" Outras correntes, "4.4" Investimentos, "4.5" Inversões, "4.6" Amortização. */
export function parseExpenseGroupCode(raw: string | undefined): string | null {
  const n = parseExpenseNature(raw);
  return n && !n.intra ? n.group : null;
}

/** A linha do grupo já inclui o que foi pago a órgãos do próprio ente; esse pedaço sai, como nas despesas por função. */
export function parseDcaDespesasNatureza(rows: SiconfiRow[], unit: FetchUnit): { facts: FactInput[]; skipped: number } {
  const nome = textoNormal();
  const cols = new Set(rows.map((r) => nome(r.coluna)));
  const map = new Map<string, FactInput["metric"]>();
  const add = (metric: FactInput["metric"], exact: string, fuzzy: (c: string) => boolean) => {
    const c = pickColumn(cols, [exact], fuzzy);
    if (c) map.set(c, metric);
  };
  add("EXPENSE_COMMITTED", "despesas empenhadas", (c) => /empenhad/.test(c) && !/restos|inscri/.test(c));
  add("EXPENSE_LIQUIDATED", "despesas liquidadas", (c) => /liquidad/.test(c) && !/restos|inscri/.test(c));
  add("EXPENSE_PAID", "despesas pagas", (c) => /^despesas? pagas?$/.test(c));
  const groups = new Map<string, FactInput>();
  const intra = new Map<string, number>();
  let skipped = 0;
  for (const r of rows) {
    const col = nome(r.coluna);
    const metric = map.get(col);
    const nature = parseExpenseNature(r.cod_conta);
    const value = parseNumber(r.valor);
    const rot = nome(r.rotulo);
    if (!metric || !nature || value === null || (rot.includes("intra") && !rot.includes("exceto"))) { skipped++; continue; }
    const key = `${nature.group}|${col}`;
    if (nature.intra) { intra.set(key, (intra.get(key) ?? 0) + value); continue; }
    if (groups.has(key)) { skipped++; continue; }
    groups.set(key, {
      entity_type: unit.entity.type, entity_code: unit.entity.code, metric, category_type: "EXPENSE_GROUP", category_code: nature.group,
      category_label: nomeDaConta(r.conta, nature.group),
      period_type: "YEAR", period_year: unit.year, period_number: 0, value, unit: "BRL", source_dataset: "DCA-Anexo I-D", source_record_id: key,
    });
  }
  return { facts: [...groups].map(([key, f]) => ({ ...f, value: f.value - (intra.get(key) ?? 0) })), skipped };
}

/** Linhas de dívida do Anexo 02: a API identifica cada uma por `cod_conta`; o texto só serve de reserva. */
function debtLine(r: SiconfiRow, nome: (s: string | null | undefined) => string): "DC" | "DCL" | null {
  if (r.cod_conta === "DividaConsolidada") return "DC";
  if (r.cod_conta === "DividaConsolidadaLiquida") return "DCL";
  if (r.cod_conta) return null; // ex.: DividaConsolidadaPrevidenciaria — outro demonstrativo
  const text = nome(r.conta) || nome(r.rotulo);
  return /^divida consolidada liquida/.test(text) ? "DCL" : /^divida consolidada\s*-?\s*dc\b/.test(text) ? "DC" : null;
}

/**
 * Dívida (RGF, Anexo 02). O relatório de um período repete os anteriores do mesmo ano, uma coluna para cada ("Até o 1º Quadrimestre",
 * "Até o 2º Quadrimestre"…): uma resposta resolve o ano inteiro. "Saldo do exercício anterior" é do ano passado e fica de fora.
 */
export function parseRgfDivida(rows: SiconfiRow[], unit: FetchUnit, periodType: "QUARTER" | "SEMESTER"): { facts: FactInput[]; skipped: number } {
  const nome = textoNormal();
  const facts: FactInput[] = [];
  const seen = new Set<string>();
  let skipped = 0;
  for (const r of rows) {
    const line = debtLine(r, nome);
    const period = nome(r.coluna).match(/^ate o (\d)\D*(quadrimestre|semestre)$/);
    const value = parseNumber(r.valor);
    if (!line || !period || value === null || (period[2] === "semestre") !== (periodType === "SEMESTER") || seen.has(`${line}|${period[1]}`)) { skipped++; continue; }
    seen.add(`${line}|${period[1]}`);
    facts.push({
      entity_type: unit.entity.type, entity_code: unit.entity.code, metric: "DEBT",
      category_type: line === "DCL" ? "DEBT_NET_CONSOLIDATED" : "DEBT_CONSOLIDATED", category_code: line,
      category_label: line === "DCL" ? "Dívida consolidada líquida" : "Dívida consolidada",
      period_type: periodType, period_year: unit.year, period_number: Number(period[1]), value, unit: "BRL",
      source_dataset: "RGF-Anexo 02", source_record_id: line,
    });
  }
  return { facts, skipped };
}

/* ───────────── adaptador ───────────── */

const enc = encodeURIComponent;

export const siconfiAdapter: IGovernmentSource = {
  definition: SICONFI_DEFINITION,
  adapterKey: "siconfi",
  datasets: ["siconfi.dca.receitas", "siconfi.dca.despesas_funcao", "siconfi.dca.despesas_natureza", "siconfi.rgf.divida"],

  async testConnection(ctx) {
    return pingSource(ctx.http, healthUrl(ctx.source, SICONFI_DEFINITION.healthPath));
  },

  async fetchUnit(unit, ctx): Promise<FetchResult> {
    const id = toIdEnte(unit.entity);
    if (unit.dataset.startsWith("siconfi.dca.")) {
      const anexo = unit.dataset === "siconfi.dca.receitas" ? "DCA-Anexo I-C" : unit.dataset === "siconfi.dca.despesas_natureza" ? "DCA-Anexo I-D" : "DCA-Anexo I-E";
      const path = `/dca?an_exercicio=${unit.year}&no_anexo=${enc(anexo)}&id_ente=${id}`;
      const rows = await fetchAll<SiconfiRow>(ctx, path, `siconfi ${anexo}`);
      const parsed = unit.dataset === "siconfi.dca.receitas" ? parseDcaReceitas(rows, unit) : unit.dataset === "siconfi.dca.despesas_natureza" ? parseDcaDespesasNatureza(rows, unit) : parseDcaDespesasFuncao(rows, unit);
      if (rows.length > 0 && parsed.facts.length === 0) {
        throw new AppError("BAD_RESPONSE", `siconfi ${anexo}: ${rows.length} linhas recebidas, nenhuma reconhecida pelo parser v${ctx.source.parserVersion} (colunas/códigos mudaram?) ${describeRows(rows)}`);
      }
      return { facts: parsed.facts, recordsReceived: rows.length, skipped: parsed.skipped, endpoint: path };
    }
    if (unit.dataset === "siconfi.rgf.divida") {
      // Um pedido basta para o ano: o relatório do último período traz também os anteriores. A maioria publica por quadrimestre;
      // cidades com menos de 50 mil habitantes podem publicar por semestre, no demonstrativo simplificado.
      const forms = (back: number) => [
        { per: "Q", pt: "QUARTER", kind: "RGF", n: closedPeriods(unit.year, ctx.now, 3) - back, last: 3 },
        ...(unit.entity.type === "MUNICIPALITY" ? [{ per: "S", pt: "SEMESTER", kind: "RGF Simplificado", n: closedPeriods(unit.year, ctx.now, 2) - back, last: 2 }] as const : []),
      ] as const;
      for (const { per, pt, kind, n, last } of [...forms(0), ...forms(1)]) {
        if (n < 1) continue;
        const path = `/rgf?an_exercicio=${unit.year}&in_periodicidade=${per}&nr_periodo=${n}&co_tipo_demonstrativo=${enc(kind)}&no_anexo=${enc("RGF-Anexo 02")}&co_esfera=${esferaOf(unit.entity)}&co_poder=E&id_ente=${id}`;
        const rows = await fetchAll<SiconfiRow>(ctx, path, "siconfi RGF-Anexo 02");
        if (rows.length === 0) continue;
        const parsed = parseRgfDivida(rows, unit, pt);
        if (parsed.facts.length === 0) throw new AppError("BAD_RESPONSE", `siconfi RGF-Anexo 02: ${rows.length} linhas recebidas, nenhuma reconhecida pelo parser v${ctx.source.parserVersion} ${describeRows(rows)}`);
        // fechou o ano ⇒ os três quadrimestres estão resolvidos (no semestral, o 3º não existe); senão, só os que vieram
        const covers = n === last ? [1, 2, 3] : Array.from({ length: n }, (_, i) => i + 1);
        return { facts: parsed.facts, recordsReceived: rows.length, skipped: parsed.skipped, endpoint: path, covers };
      }
      return { facts: [], recordsReceived: 0, skipped: 0, endpoint: "rgf", covers: [1, 2, 3] };
    }
    throw new AppError("INTERNAL", `siconfi não suporta o dataset ${unit.dataset}`);
  },

  async listEntities(ctx): Promise<EntityCandidate[]> {
    return parseEntes(await fetchAll<EnteRow>(ctx, "/entes", "siconfi entes"));
  },
};

export interface EnteRow { cod_ibge: number | string; ente: string; uf?: string | null; esfera: string; populacao?: number | string | null; cnpj?: string | null }

/** A API responde a esfera com uma letra (U, E, D, M); versões antigas usavam a palavra. */
function enteType(esfera: string): EntityCandidate["type"] | null {
  const e = normalizeText(esfera);
  if (e === "u" || e.startsWith("uniao")) return "COUNTRY";
  if (e === "e" || e === "d" || e === "estado" || e === "distrito federal") return "STATE";
  return e === "m" || e === "municipio" ? "MUNICIPALITY" : null;
}

/**
 * Cadastro de entes. Estados e DF vêm com `uf: "BR"`, então a sigla sai do código do IBGE. A população dos municípios é a
 * estimativa mais recente, mas a dos estados mistura anos e a da União não é a do país: com o cadastro completo, as duas saem
 * da soma dos municípios.
 */
export function parseEntes(rows: EnteRow[]): EntityCandidate[] {
  const out = new Map<string, EntityCandidate>();
  const byUf = new Map<string, number>();
  let cities = 0;
  for (const r of rows) {
    const code = String(r.cod_ibge ?? "").trim();
    const type = enteType(r.esfera ?? "");
    const population = parseNumber(r.populacao ?? null);
    if (!code || !r.ente || !type) continue;
    const uf = UF_BY_CODE[code.slice(0, 2)] ?? null;
    const cnpj = r.cnpj ?? null;
    if (type === "COUNTRY") out.set("COUNTRY:1", { type, code: "1", name: "Brasil", uf: null, population: null, parentCode: null, cnpj });
    else if (type === "STATE" && uf) out.set(`STATE:${code}`, { type, code, name: cleanEnteName(r.ente), uf, population, parentCode: "1", cnpj });
    else if (type === "MUNICIPALITY" && uf && code.length === 7) {
      out.set(`MUNICIPALITY:${code}`, { type, code, name: cleanEnteName(r.ente), uf, population, parentCode: code.slice(0, 2), cnpj });
      byUf.set(code.slice(0, 2), (byUf.get(code.slice(0, 2)) ?? 0) + (population ?? 0));
      cities++;
    }
  }
  if (cities >= 5000) {
    for (const [uf, total] of byUf) { const st = out.get(`STATE:${uf}`); if (st && total > 0) st.population = total; }
    const br = out.get("COUNTRY:1"), all = [...byUf.values()].reduce((a, b) => a + b, 0);
    if (br && all > 0) br.population = all;
  }
  return [...out.values()];
}

/** "Município de Praia Grande", "Prefeitura Municipal de X", "Governo do Estado de São Paulo" → nome simples. */
export function cleanEnteName(raw: string): string {
  return raw
    .replace(/^(Prefeitura Municipal|Munic[ií]pio|Governo do Estado|Estado|Governo do Distrito Federal)\s+(d[eoa]s?\s+)?/i, "")
    .replace(/\s+-\s+[A-Z]{2}$/, "")
    .trim() || raw.trim();
}
