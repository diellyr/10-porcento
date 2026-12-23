// Carrega um GLB com o mesmo GLTFLoader do jogo e confere malhas, expressões, animações e texturas embutidas.
//   node tools/blender/teste-glb.mjs public/jogo/3d/blender/gestor.glb
import fs from "node:fs";
let texturas = 0; const ruins = [];
globalThis.self = globalThis;                                   // o Node não decodifica imagens: valida só a assinatura do arquivo
globalThis.createImageBitmap = async (blob) => {
  const h = Buffer.from(await blob.arrayBuffer()).subarray(0, 12); texturas++;
  const ok = h.toString("latin1", 0, 4) === "RIFF" || h.toString("latin1", 1, 4) === "PNG" || (h[0] === 0xff && h[1] === 0xd8);
  if (!ok) ruins.push(h.toString("hex")); return { width: 1, height: 1, close() {} };
};
const { GLTFLoader } = await import("three/examples/jsm/loaders/GLTFLoader.js");
const arq = process.argv[2];
const b = fs.readFileSync(arq); const ab = b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength);
new GLTFLoader().parse(ab, "", (g) => {
  let malhas = 0, morf = 0, tris = 0, nan = 0; g.scene.traverse((o) => { if (o.isMesh) { malhas++; tris += (o.geometry.index?.count ?? 0) / 3; if (o.morphTargetDictionary) morf++; const p = o.geometry.attributes.position; for (let i = 0; i < p.count; i++) if (!Number.isFinite(p.getX(i))) nan++; } });
  const ok = !ruins.length && !nan; console.log(ok ? "OK" : "ERRO", arq, "malhas", malhas, "triângulos", tris, "com morph", morf, "animações", g.animations.length, "texturas", texturas, ...(ok ? [] : ["inválidos:", nan, ruins])); process.exitCode = ok ? 0 : 1;
}, (e) => { console.log("ERRO", arq, String(e?.message ?? e).slice(0, 500)); process.exitCode = 1; });
