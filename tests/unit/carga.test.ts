import { afterEach, describe, expect, it, vi } from "vitest";
import { baixar, quantoChegou } from "@/game/ui/three/carga";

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
