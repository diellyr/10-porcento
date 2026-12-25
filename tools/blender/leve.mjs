/**
 * Versão leve de um modelo: acrescenta a cada malha do .glb uma segunda lista de triângulos, sobre os mesmos vértices.
 *
 *     node tools/blender/leve.mjs public/jogo/3d/salas/*.glbz public/jogo/3d/elenco/*-sala.glb      (refaz a de arquivos já gravados)
 *
 * O jogo usa a lista leve na qualidade baixa, no que está longe e nas sombras (src/game/ui/three/leve.ts): como os vértices são os
 * mesmos, ela só custa alguns KB. gravar.mjs (salas) e versoes.mjs (elenco) chamam `aliviar` ao gravar.
 * O número do acessor fica em `extras.leve` de cada malha; os dados vão no fim do arquivo, e refazer troca só esse trecho.
 */
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";
import zlib from "node:zlib";
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from "meshoptimizer";

await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready, MeshoptSimplifier.ready]);
const TIPO = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array }, NC = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
/** Quanto a superfície pode se afastar da original, em metros. Num celular, a sala inteira tem uns 2,5 cm por ponto da tela; acima disto, vidro e cartaz afundam na peça de trás. */
const ERRO = { sala: 0.009, elenco: 0.006 };
/** Camada dos cachos de folhas (plantas.py) e quantos ficam: saem primeiro os de dentro da copa, que são os mais escuros. */
const RAMO = 29, FOLHAS = 0.6;
/** Quantas repetições de textura vale uma coordenada 1 nas salas (o mesmo UV de src/game/ui/three/salas3d.ts). */
const UV = 16;

/** Lê um acessor (comprimido ou não) como vetor de `n` × componentes. */
function leitor(j, bin) {
  return (i) => {
    const a = j.accessors[i], v = j.bufferViews[a.bufferView], e = v.extensions?.EXT_meshopt_compression, T = TIPO[a.componentType], nc = NC[a.type], w = nc * T.BYTES_PER_ELEMENT; let b, passo, de = a.byteOffset ?? 0;
    if (e) { b = new Uint8Array(e.count * e.byteStride); passo = e.mode === "ATTRIBUTES" ? e.byteStride : w; MeshoptDecoder.decodeGltfBuffer(b, e.count, e.byteStride, new Uint8Array(bin.subarray(e.byteOffset ?? 0, (e.byteOffset ?? 0) + e.byteLength)), e.mode, e.filter); }
    else { b = bin; passo = v.byteStride ?? w; de += v.byteOffset ?? 0; }
    const r = new T(a.count * nc), d = new Uint8Array(r.buffer); for (let k = 0; k < a.count; k++) d.set(b.subarray(de + k * passo, de + k * passo + w), k * w); return r;
  };
}

/** Folhas: dois triângulos por cacho, que não dá para simplificar. Fica só com os mais claros. */
function podar(folhas, luz) {
  const claro = (k) => { let s = 0; for (let i = 0; i < 6; i++) { const v = folhas[k * 6 + i] * 4; s += luz[v] + luz[v + 1] + luz[v + 2] + luz[v + 3]; } return s; };
  const n = folhas.length / 6, ordem = Array.from({ length: n }, (_, k) => [claro(k), k]).sort((a, b) => b[0] - a[0]).slice(0, Math.ceil(n * FOLHAS)).map((x) => x[1]).sort((a, b) => a - b);
  return ordem.flatMap((k) => [...folhas.subarray(k * 6, k * 6 + 6)]);
}

