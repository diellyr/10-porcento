import type { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

/**
 * Abre os modelos .glb comprimidos (extensão EXT_meshopt_compression) só com JavaScript.
 * O decodificador que acompanha o three.js é em WebAssembly, e a política de segurança do site publicado (src/lib/security-headers.ts) não permite
 * WebAssembly: com ele, os personagens apareciam no ambiente de desenvolvimento e sumiam no site. Este funciona igual nos dois.
 *
 * Formato: https://github.com/KhronosGroup/glTF/tree/main/extensions/2.0/Vendor/EXT_meshopt_compression
 * Feito a partir do decodificador de referência do meshoptimizer (MIT, © 2016-2026 Arseny Kapoulkine; referência de Jasper St. Pierre), reescrito para ser rápido.
 * Só lê o que os modelos do jogo usam; tests/unit/meshopt.test.ts abre todos eles e compara com o decodificador oficial.
 */
const exigir = (ok: boolean, oque: string) => { if (!ok) throw new Error(`modelo 3D ilegível: ${oque}`); };

/** Vértices: cada byte do registro vem numa coluna separada, como diferença para o registro anterior, em grupos de 16 com 0, 2, 4 ou 8 bits. */
function vertices(dst: Uint8Array, n: number, passo: number, src: Uint8Array) {
  exigir(src[0] === 0xa0, "versão dos vértices");
  const bloco = Math.min((0x2000 / passo) & ~15, 256), anterior = src.slice(src.length - passo), d = new Uint8Array(256); let s = 1;
  for (let ini = 0; ini < n; ini += bloco) {
    const m = Math.min(bloco, n - ini), grupos = (m + 15) >> 4;
    for (let k = 0; k < passo; k++) {
      const cab = s; s += (grupos + 3) >> 2;
      for (let g = 0; g < grupos; g++) {
        let o = g << 4; const fim = o + 16;
        switch ((src[cab + (g >> 2)]! >> ((g & 3) << 1)) & 3) {
          case 0: d.fill(0, o, fim); break;
          // 2 bits por valor; 3 quer dizer "o valor inteiro vem depois"
          case 1: { let p = s; s += 4; while (o < fim) { const b = src[p++]!; for (let t = 6; t >= 0; t -= 2) { const v = (b >> t) & 3; d[o++] = v === 3 ? src[s++]! : v; } } break; }
          // 4 bits por valor; 15 quer dizer "o valor inteiro vem depois"
          case 2: { let p = s; s += 8; while (o < fim) { const b = src[p++]!, x = b >> 4, y = b & 15; d[o++] = x === 15 ? src[s++]! : x; d[o++] = y === 15 ? src[s++]! : y; } break; }
          default: while (o < fim) d[o++] = src[s++]!;
        }
      }
      let a = anterior[k]!;
      for (let i = 0, t = ini * passo + k; i < m; i++, t += passo) { const v = d[i]!; a = (a + ((v >>> 1) ^ -(v & 1))) & 255; dst[t] = a; }
      anterior[k] = a;
    }
  }
  exigir(s === src.length - Math.max(passo, 32), "fim dos vértices");
}

/** Triângulos: cada um reaproveita uma aresta ou um vértice recente (duas filas de 16) ou traz um índice novo. */
function triangulos(dst: Uint16Array | Uint32Array, n: number, src: Uint8Array) {
  exigir(src[0] === 0xe1 && n % 3 === 0, "versão dos triângulos");
  const tabela = src.length - 16, arestas = new Uint32Array(32), recentes = new Uint32Array(16);
  let codigo = 1, s = 1 + n / 3, na = 0, nv = 0, proximo = 0, ultimo = 0;
  const guarda = (v: number) => { recentes[nv++ & 15] = v; };
  const aresta = (a: number, b: number) => { const i = (na++ & 15) << 1; arestas[i] = a; arestas[i + 1] = b; };
  const livre = () => { let v = 0, t = 0, b: number; do { b = src[s++]!; v |= (b & 127) << t; t += 7; } while (b > 127); return (ultimo = (ultimo + ((v >>> 1) ^ -(v & 1))) >>> 0); };
  for (let i = 0; i < n; i += 3) {
    const t = src[codigo++]!, x = t >> 4, y = t & 15; let a: number, b: number, c: number;
    if (x < 15) {
      const e = ((na - 1 - x) & 15) << 1; a = arestas[e]!; b = arestas[e + 1]!;
      if (y > 0 && y < 13) c = recentes[(nv - 1 - y) & 15]!;
      else { c = y === 0 ? proximo++ : y === 15 ? livre() : (ultimo = (ultimo + (y === 13 ? -1 : 1)) >>> 0); guarda(c); }
      aresta(c, b); aresta(a, c);
    } else {
      const tab = y < 14, w = tab ? src[tabela + y]! : src[s++]!, p = w >> 4, q = w & 15; if (!tab && w === 0) proximo = 0;
      const novoB = p === 0 || (p === 15 && !tab), novoC = q === 0 || (q === 15 && !tab), antes = nv;
      a = y === 15 ? livre() : proximo++;
      b = p === 0 ? proximo++ : novoB ? livre() : recentes[(antes - p) & 15]!;
      c = q === 0 ? proximo++ : novoC ? livre() : recentes[(antes - q) & 15]!;
      guarda(a); if (novoB) guarda(b); if (novoC) guarda(c);
      aresta(b, a); aresta(c, b); aresta(a, c);
    }
    dst[i] = a; dst[i + 1] = b; dst[i + 2] = c;
  }
}

/** Normais: duas coordenadas do octaedro viram o vetor de três. */
function octaedro(v: Int8Array | Int16Array) {
  const max = v.BYTES_PER_ELEMENT === 1 ? 127 : 32767;
  for (let i = 0; i < v.length; i += 4) {
    let x = v[i]!, y = v[i + 1]!; const z = v[i + 2]! - Math.abs(x) - Math.abs(y), t = Math.min(z, 0);
    x += x >= 0 ? t : -t; y += y >= 0 ? t : -t; const e = max / Math.hypot(x, y, z);
    v[i] = Math.round(x * e); v[i + 1] = Math.round(y * e); v[i + 2] = Math.round(z * e);
  }
}
/** Rotações: vêm sem a maior componente, que se recalcula. */
function rotacoes(v: Int16Array) {
  for (let i = 0; i < v.length; i += 4) {
    const w = v[i + 3]!, k = w & 3, e = (32767 * Math.SQRT1_2) / (w | 3), x = v[i]! * e, y = v[i + 1]! * e, z = v[i + 2]! * e;
    v[i + ((k + 1) & 3)] = Math.round(x); v[i + ((k + 2) & 3)] = Math.round(y); v[i + ((k + 3) & 3)] = Math.round(z);
    v[i + k] = Math.round(Math.sqrt(Math.max(0, 32767 * 32767 - x * x - y * y - z * z)));
  }
}
/** Números com expoente (8 bits) e mantissa (24 bits) viram números comuns. */
function expoentes(b: ArrayBuffer) { const de = new Int32Array(b), para = new Float32Array(b); for (let i = 0; i < de.length; i++) { const v = de[i]!; para[i] = ((v << 8) >> 8) * 2 ** (v >> 24); } }

export function decodificar(n: number, passo: number, src: Uint8Array, modo: string, filtro = "NONE"): Uint8Array<ArrayBuffer> {
  const r = new Uint8Array(n * passo), b = r.buffer;
  if (modo === "TRIANGLES") triangulos(passo === 2 ? new Uint16Array(b) : new Uint32Array(b), n, src);
  else { exigir(modo === "ATTRIBUTES", `modo ${modo}`); vertices(r, n, passo, src); }
  if (filtro === "OCTAHEDRAL") octaedro(passo === 4 ? new Int8Array(b) : new Int16Array(b));
  else if (filtro === "QUATERNION") rotacoes(new Int16Array(b));
  else if (filtro === "EXPONENTIAL") expoentes(b);
  else exigir(filtro === "NONE", `filtro ${filtro}`);
  return r;
}

type Decodificador = NonNullable<Parameters<GLTFLoader["setMeshoptDecoder"]>[0]>;
/** Para o GLTFLoader: `new GLTFLoader().setMeshoptDecoder(MeshoptJS)`. Ele só usa estes três campos. */
export const MeshoptJS = {
  supported: true, ready: Promise.resolve(),
  decodeGltfBufferAsync: async (n: number, passo: number, src: Uint8Array, modo: string, filtro?: string) => decodificar(n, passo, src, modo, filtro),
} satisfies Partial<Decodificador> as unknown as Decodificador;
