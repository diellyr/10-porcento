/**
 * Versões leves de um personagem, a partir do modelo completo que `bonecos.py` gera:
 *
 *   sala   – o que anda pelas salas: uma malha, um material, um atlas; dedos fundidos na mão; 2 a 4 animações; com uma lista
 *            leve de triângulos para quem está longe, para a qualidade baixa e para as sombras (leve.mjs)
 *   busto  – o que aparece nas conversas: do quadril para cima, todas as expressões, dedos inteiros
 *
 *     node tools/blender/versoes.mjs <pasta dos modelos completos> <pasta de saída> nome…
 *     node tools/blender/versoes.mjs <pasta do cenário> public/jogo/3d/blender cenario-sala-trono                       (sala_trono.py)
 *     node tools/blender/versoes.mjs <pasta das mãos> public/jogo/3d/maos mao-av1…      (mão da caneta, gerada por mao.py)
 *
 * A malha é simplificada pelo meshoptimizer (os vértices que sobram são os originais: UV, pesos e expressões continuam exatos),
 * as posições viram inteiros de 16 bits e tudo vai comprimido em EXT_meshopt_compression, que o three.js lê com o MeshoptDecoder.
 * A altura, a posição da cabeça e o apoio na cadeira de cada um (em metros) vão para src/game/ui/three/elenco.json.
 */
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { MeshoptEncoder, MeshoptSimplifier } from "meshoptimizer";
import sharp from "sharp";
import { aliviar } from "./leve.mjs";

const RAIZ = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const MANIFESTO = path.join(RAIZ, "src/game/ui/three/elenco.json");
const TIPO = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
const NC = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
const ESCALA = { 5120: 127, 5121: 255, 5122: 32767, 5123: 65535 };

/** Expressão de repouso de cada um na sala (0 a 1). Quem não está aqui fica com um sorriso discreto. */
const JEITO = {
  roberto: { boca_triste: 0.12 }, pedro: {}, helena: { boca_triste: 0.1 }, iara: {}, heitor: { boca_triste: 0.1 }, osvaldo: { boca_triste: 0.15 }, ana: { sorriso: 0.12 }, valdemar: {}, rita: { sorriso: 0.1 },
  guardiao: {}, gestor: { sorriso: 0.55 }, estevao: { sorriso: 0.5 }, goncalo: { sorriso: 0.5 }, nelson: { sorriso: 0.5 }, vivian: { sorriso: 0.45 }, fig_paciente: { boca_triste: 0.35 }, fig_senhor: {}, fig_operario: {},
};
export const jeito = (nome) => JEITO[nome] ?? { sorriso: 0.3 };
/** Animações que cada um leva para a sala. */
const CLIPES = { gestor: ["Parado", "Falando", "Comemorar", "Derrota"] };
const AVATAR = /^av\d$/;   // o avatar só aparece de corpo inteiro no trono da coroação final
const clipesDaSala = (nome) => CLIPES[nome] ?? (nome.startsWith("fig_") ? ["Parado", "Sentado", "Andar"] : AVATAR.test(nome) ? ["Sentado"] : ["Parado", "Falando"]);
const morfosDaSala = (nome) => (nome.startsWith("fig_") ? [] : AVATAR.test(nome) ? ["piscar", "sorriso", "sobrancelha_medo", "boca_triste", "olhos_abertos"] : ["piscar"]);

// ───────────────────────── matrizes (coluna a coluna, como no glTF) ─────────────────────────
const I4 = () => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
const mul = (a, b) => { const r = new Array(16); for (let c = 0; c < 4; c++) for (let l = 0; l < 4; l++) r[c * 4 + l] = a[l] * b[c * 4] + a[4 + l] * b[c * 4 + 1] + a[8 + l] * b[c * 4 + 2] + a[12 + l] * b[c * 4 + 3]; return r; };
function compor(t, q, s) {
  const [x, y, z, w] = q, X = 2 * x, Y = 2 * y, Z = 2 * z;
  return [(1 - Y * y - Z * z) * s[0], (X * y + Z * w) * s[0], (X * z - Y * w) * s[0], 0, (X * y - Z * w) * s[1], (1 - X * x - Z * z) * s[1], (Y * z + X * w) * s[1], 0, (X * z + Y * w) * s[2], (Y * z - X * w) * s[2], (1 - X * x - Y * y) * s[2], 0, ...t, 1];
}
function inversa(m) {
  const a = [0, 1, 2, 3].map((l) => [m[l], m[4 + l], m[8 + l], m[12 + l], +(l === 0), +(l === 1), +(l === 2), +(l === 3)]);
  for (let i = 0; i < 4; i++) { let p = i; for (let k = i + 1; k < 4; k++) if (Math.abs(a[k][i]) > Math.abs(a[p][i])) p = k; [a[i], a[p]] = [a[p], a[i]]; const d = a[i][i]; for (let c = 0; c < 8; c++) a[i][c] /= d; for (let k = 0; k < 4; k++) if (k !== i) { const f = a[k][i]; for (let c = 0; c < 8; c++) a[k][c] -= f * a[i][c]; } }
  const r = []; for (let c = 0; c < 4; c++) for (let l = 0; l < 4; l++) r.push(a[l][4 + c]); return r;
}

// ───────────────────────── leitura do GLB completo ─────────────────────────
function ler(arq) {
  const b = fs.readFileSync(arq), n = b.readUInt32LE(12); return { j: JSON.parse(b.subarray(20, 20 + n)), bin: b.subarray(28 + n) };
}
function vista(g, vi, desloc, conta, nc, comp, passo) {
  const T = TIPO[comp], v = g.j.bufferViews[vi], o = (v.byteOffset ?? 0) + (desloc ?? 0), st = passo || v.byteStride || nc * T.BYTES_PER_ELEMENT, r = new T(conta * nc);
  for (let i = 0; i < conta; i++) new Uint8Array(r.buffer, i * nc * T.BYTES_PER_ELEMENT, nc * T.BYTES_PER_ELEMENT).set(g.bin.subarray(o + i * st, o + i * st + nc * T.BYTES_PER_ELEMENT));
  return r;
}
function acesso(g, i) {
  const a = g.j.accessors[i], nc = NC[a.type]; const cru = a.bufferView !== undefined ? vista(g, a.bufferView, a.byteOffset, a.count, nc, a.componentType) : new TIPO[a.componentType](a.count * nc);
  if (a.sparse) { const s = a.sparse, ix = vista(g, s.indices.bufferView, s.indices.byteOffset, s.count, 1, s.indices.componentType, TIPO[s.indices.componentType].BYTES_PER_ELEMENT), vs = vista(g, s.values.bufferView, s.values.byteOffset, s.count, nc, a.componentType, nc * TIPO[a.componentType].BYTES_PER_ELEMENT); ix.forEach((d, k) => { for (let c = 0; c < nc; c++) cru[d * nc + c] = vs[k * nc + c]; }); }
  return a.normalized ? Float32Array.from(cru, (x) => Math.max(x / ESCALA[a.componentType], -1)) : cru;
}
function abrir(arq) {
  const g = ler(arq), { j } = g, partes = [];
  for (const m of j.meshes) for (const p of m.primitives) {
    const A = p.attributes, pos = Float32Array.from(acesso(g, A.POSITION)), n = pos.length / 3, alvos = {};
    (p.targets ?? []).forEach((t, k) => { alvos[m.extras.targetNames[k]] = Float32Array.from(acesso(g, t.POSITION)); });
    partes.push({ nome: m.name, mat: j.materials[p.material], n, pos, nor: Float32Array.from(acesso(g, A.NORMAL)), uv: A.TEXCOORD_0 !== undefined ? Float32Array.from(acesso(g, A.TEXCOORD_0)) : new Float32Array(n * 2), jo: Uint16Array.from(acesso(g, A.JOINTS_0)), we: Float32Array.from(acesso(g, A.WEIGHTS_0)), idx: Uint32Array.from(acesso(g, p.indices)), alvos });
  }
  const sk = j.skins[0], ibm = acesso(g, sk.inverseBindMatrices); const pai = new Map(); j.nodes.forEach((n, i) => (n.children ?? []).forEach((c) => pai.set(c, i)));
  const ossos = sk.joints.map((n, i) => ({ nome: j.nodes[n].name, no: n, pai: sk.joints.indexOf(pai.get(n)), t: j.nodes[n].translation ?? [0, 0, 0], q: j.nodes[n].rotation ?? [0, 0, 0, 1], s: j.nodes[n].scale ?? [1, 1, 1], ibm: [...ibm.subarray(i * 16, i * 16 + 16)] }));
  const clipes = (j.animations ?? []).map((a) => ({ nome: a.name, canais: a.channels.map((c) => { const s = a.samplers[c.sampler]; return { osso: sk.joints.indexOf(c.target.node), tipo: c.target.path, t: Float32Array.from(acesso(g, s.input)), v: Float32Array.from(acesso(g, s.output)) }; }).filter((c) => c.osso >= 0) }));
  const imagem = (ti) => { const t = j.textures[ti], im = j.images[t.extensions?.EXT_texture_webp?.source ?? t.source], v = j.bufferViews[im.bufferView]; return Buffer.from(g.bin.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength)); };
  return { partes, ossos, clipes, imagem };
}

