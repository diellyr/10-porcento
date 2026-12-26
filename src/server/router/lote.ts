import { isExternalCall, type CoverageEntry, type ICacheRepository, type ISourceRegistry, type RequestLog, type SourceHealthPatch } from "../core/interfaces";
import type { SourceRecord } from "../core/types";

/** A situação "no ar" de uma fonte só é regravada depois deste intervalo; mudança de situação ou erro grava na hora. */
const HEALTH_FRESH_MS = 60_000;

/**
 * Gravações de apoio de UMA consulta (registro de requisições, cobertura e situação das fontes), feitas juntas no fim.
 * Antes cada unidade buscada fazia de quatro a cinco idas ao banco só para isso, e uma página de estado passava do limite de
 * chamadas por visita do Cloudflare. Os números em si (fatos) continuam gravados unidade por unidade.
 */
export class Lote {
  private logs: RequestLog[] = [];
  private coverage: Array<Omit<CoverageEntry, "fetchedAt">> = [];
  private health = new Map<string, SourceHealthPatch>();
  private counted = new Map<string, Promise<number>>();

  constructor(private registry: ISourceRegistry, private cache: ICacheRepository, private now: Date) {}

  log = async (l: RequestLog) => { this.logs.push(l); };

  cover(entries: Array<Omit<CoverageEntry, "fetchedAt">>) { this.coverage.push(...entries); }

  setHealth(source: SourceRecord, patch: SourceHealthPatch) {
    const steady = patch.lastError === null
      ? source.status === patch.status && !source.lastError && !!source.lastSuccessAt && Date.now() - new Date(source.lastSuccessAt).getTime() < HEALTH_FRESH_MS
      : patch.lastFailureAt === undefined && source.status === patch.status && source.lastError === patch.lastError;
    if (steady && !this.health.has(source.id)) return;
    this.health.set(source.id, { ...this.health.get(source.id), ...patch });
  }

  /** Chamadas externas da fonte no último minuto: as já registradas no banco (lidas uma vez) mais as desta consulta. */
  async recentCalls(sourceId: string): Promise<number> {
    let base = this.counted.get(sourceId);
    if (!base) this.counted.set(sourceId, (base = this.registry.countExternalCalls(sourceId, new Date(this.now.getTime() - 60_000))));
    const own = this.logs.filter((l) => l.sourceId === sourceId && isExternalCall(l)).length;
    return (await base) + own;
  }

  /** Falha ao gravar o apoio não derruba a resposta: os números já foram salvos, e na próxima visita a unidade é buscada de novo. */
  async flush() {
    const jobs: Array<Promise<unknown>> = [...this.health].map(([id, patch]) => this.registry.recordHealth(id, patch));
    if (this.coverage.length) jobs.push(this.cache.putCoverages(this.coverage));
    if (this.logs.length) jobs.push(this.registry.logRequests(this.logs));
    this.logs = []; this.coverage = []; this.health.clear();
    for (const r of await Promise.allSettled(jobs)) {
      if (r.status === "rejected") console.error("[brasil-fiscal] registro da consulta", r.reason instanceof Error ? r.reason.message : r.reason);
    }
  }
}
