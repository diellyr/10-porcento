/** Desenha a folha de gráficos de uma sala (placas, telas, mapas, cartazes): node graficos.mjs <itens.json> <saida.png> — os itens são HTML com medidas em cqw/cqh. */
import fs from "node:fs";
import { chromium } from "playwright";

const [arq, saida] = process.argv.slice(2), { largura, altura, itens, css, fontes } = JSON.parse(fs.readFileSync(arq, "utf8"));
const faces = [["Archivo Black", "archivo-black-latin-400-normal"], ["Barlow Condensed", "barlow-condensed-latin-700-normal"], ["Playfair Display", "playfair-display-latin-700-normal"], ["Caveat", "caveat-latin-600-normal"]].map(([f, a]) => `@font-face{font-family:"${f}";src:url(data:font/woff2;base64,${fs.readFileSync(`${fontes}/${a}.woff2`).toString("base64")})}`).join("");
const b = await chromium.launch(process.env.PW_CHROMIUM_PATH ? { executablePath: process.env.PW_CHROMIUM_PATH } : {}), p = await b.newPage({ viewport: { width: largura, height: altura } });
await p.setContent(`<!doctype html><meta charset="utf-8"><style>${faces}*{box-sizing:border-box;margin:0;padding:0}body{background:#777;width:${largura}px;height:${altura}px;position:relative;font-family:Inter,sans-serif;overflow:hidden}.i{position:absolute;overflow:hidden;container-type:size;background:#fff;color:#1c2333}${css}</style>${itens.map((i) => `<div class="i" style="left:${i.x}px;top:${i.y}px;width:${i.w}px;height:${i.h}px"><div style="width:100%;height:100%;position:relative">${i.html}</div></div>`).join("")}`);
await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: saida }); await b.close();