/** Cenário (sem esqueleto): cada malha com a cor dos vértices (luz assada) e o nome do nó que a agrupa. */
function abrirCenario(arq) {
  const g = ler(arq), { j } = g, grupo = new Map(), partes = []; j.nodes.forEach((n) => (n.children ?? []).forEach((c) => grupo.set(c, n.name)));
  j.nodes.forEach((n, i) => { if (n.mesh === undefined) return; for (const p of j.meshes[n.mesh].primitives) {
    const A = p.attributes, pos = Float32Array.from(acesso(g, A.POSITION)), q = pos.length / 3, c = A.COLOR_0 === undefined ? null : acesso(g, A.COLOR_0), k = c ? c.length / q : 0, e = c && c instanceof Uint16Array ? 65535 : 1, t = n.translation ?? [0, 0, 0]; for (let v = 0; v < pos.length; v++) pos[v] += t[v % 3];
    partes.push({ nome: n.name, grupo: grupo.get(i) ?? n.name, mat: j.materials[p.material], n: q, pos, nor: Float32Array.from(acesso(g, A.NORMAL)), uv: A.TEXCOORD_0 !== undefined ? Float32Array.from(acesso(g, A.TEXCOORD_0)) : new Float32Array(q * 2), ...(c ? { cor: Float32Array.from({ length: q }, (_, v) => c[v * k] / e) } : {}), idx: Uint32Array.from(acesso(g, p.indices)), alvos: {} });
  } });
  const imagem = (ti) => { const im = j.images[j.textures[ti].source], v = j.bufferViews[im.bufferView]; return Buffer.from(g.bin.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength)); }; return { partes, imagem };
}

// ───────────────────────── malha ─────────────────────────
/** Tira os vértices que nenhum triângulo usa. */
function compactar(p) {
  const novo = new Int32Array(p.n).fill(-1); let k = 0; const idx = Uint32Array.from(p.idx, (i) => (novo[i] < 0 ? (novo[i] = k++) : novo[i])); const de = new Uint32Array(k); novo.forEach((a, i) => { if (a >= 0) de[a] = i; });
  const pega = (v, c) => { const r = new v.constructor(k * c); for (let i = 0; i < k; i++) for (let x = 0; x < c; x++) r[i * c + x] = v[de[i] * c + x]; return r; };
  return { ...p, n: k, idx, pos: pega(p.pos, 3), nor: pega(p.nor, 3), uv: pega(p.uv, 2), ...(p.jo ? { jo: pega(p.jo, 4), we: pega(p.we, 4) } : {}), ...(p.cor ? { cor: pega(p.cor, 1) } : {}), alvos: Object.fromEntries(Object.entries(p.alvos).map(([n, v]) => [n, pega(v, 3)])) };
}
const filtrar = (p, fica) => { const r = []; for (let i = 0; i < p.idx.length; i += 3) if (fica(p.idx[i], p.idx[i + 1], p.idx[i + 2])) r.push(p.idx[i], p.idx[i + 1], p.idx[i + 2]); return compactar({ ...p, idx: Uint32Array.from(r) }); };
/** Simplifica até o erro (em metros). Normal, UV e as expressões que mais deformam contam como atributos: o desenho não escorrega nem a pálpebra quebra. */
function simplificar(p, erro, { minimo = 0, morfos = [], borda = false, uv = 0.25, normal = 0.004 } = {}) {
  if (p.idx.length < 60) return p;
  const am = morfos.filter((m) => p.alvos[m]), esc = MeshoptSimplifier.getScale(p.pos, 3), k = 5 + am.length * 3, at = new Float32Array(p.n * k);
  for (let i = 0; i < p.n; i++) { at.set(p.nor.subarray(i * 3, i * 3 + 3), i * k); at.set(p.uv.subarray(i * 2, i * 2 + 2), i * k + 3); am.forEach((m, a) => at.set(p.alvos[m].subarray(i * 3, i * 3 + 3), i * k + 5 + a * 3)); }
  const [idx] = MeshoptSimplifier.simplifyWithAttributes(p.idx, p.pos, 3, at, k, [normal, normal, normal, uv, uv, ...am.flatMap(() => [0.7 / esc, 0.7 / esc, 0.7 / esc])], null, Math.max(minimo, 3), erro, ["ErrorAbsolute", ...(borda ? ["LockBorder"] : [])]);
  return compactar({ ...p, idx });
}
/** Assa uma expressão na malha (o que sobra das outras continua válido: são deslocamentos). */
function assar(p, pesos) { const pos = p.pos.slice(); for (const [k, f] of Object.entries(pesos)) { const d = p.alvos[k]; if (d) for (let i = 0; i < pos.length; i++) pos[i] += d[i] * f; } return { ...p, pos }; }

