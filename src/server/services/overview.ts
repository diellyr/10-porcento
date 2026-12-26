import { formatBRLCompact } from "@/lib/format";
import { METRIC_INFO } from "../core/catalog-info";
import type { IQueryEngine, QueryResult } from "../core/interfaces";
import type { QuerySpec } from "../core/query-spec";
import type { Entity, FiscalMetric, Provenance } from "../core/types";
import { aggregatePoints, breakdown, totalOf, type BreakdownItem } from "./views";

export interface Indicator {
  key: "revenue" | "expense" | "result" | "debt";
  label: string;
  metric: FiscalMetric | null;
  /** concept explicitly shown to the user, so different accounting concepts are never silently mixed */
  concept: string;
  glossary: string;
  value: number | null;
  year: number | null;
  /** ressalva sobre o próprio número (ex.: resultado positivo só porque os empréstimos contam como receita) */
  remark?: string | null;
  freshness: QueryResult["freshness"] | "unavailable";
  notice: string | null;
  provenance: Provenance[];
}

export interface Overview { entity: { type: string; code: string; name: string; uf: string | null }; year: number; indicators: Indicator[]; generatedAt: string }

type Base = Omit<QuerySpec, "year_from" | "year_to">;
type Pick1 = (r: QueryResult, y: number) => number | null;
type Probe = { result: QueryResult; value: number | null; year: number | null };
interface Want { base: Base; pick: Pick1 }

const emptyResult = (base: Base, year: number): QueryResult => ({
  spec: { ...base, year_from: year, year_to: year } as QuerySpec, facts: [], provenance: [], freshness: "unavailable",
  notice: "Os dados oficiais não estão disponíveis no momento.", diagnostics: [], generatedAt: new Date().toISOString(),
});

/** Consultas de uma vez quando o motor sabe; uma falha não derruba as outras. */
async function ask(engine: IQueryEngine, specs: QuerySpec[]): Promise<Array<QueryResult | null>> {
  if (engine.executeMany) {
    const all = await engine.executeMany(specs).catch(() => null);
    if (all) return all;
  }
  return Promise.all(specs.map((s) => engine.execute(s).catch(() => null)));
}

/** Tenta o ano pedido e, para o que a fonte ainda não publicou, o anterior (informando o ano realmente usado). */
async function probe(engine: IQueryEngine, wants: Want[], year: number, tries = 2): Promise<Probe[]> {
  const out: Probe[] = wants.map((w) => ({ result: emptyResult(w.base, year), value: null, year: null }));
  let open = wants.map((_, i) => i);
  for (let t = 0; t < tries && open.length; t++) {
    const y = year - t;
    const results = await ask(engine, open.map((i) => ({ ...wants[i]!.base, year_from: y, year_to: y }) as QuerySpec));
    open = open.filter((i, k) => {
      const result = results[k];
      if (!result) return true;
      const value = wants[i]!.pick(result, y);
      out[i] = { result, value, year: y };
      return value === null;
    });
  }
  return out;
}

const totalPick: Pick1 = (r, y) => totalOf(aggregatePoints(r.facts), y);
const stockPick: Pick1 = (r, y) => aggregatePoints(r.facts).find((p) => p.year === y)?.value ?? null;
/** Empréstimos que entraram no ano (origem 2.1, operações de crédito): contam como receita orçamentária, mas são dívida nova. */
const loansOf = (r: QueryResult, y: number) => aggregatePoints(r.facts).filter((p) => p.year === y && /^2\.1\.0(\.0+)*$/.test(p.categoryCode ?? "")).reduce((a, p) => a + p.value, 0);

