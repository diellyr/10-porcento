// Refaz as imagens da página inicial (public/promo) com capturas reais do jogo, sem os botões por cima da cena.
// uso: node tools/capturas/promo.mjs http://localhost:3130 [upa upa-melhor gabinete-luxo mapa caneta-3d rosto-3d og]     (servidor de desenvolvimento ligado)
import { mkdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";
import sharp from "sharp";

const [base = "http://localhost:3130", ...nomes] = process.argv.slice(2);
const SAIDA = process.env.SAIDA || fileURLToPath(new URL("../../public/promo/", import.meta.url)); mkdirSync(SAIDA, { recursive: true });
const sala = (l, caso, extra = "") => `/mundo3d?modo=sala&l=${l}&q=alta&nivel=1&caso=${caso}&efeitos=fixos&reduzir=1${extra}`;
const IMAGENS = {
  "upa": { url: sala("recepcao", 1, "&fila=94"), w: 1100, h: 619, zoom: 1 },
  "upa-melhor": { url: sala("recepcao", 1, "&fila=18&qualidade=88"), w: 1100, h: 619, zoom: 1 },
  "gabinete-luxo": { url: sala("administracao", 2, "&patrimonio=900000"), w: 1100, h: 619, zoom: 1 },
  "mapa": { url: "/mundo3d?modo=mapa&q=alta&nivel=1&caso=1&efeitos=fixos&reduzir=1", w: 1200, h: 757, botoes: true },
  "caneta-3d": { url: "/cena3d/caneta?g=assinar&t=3.1", w: 1100, h: 620, pagina: true },
  "rosto-3d": { url: "/cena3d?c=guardiao&e=ir%C3%B4nico&q=alta", w: 900, h: 600, pagina: true },
};
const abrir = () => chromium.launch({ executablePath: process.env.PW_CHROMIUM_PATH || "/opt/pw-browsers/chromium", args: ["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });

/** Imagem de compartilhamento: fundo e logotipo da página inicial com três personagens do jogo na frente. */
async function compartilhar() {
  const nav = await abrir(), pg = await nav.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 2 });
  await pg.goto(`${base}/cena3d?c=nenhum`, { waitUntil: "load", timeout: 60000 }); await pg.waitForFunction(() => window.retratar);
  const figuras = []; for (const [id, emocao, forca] of [["celia", "irônico", 0.8], ["guardiao", "sério", 0.7], ["gestor", "feliz", 0.75]]) figuras.push((await pg.evaluate(([i, e, f]) => window.retratar(i, [[e, f]], 960, 1200), [id, emocao, forca]))[0]);
  await pg.goto(base, { waitUntil: "load", timeout: 60000 });
  await pg.addStyleTag({ content: `nextjs-portal,.mx-nav,.mx-menu,.mx-tela-corpo>.mx-slogan+.mx-slogan,.mx-rodape{display:none!important}.mx-tela{min-height:630px!important;height:630px!important;overflow:hidden}
    .mx-tela-corpo{position:absolute!important;left:28px;top:0;width:600px;height:630px;display:flex!important;flex-direction:column;justify-content:center;align-items:center;margin:0!important;padding:0!important}*{animation:none!important;transition:none!important}
    .fig{position:absolute;bottom:-34px;filter:drop-shadow(0 12px 26px rgb(0 0 0/.55))}` });
  await pg.evaluate((f) => { const t = document.querySelector(".mx-tela"); for (const [src, css] of [[f[0], "left:560px;height:430px;z-index:3"], [f[1], "left:800px;height:560px;z-index:2"], [f[2], "left:650px;height:610px;z-index:4"]]) { const i = new Image(); i.src = src; i.className = "fig"; i.style.cssText = css; t.appendChild(i); } scrollTo(0, 0); }, figuras);
  await pg.waitForTimeout(2500); const png = await pg.screenshot({ clip: { x: 0, y: 0, width: 1200, height: 630 } }); await nav.close();
  const { size } = await sharp(png).resize(1200, 630, { kernel: "lanczos3" }).jpeg({ quality: 86, mozjpeg: true }).toFile(`${SAIDA}/og.jpg`); console.log("og 1200×630", `${(size / 1024).toFixed(0)} KB`);
}

for (const n of nomes.length ? nomes : [...Object.keys(IMAGENS), "og"]) {
  if (n === "og") { await compartilhar(); continue; }
  const c = IMAGENS[n]; if (!c) throw new Error(`imagem desconhecida: ${n}`); const nav = await abrir();
  const pg = await nav.newPage({ viewport: { width: c.w, height: c.h }, deviceScaleFactor: Number(process.env.DPR || 2) }); const erros = [];
  pg.on("pageerror", (e) => erros.push(String(e).slice(0, 200)));
  await pg.goto(base + (process.env.QUERY ? c.url.replace(/&t=[\d.]+/, "") + process.env.QUERY : c.url), { waitUntil: "load", timeout: 60000 });
  await pg.addStyleTag({ content: `nextjs-portal{display:none!important}${c.pagina ? "" : `[role=group][aria-label^="Mapa 3D"]{position:fixed!important;inset:0;width:100vw!important;height:100vh!important;max-height:none!important;aspect-ratio:auto!important;border-radius:0!important;z-index:99}`}` });
  if (!c.pagina) {
    await pg.waitForSelector("[data-pronto]", { timeout: 40000 });
    for (let i = 0; i < (c.zoom ?? 0); i++) await pg.evaluate(() => document.querySelector('button[aria-label="Aproximar"]').click());
    await pg.addStyleTag({ content: `[role=group][aria-label^="Mapa 3D"] ${c.botoes ? "> :last-child, [role=group] > div:has(> .g-btn)" : "> :not(canvas)"}{visibility:hidden!important}${c.botoes ? "" : "[data-hotspot]{display:none!important}"}` });
  }
  await pg.waitForTimeout(Number(process.env.ESPERA || 16000));
  const png = await pg.screenshot({ timeout: 40000 }); await nav.close();
  const { size } = await sharp(png).resize(c.w, c.h, { kernel: "lanczos3" }).webp({ quality: 82, effort: 6 }).toFile(`${SAIDA}/${n}.webp`);
  console.log(n, `${c.w}×${c.h}`, `${(size / 1024).toFixed(0)} KB`, erros.length ? "ERROS " + erros.join(" | ") : "sem erros");
}
