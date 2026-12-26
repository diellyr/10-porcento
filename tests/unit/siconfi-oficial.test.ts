import { describe, expect, it } from "vitest";
import { UF_BY_CODE } from "@/server/core/geo";
import type { FetchContext, FetchUnit } from "@/server/core/interfaces";
import type { FactInput } from "@/server/core/types";
import { fakeFetch } from "@/server/dev/fake-fetch";
import { memoryStack } from "@/server/dev/memory";
import { SourceRuntime } from "@/server/router/runtime";
import { resetRateWindows } from "@/server/sources/http";
import { esferaOf, parseDcaDespesasNatureza, parseDcaReceitas, parseEntes, parseExpenseNature, parseRgfDivida, revenueCodeInfo, siconfiAdapter, type EnteRow } from "@/server/sources/siconfi";
import { DIVIDA_ADAMANTINA_2025, DIVIDA_SP_2025, ENTES, NATUREZA_SP_2025, RECEITA_SP_2016, RECEITA_SP_2025, RECEITA_UNIAO_2021, RECEITA_UNIAO_2025 } from "../fixtures/siconfi-real";

/** Leitura do SICONFI conferida com as linhas oficiais: os totais esperados vêm de OUTRO relatório do Tesouro, não do próprio leitor. */
const uniao = { type: "COUNTRY", code: "1" } as const, sp = { type: "STATE", code: "35" } as const, praiaGrande = { type: "MUNICIPALITY", code: "3541000" } as const;
const unit = (dataset: string, entity: FetchUnit["entity"], year: number): FetchUnit => ({ dataset, entity, year, periodNumber: 0 });
const valor = (facts: FactInput[], code: string) => facts.find((f) => f.category_code === code)?.value;
const nivel1 = (facts: FactInput[]) => facts.filter((f) => /^[12]\.0\.0\.0/.test(f.category_code!)).reduce((a, f) => a + f.value, 0);

describe("receita (DCA, Anexo I-C)", () => {
  it("São Paulo 2025: bruta menos FUNDEB é o total do RREO, e o que circula entre órgãos do estado fica fora", () => {
    const { facts } = parseDcaReceitas(RECEITA_SP_2025, unit("siconfi.dca.receitas", sp, 2025));
    expect(nivel1(facts)).toBeCloseTo(358_946_518_136.71, 1); // RREO, Anexo 01, 6º bimestre de 2025: "Receitas (exceto intraorçamentárias)"
    expect(valor(facts, "1.1.0.0.00.0.0")).toBeCloseTo(308_817_766_033.1 - 40_417_626_862.79, 1);
    expect(facts.some((f) => f.category_code!.startsWith("7"))).toBe(false);
    expect(facts.every((f) => f.metric === "REVENUE_REALIZED")).toBe(true);
  });
  it("a dedução sai do total com qualquer sinal: negativo na União de 2025, positivo na de 2021", () => {
    const f25 = parseDcaReceitas(RECEITA_UNIAO_2025, unit("siconfi.dca.receitas", uniao, 2025)).facts;
    expect(valor(f25, "1.0.0.0.00.0.0")).toBeCloseTo(3_119_324_888_439.1 - 137_526_071_824.7, 0);
    // RREO de 2025: receitas (exceto intra) + refinanciamento da dívida, que lá aparece em linha separada. Diferença de 0,004%
    expect(Math.abs(nivel1(f25) / (3_942_569_605_501.59 + 1_752_413_489_960.23) - 1)).toBeLessThan(0.0005);
    const f21 = parseDcaReceitas(RECEITA_UNIAO_2021, unit("siconfi.dca.receitas", uniao, 2021)).facts;
    expect(Math.abs(nivel1(f21) / (2_602_185_032_328 + 1_647_492_679_205) - 1)).toBeLessThan(0.0005);
  });
  it("código com zero no meio é detalhe, não agregado: não soma duas vezes", () => {
    expect(revenueCodeInfo("RO1.2.2.0.02.0.0")?.level).toBe(5);
    expect(revenueCodeInfo("RO1.9.0.9.00.00.00")?.level).toBe(4);
    const { facts } = parseDcaReceitas(RECEITA_UNIAO_2021, unit("siconfi.dca.receitas", uniao, 2021));
    expect(facts.map((f) => f.category_code)).toEqual(expect.arrayContaining(["1.2.2.0.00.0.0"]));
    expect(facts.some((f) => f.category_code!.startsWith("1.2.2.0.0") && f.category_code !== "1.2.2.0.00.0.0")).toBe(false);
  });
  it("o formato antigo (2016) sai com o mesmo código de hoje, e o nome vem sem o número", () => {
    const { facts } = parseDcaReceitas(RECEITA_SP_2016, unit("siconfi.dca.receitas", sp, 2016));
    expect(facts.map((f) => [f.category_code, f.category_label])).toEqual([
      ["1.0.0.0.00.0.0", "Receitas Correntes"], ["1.2.0.0.00.0.0", "Receitas de Contribuições"], ["1.2.1.0.00.0.0", "Contribuições Sociais"],
    ]);
  });
});

