import { AppError, publicMessage } from "../core/errors";
import { DATASETS, type DatasetDef } from "../core/datasets";
import type {
  CachedQueryInput, CoverageEntry, FetchUnit, ICacheRepository, IDataRepository, IGovernmentSource, IQueryEngine, ISourceRegistry, QueryResult,
} from "../core/interfaces";
import { normalizeSpec, queryHash, type QuerySpec } from "../core/query-spec";
import type { Entity, Fact, Provenance, SourceRecord } from "../core/types";
import { CatalogService } from "./catalog";
import { Lote } from "./lote";
import { SourceRuntime } from "./runtime";
import { applyPersistencePolicy, validateFacts } from "./validate";

export interface RouterOptions {
  /** máximo de unidades buscadas em fontes externas por consulta (o resto fica `partial` e é completado na próxima) */
  maxUnitsPerQuery: number;
  /** orçamento de tempo para buscas externas em uma consulta */
  maxExternalMs: number;
  /** TTL de resultado vazio (cache negativo), em minutos */
  emptyTtlMinutes: number;
  /** anos fechados há mais de 1 ano mudam pouco: TTL multiplicado */
  historicalTtlMultiplier: number;
}

export const DEFAULT_ROUTER_OPTIONS: RouterOptions = { maxUnitsPerQuery: 14, maxExternalMs: 25_000, emptyTtlMinutes: 360, historicalTtlMultiplier: 7 };

interface Plan { unit: FetchUnit; ds: DatasetDef }

/** Leitura da lista de fontes aceita pelo roteador (o painel administrativo sempre lê a atual). */
const SOURCES_MAX_AGE_MS = 5_000;
/** Conjuntos de dados buscados ao mesmo tempo (o Cloudflare aceita até seis conexões abertas por visita). */
const PARALLEL = 3;

type Outcome =
  | { state: "ok"; sourceId: string; ttlMinutes: number }
  | { state: "partial"; sourceId: string }
  | { state: "failed"; reason: AppError["kind"] }
  | { state: "deferred" };
/** Uma unidade que falta buscar; consultas diferentes que precisam dela dividem o mesmo trabalho. */
interface Work { plan: Plan; entity: Entity; diagnostics: string[]; done?: Outcome }
interface Ask { spec: QuerySpec; hash: string; entity: Entity; plans: Plan[]; works: Work[] }

export interface RouterDeps {
  data: IDataRepository;
  cache: ICacheRepository;
  registry: ISourceRegistry;
  runtime: SourceRuntime;
  options?: Partial<RouterOptions>;
}

const fmtDate = (iso: string) => new Date(iso).toLocaleDateString("pt-BR", { timeZone: "America/Sao_Paulo" });

/** Datasets capazes de responder à consulta. */
export function datasetsFor(spec: QuerySpec): DatasetDef[] {
  return Object.values(DATASETS).filter(
    (d) => d.metrics.includes(spec.metric) && d.entityTypes.includes(spec.entity_type) && (!spec.category_type || d.categoryTypes.includes(spec.category_type)) &&
      (!spec.category_code || !d.categoryCodes || d.categoryCodes.includes(spec.category_code)),
  );
}

export function planUnits(spec: QuerySpec, entity: Entity, now: Date): Plan[] {
  const plans: Plan[] = [];
  for (const ds of datasetsFor(spec)) {
    for (let year = spec.year_from; year <= spec.year_to; year++) {
      if (!ds.availableForYear(year, now)) continue;
      for (const periodNumber of ds.periods(year, now)) {
        plans.push({ ds, unit: { dataset: ds.id, entity: { type: entity.type, code: entity.code, name: entity.name }, year, periodNumber } });
      }
    }
  }
  return plans;
}

export class QueryRouter implements IQueryEngine {
  private opts: RouterOptions;
  private data: IDataRepository;
  private cache: ICacheRepository;
  private registry: ISourceRegistry;
  private runtime: SourceRuntime;
  readonly catalog: CatalogService;
  private registered = false;

  constructor(deps: RouterDeps) {
    this.opts = { ...DEFAULT_ROUTER_OPTIONS, ...deps.options };
    ({ data: this.data, cache: this.cache, registry: this.registry, runtime: this.runtime } = deps);
    this.catalog = new CatalogService(this.data, this.registry, this.runtime);
  }

  /** Primeira execução: cadastra as fontes no Source Registry (idempotente). */
  async ensureRegistry() {
    if (this.registered) return;
    await this.registry.ensureSources(this.runtime.adapters.filter((a) => !a.template).map((a) => a.definition));
    this.registered = true;
  }

