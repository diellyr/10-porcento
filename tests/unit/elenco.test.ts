import { createHash } from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { AVATARS, CHARACTERS } from "@/game/content/characters";
import { LEVELS } from "@/game/content/levels";
import FICHAS from "@/game/ui/three/elenco.json";
import { figurantesDoNivel } from "@/game/ui/three/figurantes";
import { RETRATOS, caminhoRetrato, retratoDe } from "@/game/ui/art/retratos";
import { retratosPrecisos } from "@/game/ui/art/retratosPrecisos";
import type { Emotion } from "@/game/engine/types";

/** O elenco em 3D é gerado fora do jogo (tools/blender): aqui se confere que tudo o que o jogo pede foi mesmo gerado. */
const PASTA = path.join(process.cwd(), "public/jogo/3d/elenco"), publico = (url: string) => path.join(process.cwd(), "public", url.split("?")[0]!);
const fichas = FICHAS as Record<string, { alt: number; cabeca: number; v: string; sentado?: number[] }>;
type Gltf = { animations?: { name: string }[]; meshes: { weights?: number[]; extras?: { targetNames?: string[] } }[]; nodes: { name?: string; weights?: number[] }[] };
function abrir(nome: string): Gltf {
  const b = fs.readFileSync(path.join(PASTA, `${nome}.glb`)); expect(b.toString("latin1", 0, 4), nome).toBe("glTF"); expect(b.readUInt32LE(8), `${nome} incompleto`).toBe(b.length);
  return JSON.parse(b.toString("utf8", 20, 20 + b.readUInt32LE(12))) as Gltf;
}
const clipes = (g: Gltf) => (g.animations ?? []).map((a) => a.name), morfos = (g: Gltf) => new Set(g.meshes.flatMap((m) => m.extras?.targetNames ?? []));
const falantes = [...Object.keys(CHARACTERS).filter((id) => id !== "voce"), "gestor"], avatares = AVATARS.map((a) => a.id);
const figurantes = Object.fromEntries(Object.entries(LEVELS).map(([n, l]) => [n, figurantesDoNivel(Number(n), l.locais, 5)]));

describe("elenco em 3D", () => {
  it("cada personagem tem a versão da sala e a da conversa, com os movimentos que o jogo toca", () => {
    for (const id of falantes) {
      expect(fichas[id], `${id} fora do manifesto`).toBeDefined();
      expect(clipes(abrir(`${id}-sala`)), id).toEqual(expect.arrayContaining(["Parado", "Falando"]));
      const b = abrir(`${id}-busto`); expect(clipes(b), id).toEqual(expect.arrayContaining(["Parado", "Falando"]));
      for (const m of ["boca_aberta", "sorriso", "boca_triste", "sobrancelha_raiva", "sobrancelha_surpresa", "sobrancelha_medo"]) expect(morfos(b), `${id}: ${m}`).toContain(m);
    }
  });
  it("cada avatar tem o busto e a pose no trono da coroação", () => {
    for (const id of avatares) { expect(clipes(abrir(`${id}-sala`)), id).toContain("Sentado"); expect(fichas[id]!.sentado, id).toHaveLength(2); expect(morfos(abrir(`${id}-busto`)), id).toContain("sorriso"); }
  });
  it("todo figurante posto numa sala existe, fica numa sala do nível e sabe fazer a pose pedida", () => {
    for (const [nivel, lista] of Object.entries(figurantes)) {
      expect(lista.length, `nível ${nivel}`).toBeGreaterThan(3);
      for (const f of lista) {
        if (f.sala) expect(LEVELS[Number(nivel)]!.locais, `nível ${nivel}: ${f.id}`).toContain(f.sala);
        expect(fichas[f.id], f.id).toBeDefined(); if (f.pose === "sentado") expect(fichas[f.id]!.sentado, f.id).toHaveLength(2);
        expect(clipes(abrir(`${f.id}-sala`)), f.id).toContain(f.pose === "sentado" ? "Sentado" : f.pose === "andando" ? "Andar" : "Parado");
      }
    }
  });
  it("nenhum rosto nasce com expressão ligada", () => {
    for (const a of fs.readdirSync(PASTA).filter((x) => x.endsWith(".glb"))) { const g = abrir(a.slice(0, -4)); for (const x of [...g.meshes, ...g.nodes]) expect((x.weights ?? []).every((p) => p === 0), `${a}: ${JSON.stringify(x.weights)}`).toBe(true); }
  });
  it("o manifesto corresponde aos arquivos: quem já tem o jogo em cache recebe a versão nova", () => {
    for (const [id, f] of Object.entries(fichas)) {
      const h = createHash("sha1"); for (const v of ["sala", "busto"]) { const a = path.join(PASTA, `${id}-${v}.glb`); if (fs.existsSync(a)) h.update(fs.readFileSync(a)); }
      expect(f.v, id).toBe(h.digest("hex").slice(0, 8));
    }
  });
});

describe("retratos do elenco", () => {
  const existe = (id: string, e: Emotion, fala: boolean) => { const r = retratoDe(id, e); expect(r, `${id} ${e}`).not.toBeNull(); expect(r!.imagem, `${id} ${e}`).toContain(caminhoRetrato(id, e)); expect(fs.existsSync(publico(r!.imagem)), r!.imagem).toBe(true); if (fala) { expect(r!.fala, `${id} ${e} falando`).not.toBeNull(); expect(fs.existsSync(publico(r!.fala!)), r!.fala!).toBe(true); } };
  it("toda emoção usada nas conversas, nos cartões e nos avatares tem imagem", () => {
    for (const [id, x] of Object.entries(retratosPrecisos())) { for (const e of x.emo) existe(id, e, false); for (const e of x.fala) existe(id, e, true); }
  });
  it("os finais também: as falas escritas em Ending.tsx", () => {
    const s = fs.readFileSync(path.join(process.cwd(), "src/game/ui/Ending.tsx"), "utf8"), falas = [...s.matchAll(/\bn\((who|"[a-z]+"), "([^"]+)"/g)]; expect(falas.length).toBeGreaterThan(25);
    const guias = [...s.match(/GUIA_NIVEL[^{]*\{([^}]*)\}/)![1]!.matchAll(/"([a-z]+)"/g)].map((m) => m[1]!); expect(guias.length).toBeGreaterThanOrEqual(4);
    for (const [, who, emo] of falas) for (const id of who === "who" ? guias : [who!.slice(1, -1)]) existe(id, emo as Emotion, true);
  });
  it("sem imagem para a emoção, cai no neutro; sem personagem, no desenho", () => {
    expect(retratoDe("gestor", "surpreso")?.imagem).toContain("gestor-neutro.webp"); expect(retratoDe("ninguem", "feliz")).toBeNull(); expect(retratoDe(undefined, "feliz")).toBeNull();
  });
  it("não sobra imagem que nenhum manifesto cita", () => {
    const citadas = new Set(Object.entries(RETRATOS).flatMap(([id, f]) => [...f!.emo.map((e) => `${id}-${e}.webp`), ...f!.fala.map((e) => `${id}-${e}-fala.webp`)]));
    expect(fs.readdirSync(path.join(process.cwd(), "public/jogo/retratos")).filter((a) => !citadas.has(a))).toEqual([]);
  });
});
