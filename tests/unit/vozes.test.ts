import { createHash } from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { falasDoJogo } from "@/game/audio/falas";
import { enderecoDaFala, impressao, type Gravadas } from "@/game/audio/gravadas";
import VOZES from "@/game/audio/vozes.json";
import { CHARACTERS } from "@/game/content/characters";

const PASTA = path.join(process.cwd(), "public/audio/vozes"), G = VOZES as unknown as Gravadas, FALAS = falasDoJogo();

describe("vozes gravadas", () => {
  it("toda fala do jogo tem gravação da legenda atual (mudou a legenda? grave de novo: tools/vozes/LEIA.md)", () => {
    expect(FALAS.length).toBeGreaterThan(500);
    expect(new Set(FALAS.map((f) => f.id)).size).toBe(FALAS.length);
    expect(FALAS.filter((f) => !enderecoDaFala(G, f.id, f.texto)).map((f) => f.id)).toEqual([]);
  });

  it("cada item da lista tem o seu arquivo, com a versão certa, e não sobra arquivo", () => {
    const arquivos = fs.readdirSync(PASTA).filter((f) => f.endsWith(".mp3")).map((f) => f.slice(0, -4)).sort();
    expect(arquivos).toEqual(Object.keys(G).sort());
    expect(Object.keys(G).sort()).toEqual(FALAS.map((f) => f.id).sort());
    for (const [id, [, v]] of Object.entries(G)) {
      const b = fs.readFileSync(path.join(PASTA, `${id}.mp3`));
      expect(createHash("sha256").update(b).digest("hex").slice(0, 8), id).toBe(v);
      expect(b.length, id).toBeGreaterThan(4_000); expect(b.length, id).toBeLessThan(260_000);
    }
  });

  it("nenhuma fala tem “(a)”: a legenda e a voz tratam quem joga sem marcar gênero", () => {
    expect(FALAS.filter((f) => /\w\([ao]s?\)/.test(f.texto)).map((f) => f.id)).toEqual([]);
  });

  it("a gravação só vale para a mesma legenda, e a fala com versões acha a sua", () => {
    const g: Gravadas = { "c.a": [impressao("Olá."), "11111111"], "c.b.limpo": [impressao("Tudo certo."), "22222222"], "c.b.desvio": [impressao("Falta dinheiro."), "33333333"] };
    expect(enderecoDaFala(g, "c.a", "Olá.")).toBe("/audio/vozes/c.a.mp3?v=11111111");
    expect(enderecoDaFala(g, "c.a", "Olá!")).toBeNull();
    expect(enderecoDaFala(g, "c.b", "Falta dinheiro.")).toBe("/audio/vozes/c.b.desvio.mp3?v=33333333");
    expect(enderecoDaFala(g, "c", "Tudo certo.")).toBeNull();
    expect(enderecoDaFala(g, "c.z", "Olá.")).toBeNull();
  });
});

/* ───── tocador, com áudio de mentira ───── */
interface Fonte { tocando: boolean; onended: (() => void) | null }
const fontes: Fonte[] = [], pedidos: string[] = [], faladas: string[] = [];
const no = () => ({ gain: { value: 1, setTargetAtTime: () => undefined }, connect: () => undefined, disconnect: () => undefined });
class Contexto {
  state = "running"; currentTime = 0; destination = {};
  createGain = no; createAnalyser = () => ({ ...no(), fftSize: 0, getByteTimeDomainData: (d: Uint8Array) => d.fill(160) });
  decodeAudioData = async (b: ArrayBuffer) => { if (!b.byteLength) throw new Error("arquivo inválido"); return { duration: 1 }; };
  createBufferSource = () => { const f = { ...no(), tocando: false, onended: null as (() => void) | null, buffer: null, start() { f.tocando = true; }, stop() { f.tocando = false; queueMicrotask(() => f.onended?.()); } }; fontes.push(f); return f; };
}
const fala = (id: string) => { const f = FALAS.find((x) => x.id === id)!; return { id, texto: f.texto, personagem: f.quem, voz: CHARACTERS[f.quem].voz }; };

