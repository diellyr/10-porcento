import { afterEach, describe, expect, it, vi } from "vitest";
import { baixar, enquantoAnda, quantoChegou } from "@/game/ui/three/carga";

/** Uma resposta que chega aos pedaços, quando o teste manda. */
function resposta(total: number, cabecalhos: Record<string, string> = {}) {
  let porta!: ReadableStreamDefaultController<Uint8Array>;
  const corpo = new ReadableStream<Uint8Array>({ start: (c) => { porta = c; } });
  return { r: new Response(corpo, { headers: { "content-length": String(total), ...cabecalhos } }), chega: async (n: number) => { porta.enqueue(new Uint8Array(n).fill(7)); await new Promise((ok) => setTimeout(ok, 0)); }, fim: () => porta.close(), cai: () => porta.error(new Error("rede")) };
}
afterEach(() => vi.unstubAllGlobals());

describe("barra de carregamento das salas", () => {
  it("mede o que já chegou, sem contar arquivo que ainda não começou como pronto", async () => {
    const a = resposta(100), b = resposta(300); vi.stubGlobal("fetch", vi.fn(async (u: string) => (u === "/a" ? a.r : b.r)));
    expect(quantoChegou(["/a", "/b"])).toBe(0);
    const pa = baixar("/a"); await a.chega(50); expect(quantoChegou(["/a"])).toBeCloseTo(0.5); expect(quantoChegou(["/a", "/b"])).toBeCloseTo(0.25);
    const pb = baixar("/b"); await b.chega(150); expect(quantoChegou(["/a", "/b"])).toBeCloseTo(0.5);
    await a.chega(50); a.fim(); await b.chega(150); b.fim(); const [da, db] = await Promise.all([pa, pb]);
    expect([da.length, db.length, da[99], db[299]]).toEqual([100, 300, 7, 7]); expect(quantoChegou(["/a", "/b"])).toBe(1);
  });
  it("com a rede comprimindo o arquivo, não inventa porcentagem: só conta quando termina", async () => {
    const a = resposta(40, { "content-encoding": "br" }); vi.stubGlobal("fetch", vi.fn(async () => a.r));
    const p = baixar("/c"); await a.chega(60); expect(quantoChegou(["/c"])).toBe(0); await a.chega(60); a.fim(); expect((await p).length).toBe(120); expect(quantoChegou(["/c"])).toBe(1);
  });
  it("queda da rede ou erro do servidor zera a conta e avisa quem pediu", async () => {
    const a = resposta(100); vi.stubGlobal("fetch", vi.fn(async () => a.r)); const p = baixar("/d"); await a.chega(80); expect(quantoChegou(["/d"])).toBeCloseTo(0.8); a.cai(); await expect(p).rejects.toThrow("rede"); expect(quantoChegou(["/d"])).toBe(0);
    vi.stubGlobal("fetch", vi.fn(async () => new Response("", { status: 404 }))); await expect(baixar("/d")).rejects.toThrow("404"); expect(quantoChegou(["/d"])).toBe(0);
  });
});

describe("fila das salas em internet lenta", () => {
  /** Roda a espera com um relógio de mentira e diz em que segundo ela parou (null: ainda esperando aos 60 s). `trava`: períodos em que a página fica travada e nada nela roda. */
  async function parouEm(quanto: (s: number) => number, o: { acaba?: number; urgente?: number; trava?: [number, number][] } = {}) {
    vi.useFakeTimers({ toFake: ["setTimeout", "performance"] });
    try {
      const t0 = performance.now(), agora = () => (performance.now() - t0) / 1000; let parou: number | null = null;
      const relogio = globalThis.setTimeout; vi.stubGlobal("setTimeout", (f: () => void, ms: number) => { const alvo = agora() + ms / 1000; return relogio(f, ((o.trava?.find(([de, ate]) => alvo >= de && alvo < ate)?.[1] ?? alvo) - agora()) * 1000); });
      const tarefa = new Promise<void>((ok) => { if (o.acaba !== undefined) setTimeout(ok, o.acaba * 1000); });
      void enquantoAnda(tarefa, () => quanto(agora()), 8000, () => o.urgente !== undefined && agora() >= o.urgente).then(() => { parou = agora(); });
      await vi.advanceTimersByTimeAsync(60_000); return parou;
    } finally { vi.unstubAllGlobals(); vi.useRealTimers(); }
  }
  it("espera a sala inteira enquanto o download anda, mesmo que demore", async () => { expect(await parouEm((s) => s / 40, { acaba: 40 })).toBeCloseTo(40, 0); });
  it("para de esperar quando o download trava por 8 s", async () => { expect(await parouEm(() => 0)).toBeCloseTo(8, 0); expect(await parouEm((s) => Math.min(s, 5) / 40)).toBeCloseTo(13, 0); });
  it("queda da rede que volta ao mesmo ponto não conta como avanço", async () => { expect(await parouEm((s) => (s % 4) / 10)).toBeLessThan(13); });
  it("página travada não é download parado: aparelho lento passa segundos montando a cena, e o arquivo continua chegando", async () => {
    const trava: [number, number][] = [[0, 5.2], [5.2, 9.7]];                    // medido numa máquina lenta: a fila desistia aos 9,7 s com 20% já baixados
    expect(await parouEm((s) => (s < 9.6 ? 0 : s / 48), { acaba: 40, trava })).toBeCloseTo(40, 0);
    expect(await parouEm((s) => (s < 11 ? 0 : s / 48), { acaba: 40, trava })).toBeCloseTo(40, 0);   // nem quando a página volta antes de a rede avisar o que trouxe
    expect(await parouEm(() => 0, { trava })).toBeCloseTo(15.7, 0);               // download parado de verdade: desiste, só um pouco depois
  });
  it("para na hora se o jogador entra em outra sala que ainda falta", async () => { expect(await parouEm((s) => s / 40, { urgente: 6 })).toBeCloseTo(6, 0); });
});