  async execute(input: unknown, o: { forceRefresh?: boolean; sourceSlug?: string } = {}): Promise<QueryResult> {
    return (await this.run([input], o))[0]!;
  }

  /**
   * Várias consultas de uma vez (as de uma página). As leituras de cache e cobertura viram uma só, e cada unidade é buscada
   * no máximo uma vez, mesmo que duas consultas precisem dela.
   */
  async executeMany(inputs: unknown[]): Promise<QueryResult[]> {
    return this.run(inputs, {});
  }

  private async run(inputs: unknown[], o: { forceRefresh?: boolean; sourceSlug?: string }): Promise<QueryResult[]> {
    const started = Date.now();
    const now = this.runtime.now();
    const specs = inputs.map((i) => normalizeSpec(i));
    await this.ensureRegistry();
    const asks: Ask[] = [];
    for (const spec of specs) asks.push({ spec, hash: queryHash(spec), entity: await this.entityOf(spec), plans: [], works: [] });

    const lote = new Lote(this.registry, this.cache, now);
    try {
      // 1) cache de consulta (caminho rápido)
      const cached = new Map((o.forceRefresh ? [] : await this.cache.getQueries([...new Set(asks.map((a) => a.hash))])).map((q) => [q.queryHash, q]));
      const hitOf = (a: Ask) => { const q = cached.get(a.hash); return q && new Date(q.expiresAt) > now ? q : null; };

      // 2) cobertura por unidade (reuso entre consultas diferentes) e 3) busca do que falta
      const missing = asks.filter((a) => !hitOf(a));
      const sources = await this.registry.list({ maxAgeMs: SOURCES_MAX_AGE_MS });
      if (missing.length) {
        const works = await this.pendingWorks(missing, now, !!o.forceRefresh);
        await this.fetchAll(works, sources, o.sourceSlug, now, lote);
      }

      const complete: CachedQueryInput[] = [];
      const results = await Promise.all(asks.map(async (ask) => {
        const hit = hitOf(ask);
        if (hit) {
          const facts = await this.data.queryFacts(ask.spec);
          await this.cache.touchQuery(ask.hash);
          await this.logRouter(lote, hit.sourceId, ask.spec, true, true, started);
          return this.result(ask.spec, facts, "cached", null, [], now, sources);
        }
        return this.answer(ask, sources, now, started, lote, complete);
      }));
      // só consolida no cache de consulta o que foi resolvido por inteiro
      await this.cache.putQueries([...new Map(complete.map((q) => [q.hash, q])).values()]);
      return results;
    } finally {
      await lote.flush();
    }
  }

  private async entityOf(spec: QuerySpec): Promise<Entity> {
    const ref = { type: spec.entity_type, code: spec.entity_code };
    let entity = await this.data.findEntity(ref);
    if (!entity) {
      await this.catalog.ensure();
      entity = await this.data.findEntity(ref);
    }
    if (!entity) throw new AppError("NOT_FOUND", `Ente ${spec.entity_type}:${spec.entity_code} não existe no cadastro`);
    return entity;
  }

  /** Planeja as unidades de cada consulta e devolve as que ainda não têm cobertura válida, sem repetição. */
  private async pendingWorks(asks: Ask[], now: Date, force: boolean): Promise<Work[]> {
    const works = new Map<string, Work>();
    const byEntity = new Map<string, Ask[]>();
    for (const a of asks) {
      a.plans = planUnits(a.spec, a.entity, now);
      byEntity.set(a.entity.id, [...(byEntity.get(a.entity.id) ?? []), a]);
    }
    for (const [entityId, group] of byEntity) {
      const keys = group.flatMap((a) => a.plans.map((p) => ({ dataset: p.unit.dataset, year: p.unit.year, periodNumber: p.unit.periodNumber })));
      const coverage = force ? [] : await this.cache.getCoverage(entityId, keys);
      for (const a of group) {
        for (const plan of a.plans) {
          if (coverage.some((c) => this.coversUnit(c, plan.unit, now))) continue;
          const key = `${entityId}|${plan.unit.dataset}|${plan.unit.year}|${plan.unit.periodNumber}`;
          const work = works.get(key) ?? { plan, entity: a.entity, diagnostics: [] };
          works.set(key, work);
          a.works.push(work);
        }
      }
    }
    return [...works.values()];
  }

