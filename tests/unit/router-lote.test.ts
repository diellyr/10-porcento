import { AsyncLocalStorage } from "node:async_hooks";
import { describe, expect, it } from "vitest";
import type { QuerySpec } from "@/server/core/query-spec";
import { fakeFetch, type FakeRoute } from "@/server/dev/fake-fetch";
import { memoryStack } from "@/server/dev/memory";
import { QueryRouter } from "@/server/router/query-router";
import { SourceRuntime } from "@/server/router/runtime";
import { buildOverview } from "@/server/services/overview";
import { resetRateWindows } from "@/server/sources/http";
import { dcaDespesasRows, dcaReceitasRows } from "../fixtures/siconfi";
import { DIVIDA_SP_2025 } from "../fixtures/siconfi-real";

/** Uma página do portal junta várias consultas: aqui se conta quantas vezes a fonte e o banco são chamados por visita. */
const sp = { type: "STATE" as const, code: "35", name: "São Paulo", uf: "SP" };
const base = { entity_type: "STATE", entity_code: "35", year_from: 2025, year_to: 2025 } as const;
const receita = { ...base, kind: "breakdown", metric: "REVENUE_REALIZED", category_type: "REVENUE_SOURCE" } as QuerySpec;
const despesa = { ...base, kind: "breakdown", metric: "EXPENSE_LIQUIDATED", category_type: "FUNCTION" } as QuerySpec;
const divida = { ...base, kind: "series", metric: "DEBT", category_type: "DEBT_CONSOLIDATED" } as QuerySpec;

const dca = (publicado: (ano: number) => boolean = () => true): FakeRoute => ({
  match: /\/dca\?/, body: (u: string) => {
    const p = new URL(u).searchParams, ano = Number(p.get("an_exercicio"));
    return { items: !publicado(ano) ? [] : p.get("no_anexo") === "DCA-Anexo I-C" ? dcaReceitasRows : dcaDespesasRows, hasMore: false };
  },
});
const rgf = (linhas: typeof DIVIDA_SP_2025 = DIVIDA_SP_2025): FakeRoute => ({ match: /\/rgf\?/, body: (u: string) => ({ items: new URL(u).searchParams.get("in_periodicidade") === "Q" ? linhas : [], hasMore: false }) });

async function monta(rotas: FakeRoute[], now = "2026-12-26T12:00:00Z") {
  resetRateWindows();
  const s = memoryStack(), ff = fakeFetch(rotas);
  const runtime = new SourceRuntime({ registry: s.registry, fetchImpl: ff.impl, sleep: async () => undefined, now: () => new Date(now), env: {} });
  const router = new QueryRouter({ data: s.data, cache: s.cache, registry: s.registry, runtime });
  await router.ensureRegistry();
  await s.data.upsertEntities([{ type: "COUNTRY", code: "1", name: "Brasil", uf: null, population: null, parentCode: null }, { ...sp, population: null, parentCode: "1" }], "seed");
  // conta as idas ao banco; o que um método chama por dentro (a gravação em lote usa a simples, na versão em memória) é a mesma ida
  const banco: string[] = [], dentro = new AsyncLocalStorage<boolean>();
  const vigia = (nome: string, alvo: object) => {
    const o = alvo as Record<string, unknown>;
    for (const k of Object.getOwnPropertyNames(Object.getPrototypeOf(alvo)).concat(Object.keys(alvo))) {
      const f = o[k]; if (k === "constructor" || k === "findEntity" || typeof f !== "function") continue; // o cadastro de lugares fica na memória do servidor (data.ts)
      o[k] = (...a: unknown[]) => { if (!dentro.getStore()) banco.push(`${nome}.${k}`); return dentro.run(true, () => (f as (...x: unknown[]) => unknown).apply(alvo, a)); };
    }
  };
  vigia("data", s.data); if ((s.cache as object) !== (s.data as object)) vigia("cache", s.cache); vigia("registry", s.registry);
  return { ...s, router, banco, chamadas: ff.calls };
}