describe("despesa por tipo de gasto (DCA, Anexo I-D)", () => {
  it("São Paulo 2025: a soma dos grupos é o total da despesa por função (Anexo I-E, sem o pago ao próprio estado)", () => {
    const { facts } = parseDcaDespesasNatureza(NATUREZA_SP_2025, unit("siconfi.dca.despesas_natureza", sp, 2025));
    expect(facts.map((f) => f.category_code).sort()).toEqual(["3.1", "3.2", "3.3", "4.4", "4.5", "4.6"]);
    expect(facts.reduce((a, f) => a + f.value, 0)).toBeCloseTo(355_439_276_197.86, 1);
    expect(facts.find((f) => f.category_code === "3.1")).toMatchObject({ category_type: "EXPENSE_GROUP", metric: "EXPENSE_LIQUIDATED", category_label: "Pessoal e Encargos Sociais" });
  });
  it("só o grupo e a modalidade 91 contam: modalidade comum e elemento são detalhe", () => {
    expect(parseExpenseNature("DO3.1.00.00.00.00")).toEqual({ group: "3.1", intra: false });
    expect(parseExpenseNature("DI3.1.91.00.00.00")).toEqual({ group: "3.1", intra: true });
    for (const c of ["DO3.1.90.00.00.00", "DO3.1.90.01.00.00", "DI3.1.91.13.00.00", "TotalDespesas", undefined]) expect(parseExpenseNature(c), String(c)).toBeNull();
  });
});