  /**
   * Busca as unidades pendentes. Cada grupo (ente × conjunto × ano) anda em sequência, porque uma resposta pode resolver as
   * unidades seguintes do grupo; grupos diferentes andam em paralelo.
   */
  private async fetchAll(works: Work[], sources: SourceRecord[], only: string | undefined, now: Date, lote: Lote) {
    const groups = new Map<string, Work[]>();
    for (const w of works) {
      const k = `${w.entity.id}|${w.plan.unit.dataset}|${w.plan.unit.year}`;
      groups.set(k, [...(groups.get(k) ?? []), w]);
    }
    const queue = [...groups.values()];
    const deadline = Date.now() + this.opts.maxExternalMs;
    let calls = 0;
    const worker = async () => {
      for (let group = queue.shift(); group; group = queue.shift()) {
        for (const w of group) {
          if (w.done) continue;
          if (calls >= this.opts.maxUnitsPerQuery || Date.now() > deadline) { w.done = { state: "deferred" }; continue; }
          calls++;
          const open = group.filter((g) => !g.done).map((g) => g.plan.unit.periodNumber);
          const r = await this.fetchWithFallback(w, open, sources, only, now, lote);
          w.done = r.outcome;
          for (const g of group) if (!g.done && r.covers.includes(g.plan.unit.periodNumber)) g.done = r.outcome;
        }
      }
    };
    await Promise.all(Array.from({ length: Math.min(PARALLEL, queue.length) }, worker));
  }

  private async answer(ask: Ask, sources: SourceRecord[], now: Date, started: number, lote: Lote, complete: CachedQueryInput[]): Promise<QueryResult> {
    const { spec } = ask;
    const outcomes = ask.works.map((w) => w.done!);
    const diagnostics = [...new Set(ask.works.flatMap((w) => w.diagnostics))];
    const reasons = new Set(outcomes.flatMap((r) => (r.state === "failed" ? [r.reason] : [])));
    const fetched = outcomes.filter((r) => r.state === "ok");
    const failed = outcomes.some((r) => r.state === "failed");
    const deferred = outcomes.some((r) => r.state === "deferred" || r.state === "partial");
    const usedSourceId = outcomes.reduce<string | null>((id, r) => ("sourceId" in r ? r.sourceId : id), null);

    const facts = await this.data.queryFacts(spec);
    const latest = facts.length ? facts.map((f) => f.fetchedAt).sort().at(-1)! : null;
    let freshness: QueryResult["freshness"] = fetched.length > 0 ? "fresh" : "cached";
    let notice: string | null = null;

    if (ask.plans.length === 0) {
      freshness = facts.length ? "cached" : "unavailable";
      if (!facts.length) notice = datasetsFor(spec).length === 0
        ? "Ainda não há uma fonte oficial integrada para este indicador."
        : "Os dados oficiais deste período ainda não foram divulgados.";
    } else if (failed) {
      freshness = facts.length ? "stale" : "unavailable";
      const shown = (["SOURCE_DISABLED", "SOURCE_NOT_CONFIGURED", "RATE_LIMITED"] as const).find((k) => reasons.has(k)) ?? "SOURCE_UNAVAILABLE";
      const base = publicMessage(new AppError(shown, ""));
      notice = latest ? `${base} Estamos utilizando os dados mais recentes disponíveis de ${fmtDate(latest)}.` : `${base} Ainda não temos dados salvos para esta consulta.`;
    } else if (deferred) {
      freshness = "partial";
      notice = "Estamos buscando os dados oficiais deste período. Atualize a página em instantes para ver o restante.";
    }

    if (!failed && !deferred && ask.plans.length > 0) {
      const base = fetched.length ? Math.min(...fetched.map((r) => r.ttlMinutes)) : Math.min(...sources.filter((s) => s.enabled).map((s) => s.cacheTtlMinutes), 1440);
      const ttl = facts.length === 0 ? Math.min(base, this.opts.emptyTtlMinutes) : base;
      complete.push({
        hash: ask.hash, type: spec.kind, normalized: spec, sourceId: usedSourceId, recordCount: facts.length,
        expiresAt: new Date(now.getTime() + ttl * 60_000), reference: { entity_id: ask.entity.id, metric: spec.metric, years: [spec.year_from, spec.year_to] },
      });
    }
    await this.logRouter(lote, usedSourceId, spec, false, !failed, started, failed ? diagnostics.join(" | ").slice(0, 900) : null);
    return this.result(spec, facts, freshness, notice, diagnostics, now, sources);
  }

  /* ───────────── internos ───────────── */