describe("várias consultas de uma vez", () => {
  it("respondem na ordem pedida, cada uma com os seus fatos, e a mesma unidade é buscada uma vez", async () => {
    const m = await monta([dca(), rgf()]);
    const [a, b, c, d] = await m.router.executeMany([divida, despesa, receita, despesa]);
    expect(a!.facts.every((f) => f.metric === "DEBT")).toBe(true); expect(a!.facts).toHaveLength(3);
    expect(b!.facts.map((f) => f.categoryCode).sort()).toEqual(["10", "12"]); expect(d!.facts).toEqual(b!.facts);
    expect(c!.facts.length).toBeGreaterThan(0); expect(c!.facts.every((f) => f.metric === "REVENUE_REALIZED")).toBe(true);
    expect(m.chamadas.map((x) => new URL(x.url).pathname.split("/").at(-1)).sort()).toEqual(["dca", "dca", "rgf"]);
  });
  it("a segunda visita sai inteira do que está salvo, sem tocar a fonte", async () => {
    const m = await monta([dca(), rgf()]);
    await m.router.executeMany([receita, despesa, divida]);
    const antes = m.chamadas.length;
    const r = await m.router.executeMany([receita, despesa, divida]);
    expect(r.map((x) => x.freshness)).toEqual(["cached", "cached", "cached"]); expect(m.chamadas).toHaveLength(antes);
  });
  it("uma fonte fora do ar não derruba as outras respostas", async () => {
    const m = await monta([dca(), { match: /\/rgf\?/, status: 503, text: "fora" }]);
    const [r, d] = await m.router.executeMany([receita, divida]);
    expect(r!.freshness).toBe("fresh"); expect(d!.freshness).toBe("unavailable"); expect(d!.notice).toMatch(/temporariamente indisponível/);
  });
});

describe("dívida: um relatório resolve o ano", () => {
  it("ano fechado: um pedido, três períodos cobertos, nada a buscar depois", async () => {
    const m = await monta([rgf()]);
    const r = await m.router.execute(divida);
    expect(r.facts.map((f) => [f.periodNumber, f.value])).toEqual([[1, 380_851_632_137.25], [2, 384_243_055_079.01], [3, 382_603_718_968.85]]);
    expect(m.chamadas).toHaveLength(1);
    expect(m.store.coverage.map((c) => [c.periodNumber, c.status]).sort()).toEqual([[1, "OK"], [2, "OK"], [3, "OK"]]);
  });
  it("ano em andamento: só pede e só marca os quadrimestres encerrados", async () => {
    const m = await monta([rgf(DIVIDA_SP_2025.filter((x) => !x.coluna.includes("3º")))], "2026-09-20T12:00:00Z");
    const r = await m.router.execute({ ...divida, year_from: 2026, year_to: 2026 });
    expect(m.chamadas).toHaveLength(1); expect(r.facts).toHaveLength(2);
    expect(m.store.coverage.map((c) => c.periodNumber).sort()).toEqual([1, 2]);
  });
  it("sem relatório: fica anotado como vazio, para não perguntar de novo a cada visita", async () => {
    const m = await monta([rgf([])]);
    await m.router.execute(divida);
    const n = m.chamadas.length;
    await m.router.execute(divida);
    expect(m.chamadas).toHaveLength(n); expect(new Set(m.store.coverage.map((c) => c.status))).toEqual(new Set(["EMPTY"]));
  });
});

describe("resumo de um lugar", () => {
  it("primeira visita: três pedidos à fonte e poucas idas ao banco (o plano gratuito da Cloudflare aceita 50 por visita)", async () => {
    const m = await monta([dca(), rgf()]);
    m.banco.length = 0;
    const o = await buildOverview(m.router, sp, 2025);
    expect(o.indicators.map((i) => [i.key, i.year, i.value !== null])).toEqual([["revenue", 2025, true], ["expense", 2025, true], ["result", 2025, true], ["debt", 2025, true]]);
    expect(m.chamadas).toHaveLength(3);
    expect(m.chamadas.length + m.banco.length, m.banco.join(" ")).toBeLessThanOrEqual(25);
  });
  it("ano ainda não publicado: usa o anterior só para o que faltou, e diz o ano", async () => {
    const m = await monta([dca((ano) => ano <= 2024), rgf()]);
    m.banco.length = 0;
    const o = await buildOverview(m.router, sp, 2025);
    expect(o.indicators.map((i) => [i.key, i.year])).toEqual([["revenue", 2024], ["expense", 2024], ["result", 2024], ["debt", 2025]]);
    expect(m.chamadas.filter((c) => c.url.includes("/rgf?"))).toHaveLength(1);
    expect(m.chamadas.length + m.banco.length, m.banco.join(" ")).toBeLessThanOrEqual(40);
  });
});
