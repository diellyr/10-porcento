import fs from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { decodificar } from "@/game/ui/three/meshopt";
import { SALAS3D } from "@/game/ui/three/fichas";
import { FOLHAS } from "@/game/ui/three/salas3d";
import { MODELOS as PASTA, lerModelo, versao } from "../fixtures/modelos";

/**
 * Versão leve das salas e do elenco (tools/blender/leve.mjs): uma segunda lista de triângulos sobre os mesmos vértices, usada na
 * qualidade baixa, ao longe e nas sombras. Uma sala sem ela, ou com ela trocada, só apareceria como lentidão ou buraco no celular.
 */
interface Bloco { byteOffset?: number; byteLength: number; byteStride: number; count: number; mode: string; filter?: string }
interface Gltf { meshes: { name?: string; primitives: { indices: number; attributes: Record<string, number>; extras?: { leve?: number } }[] }[]; accessors: { bufferView: number; componentType: number; count: number; type: string }[]; bufferViews: { extensions?: { EXT_meshopt_compression?: Bloco } }[] }
const salas = fs.readdirSync(path.join(PASTA, "salas")).filter((f) => f.endsWith(".glbz"));
// os avatares ficam de fora: de corpo inteiro só aparecem no trono da coroação, de perto
const pessoas = fs.readdirSync(path.join(PASTA, "elenco")).filter((f) => f.endsWith("-sala.glb") && !/^av\d/.test(f));

function abrir(arquivo: string) {
  const b = lerModelo(arquivo), n = b.readUInt32LE(12), j = JSON.parse(b.toString("utf8", 20, 20 + n)) as Gltf;
  const indices = (i: number): ArrayLike<number> => {
    const a = j.accessors[i]!, e = j.bufferViews[a.bufferView]!.extensions!.EXT_meshopt_compression!, de = 28 + n + (e.byteOffset ?? 0), cru = decodificar(e.count, e.byteStride, new Uint8Array(b.subarray(de, de + e.byteLength)), e.mode, e.filter);
    expect(a.count, "tamanho anotado").toBe(e.count); return e.byteStride === 2 ? new Uint16Array(cru.buffer, cru.byteOffset, e.count) : new Uint32Array(cru.buffer, cru.byteOffset, e.count);
  };
  return { j, indices };
}

describe("versão leve dos modelos", () => {
  it.each([["salas", salas, 0.72], ["elenco", pessoas, 0.6]] as const)("%s: toda malha tem a lista leve, com triângulos válidos e bem menos que a inteira", (pasta, arquivos, media) => {
    expect(arquivos.length).toBeGreaterThan(30); let todos = 0, todosLeves = 0;
    for (const f of arquivos) {
      const { j, indices } = abrir(path.join(PASTA, pasta, f)); let cheios = 0, leves = 0;
      for (const m of j.meshes) for (const p of m.primitives) {
        const onde = `${f} ${m.name ?? ""}`, i = p.extras?.leve; expect(i, `${onde}: sem lista leve`).toBeDefined(); expect(i, onde).not.toBe(p.indices);
        const cheia = j.accessors[p.indices]!.count, leve = indices(i!), vertices = j.accessors[p.attributes.POSITION!]!.count; let maior = 0; for (let k = 0; k < leve.length; k++) maior = Math.max(maior, leve[k]!);
        expect(leve.length % 3, onde).toBe(0); expect(leve.length, onde).toBeGreaterThan(0); expect(leve.length, onde).toBeLessThanOrEqual(cheia); expect(maior, onde).toBeLessThan(vertices);
        cheios += cheia; leves += leve.length;
      }
      expect(leves / cheios, `${f}: a lista leve pesa demais`).toBeLessThan(0.85); todos += cheios; todosLeves += leves;
    }
    expect(todosLeves / todos, "no conjunto, a lista leve pesa demais").toBeLessThan(media);
  });
  it("a versão de cada sala e de cada folha de texturas corresponde ao arquivo: quem já tem o jogo em cache recebe a versão nova", () => {
    for (const f of salas) { const id = f.slice(0, -5); expect(SALAS3D[id]?.v, id).toBe(versao(path.join(PASTA, "salas", f))); }
    for (const [f, v] of Object.entries(FOLHAS)) expect(v, f).toBe(versao(path.join(PASTA, "salas", f)));
  });
});
