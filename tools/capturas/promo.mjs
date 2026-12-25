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
  "mapa": { url: "/mundo3d?modo=mapa&q=alta&nivel=1&caso=1&efeitos=fixos&reduzir=1", w: 1200, h: 757, botoes: true, dpr: 1.25 },
  "caneta-3d": { url: "/cena3d/caneta?g=assinar&t=3.1", w: 1100, h: 620, pagina: true },
};
const abrir = () => chromium.launch({ executablePath: process.env.PW_CHROMIUM_PATH || "/opt/pw-browsers/chromium", args: ["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });

/** Partida nova até a conversa de abertura, com a fala inteira na tela. */
async function conversa() {
  const nav = await abrir(), pg = await nav.newPage({ viewport: { width: 1350, height: 900 }, deviceScaleFactor: 1 });
  await pg.addInitScript(() => localStorage.setItem("meus10:config", JSON.stringify({ mudo: true, voz: 0, musica: 0, efeitos: 0, reduzirMovimento: false, qualidade3d: "alta", altoContraste: false, textoGrande: false })));
  await pg.goto(`${base}/jogo?acao=novo`, { waitUntil: "load", timeout: 60000 }); await pg.addStyleTag({ content: "nextjs-portal{display:none!important}" });
  await pg.getByLabel("Nome fictício").fill("Alex"); await pg.getByLabel("Entendi: é uma simulação satírica.").check(); await pg.getByRole("button", { name: /Começar campanha/ }).click();
  for (let i = 0; i < 3; i++) { await pg.getByRole("group", { name: "Respostas" }).getByRole("button").first().click(); await pg.waitForTimeout(1900); }
  await pg.getByRole("button", { name: /Começar a investigar/ }).click(); const d = pg.getByRole("dialog", { name: /Conversa/ }); await d.waitFor({ timeout: 40000 });
  await pg.waitForFunction(() => document.querySelector('[data-modo="3d"]'), null, { timeout: 40000 }); await pg.evaluate(() => [...document.querySelectorAll("button")].find((b) => b.textContent.includes("Mostrar tudo"))?.click());
  await pg.waitForTimeout(Number(process.env.ESPERA || 9000)); const png = await pg.screenshot({ timeout: 40000 }); await nav.close();
  const { size } = await sharp(png).resize(900, 600, { kernel: "lanczos3" }).webp({ quality: 74, effort: 6 }).toFile(`${SAIDA}/rosto-3d.webp`); console.log("rosto-3d 900×600", `${(size / 1024).toFixed(0)} KB`);
}

/** Imagem de compartilhamento: fundo e logotipo da página inicial com três personagens do jogo na frente. */
async function compartilhar() {
  const nav = await abrir(), pg = await nav.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 2 });
  await pg.goto(`${base}/cena3d?c=nenhum`, { waitUntil: "load", timeout: 60000 }); await pg.waitForFunction(() => window.retratar);
  const figuras = []; for (const q of [["celia", "irônico"], ["guardiao", "serio"], ["gestor", "irônico"]]) figuras.push((await pg.evaluate(([id, emocao]) => window.retratar(id, [[emocao, 0]], 960, 1200), q))[0]);
  await pg.goto(base, { waitUntil: "load", timeout: 60000 });
  await pg.addStyleTag({ content: `nextjs-portal,.mx-nav,.mx-menu,.mx-tela-corpo>.mx-slogan+.mx-slogan,.mx-rodape{display:none!important}.mx-tela{min-height:630px!important;height:630px!important;overflow:hidden}
    .mx-versao{visibility:hidden!important}.mx-tela-corpo{position:absolute!important;left:34px;top:0;width:760px;height:630px;transform:scale(.78);transform-origin:0 50%;display:flex!important;flex-direction:column;justify-content:center;align-items:center;margin:0!important;padding:0!important}*{animation:none!important;transition:none!important}
    .fig{position:absolute;bottom:-34px;filter:drop-shadow(0 12px 26px rgb(0 0 0/.55))}` });
  await pg.evaluate((f) => { const t = document.querySelector(".mx-tela"); for (const [src, css] of [[f[0], "left:548px;height:440px;z-index:3"], [f[1], "left:842px;height:560px;z-index:2"], [f[2], "left:704px;height:610px;z-index:4"]]) { const i = new Image(); i.src = src; i.className = "fig"; i.style.cssText = css; t.appendChild(i); } scrollTo(0, 0); }, figuras);
  await pg.waitForTimeout(2500); const png = await pg.screenshot({ clip: { x: 0, y: 0, width: 1200, height: 630 } }); await nav.close();
  const { size } = await sharp(png).resize(1200, 630, { kernel: "lanczos3" }).jpeg({ quality: 86, mozjpeg: true }).toFile(`${SAIDA}/og.jpg`); console.log("og 1200×630", `${(size / 1024).toFixed(0)} KB`);
}

for (const n of nomes.length ? nomes : [...Object.keys(IMAGENS), "rosto-3d", "og"]) {
  if (n === "og") { await compartilhar(); continue; }
  if (n === "rosto-3d") { await conversa(); continue; }
  const c = IMAGENS[n]; if (!c) throw new Error(`imagem desconhecida: ${n}`); const nav = await abrir();
  const pg = await nav.newPage({ viewport: { width: c.w, height: c.h }, deviceScaleFactor: Number(process.env.DPR || c.dpr || 2) }); const erros = [];
  pg.on("pageerror", (e) => erros.push(String(e).slice(0, 200)));
  await pg.goto(base + (process.env.QUERY ? c.url.replace(/&t=[\d.]+/, "") + process.env.QUERY : c.url), { waitUntil: "load", timeout: 60000 });
  await pg.addStyleTag({ content: `nextjs-portal{display:none!important}${c.pagina ? "" : `[role=group][aria-label^="Mapa 3D"]{position:fixed!important;inset:0;width:100vw!important;height:100vh!important;max-height:none!important;aspect-ratio:auto!important;border-radius:0!important;z-index:99}`}` });
  if (!c.pagina) {
    await pg.waitForSelector("[data-pronto]", { timeout: 40000 });
    await pg.waitForFunction(() => document.querySelector("[data-pronto]")?.dataset.faltam === "0", null, { timeout: 300000, polling: 500 });   // todas as salas do nível no lugar
    for (let i = 0; i < (c.zoom ?? 0); i++) await pg.evaluate(() => document.querySelector('button[aria-label="Aproximar"]').click());
    await pg.addStyleTag({ content: `[role=group][aria-label^="Mapa 3D"] ${c.botoes ? "> :last-child, [role=group] > div:has(> .g-btn)" : "> :not(canvas)"}{visibility:hidden!important}${c.botoes ? "" : "[data-hotspot]{display:none!important}"}` });
  }
  await pg.waitForTimeout(Number(process.env.ESPERA || (c.pagina ? 16000 : 30000)));   // sem placa de vídeo o elenco demora a entrar
  const png = await pg.screenshot({ timeout: 40000 }); await nav.close();
  const { size } = await sharp(png).resize(c.w, c.h, { kernel: "lanczos3" }).webp({ quality: 72, effort: 6 }).toFile(`${SAIDA}/${n}.webp`);
  console.log(n, `${c.w}×${c.h}`, `${(size / 1024).toFixed(0)} KB`, erros.length ? "ERROS " + erros.join(" | ") : "sem erros");
}