describe("dívida (RGF, Anexo 02)", () => {
  it("um relatório traz os três quadrimestres; o saldo do ano anterior e as outras linhas ficam fora", () => {
    const { facts } = parseRgfDivida(DIVIDA_SP_2025, unit("siconfi.rgf.divida", sp, 2025), "QUARTER");
    expect(facts.filter((f) => f.category_code === "DC").map((f) => [f.period_number, f.value])).toEqual([[1, 380_851_632_137.25], [2, 384_243_055_079.01], [3, 382_603_718_968.85]]);
    expect(facts.filter((f) => f.category_type === "DEBT_NET_CONSOLIDATED").map((f) => f.value)).toEqual([306_933_956_645.12, 314_792_804_685.91, 330_471_301_118.9]);
    expect(facts).toHaveLength(6);
  });
  it("cidade pequena publica por semestre, e o caixa maior que a dívida deixa a líquida negativa", () => {
    const { facts } = parseRgfDivida(DIVIDA_ADAMANTINA_2025, unit("siconfi.rgf.divida", { type: "MUNICIPALITY", code: "3500105" }, 2025), "SEMESTER");
    expect(facts.map((f) => [f.category_code, f.period_type, f.period_number, f.value])).toEqual([
      ["DC", "SEMESTER", 1, 20_914_818.68], ["DC", "SEMESTER", 2, 22_953_217.91], ["DCL", "SEMESTER", 1, -97_218_479.83], ["DCL", "SEMESTER", 2, -68_925_467.28],
    ]);
  });
  it("o Distrito Federal é pedido como estado", () => {
    expect([uniao, sp, { type: "STATE", code: "53" }, praiaGrande].map(esferaOf)).toEqual(["U", "E", "E", "M"]);
  });

  type Rota = { q: Record<string, string>; items: unknown[] };
  /** Pedidos feitos à API para um ente e um ano, com o que ela responderia. */
  async function pedidos(entity: FetchUnit["entity"], year: number, now: string, rotas: Rota[]) {
    resetRateWindows();
    const s = memoryStack(), ff = fakeFetch([{ match: /\/rgf\?/, body: (u: string) => { const p = new URL(u).searchParams; return { items: rotas.find((r) => Object.entries(r.q).every(([k, v]) => p.get(k) === v))?.items ?? [], hasMore: false }; } }]);
    const rt = new SourceRuntime({ registry: s.registry, fetchImpl: ff.impl, sleep: async () => undefined, now: () => new Date(now), env: {} });
    await s.registry.ensureSources(rt.adapters.map((a) => a.definition));
    const ctx: FetchContext = await rt.context((await s.registry.getBySlug("siconfi"))!);
    const r = await siconfiAdapter.fetchUnit(unit("siconfi.rgf.divida", entity, year), ctx);
    return { r, chamadas: ff.calls.map((c) => { const p = new URL(c.url).searchParams; return `${p.get("in_periodicidade")}${p.get("nr_periodo")} ${p.get("co_tipo_demonstrativo")} ${p.get("co_esfera")}`; }) };
  }
  it("ano fechado: um pedido só, e os três períodos ficam resolvidos", async () => {
    const { r, chamadas } = await pedidos(sp, 2025, "2026-12-26T12:00:00Z", [{ q: { in_periodicidade: "Q", nr_periodo: "3" }, items: DIVIDA_SP_2025 }]);
    expect(chamadas).toEqual(["Q3 RGF E"]); expect(r.covers).toEqual([1, 2, 3]); expect(r.facts).toHaveLength(6);
  });
  it("ano em andamento: pede o último quadrimestre encerrado e só marca os que vieram", async () => {
    const { r, chamadas } = await pedidos(sp, 2026, "2026-09-10T12:00:00Z", [{ q: { in_periodicidade: "Q", nr_periodo: "2" }, items: DIVIDA_SP_2025.filter((x) => !x.coluna.includes("3º")) }]);
    expect(chamadas).toEqual(["Q2 RGF E"]); expect(r.covers).toEqual([1, 2]); expect(r.facts).toHaveLength(4);
  });
  it("cidade pequena: tenta o quadrimestral e acha o semestral simplificado", async () => {
    const { r, chamadas } = await pedidos({ type: "MUNICIPALITY", code: "3500105" }, 2025, "2026-12-26T12:00:00Z", [{ q: { in_periodicidade: "S", nr_periodo: "2" }, items: DIVIDA_ADAMANTINA_2025 }]);
    expect(chamadas).toEqual(["Q3 RGF M", "S2 RGF Simplificado M"]); expect(r.covers).toEqual([1, 2, 3]); expect(r.facts).toHaveLength(4);
  });
  it("sem relatório publicado: poucos pedidos e resposta vazia, sem erro", async () => {
    const { r, chamadas } = await pedidos(praiaGrande, 2025, "2026-12-26T12:00:00Z", []);
    expect(chamadas).toEqual(["Q3 RGF M", "S2 RGF Simplificado M", "Q2 RGF M", "S1 RGF Simplificado M"]);
    expect(r).toMatchObject({ facts: [], covers: [1, 2, 3] });
  });
});

describe("cadastro de entes", () => {
  it("lê a esfera por letra e tira a sigla do código do IBGE", () => {
    const out = parseEntes(ENTES as EnteRow[]);
    expect(out.map((e) => [e.type, e.code, e.name, e.uf])).toEqual([
      ["COUNTRY", "1", "Brasil", null], ["STATE", "35", "São Paulo", "SP"], ["STATE", "53", "Distrito Federal", "DF"],
      ["MUNICIPALITY", "3541000", "Praia Grande", "SP"], ["MUNICIPALITY", "3541406", "Presidente Prudente", "SP"], ["MUNICIPALITY", "3548500", "Santos", "SP"],
    ]);
  });
  it("com o cadastro completo, a população do estado e do país é a soma dos municípios; incompleto, fica a do cadastro", () => {
    const ufs = Object.keys(UF_BY_CODE), cidades = Array.from({ length: 5570 }, (_, i): EnteRow => ({ cod_ibge: `${ufs[i % 27]}${String(i).padStart(5, "0")}`, ente: `Cidade ${i}`, uf: "X", esfera: "M", populacao: 1000 }));
    const base = [...(ENTES as EnteRow[]).filter((e) => e.esfera !== "M"), ...cidades];
    const por = (l: EnteRow[], id: string) => parseEntes(l).find((e) => `${e.type}:${e.code}` === id)!.population;
    expect(por(base, "COUNTRY:1")).toBe(5_570_000);
    expect(por(base, "STATE:35")).toBe(1000 * cidades.filter((c) => String(c.cod_ibge).startsWith("35")).length);
    expect(por(base.slice(0, 100), "STATE:35")).toBe(46_024_937);
    expect(por(base.slice(0, 100), "COUNTRY:1")).toBeNull(); // o cadastro traz 8,5 milhões para a União, que não é a população do país
  });
});