/** O que se nota numa peça, lado por lado (±x, ±y, ±z): área, luz e quanto de cada desenho ela mostra. `onde` diz em que atributo está cada coisa. */
function aspecto(idx, pos, at, nc, onde) {
  const area = Array(6).fill(0), luz = Array(6).fill(0), desenhos = onde.desenhos.map(() => 0);
  for (let t = 0; t < idx.length; t += 3) {
    const [a, b, c] = [idx[t], idx[t + 1], idx[t + 2]], u = [0, 1, 2].map((k) => pos[b * 3 + k] - pos[a * 3 + k]), v = [0, 1, 2].map((k) => pos[c * 3 + k] - pos[a * 3 + k]);
    let claro = 0; if (onde.luz) for (const i of [a, b, c]) for (let k = 0; k < 3; k++) claro += at[i * nc + onde.luz + k] / 9;
    for (let k = 0; k < 3; k++) { const n = (u[(k + 1) % 3] * v[(k + 2) % 3] - u[(k + 2) % 3] * v[(k + 1) % 3]) / 2, lado = k * 2 + (n < 0 ? 1 : 0); area[lado] += Math.abs(n); luz[lado] += Math.abs(n) * claro; }
    onde.desenhos.forEach((o, k) => { const d = (i, e) => at[i * nc + o + e] - at[a * nc + o + e]; desenhos[k] += Math.abs(d(b, 0) * d(c, 1) - d(c, 0) * d(b, 1)) / 2; });
  }
  return { area, luz, desenhos };
}
/** Diferença que passa despercebida: 12% da área e 4% da luz em cada lado com mais de 4 cm², e 15% do desenho. */
const parecida = (a, b) => a.area.every((v, k) => v < 4e-4 || (Math.abs(b.area[k] / v - 1) < 0.12 && Math.abs(b.luz[k] / b.area[k] - a.luz[k] / v) < 0.04)) && a.desenhos.every((v, k) => v < 1e-6 || Math.abs(b.desenhos[k] / v - 1) < 0.15);

/**
 * Simplifica peça por peça: peça fina (folha de papel, vidro, moldura) admite menos erro que as grandes, e a que não chega a 1 cm sai. Depois confere: se algum lado
 * mudou de tamanho, de luz ou de desenho, tenta com menos erro e, em último caso, fica a peça original. (O erro que a biblioteca mede é a média em volta do ponto:
 * uma face estreita colada a uma grande, como a borda de uma pilha de papel, pode ficar com a luz errada sem que ele acuse.)
 */
function porPecas(idx, pos, at, nc, peso, onde, erro) {
  const n = pos.length / 3, igual = MeshoptSimplifier.generatePositionRemap(pos, 3), pai = Uint32Array.from({ length: n }, (_, i) => i), raiz = (i) => { while (pai[i] !== i) { pai[i] = pai[pai[i]]; i = pai[i]; } return i; };
  for (let t = 0; t < idx.length; t += 3) { const a = raiz(igual[idx[t]]); pai[raiz(igual[idx[t + 1]])] = a; pai[raiz(igual[idx[t + 2]])] = a; }
  const pecas = new Map(); for (let t = 0; t < idx.length; t += 3) { const r = raiz(igual[idx[t]]); let l = pecas.get(r); if (!l) pecas.set(r, (l = [])); l.push(idx[t], idx[t + 1], idx[t + 2]); }
  const local = new Uint32Array(n).fill(0xffffffff), saida = [];
  for (const l of pecas.values()) {
    const de = []; for (const i of l) if (local[i] === 0xffffffff) { local[i] = de.length; de.push(i); }
    const I = Uint32Array.from(l, (i) => local[i]), P = new Float32Array(de.length * 3), A = new Float32Array(de.length * nc); de.forEach((i, k) => { P.set(pos.subarray(i * 3, i * 3 + 3), k * 3); A.set(at.subarray(i * nc, i * nc + nc), k * nc); local[i] = 0xffffffff; });
    const { fina, maior } = medidas(P); if (maior < 0.01) continue;
    let fica = I; if (l.length > 12) { const antes = aspecto(I, P, A, nc, onde), pesos = peso.map((x) => x / maior), e = Math.min(erro, Math.max(0.002, fina * 0.25));   // a biblioteca mede tudo em relação ao tamanho da peça: sem a divisão, luz e desenho quase não contam nas pequenas
      for (const k of [1, 0.7, 0.5, 0.35, 0.25, 0.12]) { const [r] = MeshoptSimplifier.simplifyWithAttributes(I, P, 3, A, nc, pesos, null, 0, e * k, ["ErrorAbsolute"]); if (r.length < fica.length && parecida(antes, aspecto(r, P, A, nc, onde))) { fica = r; break; } } }
    for (const i of fica) saida.push(de[i]);
  }
  return Uint32Array.from(saida);
}
/** Espessura (a menor medida, girando a peça de 15 em 15 graus) e maior medida de uma peça. */
function medidas(P) {
  let fina = 9, maior = 0;
  for (let g = 0; g < 6; g++) {
    const c = Math.cos((g * Math.PI) / 12), s = Math.sin((g * Math.PI) / 12), a = [9e9, 9e9, 9e9], b = [-9e9, -9e9, -9e9];
    for (let i = 0; i < P.length; i += 3) { const v = [P[i] * c - P[i + 2] * s, P[i + 1], P[i] * s + P[i + 2] * c]; for (let k = 0; k < 3; k++) { a[k] = Math.min(a[k], v[k]); b[k] = Math.max(b[k], v[k]); } }
    const d = b.map((x, k) => x - a[k]); fina = Math.min(fina, ...d); if (!g) maior = Math.max(...d);
  }
  return { fina, maior };
}

