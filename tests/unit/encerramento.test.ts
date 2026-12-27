import { createHash } from "node:crypto";
import { readdirSync, readFileSync, statSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { falasDoJogo } from "@/game/audio/falas";
import { enderecoDaFala, type Gravadas } from "@/game/audio/gravadas";
import VOZES from "@/game/audio/vozes.json";
import { encerramento, FALAS_DO_FIM, rotaDoFim, type FalaDoFim } from "@/game/content/encerramento";
import { arquivoDoFilme, falasDoFilme, filmeDoComeco, filmeDoFim, FILMES, videoDoFilme, type FilmeId } from "@/game/content/filmes";
import ARQUIVOS from "@/game/content/filmes.json";
import { LEVELS } from "@/game/content/levels";
import { fictionalScenario, levelScenario } from "@/game/content/scenario";
import { buildEnding } from "@/game/engine/endings";
import { brlShort } from "@/game/engine/money";
import { apply } from "@/game/engine/rules";
import type { EndingResult, GameState } from "@/game/engine/types";

/**
 * O fim de cada fase tocava a voz do navegador porque as frases levavam o nome e os números da partida, e uma frase que muda não tem
 * gravação. Aqui se percorrem os encerramentos das sete fases, com partidas de números quebrados, e se cobra uma gravação para cada fala.
 */
const inicio = (() => { const r = apply(null, "e0", { type: "start", playerName: "Zuleica Quadros", avatar: "av3", scenario: fictionalScenario("2026-10-08T00:00:00.000Z"), seed: 7, gameId: "fim" }); if (!r.ok) throw new Error(r.error); return r.state; })();
type Muda = { pub?: Partial<GameState["pub"]>; attrs?: Partial<GameState["attrs"]>; personal?: Partial<GameState["personal"]>; eleicao?: GameState["eleicao"]; reparado?: boolean; viaRede?: boolean; elegivel?: boolean; bens?: number; legado?: number };
/** Partida encerrada na fase `nv` com o desfecho pedido; os números são quebrados de propósito. */
function partida(nv: number, id: EndingResult["id"], m: Muda = {}): GameState {
  const s: GameState = { ...inicio, nivel: nv, scenario: levelScenario(inicio.scenario, nv), phase: "encerrada", caso: LEVELS[nv]!.ultimo, pub: { ...inicio.pub, qualidade: 71.4, acesso: 66.6, filaMin: 37.3, ...m.pub }, attrs: { ...inicio.attrs, confianca: 63.7, ...m.attrs }, personal: { ...inicio.personal, ...m.personal }, eleicao: m.eleicao };
  const e = buildEnding(s, id === "balanco-parcial" ? id : undefined);
  return { ...s, ending: { ...e, id, reparado: !!m.reparado, bensPerdidos: m.bens ?? 0, legado: m.legado ?? 72, promocao: { ...e.promocao, viaRede: !!m.viaRede, elegivel: !!m.elegivel } } };
}
const desvio = { desviado: 1_234_567.89, restituido: 45_678.9, patrimonio: 987_654.32 }, seis = [1, 2, 3, 4, 5, 6], casos: Array<[string, GameState, boolean]> = [];
for (const nv of seis) {
  for (const livre of [false, true]) {
    casos.push([`fase ${nv}, reconhecimento${livre ? ", passagem livre" : ""}`, partida(nv, "reconhecimento", { elegivel: !livre }), livre]);
    for (const bens of [0, 54_321.98]) for (const reparado of [false, true]) for (const viaRede of [false, true]) casos.push([`fase ${nv}, responsabilização, bens ${bens}, reparado ${reparado}, rede ${viaRede}, livre ${livre}`, partida(nv, "responsabilizacao", { personal: desvio, bens, reparado, viaRede }), livre]);
  }
  casos.push([`fase ${nv}, reconhecimento sem promoção`, partida(nv, "reconhecimento"), false]);
}
for (const nv of [...seis, 7]) {
  const ruins: Muda[] = [{}, { attrs: { confianca: 21.2 } }, { pub: { acesso: 12.9 } }, { pub: { qualidade: 8.1 } }, { legado: 11.7 }, { pub: { qualidade: 33, acesso: 44 }, attrs: { confianca: 47 }, legado: 55 }];
  if (nv === 7) ruins.push({ eleicao: { pct: 41.37, venceu: false } }, { eleicao: { pct: 49.99, venceu: false }, attrs: { confianca: 10 } });
  for (const r of ruins) for (const livre of nv === 7 ? [false] : [false, true]) casos.push([`fase ${nv}, insuficiente ${JSON.stringify(r)}, livre ${livre}`, partida(nv, "gestao-insuficiente", r), livre]);
}
casos.push(["presidência", partida(7, "presidencia", { eleicao: { pct: 57.31, venceu: true } }), false]);
for (const bens of [0, 77_777.77]) casos.push([`imperador, bens ${bens}`, partida(7, "imperador", { personal: desvio, bens }), false]);

const G = VOZES as unknown as Gravadas;
describe("fim de cada fase", () => {
  it("em toda partida, cada fala do encerramento tem gravação: nada cai na voz do navegador", () => {
    expect(casos.length).toBeGreaterThan(150);
    for (const [nome, s, livre] of casos) {
      const c = encerramento(s, livre)!; expect(c, nome).not.toBeNull();
      const visto: string[] = [];
      for (let k: string | undefined = c.start; k; k = c.nodes[k]!.next) {
        expect(visto, `${nome}: volta`).not.toContain(k); visto.push(k);
        const texto = String(c.nodes[k]!.text); expect(enderecoDaFala(G, `${c.id}.${k}`, texto), `${nome}: ${k}`).toMatch(new RegExp(`^/audio/vozes/fim\\.${k}\\.mp3\\?v=`));
        expect(texto, nome).not.toMatch(/Zuleica|\d/); // nem nome nem número dentro da frase
      }
      expect(visto.length, nome).toBeGreaterThanOrEqual(2); expect(Object.keys(c.nodes).sort(), nome).toEqual([...visto].sort());
    }
  });
  it("toda frase gravada é usada em algum encerramento", () => {
    const usadas = new Set(casos.flatMap(([, s, livre]) => rotaDoFim(s, livre).map(([k]) => k)));
    expect((Object.keys(FALAS_DO_FIM) as FalaDoFim[]).filter((k) => !usadas.has(k))).toEqual([]);
  });
  it("o nome e os números da partida aparecem como etiquetas", () => {
    const etiquetas = (s: GameState, livre = false) => new Map(rotaDoFim(s, livre).flatMap(([, d]) => d ?? []));
    const boa = etiquetas(partida(1, "reconhecimento", { elegivel: true }));
    expect(boa.get("Gestão de")).toBe("Zuleica Quadros"); expect([...boa.values()].join(" ")).toMatch(/\b37\b/);
    const ruim = etiquetas(partida(2, "responsabilizacao", { personal: desvio, bens: 54_321.98, reparado: true }));
    expect(ruim.get("Total (simulado)")).toMatch(/1,2/); expect(ruim.get("Bens perdidos (simulado)")).toMatch(/54/); expect(ruim.get("Devolvido (simulado)")).toMatch(/45|46/);
    expect([130_000, 1_400_000, 24_000_000, 1_200_000_000, 4_960_500_000].map(brlShort)).toEqual(["R$ 130 mil", "R$ 1,4 milhão", "R$ 24 milhões", "R$ 1,2 bilhão", "R$ 5 bilhões"]);
    const urna = etiquetas(partida(7, "gestao-insuficiente", { eleicao: { pct: 41.37, venceu: false } }));
    expect(urna.get("Votos")).toBe("41,4% (precisava de 50%)");
  });
  it("na gestão insuficiente, a última explicação é o que mais faltou", () => {
    const ultima = (m: Muda) => rotaDoFim(partida(4, "gestao-insuficiente", m), false).at(-1)![0];
    expect([ultima({ attrs: { confianca: 5 } }), ultima({ pub: { acesso: 5 } }), ultima({ pub: { qualidade: 5 } }), ultima({ legado: 5 }), ultima({ pub: { qualidade: 50, acesso: 10 } })]).toEqual(["confianca", "acesso", "qualidade", "legado", "acesso"]);
  });
  it("quem encerra no meio vai direto para o balanço", () => { for (let nv = 1; nv <= 7; nv++) expect(encerramento(partida(nv, "balanco-parcial"), false), String(nv)).toBeNull(); });
});

const FASES = [1, 2, 3, 4, 5, 6, 7], VIDEOS = ["vitoria", "prisao", ...FASES.flatMap((n) => [`posse-${n}`, `festa-${n}`] as const)] satisfies FilmeId[];
describe("vídeos", () => {
  it("vitória só para quem venceu sem desvio; prisão só para o final “imperador”; festa para toda fase terminada, com qualquer resultado", () => {
    expect(filmeDoFim(partida(7, "presidencia"))).toBe("vitoria"); expect(filmeDoFim(partida(7, "imperador"))).toBe("prisao");
    for (const nv of FASES) {
      for (const id of [...(nv < 7 ? ["reconhecimento", "responsabilizacao"] as const : []), "gestao-insuficiente"] as const) expect(filmeDoFim(partida(nv, id)), `${nv} ${id}`).toBe(`festa-${nv}`);
      expect(filmeDoFim({ ...partida(nv, "balanco-parcial"), phase: "abandonada" }), `${nv}: largar no meio não tem festa`).toBeNull();
      expect(filmeDoFim({ ...partida(nv, "reconhecimento"), phase: "jogando", ending: null }), `${nv}: fase em andamento`).toBeNull();
      expect(filmeDoComeco(nv), `posse ${nv}`).toBe(`posse-${nv}`);
    }
  });
  it("na festa, a última fala muda com o resultado: desvio nunca é comemorado em silêncio", () => {
    for (const nv of seis) {
      const fim = (id: EndingResult["id"]) => falasDoFilme(`festa-${nv}`, partida(nv, id)), ultimas = (["reconhecimento", "responsabilizacao", "gestao-insuficiente"] as const).map((id) => fim(id).at(-1)!);
      expect(new Set(ultimas.map((x) => x.texto)).size).toBe(3); expect(ultimas.map((x) => x.so)).toEqual(["boa", "desvio", "fraca"]); expect(ultimas[1]!.quem).toBe("celia");
      for (const id of ["reconhecimento", "responsabilizacao", "gestao-insuficiente"] as const) expect(fim(id)).toHaveLength(4);
    }
    // na última fase, a vitória e o desvio têm vídeo próprio: a festa é de quem perdeu a eleição, ou venceu e ficou abaixo do mínimo
    const [perdeu, venceu] = [false, true].map((v) => falasDoFilme("festa-7", partida(7, "gestao-insuficiente", { eleicao: { pct: v ? 52.4 : 41.37, venceu: v } }))) as [ReturnType<typeof falasDoFilme>, ReturnType<typeof falasDoFilme>];
    expect([perdeu.at(-1)!.so, venceu.at(-1)!.so]).toEqual(["fraca", "eleita"]); expect(perdeu).toHaveLength(4); expect(venceu).toHaveLength(4); expect(perdeu.at(-1)!.texto).not.toBe(venceu.at(-1)!.texto);
  });
  it("a narração está gravada e entra na ordem, sem uma fala por cima da outra", () => {
    const todas = new Set(falasDoJogo().map((f) => f.id));
    for (const f of Object.values(FILMES)) {
      for (const d of ["boa", "desvio", "fraca", "eleita"] as const) {
        const L = f.falas.filter((x) => !x.so || x.so === d), fim = L.map((x) => x.t + statSync(`public/audio/vozes/filme-${f.id}.${x.id}.mp3`).size / 8000 - 0.08); // MP3 de 64 kbit/s constantes; o formato acrescenta 0,08 s de silêncio
        L.slice(1).forEach((x, i) => expect(x.t, `${f.id} ${x.id}`).toBeGreaterThan(fim[i]!)); expect(fim.at(-1), `${f.id}: a última fala cabe no vídeo`).toBeLessThan(f.dura);
      }
      for (const x of f.falas) { expect(todas.has(`filme-${f.id}.${x.id}`)).toBe(true); expect(enderecoDaFala(G, `filme-${f.id}.${x.id}`, x.texto), `${f.id} ${x.id}`).not.toBeNull(); }
    }
  });
  it("na posse, o letreiro diz o nome do lugar daquela fase, e as fichas dizem o que cada vídeo mostra", () => {
    const lugar: Record<number, string> = { 1: "UPA 24h Dona Esperança", 2: "Secretaria Municipal de Saúde de Vila Esperança", 3: "Consórcio Intermunicipal de Saúde da Região de Vila Esperança", 4: "Secretaria Estadual de Saúde", 5: "Agência Federal de Programas de Saúde", 6: "Ministério da Saúde", 7: "Presidência da República" };
    for (const n of FASES) {
      const posse = FILMES[`posse-${n}`]!, festa = FILMES[`festa-${n}`]!, L = posse.letreiros(partida(n, "reconhecimento")); expect(L.map((l) => [l.rotulo, l.detalhe]), `fase ${n}`).toEqual([[n === 7 ? "Candidatura" : "Posse", lugar[n]]]);
      expect(festa.titulo).toContain(`fase ${n}`); for (const f of [posse, festa]) { expect(f.descricao, f.id).toMatch(/^Vídeo: [^A-Z].{60,}\.$/); expect(f.descricao, f.id).not.toMatch(/PROVISÓRIO|\b(?:o gestor|a gestora|eleito|eleita)\b/i); }
    }
    expect(new Set(Object.values(FILMES).map((f) => f.descricao)).size).toBe(VIDEOS.length); expect(new Set(Object.values(FILMES).map((f) => f.titulo)).size).toBe(VIDEOS.length);
  });
  it("os letreiros entram um de cada vez, com o nome e os números da partida", () => {
    const boa = partida(7, "presidencia", { eleicao: { pct: 57.31, venceu: true } }), ruim = partida(7, "imperador", { personal: desvio, bens: 77_777.77 });
    const fases = FASES.flatMap((n) => [[partida(n, "reconhecimento"), FILMES[`posse-${n}`]!], [partida(n, "responsabilizacao", { personal: desvio, bens: 54_321.98 }), FILMES[`festa-${n}`]!]] as const);
    for (const [s, f] of [[boa, FILMES.vitoria], [ruim, FILMES.prisao], ...fases] as const) {
      const L = f.letreiros(s); let antes = 0;
      for (const l of L) { expect(l.de, l.texto).toBeGreaterThanOrEqual(antes); expect(l.ate - l.de, l.texto).toBeGreaterThan(3); antes = l.ate; } // mais de 3 segundos para ler
      expect(antes).toBeLessThanOrEqual(f.dura); expect(L.map((l) => l.texto).join(" ")).toContain("Zuleica Quadros");
      expect(L.map((l) => `${l.rotulo} ${l.texto} ${l.detalhe ?? ""}`).join(" ")).not.toMatch(/undefined|NaN|\w\([ao]s?\)/);
    }
    expect(FILMES.vitoria.letreiros(boa).map((l) => l.detalhe)).toContain("57,3% dos votos");
    expect(FILMES.prisao.letreiros(ruim).map((l) => l.detalhe)).toEqual(expect.arrayContaining(["Desvios registrados: R$ 1,2 milhão", "Bens perdidos: R$ 78 mil"]));
    expect(FILMES.prisao.letreiros(partida(7, "imperador", { personal: desvio })).at(-1)!.detalhe).toBeUndefined(); // sem bens perdidos, sem a linha
  });
  it("cada avatar tem o seu vídeo, o primeiro também em WebM, e a lista confere com os arquivos", () => {
    const nomes = ["av1.mp4", "av1.webm", "av2.mp4", "av3.mp4", "av4.mp4", "av5.mp4", "av6.mp4", "cartaz.webp", "efeitos.mp3", "musica.mp3"];
    expect(Object.keys(FILMES).sort()).toEqual([...VIDEOS].sort()); expect(Object.keys(ARQUIVOS).sort()).toEqual([...VIDEOS].sort());
    for (const id of VIDEOS) {
      const lista = (ARQUIVOS as unknown as Record<string, Record<string, [string, number]>>)[id]!, pasta = `public/jogo/filmes/${id}`;
      expect(readdirSync(pasta).sort(), id).toEqual(nomes); expect(Object.keys(lista).sort(), id).toEqual(nomes);
      for (const n of nomes) {
        const b = readFileSync(`${pasta}/${n}`); expect([createHash("sha256").update(b).digest("hex").slice(0, 8), b.length], `${id}/${n}`).toEqual(lista[n]);
        expect(b.length, `${id}/${n}`).toBeLessThan(8_000_000); expect(arquivoDoFilme(id, n)!.url).toBe(`/jogo/filmes/${id}/${n}?v=${lista[n]![0]}`);
      }
      expect(videoDoFilme(id, "av4", "mp4")!.url).toContain("/av4.mp4?"); expect(videoDoFilme(id, "av4", "webm")!.url).toContain("/av1.webm?");
    }
  });
});
