import fs from "node:fs";
import path from "node:path";
import { describe, expect, it, vi } from "vitest";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { descomprimir } from "@/game/ui/three/glbz";
import { decodificar } from "@/game/ui/three/meshopt";
import { buildCsp } from "@/lib/security-headers";
import { MODELOS, lerModelo } from "../fixtures/modelos";

/** O site publicado proíbe WebAssembly: o jogo abre os modelos comprimidos com o próprio decodificador, conferido aqui contra o oficial. */
const listar = (d: string, fim: RegExp): string[] => fs.readdirSync(d, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? listar(path.join(d, e.name), fim) : fim.test(e.name) ? [path.join(d, e.name)] : []));
interface Bloco { buffer: number; byteOffset?: number; byteLength: number; byteStride: number; count: number; mode: string; filter?: string }
const modelos = listar(MODELOS, /\.glbz?$/);

describe("modelos 3D comprimidos", () => {
  it("todos os modelos do jogo abrem sem WebAssembly, com o mesmo resultado do decodificador oficial", async () => {
    await MeshoptDecoder.ready; let blocos = 0; const erros: string[] = [];
    for (const f of modelos) {
      const b = lerModelo(f), n = b.readUInt32LE(12), j = JSON.parse(b.toString("utf8", 20, 20 + n)) as { bufferViews?: { extensions?: { EXT_meshopt_compression?: Bloco } }[] };
      for (const [i, v] of (j.bufferViews ?? []).entries()) {
        const e = v.extensions?.EXT_meshopt_compression; if (!e) continue; blocos++;
        const de = 28 + n + (e.byteOffset ?? 0), src = new Uint8Array(b.subarray(de, de + e.byteLength)), certo = new Uint8Array(e.count * e.byteStride); MeshoptDecoder.decodeGltfBuffer(certo, e.count, e.byteStride, src, e.mode, e.filter);
        const meu = decodificar(e.count, e.byteStride, src, e.mode, e.filter), onde = `${path.basename(f)} bloco ${i} (${e.mode} ${e.filter ?? ""})`;
        if (e.filter === "OCTAHEDRAL" || e.filter === "QUATERNION") {
          // o oficial arredonda em 32 bits: aceita-se 1 unidade em 127 (normais) ou 32.767 (rotações)
          const T = e.byteStride === 4 ? Int8Array : Int16Array, x = new T(certo.buffer), y = new T(meu.buffer); if (x.some((q, k) => Math.abs(q - y[k]!) > 1)) erros.push(onde);
        } else if (!Buffer.from(certo).equals(Buffer.from(meu))) erros.push(onde);
      }
    }
    expect(erros).toEqual([]); expect(blocos).toBeGreaterThan(1000);
  });

  it("sala guardada com gzip abre igual em navegador novo, em navegador sem descompressão própria e quando o servidor já entrega aberta", async () => {
    const f = path.join(MODELOS, "salas/recepcao.glbz"), certo = lerModelo(f), bytes = (b: Buffer) => new Uint8Array(b), igual = async (b: Buffer) => Buffer.from(await descomprimir(bytes(b))).equals(certo), guardada = fs.readFileSync(f);
    expect(certo.toString("latin1", 0, 4)).toBe("glTF"); expect(guardada.length).toBeLessThan(certo.length * 0.8);
    expect(await igual(guardada)).toBe(true); expect(await igual(certo)).toBe(true); await expect(descomprimir(bytes(guardada.subarray(0, 9000)))).rejects.toThrow();
    vi.stubGlobal("DecompressionStream", undefined); try { expect(await igual(guardada)).toBe(true); } finally { vi.unstubAllGlobals(); }
  });

  it("arquivo estragado dá erro em vez de desenhar lixo", () => {
    expect(() => decodificar(4, 4, new Uint8Array(40), "ATTRIBUTES")).toThrow(/ilegível/);
    expect(() => decodificar(4, 4, new Uint8Array([0xa0, ...new Array(60).fill(0)]), "ATTRIBUTES")).toThrow(/ilegível/);
    expect(() => decodificar(3, 2, new Uint8Array(20), "INDICES")).toThrow(/ilegível/);
  });

  it("nada no jogo depende de WebAssembly enquanto a política de produção não o permitir", () => {
    expect(buildCsp({ production: true })).not.toMatch(/unsafe-eval/);
    const usa = listar(path.join(process.cwd(), "src"), /\.tsx?$/).filter((f) => /^import .*(meshopt_decoder|DRACOLoader|KTX2Loader|basis_transcoder)|WebAssembly\.|\.wasm"/m.test(fs.readFileSync(f, "utf8")));
    expect(usa.map((f) => path.relative(process.cwd(), f))).toEqual([]);
  });
});