// ───────────────────────── esqueleto e animação ─────────────────────────
function amostrar(c, t) {
  const n = c.v.length / c.t.length, q = c.t; if (t <= q[0]) return [...c.v.subarray(0, n)]; if (t >= q[q.length - 1]) return [...c.v.subarray(c.v.length - n)];
  let a = 0, b = q.length - 1; while (b - a > 1) { const m = (a + b) >> 1; if (q[m] <= t) a = m; else b = m; }
  const f = (t - q[a]) / (q[b] - q[a]), x = c.v.subarray(a * n, a * n + n), y = c.v.subarray(b * n, b * n + n); let s = 1; if (c.tipo === "rotation" && x[0] * y[0] + x[1] * y[1] + x[2] * y[2] + x[3] * y[3] < 0) s = -1;
  const r = Array.from(x, (v, i) => v * (1 - f) + y[i] * s * f); if (c.tipo === "rotation") { const l = Math.hypot(...r); return r.map((v) => v / l); } return r;
}
function mundo(ossos, clipe, t) {
  const M = []; ossos.forEach((o, i) => { const v = { translation: o.t, rotation: o.q, scale: o.s }; for (const c of clipe?.canais ?? []) if (c.osso === i) v[c.tipo] = amostrar(c, t); const l = compor(v.translation, v.rotation, v.scale); M.push(o.pai >= 0 ? mul(M[o.pai], l) : l); }); return M;
}
/** Onde o corpo sentado encosta: altura do assento e profundidade do encosto (z), em metros. */
function apoio(m) {
  const c = m.clipes.find((k) => k.nome === "Sentado"); if (!c) return null; const W = mundo(m.ossos, c, 0), M = m.ossos.map((o, i) => mul(W[i], o.ibm)), nome = (i) => m.ossos[i].nome, joelho = W[m.ossos.findIndex((o) => o.nome === "calf_l")][14]; const baixo = [], tras = [];
  for (const p of m.partes) for (let i = 0; i < p.n; i++) {
    let y = 0, z = 0, coxa = 0, tronco = 0; const x = p.pos.subarray(i * 3, i * 3 + 3); for (let k = 0; k < 4; k++) { const w = p.we[i * 4 + k], o = p.jo[i * 4 + k], A = M[o]; if (!w) continue; y += w * (A[1] * x[0] + A[5] * x[1] + A[9] * x[2] + A[13]); z += w * (A[2] * x[0] + A[6] * x[1] + A[10] * x[2] + A[14]); if (/^(pelvis|thigh)/.test(nome(o))) coxa += w; if (/^(pelvis|spine)/.test(nome(o))) tronco += w; }
    if (coxa > 0.6 && z < joelho - 0.10) baixo.push(y); if (tronco > 0.6) tras.push(z);
  }
  const pct = (v, q) => v.sort((a, b) => a - b)[Math.floor(v.length * q)]; return [+pct(baixo, 0.03).toFixed(3), +pct(tras, 0.02).toFixed(3)];
}
/** Funde ossos no ancestral que fica: a pose deles em `clipe` no tempo `t` é assada na malha e os pesos passam para o ancestral. */
function fundirOssos(m, fica, clipe, t) {
  const W = mundo(m.ossos, clipe, t), dono = [], mat = [];
  m.ossos.forEach((o, i) => { let d = i; while (!fica(m.ossos[d].nome) && m.ossos[d].pai >= 0) d = m.ossos[d].pai; dono.push(d); mat.push(d === i ? null : mul(inversa(m.ossos[d].ibm), mul(inversa(W[d]), mul(W[i], o.ibm)))); });
  const vivos = m.ossos.map((_, i) => i).filter((i) => dono[i] === i), novo = new Map(vivos.map((o, k) => [o, k]));
  const partes = m.partes.map((p) => {
    const pos = p.pos.slice(), nor = p.nor.slice(), jo = new Uint16Array(p.n * 4), we = new Float32Array(p.n * 4);
    for (let i = 0; i < p.n; i++) {
      const soma = new Map(); let mexe = false; const a = [0, 0, 0], b = [0, 0, 0], x = p.pos.subarray(i * 3, i * 3 + 3), y = p.nor.subarray(i * 3, i * 3 + 3); let tot = 0;
      for (let k = 0; k < 4; k++) { const w = p.we[i * 4 + k]; if (!w) continue; const o = p.jo[i * 4 + k], M = mat[o]; tot += w; soma.set(dono[o], (soma.get(dono[o]) ?? 0) + w); if (M) mexe = true; for (let c = 0; c < 3; c++) { a[c] += w * (M ? M[c] * x[0] + M[4 + c] * x[1] + M[8 + c] * x[2] + M[12 + c] : x[c]); b[c] += w * (M ? M[c] * y[0] + M[4 + c] * y[1] + M[8 + c] * y[2] : y[c]); } }
      if (mexe) { const l = Math.hypot(...b) || 1; for (let c = 0; c < 3; c++) { pos[i * 3 + c] = a[c] / tot; nor[i * 3 + c] = b[c] / l; } }
      [...soma].sort((u, v) => v[1] - u[1]).slice(0, 4).forEach(([o, w], k) => { jo[i * 4 + k] = novo.get(o); we[i * 4 + k] = w / tot; });
    }
    return { ...p, pos, nor, jo, we };
  });
  const ossos = vivos.map((i) => ({ ...m.ossos[i], pai: m.ossos[i].pai >= 0 ? novo.get(dono[m.ossos[i].pai]) : -1 }));
  const clipes = m.clipes.map((c) => ({ ...c, canais: c.canais.filter((k) => novo.has(k.osso)).map((k) => ({ ...k, osso: novo.get(k.osso) })) }));
  return { ...m, partes, ossos, clipes };
}
/** Reamostra a animação em intervalos iguais; canal parado vira uma chave só. */
function reamostrar(clipe, qps) {
  const dur = Math.max(...clipe.canais.map((c) => c.t[c.t.length - 1])), n = Math.max(2, Math.round(dur * qps) + 1), t = Float32Array.from({ length: n }, (_, i) => (i / (n - 1)) * dur);
  const canais = clipe.canais.filter((c) => c.tipo !== "scale").map((c) => { const k = Array.from(t, (x) => amostrar(c, x)); if (c.tipo === "rotation") for (let i = 1; i < n; i++) if (k[i].reduce((s, v, a) => s + v * k[i - 1][a], 0) < 0) k[i] = k[i].map((v) => -v); const parado = k.every((v) => v.every((x, a) => Math.abs(x - k[0][a]) < (c.tipo === "rotation" ? 4e-4 : 1e-4))); return { ...c, v: parado ? [k[0]] : k, parado }; });
  return { nome: clipe.nome, t, canais };
}

