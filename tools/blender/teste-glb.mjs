// Carrega os GLB com o mesmo GLTFLoader (e o mesmo descompressor) do jogo e confere malhas, expressões, animações e texturas embutidas.
//   node tools/blender/teste-glb.mjs public/jogo/3d/elenco/*.glb public/jogo/3d/blender/*.glb public/jogo/3d/maos/*.glb
import fs from "node:fs";
let texturas = 0, ruins = [];
globalThis.self = globalThis;                                   // o Node não decodifica imagens: valida só a assinatura do arquivo
globalThis.createImageBitmap = async (blob) => {
  const h = Buffer.from(await blob.arrayBuffer()).subarray(0, 12); texturas++;
  const ok = h.toString("latin1", 0, 4) === "RIFF" || h.toString("latin1", 1, 4) === "PNG" || (h[0] === 0xff && h[1] === 0xd8);
  if (!ok) ruins.push(h.toString("hex")); return { width: 1, height: 1, close() {} };
};
const { GLTFLoader } = await import("three/examples/jsm/loaders/GLTFLoader.js");
const { MeshoptDecoder } = await import("three/examples/jsm/libs/meshopt_decoder.module.js");
const leitor = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), arquivos = process.argv.slice(2); let erros = 0, bytes = 0, triangulos = 0;
for (const arq of arquivos) {
  const b = fs.readFileSync(arq); bytes += b.length; texturas = 0; ruins = [];
  try {
    const g = await leitor.parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength), "");
    let malhas = 0, morf = 0, tris = 0, nan = 0; const ossos = new Set();
    g.scene.traverse((o) => {
      if (o.isBone) ossos.add(o.name); if (!o.isMesh) return; malhas++; tris += (o.geometry.index?.count ?? o.geometry.attributes.position.count) / 3; if (o.morphTargetDictionary) morf++;
      const p = o.geometry.attributes.position; for (let i = 0; i < p.count; i++) if (!Number.isFinite(p.getX(i) + p.getY(i) + p.getZ(i))) nan++;
    });
    // toda trilha de animação precisa ter o osso ou a malha que ela move
    const soltas = g.animations.flatMap((a) => a.tracks.map((t) => t.name.split(".")[0])).filter((n) => !g.scene.getObjectByName(n)); const ok = malhas > 0 && !ruins.length && !nan && !soltas.length; triangulos += tris; if (!ok) erros++;
    console.log(ok ? "OK  " : "ERRO", arq.split("/").pop().padEnd(26), `${(b.length / 1024).toFixed(0)} KB`.padStart(8), `${tris} tri`.padStart(11), `${malhas} malhas, ${morf} com expressões, ${ossos.size} ossos, ${texturas} texturas,`, g.animations.map((a) => a.name).join("+") || "sem animação", ...(ok ? [] : [`texturas ruins ${ruins}`, `vértices inválidos ${nan}`, `trilhas soltas ${[...new Set(soltas)]}`]));
  } catch (e) { erros++; console.log("ERRO", arq, String(e?.message ?? e).slice(0, 300)); }
}
console.log(`${arquivos.length} arquivos, ${(bytes / 1048576).toFixed(1)} MB, ${triangulos} triângulos, ${erros} com erro`); if (erros) process.exitCode = 1;