/** Posição de cada vértice no desenho, em repetições da textura (ou em quartos da folha de cartazes): sem ela, um tapete de desenho espelhado viraria uma cor só. */
function desenho(uv, mat) { const r = new Float32Array(uv.length); for (let i = 0; i < uv.length; i++) r[i] = uv[i] * (mat[(i >> 1) * 4] === 255 ? 4 : UV); return r; }

export function aliviar(glb) {
  const nj = glb.readUInt32LE(12), j = JSON.parse(glb.toString("utf8", 20, 20 + nj)), antes = j.asset.extras?.leve; let bin = glb.subarray(28 + nj, 28 + nj + glb.readUInt32LE(20 + nj));
  if (antes) { j.bufferViews.length = antes.vistas; j.accessors.length = antes.acessos; bin = bin.subarray(0, antes.bytes); j.buffers[1].byteLength = antes.virtual; }
  if (!j.buffers[1]) throw new Error("só para modelos comprimidos");
  j.asset.extras = { ...j.asset.extras, leve: { vistas: j.bufferViews.length, acessos: j.accessors.length, bytes: bin.length, virtual: j.buffers[1].byteLength } };
  const ler = leitor(j, bin), sala = j.meshes.some((m) => m.primitives[0].attributes._LUZ !== undefined), novos = [bin]; let tam = bin.length, virtual = j.buffers[1].byteLength, cheios = 0, leves = 0;
  const medida = (m) => { if (!sala && j.skins) { const b = ler(j.skins[0].inverseBindMatrices); return Math.hypot(b[0], b[1], b[2]); } return j.nodes.find((n) => n.mesh === m)?.scale?.[0] ?? 1; };   // a posição vai de −1 a 1: quantos metros vale 1
  for (const [im, m] of j.meshes.entries()) for (const p of m.primitives) {
    const A = p.attributes, un = medida(im), idx = Uint32Array.from(ler(p.indices)), q = ler(A.POSITION), n = q.length / 3, pos = Float32Array.from(q, (x) => (x / 32767) * un), nor = ler(A.NORMAL), mat = sala ? ler(A._MAT) : null, extra = sala ? [[ler(A._LUZ), 4, 255, 0.05], [ler(A.COLOR_0), 3, 255, 0.05, 4], [desenho(ler(A.TEXCOORD_0), mat), 2, 32767, 0.15], [ler(A.TEXCOORD_1), 2, 65535, 1]] : [[ler(A.TEXCOORD_0), 2, 65535, 0.15]];   // valores, quantos por vértice, quanto vale 1, peso em metros
    const nc = 3 + extra.reduce((s, e) => s + e[1], 0), at = new Float32Array(n * nc), peso = [0.012, 0.012, 0.012, ...extra.flatMap((e) => Array(e[1]).fill(e[3]))];
    for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) at[i * nc + k] = nor[i * 3 + k] / 127; let c = 3; for (const [v, w, max, , passo] of extra) { for (let k = 0; k < w; k++) at[i * nc + c + k] = v[i * (passo ?? w) + k] / max; c += w; } }
    let liso = idx, folhas = []; if (sala) { const f = [], r = []; for (let t = 0; t < idx.length; t += 3) (mat[idx[t] * 4] === RAMO ? f : r).push(idx[t], idx[t + 1], idx[t + 2]); if (f.length) { liso = Uint32Array.from(r); folhas = podar(Uint32Array.from(f), extra[0][0]); } }
    const curta = porPecas(liso, pos, at, nc, peso, sala ? { luz: 3, desenhos: [10, 12] } : { luz: 0, desenhos: [3] }, sala ? ERRO.sala : ERRO.elenco);
    const nova = Uint32Array.from([...curta, ...folhas]), [mapa, unicos] = MeshoptEncoder.reorderMesh(nova, true, true), de = new Uint32Array(unicos); for (let i = 0; i < mapa.length; i++) if (mapa[i] !== 0xffffffff) de[mapa[i]] = i;
    const lista = n > 65535 ? nova.map((i) => de[i]) : Uint16Array.from(nova, (i) => de[i]), w = lista.BYTES_PER_ELEMENT, c = Buffer.from(MeshoptEncoder.encodeGltfBuffer(new Uint8Array(lista.buffer), lista.length, w, "TRIANGLES"));
    while (tam % 4) { novos.push(Buffer.alloc(1)); tam++; }
    j.bufferViews.push({ buffer: 1, byteOffset: virtual, byteLength: lista.byteLength, target: 34963, extensions: { EXT_meshopt_compression: { buffer: 0, byteOffset: tam, byteLength: c.length, byteStride: w, count: lista.length, mode: "TRIANGLES" } } }); novos.push(c); tam += c.length; virtual += Math.ceil(lista.byteLength / 4) * 4;
    j.accessors.push({ bufferView: j.bufferViews.length - 1, componentType: w === 2 ? 5123 : 5125, count: lista.length, type: "SCALAR" }); p.extras = { ...p.extras, leve: j.accessors.length - 1 }; cheios += idx.length / 3; leves += lista.length / 3;
  }
  while (tam % 4) { novos.push(Buffer.alloc(1)); tam++; }
  j.buffers[0].byteLength = tam; j.buffers[1].byteLength = virtual; let js = Buffer.from(JSON.stringify(j)); js = Buffer.concat([js, Buffer.alloc((4 - (js.length % 4)) % 4, 32)]); const cab = Buffer.alloc(20), c2 = Buffer.alloc(8);
  cab.write("glTF", 0); cab.writeUInt32LE(2, 4); cab.writeUInt32LE(28 + js.length + tam, 8); cab.writeUInt32LE(js.length, 12); cab.write("JSON", 16); c2.writeUInt32LE(tam, 0); c2.write("BIN\0", 4);
  return { glb: Buffer.concat([cab, js, c2, ...novos]), cheios, leves };
}