// ───────────────────────── texturas ─────────────────────────
const bruto = async (buf, x, y, w, h, W, H, nucleo = "lanczos3") => sharp(buf).ensureAlpha().extract({ left: x, top: y, width: w, height: h }).resize(W, H, { fit: "fill", kernel: nucleo }).raw().toBuffer();
const linear = (c) => (c <= 0.0031308 ? c * 12.92 : 1.055 * c ** (1 / 2.4) - 0.055);
/** Sombreado das dobras: concavidade tirada do mapa normal e somada à cor (a versão de sala não leva mapa normal). */
async function dobras(buf, x, y, w, h, W, H, forca) {
  const px = await sharp(buf).removeAlpha().extract({ left: x, top: y, width: w, height: h }).resize(W, H, { fit: "fill" }).blur(Math.max(0.6, W / 260)).raw().toBuffer(); const r = new Float32Array(W * H), at = (i, j, c) => px[(Math.min(H - 1, Math.max(0, j)) * W + Math.min(W - 1, Math.max(0, i))) * 3 + c] / 127.5 - 1;
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const d = at(i + 1, j, 0) - at(i - 1, j, 0) - (at(i, j + 1, 1) - at(i, j - 1, 1)); r[j * W + i] = Math.min(1.18, Math.max(0.62, 1 + d * 1.1 * forca - (1 - at(i, j, 2)) * 0.55 * forca)); }
  return r;
}
const DENSIDADE = { pele: 0.80, terno: 0.60, roupa2: 0.60, cabelo: 0.42, barba: 0.55, cachos: 0.25, olho: 1.0, dentes: 0.22, sobrancelhas: 0.45, gravata: 0.5, paleta: 0.25, plastico: 0.25, louca: 0.25, colete: 0.25, tela: 0.25 };
/** No figurante o atlas é pequeno: o rosto fica com a maior parte dele. */
const DENSIDADE_FIGURA = { ...DENSIDADE, pele: 0.85, terno: 0.30, roupa2: 0.30, cabelo: 0.26, barba: 0.30, cachos: 0.22, olho: 0.5, dentes: 0.10, sobrancelhas: 0.25 };
/** Empacota as texturas usadas num atlas único. Devolve as partes com UV novo e as imagens (cor+recorte e aspereza/metal). */
async function atlas(m, lado, densidade = 1, tabela = DENSIDADE) {
  const blocos = new Map();
  for (const p of m.partes) {
    const M = p.mat, pbr = M.pbrMetallicRoughness ?? {}, chave = M.name; let b = blocos.get(chave);
    if (!b) blocos.set(chave, (b = { chave, M, pbr, partes: [], u0: 1, v0: 1, u1: 0, v1: 0 })); b.partes.push(p);
    if (pbr.baseColorTexture) for (const i of p.idx) { const u = Math.min(1, Math.max(0, p.uv[i * 2])), v = Math.min(1, Math.max(0, p.uv[i * 2 + 1])); b.u0 = Math.min(b.u0, u); b.u1 = Math.max(b.u1, u); b.v0 = Math.min(b.v0, v); b.v1 = Math.max(b.v1, v); }
  }
  for (const b of blocos.values()) {
    if (!b.pbr.baseColorTexture) { b.solido = true; b.w0 = b.h0 = 6; continue; }
    b.buf = m.imagem(b.pbr.baseColorTexture.index); const { width: tw, height: th } = await sharp(b.buf).metadata(); b.nitido = /^(paleta|plastico|louca|colete|tela)$/.test(b.chave);
    b.x = Math.max(0, Math.floor(b.u0 * tw) - 1); b.y = Math.max(0, Math.floor(b.v0 * th) - 1); b.w = Math.max(1, Math.min(tw, Math.ceil(b.u1 * tw) + 1) - b.x); b.h = Math.max(1, Math.min(th, Math.ceil(b.v1 * th) + 1) - b.y); b.tw = tw; b.th = th; const d = tabela[b.chave] ?? 0.5; b.w0 = Math.max(4, b.w * d); b.h0 = Math.max(4, b.h * d);
  }
  const G = 4, lista = [...blocos.values()]; let f = densidade, ok = false;
  while (!ok) {                                                             // prateleiras: diminui tudo junto até caber
    for (const b of lista) { b.W = b.solido ? 6 : Math.max(4, Math.round(b.w0 * f)); b.H = b.solido ? 6 : Math.max(4, Math.round(b.h0 * f)); } lista.sort((a, b) => b.H - a.H); let x = 0, y = 0, alt = 0; ok = true;
    const livres = [];
    for (const b of lista) {
      const w = b.W + 2 * G, h = b.H + 2 * G; const v = livres.find((r) => r.w >= w && r.h >= h);                       // aproveita as sobras em cima das peças baixas da prateleira
      if (v) { b.px = v.x + G; b.py = v.y + G; livres.splice(livres.indexOf(v), 1, { x: v.x + w, y: v.y, w: v.w - w, h: v.h }, { x: v.x, y: v.y + h, w, h: v.h - h }); continue; }
      if (x + w > lado) { livres.push({ x, y, w: lado - x, h: alt }); x = 0; y += alt; alt = 0; } if (!alt) alt = h; if (w > lado || y + h > lado) { ok = false; break; }
      b.px = x + G; b.py = y + G; if (alt > h) livres.push({ x, y: y + h, w, h: alt - h }); x += w;
    }
    if (!ok) f *= 0.96;
  }
  const cor = Buffer.alloc(lado * lado * 4), rm = Buffer.alloc((lado / 4) ** 2 * 3); for (let i = 0; i < cor.length; i += 4) { cor[i] = cor[i + 1] = cor[i + 2] = 128; cor[i + 3] = 255; } for (let i = 0; i < rm.length; i += 3) { rm[i] = 255; rm[i + 1] = 180; }
  for (const b of lista) {
    const fator = (b.pbr.baseColorFactor ?? [1, 1, 1, 1]).slice(0, 3).map((c) => (b.buf ? c : linear(c) * 255)); let px;
    if (b.buf) { px = await bruto(b.buf, b.x, b.y, b.w, b.h, b.W, b.H, b.nitido ? "nearest" : "lanczos3"); if (b.M.normalTexture && !/^(cabelo|barba|cachos)$/.test(b.chave)) { const s = await dobras(m.imagem(b.M.normalTexture.index), b.x, b.y, b.w, b.h, b.W, b.H, 1).catch(() => null); if (s) for (let i = 0; i < s.length; i++) for (let c = 0; c < 3; c++) px[i * 4 + c] = Math.min(255, px[i * 4 + c] * s[i]); } }
    const recorte = (b.M.alphaMode ?? "OPAQUE") !== "OPAQUE" && b.buf, luz = b.chave === "dentes" ? 1.12 : 1;
    for (let y = -G; y < b.H + G; y++) for (let x = -G; x < b.W + G; x++) { const o = ((b.py + y) * lado + b.px + x) * 4, i = (Math.min(b.H - 1, Math.max(0, y)) * b.W + Math.min(b.W - 1, Math.max(0, x))) * 4; for (let c = 0; c < 3; c++) cor[o + c] = b.buf ? Math.min(255, px[i + c] * fator[c] * luz) : fator[c]; cor[o + 3] = recorte ? Math.min(255, px[i + 3] * (b.chave === "sobrancelhas" ? 1.35 : 1)) : 255; }
    const r = Math.max(b.pbr.roughnessFactor ?? 1, /^(cabelo|barba|cachos)$/.test(b.chave) ? 0.66 : b.chave === "olho" ? 0.12 : b.chave === "lente" ? 0.4 : 0.2), me = b.pbr.metallicFactor ?? 1;
    for (let y = Math.floor((b.py - G) / 4); y < Math.ceil((b.py + b.H + G) / 4); y++) for (let x = Math.floor((b.px - G) / 4); x < Math.ceil((b.px + b.W + G) / 4); x++) { const o = (y * (lado / 4) + x) * 3; rm[o + 1] = Math.round(r * 255); rm[o + 2] = Math.round(me * 255); }
    for (const p of b.partes) { const uv = new Float32Array(p.n * 2); for (let i = 0; i < p.n; i++) { if (b.solido) { uv[i * 2] = (b.px + 3) / lado; uv[i * 2 + 1] = (b.py + 3) / lado; } else { uv[i * 2] = (b.px + ((Math.min(1, Math.max(0, p.uv[i * 2])) * b.tw - b.x) / b.w) * b.W) / lado; uv[i * 2 + 1] = (b.py + ((Math.min(1, Math.max(0, p.uv[i * 2 + 1])) * b.th - b.y) / b.h) * b.H) / lado; } } p.uvNovo = uv; }
  }
  return { fator: f, cor: await sharp(cor, { raw: { width: lado, height: lado, channels: 4 } }).webp({ quality: 82, alphaQuality: 70, effort: 6, exact: true }).toBuffer(), rm: await sharp(rm, { raw: { width: lado / 4, height: lado / 4, channels: 3 } }).webp({ lossless: true, effort: 6 }).toBuffer(), partes: m.partes.map((p) => ({ ...p, uv: p.uvNovo })) };
}
function juntar(partes, morfo) {
  const n = partes.reduce((s, p) => s + p.n, 0), r = { nome: "Corpo", n, pos: new Float32Array(n * 3), nor: new Float32Array(n * 3), uv: new Float32Array(n * 2), jo: new Uint16Array(n * 4), we: new Float32Array(n * 4), idx: new Uint32Array(partes.reduce((s, p) => s + p.idx.length, 0)), alvos: Object.fromEntries(morfo.map((k) => [k, new Float32Array(n * 3)])) }; let o = 0, i = 0;
  for (const p of partes) { r.pos.set(p.pos, o * 3); r.nor.set(p.nor, o * 3); r.uv.set(p.uv, o * 2); r.jo.set(p.jo, o * 4); r.we.set(p.we, o * 4); for (const k of morfo) if (p.alvos[k]) r.alvos[k].set(p.alvos[k], o * 3); r.idx.set(p.idx.map((x) => x + o), i); o += p.n; i += p.idx.length; } return r;
}

