/**
 * Sala calculada (fazer.py) → um modelo pequeno, com os mapas dentro:  node tools/blender/salas/gravar.mjs <pasta da sala> <saída.glbz>
 *
 * Um nó por parte móvel (fixo, paredes, porta), todos com o mesmo formato de vértice:
 *   POSITION int16 · NORMAL octaedro · TEXCOORD_0 textura (× uvEscala; folha de gráficos × 1) · TEXCOORD_1 mapa de luz
 *   COLOR_0 tinta (sRGB) + aspereza · _MAT camada, metal, brilho, usa o mapa? · _LUZ luz do vértice + luz principal
 * Tudo em EXT_meshopt_compression, aberto pelo decodificador em JavaScript do jogo (src/game/ui/three/meshopt.ts).
 */
import fs from "node:fs";
import path from "node:path";
import { MeshoptEncoder } from "meshoptimizer";
import sharp from "sharp";
import { aliviar, guardar } from "../leve.mjs";

const [pasta, saida] = process.argv.slice(2), P = (f) => path.join(pasta, f), meta = JSON.parse(fs.readFileSync(P("sala.json"), "utf8")), bin = fs.readFileSync(P("sala.bin"));
await MeshoptEncoder.ready;
const T = { f4: Float32Array, u1: Uint8Array, u2: Uint16Array, i2: Int16Array, u4: Uint32Array };
const vetor = ({ tipo, de, n }) => new T[tipo](bin.buffer.slice(bin.byteOffset + de, bin.byteOffset + de + n * T[tipo].BYTES_PER_ELEMENT));

const pedacos = []; let tam = 0, virtual = 0;
const j = { asset: { version: "2.0", generator: "MEUS 10% gravar.mjs" }, scene: 0, scenes: [{ nodes: [], extras: meta.extras }], nodes: [], meshes: [], materials: [], textures: [], images: [], samplers: [{ magFilter: 9729, minFilter: 9729, wrapS: 33071, wrapT: 33071 }], accessors: [], bufferViews: [], buffers: [{ byteLength: 0 }, { byteLength: 0, extensions: { EXT_meshopt_compression: { fallback: true } } }], extensionsUsed: ["EXT_meshopt_compression", "KHR_mesh_quantization", "EXT_texture_webp"], extensionsRequired: ["EXT_meshopt_compression", "KHR_mesh_quantization", "EXT_texture_webp"] };
const bytes = (b) => { const o = tam; pedacos.push(Buffer.from(b)); tam += b.length; const f = (4 - (tam % 4)) % 4; if (f) { pedacos.push(Buffer.alloc(f)); tam += f; } return o; };
const vista = (dados, n, passo, modo, filtro, alvo) => {
  const c = MeshoptEncoder.encodeGltfBuffer(new Uint8Array(dados.buffer, dados.byteOffset, dados.byteLength), n, passo, modo); const o = bytes(c);
  j.bufferViews.push({ buffer: 1, byteOffset: virtual, byteLength: n * passo, ...(modo === "ATTRIBUTES" ? { byteStride: passo } : {}), target: alvo, extensions: { EXT_meshopt_compression: { buffer: 0, byteOffset: o, byteLength: c.length, byteStride: passo, count: n, mode: modo, ...(filtro ? { filter: filtro } : {}) } } });
  virtual += n * passo; virtual += (4 - (virtual % 4)) % 4; return j.bufferViews.length - 1;
};
const acesso = (a) => (j.accessors.push(a), j.accessors.length - 1);

