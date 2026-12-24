// Fábrica dos retratos: fotografa os bustos 3D do jogo com a mesma luz e câmera das conversas.
//   1) npm run dev -- -p 3130      2) node tools/blender/retratos.mjs [http://localhost:3130] [ids separados por vírgula]
// Grava public/jogo/retratos/<id>-<emoção>[-fala].webp e a lista src/game/ui/art/retratos.json.
import { createHash } from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";

const RAIZ = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const SAIDA = path.join(RAIZ, "public/jogo/retratos"), LISTA = path.join(RAIZ, "src/game/ui/art/retratos.json");
const [url = "http://localhost:3130", so] = process.argv.slice(2), LARGURA = 480, ALTURA = 600, PAGINAS = 3;
const semAcento = (e) => e.normalize("NFD").replace(/[\u0300-\u036f]/g, "");
fs.mkdirSync(SAIDA, { recursive: true });

const nav = await chromium.launch({ executablePath: process.env.PW_CHROMIUM_PATH || undefined, args: ["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const abrir = async () => { const p = await nav.newPage(); p.on("pageerror", (e) => console.error("ERRO", e.message)); await p.goto(`${url}/cena3d?c=nenhum`, { waitUntil: "load", timeout: 60000 }); await p.waitForFunction(() => !!window.retratar, null, { timeout: 30000 }); return p; };
const primeira = await abrir(), precisos = await primeira.evaluate(() => window.retratosPrecisos());
const fila = Object.keys(precisos).filter((id) => !so || so.split(",").includes(id)), feitos = {}; let bytes = 0, n = 0;
const trabalhar = async (pg) => {
  for (let id = fila.shift(); id; id = fila.shift()) {
    const { emo, fala } = precisos[id], quadros = [...emo.map((e) => [e, 0]), ...fala.map((e) => [e, 1])];
    const fotos = await pg.evaluate(([i, q, l, a]) => window.retratar(i, q, l, a), [id, quadros, LARGURA, ALTURA]), h = createHash("sha256");
    for (const f of fs.readdirSync(SAIDA)) if (f.startsWith(`${id}-`)) fs.rmSync(path.join(SAIDA, f));
    fotos.forEach((d, k) => { const b = Buffer.from(d.split(",")[1], "base64"); if (b.length < 4000) throw new Error(`${id}: imagem vazia (${quadros[k]})`); h.update(b); bytes += b.length; n++; fs.writeFileSync(path.join(SAIDA, `${id}-${semAcento(quadros[k][0])}${quadros[k][1] ? "-fala" : ""}.webp`), b); });
    feitos[id] = { v: h.digest("hex").slice(0, 8), emo: emo.map(semAcento), fala: fala.map(semAcento) }; console.log(id, fotos.length);
  }
};
await Promise.all([trabalhar(primeira), ...Array.from({ length: Math.min(PAGINAS, fila.length) - 1 }, async () => trabalhar(await abrir()))]);
await nav.close();
const antes = JSON.parse(fs.readFileSync(LISTA, "utf8")), tudo = { ...(so ? antes : {}), ...feitos };
fs.writeFileSync(LISTA, `{\n${Object.keys(tudo).sort().map((k) => `  ${JSON.stringify(k)}: ${JSON.stringify(tudo[k])}`).join(",\n")}\n}\n`);
console.log(`${n} imagens, ${(bytes / 1048576).toFixed(1)} MB, média ${(bytes / n / 1024).toFixed(1)} KB`);