// ───────────────────────── gravação ─────────────────────────
class Glb {
  constructor() { this.pedacos = []; this.tam = 0; this.j = { asset: { version: "2.0", generator: "MEUS 10% versoes.mjs" }, scene: 0, scenes: [{ nodes: [] }], nodes: [], meshes: [], materials: [], textures: [], images: [], samplers: [{ magFilter: 9729, minFilter: 9987 }, { magFilter: 9728, minFilter: 9728 }], accessors: [], bufferViews: [], buffers: [{ byteLength: 0 }, { byteLength: 0, extensions: { EXT_meshopt_compression: { fallback: true } } }], extensionsUsed: ["KHR_mesh_quantization", "EXT_meshopt_compression", "EXT_texture_webp"], extensionsRequired: ["KHR_mesh_quantization", "EXT_meshopt_compression", "EXT_texture_webp"] }; this.virtual = 0; }
  bytes(b) { while (this.tam % 4) { this.pedacos.push(Buffer.from([0])); this.tam++; } const o = this.tam; this.pedacos.push(Buffer.from(b.buffer ?? b, b.byteOffset ?? 0, b.byteLength)); this.tam += b.byteLength; return o; }
  simples(b) { this.j.bufferViews.push({ buffer: 0, byteOffset: this.bytes(b), byteLength: b.byteLength }); return this.j.bufferViews.length - 1; }
  comprimido(dados, conta, passo, modo, filtro, alvo) {
    const c = MeshoptEncoder.encodeGltfBuffer(new Uint8Array(dados.buffer, dados.byteOffset, dados.byteLength), conta, passo, modo), o = this.bytes(c), v = { buffer: 1, byteOffset: this.virtual, byteLength: conta * passo, extensions: { EXT_meshopt_compression: { buffer: 0, byteOffset: o, byteLength: c.byteLength, byteStride: passo, count: conta, mode: modo, ...(filtro ? { filter: filtro } : {}) } } };
    if (modo === "ATTRIBUTES" && alvo) v.byteStride = passo; if (alvo) v.target = alvo; this.virtual += Math.ceil((conta * passo) / 4) * 4; this.j.bufferViews.push(v); return this.j.bufferViews.length - 1;
  }
  acesso(a) { this.j.accessors.push(a); return this.j.accessors.length - 1; }
  textura(buf, nome, nearest = false) { this.j.images.push({ name: nome, mimeType: "image/webp", bufferView: this.simples(buf) }); this.j.textures.push({ sampler: nearest ? 1 : 0, extensions: { EXT_texture_webp: { source: this.j.images.length - 1 } } }); return this.j.textures.length - 1; }
  malha(p, material, q) {
    const idx = Uint32Array.from(p.idx), [mapa, n] = MeshoptEncoder.reorderMesh(idx, true, true), de = new Uint32Array(n); mapa.forEach((a, i) => { if (a < n) de[a] = i; });
    const i16 = (v, desloc) => { const r = new Int16Array(n * 4); for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) r[i * 4 + c] = Math.round(Math.max(-1, Math.min(1, (v[de[i] * 3 + c] - (desloc ? q.c[c] : 0)) / q.h)) * 32767); return r; };
    const lim = (r) => { const a = [9e9, 9e9, 9e9], b = [-9e9, -9e9, -9e9]; for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) { a[c] = Math.min(a[c], r[i * 4 + c]); b[c] = Math.max(b[c], r[i * 4 + c]); } return { min: a, max: b }; };
    const P = i16(p.pos, true), N = new Float32Array(n * 4), U = p.uvLivre ? new Float32Array(n * 2) : new Uint16Array(n * 2), J = new Uint8Array(n * 4), W = new Uint8Array(n * 4);
    for (let i = 0; i < n; i++) {
      const d = de[i]; for (let c = 0; c < 3; c++) N[i * 4 + c] = p.nor[d * 3 + c]; N[i * 4 + 3] = 1; for (let c = 0; c < 2; c++) U[i * 2 + c] = p.uvLivre ? p.uv[d * 2 + c] : Math.round(Math.max(0, Math.min(1, p.uv[d * 2 + c])) * 65535); if (!p.jo) { W.fill(255, i * 4, i * 4 + 4); if (p.cor) W.fill(Math.round(Math.max(0, Math.min(1, p.cor[d])) * 255), i * 4, i * 4 + 3); continue; } const w = [0, 1, 2, 3].map((k) => Math.round(p.we[d * 4 + k] * 255)); w[0] += 255 - (w[0] + w[1] + w[2] + w[3]); for (let k = 0; k < 4; k++) { J[i * 4 + k] = w[k] ? p.jo[d * 4 + k] : 0; W[i * 4 + k] = w[k]; }
    }
    const at = { POSITION: this.acesso({ bufferView: this.comprimido(P, n, 8, "ATTRIBUTES", null, 34962), componentType: 5122, normalized: true, count: n, type: "VEC3", ...lim(P) }), NORMAL: this.acesso({ bufferView: this.comprimido(MeshoptEncoder.encodeFilterOct(N, n, 4, 8), n, 4, "ATTRIBUTES", "OCTAHEDRAL", 34962), componentType: 5120, normalized: true, count: n, type: "VEC3" }) };
    if (!p.semUv && p.uvLivre) at.TEXCOORD_0 = this.acesso({ bufferView: this.comprimido(MeshoptEncoder.encodeFilterExp(U, n, 8, 14), n, 8, "ATTRIBUTES", "EXPONENTIAL", 34962), componentType: 5126, count: n, type: "VEC2" });
    else if (!p.semUv) at.TEXCOORD_0 = this.acesso({ bufferView: this.comprimido(U, n, 4, "ATTRIBUTES", null, 34962), componentType: 5123, normalized: true, count: n, type: "VEC2" });
    if (!p.jo) { if (p.cor) at.COLOR_0 = this.acesso({ bufferView: this.comprimido(W, n, 4, "ATTRIBUTES", null, 34962), componentType: 5121, normalized: true, count: n, type: "VEC4" }); }
    else at.JOINTS_0 = this.acesso({ bufferView: this.comprimido(J, n, 4, "ATTRIBUTES", null, 34962), componentType: 5121, count: n, type: "VEC4" }); if (p.jo) at.WEIGHTS_0 = this.acesso({ bufferView: this.comprimido(W, n, 4, "ATTRIBUTES", null, 34962), componentType: 5121, normalized: true, count: n, type: "VEC4" });
    const curto = n <= 65535, ix = curto ? Uint16Array.from(idx) : idx, nomes = Object.keys(p.alvos), prim = { attributes: at, material, indices: this.acesso({ bufferView: this.comprimido(ix, ix.length, curto ? 2 : 4, "TRIANGLES", null, 34963), componentType: curto ? 5123 : 5125, count: ix.length, type: "SCALAR" }) };
    if (nomes.length) prim.targets = nomes.map((k) => { const D = i16(p.alvos[k], false); return { POSITION: this.acesso({ bufferView: this.comprimido(D, n, 8, "ATTRIBUTES", null, 34962), componentType: 5122, normalized: true, count: n, type: "VEC3", ...lim(D) }) }; });
    this.j.meshes.push({ name: p.nome, primitives: [prim], ...(nomes.length ? { weights: nomes.map(() => 0), extras: { targetNames: nomes } } : {}) }); return this.j.meshes.length - 1;
  }
  esqueleto(ossos, q, nome) {
    const base = this.j.nodes.length; ossos.forEach((o) => { const n = { name: o.nome }; if (o.t.some((x) => x)) n.translation = o.t; if (o.q[3] !== 1) n.rotation = o.q; if (o.s.some((x) => x !== 1)) n.scale = o.s; const f = ossos.map((x, i) => (x.pai === ossos.indexOf(o) ? base + i : -1)).filter((x) => x >= 0); if (f.length) n.children = f; this.j.nodes.push(n); });
    const D = [q.h, 0, 0, 0, 0, q.h, 0, 0, 0, 0, q.h, 0, ...q.c, 1], M = new Float32Array(ossos.flatMap((o) => mul(o.ibm, D))); this.j.skins = [{ joints: ossos.map((_, i) => base + i), inverseBindMatrices: this.acesso({ bufferView: this.simples(new Uint8Array(M.buffer)), componentType: 5126, count: ossos.length, type: "MAT4" }) }];
    this.ossoBase = base; this.raiz = this.j.nodes.push({ name: nome, children: ossos.map((o, i) => (o.pai < 0 ? base + i : -1)).filter((x) => x >= 0) }) - 1; this.j.scenes[0].nodes = [this.raiz];
  }
  animacoes(clipes) {
    if (!clipes.length) return; this.j.animations = []; const zero = this.acesso({ bufferView: this.simples(new Uint8Array(new Float32Array([0]).buffer)), componentType: 5126, count: 1, type: "SCALAR", min: [0], max: [0] });
    for (const c of clipes) {
      const tempo = this.acesso({ bufferView: this.simples(new Uint8Array(c.t.buffer)), componentType: 5126, count: c.t.length, type: "SCALAR", min: [0], max: [c.t[c.t.length - 1]] }), a = { name: c.nome, channels: [], samplers: [] };
      const rot = c.canais.filter((k) => k.tipo === "rotation"), nq = rot.reduce((s, k) => s + k.v.length, 0), bq = new Float32Array(rot.flatMap((k) => k.v.flat())), vq = nq ? this.comprimido(MeshoptEncoder.encodeFilterQuat(bq, nq, 8, 14), nq, 8, "ATTRIBUTES", "QUATERNION") : 0; let o = 0;
      for (const k of c.canais) {
        const ch = { target: { node: this.ossoBase + k.osso, path: k.tipo }, sampler: a.samplers.length }; let saida;
        if (k.tipo === "rotation") { saida = this.acesso({ bufferView: vq, byteOffset: o * 8, componentType: 5122, normalized: true, count: k.v.length, type: "VEC4" }); o += k.v.length; } else saida = this.acesso({ bufferView: this.simples(new Uint8Array(new Float32Array(k.v.flat()).buffer)), componentType: 5126, count: k.v.length, type: "VEC3" });
        a.samplers.push({ input: k.parado ? zero : tempo, output: saida }); a.channels.push(ch);
      }
      this.j.animations.push(a);
    }
  }
  no(malha, nome) { this.j.nodes.push({ name: nome, mesh: malha, skin: 0 }); this.j.nodes[this.raiz].children.push(this.j.nodes.length - 1); }
  gravar(arq) {
    while (this.tam % 4) this.bytes(Buffer.alloc(0)); this.j.buffers[0].byteLength = this.tam; this.j.buffers[1].byteLength = this.virtual; let js = Buffer.from(JSON.stringify(this.j)); js = Buffer.concat([js, Buffer.alloc((4 - (js.length % 4)) % 4, 32)]); const bin = Buffer.concat(this.pedacos), cab = Buffer.alloc(20), c2 = Buffer.alloc(8);
    cab.writeUInt32LE(0x46546c67, 0); cab.writeUInt32LE(2, 4); cab.writeUInt32LE(28 + js.length + bin.length, 8); cab.writeUInt32LE(js.length, 12); cab.writeUInt32LE(0x4e4f534a, 16); c2.writeUInt32LE(bin.length, 0); c2.writeUInt32LE(0x004e4942, 4); fs.mkdirSync(path.dirname(arq), { recursive: true }); fs.writeFileSync(arq, Buffer.concat([cab, js, c2, bin])); return 28 + js.length + bin.length;
  }
}
const grade = (partes) => { const a = [9, 9, 9], b = [-9, -9, -9]; for (const p of partes) for (let i = 0; i < p.pos.length; i++) { a[i % 3] = Math.min(a[i % 3], p.pos[i]); b[i % 3] = Math.max(b[i % 3], p.pos[i]); } return { c: a.map((x, i) => (x + b[i]) / 2), h: (Math.max(...a.map((x, i) => b[i] - x)) / 2) * 1.0001 }; };
const tri = (ps) => ps.reduce((s, p) => s + p.idx.length / 3, 0);