export async function buildOverview(engine: IQueryEngine, entity: Pick<Entity, "type" | "code" | "name" | "uf">, year: number): Promise<Overview> {
  const common = { kind: "breakdown" as const, entity_type: entity.type as QuerySpec["entity_type"], entity_code: entity.code };
  const isUnion = entity.type === "COUNTRY";
  const want = (metric: FiscalMetric, category_type: string, pick: Pick1 = totalPick, kind: "breakdown" | "series" = "breakdown"): Want =>
    ({ base: { ...common, kind, metric, category_type } as Base, pick });

  const wants = [
    want("REVENUE_REALIZED", "REVENUE_SOURCE"),
    want("EXPENSE_LIQUIDATED", "FUNCTION"),
    want("DEBT", "DEBT_CONSOLIDATED", stockPick, "series"),
  ];
  let [rev, exp, debt] = await probe(engine, wants, year) as [Probe, Probe, Probe];
  let debtConcept = isUnion ? "Dívida consolidada da União (último período do ano)" : "Dívida consolidada (último período do ano)";
  if (isUnion) {
    // Sem o dado no SICONFI, a União tem as fontes federais: Receita por tributo, Transparência por órgão e Tesouro para a dívida.
    const plans = [
      { missing: rev.value === null, want: want("REVENUE_REALIZED", "TAX"), use: (p: Probe) => { rev = p; } },
      { missing: exp.value === null, want: want("EXPENSE_LIQUIDATED", "AGENCY"), use: (p: Probe) => { exp = p; } },
      { missing: debt.value === null, want: want("DEBT", "DEBT_FEDERAL", stockPick, "series"), use: (p: Probe) => { debt = p; debtConcept = "Dívida Pública Federal"; } },
    ].filter((p) => p.missing);
    const found = await probe(engine, plans.map((p) => p.want), year);
    plans.forEach((p, i) => { if (found[i]!.value !== null) p.use(found[i]!); });
  }

  const sameYear = rev.year !== null && rev.year === exp.year;
  const result = rev.value !== null && exp.value !== null && sameYear ? Math.round((rev.value - exp.value) * 100) / 100 : null;
  const loans = result !== null ? loansOf(rev.result, rev.year!) : 0;
  // saldo positivo que existe só porque o governo tomou empréstimos: dizer isso é parte do número
  const remark = result !== null && result > 0 && result < loans
    ? `A conta inclui ${formatBRLCompact(loans)} de empréstimos, que são dívida nova. Sem eles, faltariam ${formatBRLCompact(loans - result)}.` : null;
  const mk = (i: Omit<Indicator, "freshness" | "notice" | "provenance" | "year" | "value">, p: Probe[], value: number | null, y: number | null): Indicator => ({
    ...i, value, year: y,
    freshness: value === null ? "unavailable" : p.some((x) => x.result.freshness === "stale") ? "stale" : p[0]!.result.freshness,
    notice: p.map((x) => x.result.notice).find(Boolean) ?? (value === null ? "Dado oficial ainda não disponível para este período." : null),
    provenance: p.flatMap((x) => x.result.provenance),
  });
  return {
    entity: { type: entity.type, code: entity.code, name: entity.name, uf: entity.uf },
    year,
    generatedAt: new Date().toISOString(),
    indicators: [
      mk({ key: "revenue", label: "Arrecadação", metric: "REVENUE_REALIZED", concept: "Receita arrecadada, já sem o que é repassado por lei a outros governos e ao FUNDEB; inclui empréstimos", glossary: METRIC_INFO.REVENUE_REALIZED.glossary }, [rev], rev.value, rev.year),
      mk({ key: "expense", label: "Despesas", metric: "EXPENSE_LIQUIDATED", concept: "Despesa liquidada (serviço/produto entregue)", glossary: METRIC_INFO.EXPENSE_LIQUIDATED.glossary }, [exp], exp.value, exp.year),
      mk({ key: "result", label: "Resultado", metric: null, concept: "Receita arrecadada menos despesa liquidada, no mesmo ano", glossary: "resultado-orcamentario", remark }, [rev, exp], result, sameYear ? rev.year : null),
      mk({ key: "debt", label: "Dívida", metric: "DEBT", concept: debtConcept, glossary: METRIC_INFO.DEBT.glossary }, [debt], debt.value, debt.year),
    ],
  };
}

export interface Per100 {
  entity: { type: string; code: string; name: string };
  side: "expense" | "revenue";
  lens: string;
  metric: FiscalMetric;
  year: number;
  total: number | null;
  items: BreakdownItem[];
  freshness: QueryResult["freshness"];
  notice: string | null;
  provenance: Provenance[];
}

export async function buildPer100(
  engine: IQueryEngine, entity: Pick<Entity, "type" | "code" | "name">, o: { side: "expense" | "revenue"; lens: "function" | "nature" | "origin" | "tax"; year: number; metric?: FiscalMetric },
): Promise<Per100> {
  const metric: FiscalMetric = o.metric ?? (o.side === "expense" ? "EXPENSE_LIQUIDATED" : "REVENUE_REALIZED");
  const categoryType = { function: "FUNCTION", nature: "EXPENSE_GROUP", origin: "REVENUE_SOURCE", tax: "TAX" }[o.lens];
  let usedYear = o.year;
  let res: QueryResult | null = null;
  let b: ReturnType<typeof breakdown> = { items: [], total: 0 };
  for (let i = 0; i < 2 && b.items.length === 0; i++) {
    usedYear = o.year - i;
    res = await engine.execute({ kind: "breakdown", entity_type: entity.type as QuerySpec["entity_type"], entity_code: entity.code, metric, category_type: categoryType, year_from: usedYear, year_to: usedYear });
    b = breakdown(aggregatePoints(res.facts), usedYear, { lens: o.lens });
  }
  return {
    entity: { type: entity.type, code: entity.code, name: entity.name }, side: o.side, lens: o.lens, metric, year: usedYear,
    total: b.items.length ? b.total : null, items: b.items, freshness: res!.freshness, notice: res!.notice, provenance: res!.provenance,
  };
}