describe("tocador das vozes", () => {
  let resposta: (url: string) => Promise<unknown>;
  const ok = { ok: true, status: 200, arrayBuffer: async () => new ArrayBuffer(8), json: async () => ({ enabled: false }) };
  const novo = async () => { vi.resetModules(); const { audio } = await import("@/game/audio/AudioManager"); audio.unlock(); return audio; };
  beforeEach(() => {
    fontes.length = pedidos.length = faladas.length = 0; resposta = async () => ok;
    vi.doMock("@/game/audio/vozes.json", () => ({ default: Object.fromEntries(["guardiao-corte.g1", "guardiao-final.g1"].map((id) => [id, [impressao(fala(id).texto), "0badc0de"]])) }));
    vi.stubGlobal("window", { AudioContext: Contexto }); vi.stubGlobal("navigator", {});
    vi.stubGlobal("fetch", (u: string) => { pedidos.push(u); return resposta(u); });
    vi.stubGlobal("SpeechSynthesisUtterance", class { constructor(public text: string) {} });
    vi.stubGlobal("speechSynthesis", { getVoices: () => [], speak: (u: { text: string }) => { faladas.push(u.text); }, cancel: () => undefined });
  });
  afterEach(() => { vi.unstubAllGlobals(); vi.doUnmock("@/game/audio/vozes.json"); });

  it("toca a gravação e mexe a boca", async () => {
    const audio = await novo(), h = await audio.speak(fala("guardiao-corte.g1"));
    expect(h).toMatchObject({ fonte: "arquivo", provisoria: false });
    expect(pedidos).toEqual([expect.stringMatching(/^\/audio\/vozes\/guardiao-corte\.g1\.mp3\?v=[0-9a-f]{8}$/)]);
    expect(audio.falando).toBe(true); expect(audio.level()).toBeGreaterThan(0.4); // 0,25 de amplitude: vogal forte
    fontes[0]!.onended!(); await h.done;
    expect(audio.falando).toBe(false); expect(audio.level()).toBe(0);
  });

  it("se a gravação não carregar, usa a voz do navegador", async () => {
    resposta = async (u) => (u.startsWith("/audio") ? { ...ok, ok: false, status: 404 } : ok);
    const audio = await novo();
    expect(await audio.speak(fala("guardiao-corte.g1"))).toMatchObject({ fonte: "navegador", provisoria: true });
    expect(fontes).toHaveLength(0); expect(faladas).toHaveLength(1);
  });

  it("ao avançar antes de a fala baixar, só a nova toca", async () => {
    const abrir: Array<() => void> = []; resposta = () => new Promise((r) => { abrir.push(() => r(ok)); });
    const audio = await novo(), a = audio.speak(fala("guardiao-corte.g1")); await vi.waitFor(() => expect(abrir).toHaveLength(1));
    const b = audio.speak(fala("guardiao-final.g1")); await vi.waitFor(() => expect(abrir).toHaveLength(2));
    abrir.forEach((f) => f());
    expect((await a).fonte).toBe("nenhuma"); expect((await b).fonte).toBe("arquivo");
    expect(fontes.filter((f) => f.tocando)).toHaveLength(1);
    audio.stopVoice(); expect(fontes.filter((f) => f.tocando)).toHaveLength(0); expect(audio.falando).toBe(false);
  });

  it("o fim de uma fala interrompida não cala a boca da seguinte", async () => {
    const audio = await novo(); await audio.speak(fala("guardiao-corte.g1")); await audio.speak(fala("guardiao-final.g1"));
    await Promise.resolve(); expect(audio.falando).toBe(true);
  });

  it("a próxima fala preparada não é baixada de novo", async () => {
    const audio = await novo(); await audio.preparar([fala("guardiao-final.g1")]); expect(pedidos).toHaveLength(1);
    await audio.speak(fala("guardiao-final.g1")); expect(pedidos).toHaveLength(1);
  });

  it("com o áudio desligado, nada é baixado", async () => {
    const audio = await novo(); audio.set({ mudo: true, voz: 1, musica: 0, efeitos: 0 });
    expect((await audio.speak(fala("guardiao-corte.g1"))).fonte).toBe("nenhuma"); await audio.preparar([fala("guardiao-final.g1")]);
    expect(pedidos).toEqual([]);
  });
});