// ───────────────────────── as duas versões ─────────────────────────
const DEDO = /^(index|middle|pinky|ring|thumb)_/, PERNA = /^(thigh|calf|foot|ball)_/;
/** Quanto cada parte pode se afastar da malha original na sala, em metros. */
const ERRO = [[/^(armacao|prata)$/, 0.0011], [/^(pele|olho)$/, 0.0016], [/^(cabelo|barba)$/, 0.0030], [/^cachos$/, 0.0062], [/^(dentes)$/, 0.0024], [/^(sobrancelhas)$/, 0.0008], [/^cadarco$/, 0.0010], [/^(terno|roupa)/, 0.0030], [/^(capa|metal|malha|couro)$/, 0.0045], [/^ouro$/, 0.0026], [/./, 0.0026]];

async function sala(m, nome, saida) {
  const figura = nome.startsWith("fig_"), fe = figura ? 1.7 : 1, parado = m.clipes.find((c) => c.nome === "Parado"), sx = jeito(nome);
  let v = { ...m, partes: m.partes.filter((p) => !/^(lingua|cilios|cifrao)$/.test(p.mat.name) && !(p.mat.name === "lente" && p.mat.pbrMetallicRoughness.baseColorFactor[3] < 0.5)) };
  v = fundirOssos(v, (n) => !DEDO.test(n), parado, 0);
  v.partes = v.partes.map((p) => simplificar(assar(p, sx), ERRO.find(([r]) => r.test(p.mat.name))[1] * fe, { morfos: AVATAR.test(nome) ? morfosDaSala(nome) : ["piscar"], uv: /^(pele|cabelo|barba|cachos)$/.test(p.mat.name) ? 0.25 : /^(ouro|metal|capa|malha)$/.test(p.mat.name) ? 0.0005 : 0.10, normal: /^(ouro|metal)$/.test(p.mat.name) ? 0.0007 : 0.004 }));
  const at = await atlas(v, figura ? 512 : 1024, 1, figura ? DENSIDADE_FIGURA : DENSIDADE), corpo = juntar(at.partes, morfosDaSala(nome)), q = grade([corpo]), g = new Glb();
  g.esqueleto(v.ossos, q, nome); g.j.materials.push({ name: "elenco", alphaMode: "MASK", alphaCutoff: 0.42, doubleSided: true, pbrMetallicRoughness: { baseColorTexture: { index: g.textura(at.cor, "cor") }, metallicRoughnessTexture: { index: g.textura(at.rm, "aspereza", true) } } });
  g.no(g.malha(corpo, 0, q), "Corpo"); const usa = clipesDaSala(nome); g.animacoes(v.clipes.filter((c) => usa.includes(c.nome)).map((c) => reamostrar(c, c.nome === "Andar" ? 20 : 12)));
  g.gravar(saida); const { glb } = aliviar(fs.readFileSync(saida)); fs.writeFileSync(saida, glb); return { bytes: glb.length, tri: tri([corpo]), ossos: v.ossos.length, fator: at.fator };
}