/** Os modelos das salas ficam guardados com gzip (.glbz): a hospedagem não comprime arquivo 3D ao enviar. */
export const ler = (f) => (f.endsWith(".glbz") ? zlib.gunzipSync(fs.readFileSync(f)) : fs.readFileSync(f)), guardar = (f, glb) => fs.writeFileSync(f, f.endsWith(".glbz") ? zlib.gzipSync(glb, { level: 9 }) : glb);

/** Anota na ficha (salas.json ou elenco.json) que o arquivo mudou: é o que faz o navegador buscar o novo. */
function anotar(f) {
  const pasta = path.dirname(path.resolve(f)), elenco = path.basename(pasta) === "elenco", nome = path.basename(f, elenco ? "-sala.glb" : ".glbz"), arq = path.join(path.dirname(fileURLToPath(import.meta.url)), "../../src/game/ui/three", elenco ? "elenco.json" : "salas.json"); if (!["elenco", "salas"].includes(path.basename(pasta))) return;
  const h = crypto.createHash("sha1"); if (elenco) for (const v of ["sala", "busto"]) { const a = path.join(pasta, `${nome}-${v}.glb`); if (fs.existsSync(a)) h.update(fs.readFileSync(a)); }
  const v = elenco ? h.digest("hex").slice(0, 8) : zlib.crc32(fs.readFileSync(f)).toString(16).padStart(8, "0"); fs.writeFileSync(arq, fs.readFileSync(arq, "utf8").replace(new RegExp(`(^\\s*"${nome}": \\{.*?"v": ?")[0-9a-f]{8}`, "m"), `$1${v}`));
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) for (const f of process.argv.slice(2)) {
  if (/^av\d-/.test(path.basename(f))) continue;   // o avatar só aparece de corpo inteiro no trono da coroação, de perto
  const a = ler(f), r = aliviar(a); guardar(f, r.glb); anotar(f); console.log(`${path.basename(f)}: ${r.cheios} → ${r.leves} triângulos (${Math.round((r.leves / r.cheios) * 100)}%), ${(a.length / 1024) | 0} → ${(r.glb.length / 1024) | 0} KB`);
}