  private coversUnit(c: CoverageEntry, u: FetchUnit, now: Date) {
    return c.dataset === u.dataset && c.year === u.year && c.periodNumber === u.periodNumber && new Date(c.expiresAt) > now;
  }

  /** `open`: períodos do mesmo ano ainda sem dado. Só eles são gravados: os outros já vieram de outra fonte ou de um arquivo importado. */
  private async fetchWithFallback(
    work: Work, open: number[], sources: SourceRecord[], only: string | undefined, now: Date, lote: Lote,
  ): Promise<{ outcome: Outcome; covers: number[] }> {
    const { plan: { unit, ds }, entity, diagnostics: diag } = work;
    const failed = (reason: AppError["kind"]) => ({ outcome: { state: "failed" as const, reason }, covers: [] });
    const candidates = sources
      .filter((s) => (!only || s.slug === only))
      .map((s) => ({ s, a: this.runtime.adapterFor(s) }))
      .filter((c): c is { s: SourceRecord; a: IGovernmentSource } => !!c.a && c.a.datasets.includes(unit.dataset))
      .sort((x, y) => x.s.priority - y.s.priority);

    let reason: AppError["kind"] = "SOURCE_UNAVAILABLE";
    if (candidates.length === 0) { diag.push(`${unit.dataset}: nenhuma fonte cadastrada atende o dataset`); return failed(reason); }
    const name = `${unit.dataset} ${unit.year}${unit.periodNumber ? `/${unit.periodNumber}` : ""}`;
    let first = true;
    for (const { s: source, a: adapter } of candidates) {
      if (!source.enabled) { diag.push(`${source.slug}: desativada pelo administrador`); reason = first ? "SOURCE_DISABLED" : reason; first = false; continue; }
      try {
        const ctx = await this.runtime.context(source, { log: lote.log });
        if (source.requiresAuth && !ctx.credential) throw new AppError("SOURCE_NOT_CONFIGURED", `${source.slug}: credencial não configurada`);
        const recent = await lote.recentCalls(source.id);
        if (recent >= source.rateLimitPerMinute) throw new AppError("RATE_LIMITED", `${source.slug}: ${recent}/${source.rateLimitPerMinute} req/min usadas`);

        const res = await adapter.fetchUnit(unit, ctx);
        let report: ReturnType<typeof validateFacts>;
        try { report = validateFacts(res.facts, unit, ds); }
        catch (ve) {
          // o download já deu certo (ex.: HTTP 200); a rejeição guarda o status real para os logs da fonte
          if (ve instanceof AppError && ve.httpStatus === undefined && res.httpStatus !== undefined) ve.httpStatus = res.httpStatus;
          throw ve;
        }
        const covers = res.covers ? open.filter((n) => n === unit.periodNumber || res.covers!.includes(n)) : [unit.periodNumber];
        const { rows, note } = applyPersistencePolicy(res.covers ? report.valid.filter((f) => covers.includes(f.period_number)) : report.valid);
        const summary = await this.data.upsertFacts(rows, source.id);
        const ttl = this.ttlFor(source, unit.year, now);
        const saved = (endpoint: string, errorMessage: string | null) => lote.log({
          sourceId: source.id, queryType: null, endpoint, startedAt: new Date(), durationMs: 0,
          recordsReceived: res.recordsReceived, recordsSaved: summary.inserted + summary.updated, success: true, errorMessage,
        });
        if (res.incomplete) {
          // parcial: guarda o que veio, mas deixa a unidade pendente (sem cobertura) e sinaliza para o chamador
          diag.push(`${source.slug} [${unit.dataset} ${unit.year}]: parcial — ${res.incomplete.done} de ${res.incomplete.total} (${res.incomplete.reason})`);
          await saved(`persist ${unit.dataset} ${unit.year} (parcial ${res.incomplete.done}/${res.incomplete.total})`, res.incomplete.reason);
          return { outcome: { state: "partial", sourceId: source.id }, covers: [] };
        }
        lote.cover(covers.map((periodNumber) => {
          const resolved = rows.length > 0 && (!res.covers || res.covers.includes(periodNumber));
          return {
            entityId: entity.id, sourceId: source.id, dataset: unit.dataset, year: unit.year, periodNumber,
            status: resolved ? "OK" as const : "EMPTY" as const, recordCount: res.covers ? rows.filter((f) => f.period_number === periodNumber).length : rows.length,
            expiresAt: new Date(now.getTime() + (resolved ? ttl : Math.min(ttl, this.opts.emptyTtlMinutes)) * 60_000).toISOString(),
          };
        }));
        lote.setHealth(source, { status: "ONLINE", lastSuccessAt: new Date(), lastSyncAt: new Date(), lastRequestAt: new Date(), lastError: null });
        await saved(`persist ${name}`,
          [res.skipped ? `${res.skipped} linhas ignoradas pelo parser` : "", report.dropped ? `${report.dropped} inválidas (${report.reasons.join("; ")})` : "", note ?? ""].filter(Boolean).join("; ") || null);
        return { outcome: { state: "ok", sourceId: source.id, ttlMinutes: ttl }, covers };
      } catch (e) {
        const err = e instanceof AppError ? e : new AppError("INTERNAL", e instanceof Error ? e.message : String(e));
        diag.push(`${source.slug} [${unit.dataset} ${unit.year}]: ${err.kind} — ${err.technical}`);
        // HTTP 2xx seguido de falha de leitura/validação: o log do download diz "200 ok", então registramos também a importação rejeitada
        if (err.httpStatus !== undefined && err.httpStatus < 400) {
          await lote.log({
            sourceId: source.id, queryType: null, endpoint: `import ${name} (rejeitada)`,
            startedAt: new Date(), durationMs: 0, httpStatus: err.httpStatus, recordsReceived: 0, recordsSaved: 0, success: false,
            errorType: `IMPORT_${err.kind}`, errorMessage: err.technical.slice(0, 900),
          });
        }
        reason = first ? err.kind : reason;
        first = false;
        if (err.kind !== "SOURCE_NOT_CONFIGURED" && err.kind !== "RATE_LIMITED") {
          lote.setHealth(source, {
            lastFailureAt: new Date(), lastError: err.technical.slice(0, 500), lastRequestAt: new Date(), lastHttpStatus: err.httpStatus ?? null,
            status: err.kind === "SOURCE_UNAVAILABLE" ? "OFFLINE" : "DEGRADED",
          });
        } else if (err.kind === "SOURCE_NOT_CONFIGURED") {
          lote.setHealth(source, { status: "NOT_CONFIGURED", lastError: err.technical.slice(0, 500) });
        }
      }
    }
    return failed(reason);
  }