const QUALIDADE = { pele: [1024, 86], cabelo: [1024, 78], barba: [768, 78], cachos: [1024, 74], sobrancelhas: [512, 80], cilios: [256, 80], dentes: [256, 80], olho: [512, 90] };
/** Com `inteiro`, não corta no quadril: é o avatar sentado no trono da coroação, visto de perto e de corpo todo. */
async function busto(m, nome, saida, inteiro = false) {
  const pel = m.ossos.findIndex((o) => o.nome === "pelvis"), yc = mundo(m.ossos)[pel][13] - 0.02, perna = m.ossos.map((o) => PERNA.test(o.nome)), braco = m.ossos.map((o) => /arm_|hand_|clavicle/.test(o.nome) || DEDO.test(o.nome));
  let v = inteiro ? { ...m, partes: m.partes.map((p) => ({ ...p, alvos: Object.fromEntries(Object.entries(p.alvos).filter(([k]) => morfosDaSala(nome).includes(k))) })) } : { ...m, partes: m.partes.map((p) => { const solta = (i) => { let b = 0; for (let k = 0; k < 4; k++) if (braco[p.jo[i * 4 + k]]) b += p.we[i * 4 + k]; return p.pos[i * 3 + 1] < yc && b < 0.5; }; return filtrar(p, (a, b, c) => !(solta(a) && solta(b) && solta(c))); }).filter((p) => p.idx.length && !/^(sapato|meia|sola|cadarco)$/.test(p.mat.name)) };
  if (!inteiro) v = fundirOssos(v, (n) => !PERNA.test(n), null, 0);
  const erro = { terno: 0.0007, roupa2: 0.0007, dentes: 0.0005, cabelo: 0.0005, barba: 0.0006, lingua: 0.001, ouro: 0.0003, armacao: 0.0003, metal: 0.0008, malha: 0.001, capa: 0.0015, couro: 0.0008, cachos: 0.0006, colete: 0.0006, refletivo: 0.0006 };
  v.partes = v.partes.map((p) => (p.nome.startsWith("Pele_") ? simplificar(p, 0.0004, { borda: true }) : erro[p.mat.name] ? simplificar(p, erro[p.mat.name], { morfos: Object.keys(p.alvos).slice(0, 5), uv: 0.35, normal: 0.006 }) : p));
  const q = grade(v.partes), g = new Glb(), mats = new Map(), tex = new Map(); g.esqueleto(v.ossos, q, nome);
  const textura = async (i, chave, normal) => { const k = `${i}`; if (!tex.has(k)) { const [lado, ql] = QUALIDADE[chave] ?? [1024, 82]; const b = m.imagem(i), md = await sharp(b).metadata(), alfa = md.hasAlpha, L = normal ? Math.min(lado, 768) : lado; let s = sharp(b); if (md.width > L) s = s.resize(L, Math.round((md.height * L) / md.width)); const w = await s.webp({ quality: normal ? 78 : ql, alphaQuality: alfa ? 62 : 100, effort: 6, exact: true }).toBuffer(); tex.set(k, g.textura(w.length < b.length ? w : b, `${chave}${normal ? "_n" : ""}`)); } return tex.get(k); };
  for (const p of v.partes) {
    if (!mats.has(p.mat.name)) {
      const M = structuredClone(p.mat), pbr = M.pbrMetallicRoughness; if (M.name === "pele") M.doubleSided = false;   // o forro da boca e das órbitas só se vê por dentro: nunca aparece através da bochecha
      if (pbr.baseColorTexture) pbr.baseColorTexture.index = await textura(pbr.baseColorTexture.index, M.name); if (M.normalTexture) M.normalTexture.index = await textura(M.normalTexture.index, M.name, true); if (M.emissiveTexture) M.emissiveTexture.index = pbr.baseColorTexture?.index ?? (await textura(M.emissiveTexture.index, M.name));
      if (M.extensions) for (const e of Object.keys(M.extensions)) if (!g.j.extensionsUsed.includes(e)) g.j.extensionsUsed.push(e); mats.set(M.name, g.j.materials.push(M) - 1);
    }
    g.no(g.malha({ ...p, semUv: !p.mat.normalTexture && !p.mat.pbrMetallicRoughness.baseColorTexture }, mats.get(p.mat.name), q), p.nome);
  }
  g.animacoes(v.clipes.filter((c) => (inteiro ? clipesDaSala(nome) : ["Parado", "Falando"]).includes(c.nome)).map((c) => reamostrar(c, 20)));
  return { bytes: g.gravar(saida), tri: tri(v.partes), malhas: v.partes.length };
}