for (const m of meta.malhas) {
  const idx0 = vetor(m.t), [remap, unicos] = MeshoptEncoder.reorderMesh(idx0, true, true), n = unicos, de = new Uint32Array(n); for (let i = 0; i < remap.length; i++) if (remap[i] !== 0xffffffff) de[remap[i]] = i;
  const pega = (v, c) => { const r = new v.constructor(n * c); for (let i = 0; i < n; i++) for (let k = 0; k < c; k++) r[i * c + k] = v[de[i] * c + k]; return r; };
  const nor = MeshoptEncoder.encodeFilterOct(pega(vetor(m.n), 4), n, 4, 8), at = {}, pos = pega(vetor(m.v), 4), lim = [[1e9, 1e9, 1e9], [-1e9, -1e9, -1e9]]; for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) { lim[0][k] = Math.min(lim[0][k], pos[i * 4 + k]); lim[1][k] = Math.max(lim[1][k], pos[i * 4 + k]); }
  const V = (d, passo, filtro) => vista(d, n, passo, "ATTRIBUTES", filtro, 34962), i32 = n > 65535, ind = i32 ? idx0 : Uint16Array.from(idx0);
  at.POSITION = acesso({ bufferView: V(pos, 8), componentType: 5122, normalized: true, count: n, type: "VEC3", min: lim[0], max: lim[1] });
  at.NORMAL = acesso({ bufferView: V(nor, 4, "OCTAHEDRAL"), componentType: 5120, normalized: true, count: n, type: "VEC3" });
  at.TEXCOORD_0 = acesso({ bufferView: V(pega(vetor(m.uv), 2), 4), componentType: 5122, normalized: true, count: n, type: "VEC2" });
  at.TEXCOORD_1 = acesso({ bufferView: V(pega(vetor(m.uv2), 2), 4), componentType: 5123, normalized: true, count: n, type: "VEC2" });
  for (const [nome, k] of [["COLOR_0", "cor"], ["_MAT", "mat"], ["_LUZ", "luz"]]) at[nome] = acesso({ bufferView: V(pega(vetor(m[k]), 4), 4), componentType: 5121, normalized: k !== "mat", count: n, type: "VEC4" });
  const iv = acesso({ bufferView: vista(ind, ind.length, i32 ? 4 : 2, "TRIANGLES", null, 34963), componentType: i32 ? 5125 : 5123, count: ind.length, type: "SCALAR" });
  j.meshes.push({ name: m.no, primitives: [{ attributes: at, indices: iv, material: 0 }] }); j.nodes.push({ name: m.no, mesh: j.meshes.length - 1, scale: [meta.escala, meta.escala, meta.escala] }); j.scenes[0].nodes.push(j.nodes.length - 1);
}
const imagem = async (nome, buf) => { const o = bytes(buf); j.bufferViews.push({ buffer: 0, byteOffset: o, byteLength: buf.length }); j.images.push({ name: nome, bufferView: j.bufferViews.length - 1, mimeType: "image/webp" }); j.textures.push({ sampler: 0, extensions: { EXT_texture_webp: { source: j.images.length - 1 } } }); return j.textures.length - 1; };
const webp = (f, q, extra = {}) => sharp(P(f)).webp({ quality: q, effort: 6, smartSubsample: true, ...extra }).toBuffer();
const luz = await imagem("luz", await webp("luz.png", 84)), chave = await imagem("chave", await webp("chave.png", 76)), mat = { name: "sala", pbrMetallicRoughness: { metallicFactor: 0 }, emissiveTexture: { index: luz }, occlusionTexture: { index: chave } };
if (fs.existsSync(P("graficos.png"))) mat.pbrMetallicRoughness.baseColorTexture = { index: await imagem("graficos", await webp("graficos.png", 82)) };
if (fs.existsSync(P("reflexo.png"))) mat.normalTexture = { index: await imagem("reflexo", await webp("reflexo.png", 78)) };
j.materials.push(mat); j.buffers[0].byteLength = tam; j.buffers[1].byteLength = virtual;
const js = Buffer.from(JSON.stringify(j)), pj = Buffer.concat([js, Buffer.alloc((4 - (js.length % 4)) % 4, 32)]), corpo = Buffer.concat(pedacos), h = Buffer.alloc(20), hb = Buffer.alloc(8);
h.write("glTF", 0); h.writeUInt32LE(2, 4); h.writeUInt32LE(28 + pj.length + corpo.length, 8); h.writeUInt32LE(pj.length, 12); h.write("JSON", 16); hb.writeUInt32LE(corpo.length, 0); hb.write("BIN\0", 4);
const { glb, cheios, leves } = aliviar(Buffer.concat([h, pj, hb, corpo])); fs.mkdirSync(path.dirname(saida), { recursive: true }); guardar(saida, glb);
const kb = (x) => `${(x / 1024).toFixed(0)} KB`; console.log(`${path.basename(saida)}: ${kb(fs.statSync(saida).size)} (${kb(glb.length)} aberto, imagens ${kb(j.images.reduce((s, i) => s + j.bufferViews[i.bufferView].byteLength, 0))}), ${meta.malhas.length} malhas, ${cheios} triângulos (${leves} na versão leve)`);