  private ttlFor(source: SourceRecord, year: number, now: Date) {
    const historical = year < now.getUTCFullYear() - 1;
    return source.cacheTtlMinutes * (historical ? this.opts.historicalTtlMultiplier : 1);
  }

  private logRouter(lote: Lote, sourceId: string | null, spec: QuerySpec, cacheHit: boolean, success: boolean, started: number, error: string | null = null) {
    return lote.log({
      sourceId, queryType: "router", endpoint: `query:${spec.kind}:${spec.metric}:${spec.entity_type}`, startedAt: new Date(started),
      durationMs: Date.now() - started, cacheHit, success, errorType: success ? null : "UNIT_FAILED", errorMessage: error,
    });
  }

  private result(spec: QuerySpec, facts: Fact[], freshness: QueryResult["freshness"], notice: string | null, diagnostics: string[], now: Date, sources: SourceRecord[]): QueryResult {
    return { spec, facts, freshness, notice, diagnostics, provenance: this.provenance(facts, sources), generatedAt: now.toISOString() };
  }

  private provenance(facts: Fact[], list: SourceRecord[]): Provenance[] {
    if (!facts.length) return [];
    const sources = new Map(list.map((s) => [s.slug, s]));
    const groups = new Map<string, Fact[]>();
    for (const f of facts) {
      const k = `${f.sourceSlug}|${f.sourceDataset ?? ""}`;
      groups.set(k, [...(groups.get(k) ?? []), f]);
    }
    return [...groups.values()].map((fs) => {
      const f0 = fs[0]!;
      const src = sources.get(f0.sourceSlug);
      const years = fs.map((f) => f.year);
      const [y0, y1] = [Math.min(...years), Math.max(...years)];
      return {
        sourceSlug: f0.sourceSlug, sourceName: src?.name ?? f0.sourceSlug, provider: src?.provider ?? "", dataset: f0.sourceDataset,
        fetchedAt: fs.map((f) => f.fetchedAt).sort().at(-1)!, sourceUpdatedAt: fs.map((f) => f.sourceUpdatedAt).filter(Boolean).sort().at(-1) ?? null,
        url: fs.find((f) => f.sourceUrl)?.sourceUrl ?? null, documentationUrl: src?.documentationUrl ?? null,
        periodLabel: y0 === y1 ? String(y0) : `${y0}–${y1}`,
      };
    });
  }
}