/** Cenário fixo: cada grupo vira um nó, com uma malha por material. Quanto cada parte pode se afastar do original, em metros, e o lado das texturas. */
const ERRO_CENARIO = { Trono: 0.0007, Coroa: 0.0003, Escabelo: 0.0006, Chamas: 0.0015 }, LADO_CENARIO = { piso: 1536, marmore: 768, parede: 1024, tapete: 512 };
async function cenario(m, saida) {
  const g = new Glb(), grupos = [...new Set(m.partes.map((p) => p.grupo))], cache = new Map(), mats = new Map(); let soma = 0; g.j.scenes[0].nodes = [];
  const tex = async (i, nome, ql) => { if (!cache.has(i)) cache.set(i, g.textura(await sharp(m.imagem(i)).resize(LADO_CENARIO[nome] ?? 512).webp({ quality: ql }).toBuffer(), nome)); return cache.get(i); };
  for (const nome of grupos) {
    const erro = ERRO_CENARIO[nome] ?? 0.0022, ps = m.partes.filter((p) => p.grupo === nome).map((p) => simplificarCenario(p, erro)), q = grade(ps), pai = g.j.nodes.push({ name: nome, children: [] }) - 1; g.j.scenes[0].nodes.push(pai);
    for (const p of ps) {
      const t = p.mat.pbrMetallicRoughness.baseColorTexture; if (!mats.has(p.mat.name)) { const M = structuredClone(p.mat), pbr = M.pbrMetallicRoughness; for (const [k, ql] of [["baseColorTexture", 86], ["metallicRoughnessTexture", 80]]) if (pbr[k]) pbr[k].index = await tex(pbr[k].index, M.name, ql); for (const e of Object.keys(M.extensions ?? {})) if (!g.j.extensionsUsed.includes(e)) g.j.extensionsUsed.push(e); mats.set(p.mat.name, g.j.materials.push(M) - 1); }
      g.j.nodes[pai].children.push(g.j.nodes.push({ name: p.nome, mesh: g.malha({ ...p, semUv: !t && nome !== "Chamas", uvLivre: true }, mats.get(p.mat.name), q), translation: q.c, scale: [q.h, q.h, q.h] }) - 1); soma += p.idx.length / 3; console.log("  ", p.nome.padEnd(22), p.idx.length / 3, "tri");
    }
  }
  return { bytes: g.gravar(saida), tri: soma };
}
function simplificarCenario(p, erro) {
  const at = new Float32Array(p.n * 6), tex = p.mat.pbrMetallicRoughness.baseColorTexture ? 0.02 : 0; for (let i = 0; i < p.n; i++) { at.set(p.nor.subarray(i * 3, i * 3 + 3), i * 6); at.set(p.uv.subarray(i * 2, i * 2 + 2), i * 6 + 3); at[i * 6 + 5] = p.cor ? p.cor[i] : 1; }
  const nr = Math.min(0.003, erro * 3), [idx] = MeshoptSimplifier.simplifyWithAttributes(p.idx, p.pos, 3, at, 6, [nr, nr, nr, tex, tex, erro * 14], null, 3, erro, ["ErrorAbsolute"]); return compactar({ ...p, idx });
}

/** Mão da caneta (mao.py): dois ossos (mão e antebraço) e as formas "puxa" e "estica". Medidas em palmos: o erro de 0,001 é um décimo de milímetro. */
async function mao(m, nome, saida) {
  const partes = m.partes.map((p) => (/^Caneta_/.test(p.nome) ? p : simplificar(p, 0.0010, { borda: true, morfos: ["puxa"], uv: 0.35, normal: 0.006 }))), q = grade(partes), g = new Glb(); g.esqueleto(m.ossos, q, nome);
  for (const p of partes) {
    const M = structuredClone(p.mat), pbr = M.pbrMetallicRoughness, tex = async (i, lado, ql) => { const b = sharp(m.imagem(i)), md = await b.metadata(); return g.textura(await (md.width > lado ? b.resize(lado) : b).webp({ quality: ql }).toBuffer(), M.name); };
    if (pbr.baseColorTexture) pbr.baseColorTexture.index = await tex(pbr.baseColorTexture.index, 1024, 88); if (M.normalTexture) M.normalTexture.index = await tex(M.normalTexture.index, 768, 80);
    if (M.extensions) for (const e of Object.keys(M.extensions)) if (!g.j.extensionsUsed.includes(e)) g.j.extensionsUsed.push(e);
    g.no(g.malha({ ...p, semUv: !p.mat.normalTexture && !p.mat.pbrMetallicRoughness.baseColorTexture }, g.j.materials.push(M) - 1, q), p.nome);
  }
  return { bytes: g.gravar(saida), tri: tri(partes) };
}
const gravarManifesto = (arq, linhas) => { const j = fs.existsSync(arq) ? JSON.parse(fs.readFileSync(arq, "utf8")) : {}; Object.assign(j, linhas); fs.writeFileSync(arq, `{\n${Object.keys(j).sort().map((k) => `  ${JSON.stringify(k)}: ${JSON.stringify(j[k])}`).join(",\n")}\n}\n`); };

async function main() {
  const [de, para, ...nomes] = process.argv.slice(2); if (!nomes.length) { console.log("uso: node tools/blender/versoes.mjs <modelos completos> <saída> nome…"); process.exit(1); }
  await MeshoptEncoder.ready; await MeshoptSimplifier.ready; const linhas = {}, maos = {};
  for (const nome of nomes) {
    if (nome.startsWith("cenario-")) { const r = await cenario(abrirCenario(path.join(de, `${nome}.glb`)), path.join(para, `${nome.slice(8)}.glb`)); console.log(nome.padEnd(16), `${(r.bytes / 1024).toFixed(0)} KB ${r.tri} tri`); continue; }
    if (nome.startsWith("mao-")) { const arq = path.join(para, `${nome.slice(4)}.glb`), r = await mao(abrir(path.join(de, `${nome}.glb`)), nome, arq); maos[nome.slice(4)] = { v: crypto.createHash("sha1").update(fs.readFileSync(arq)).digest("hex").slice(0, 8) }; console.log(nome.padEnd(16), `${(r.bytes / 1024).toFixed(0)} KB ${r.tri} tri`); continue; }
    const m = abrir(path.join(de, `${nome}.glb`)), W = mundo(m.ossos), alt = Math.max(...m.partes.map((p) => { let y = 0; for (let i = 1; i < p.pos.length; i += 3) y = Math.max(y, p.pos[i]); return y; })), cab = m.ossos.findIndex((o) => o.nome === "Head"), r = { alt: +alt.toFixed(3), cabeca: +W[cab][13].toFixed(3) }; const partes = [], ap = apoio(m); if (ap && (nome.startsWith("fig_") || AVATAR.test(nome))) r.sentado = ap;
    const v = {};
    v.sala = AVATAR.test(nome) ? await busto(m, nome, path.join(para, `${nome}-sala.glb`), true) : await sala(m, nome, path.join(para, `${nome}-sala.glb`)); partes.push(`sala ${(v.sala.bytes / 1024).toFixed(0)} KB ${v.sala.tri} tri ${v.sala.malhas ? `${v.sala.malhas} malhas` : `${v.sala.ossos} ossos (atlas ×${v.sala.fator.toFixed(2)})`}`);
    if (!nome.startsWith("fig_")) { v.busto = await busto(m, nome, path.join(para, `${nome}-busto.glb`)); partes.push(`busto ${(v.busto.bytes / 1024).toFixed(0)} KB ${v.busto.tri} tri ${v.busto.malhas} malhas`); }
    r.v = crypto.createHash("sha1").update(Buffer.concat(Object.keys(v).map((k) => fs.readFileSync(path.join(para, `${nome}-${k}.glb`))))).digest("hex").slice(0, 8); linhas[nome] = r; console.log(nome.padEnd(16), partes.join(" · "));
  }
  if (process.env.MANIFESTO !== "nao") { if (Object.keys(linhas).length) gravarManifesto(MANIFESTO, linhas); if (Object.keys(maos).length) gravarManifesto(MANIFESTO.replace("elenco.json", "maos.json"), maos); }
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) await main();
