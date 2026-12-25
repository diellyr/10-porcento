// Mede o custo de cada quadro do mundo 3D: chamadas de desenho e triângulos, contados no próprio WebGL (serve para qualquer versão do jogo).
// O mapa de sombras é refeito a cada 4 quadros, então vale a média de uma janela múltipla de 4; o quadro mais pesado é o que refaz as sombras.
// ATENÇÃO: sem placa de vídeo (SwiftShader) os quadros por segundo não representam nenhum aparelho; aqui eles nem são informados.
// uso: node tools/capturas/medir.mjs <porta> <rótulo> [vista=url ...]     ESPERA=<ms> limite para os modelos chegarem
import { chromium } from "playwright";
const [port, rotulo, ...vistas] = process.argv.slice(2), JANELA = 12;
const contador = () => {
  const P = WebGL2RenderingContext.prototype, q = { c: 0, t: 0 }, soma = (modo, n, vezes = 1) => { q.c++; if (modo === 4) q.t += (n / 3) * vezes; }; window.__quadros = [];
  for (const [nome, ler] of [["drawElements", (a) => soma(a[0], a[1])], ["drawArrays", (a) => soma(a[0], a[2])], ["drawElementsInstanced", (a) => soma(a[0], a[1], a[4])], ["drawArraysInstanced", (a) => soma(a[0], a[2], a[3])]]) { const o = P[nome]; P[nome] = function (...a) { ler(a); return o.apply(this, a); }; }
  const fecha = () => { if (q.c) { window.__quadros.push([q.c, q.t]); q.c = q.t = 0; } requestAnimationFrame(fecha); }; requestAnimationFrame(fecha);
};
const b = await chromium.launch({ executablePath: process.env.PW_CHROMIUM_PATH || "/opt/pw-browsers/chromium", args: ["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
for (const v of vistas) {
  const i0 = v.indexOf("="), nome = v.slice(0, i0), url = v.slice(i0 + 1);
  const pg = await b.newPage({ viewport: { width: 1280, height: 720 } }); await pg.addInitScript(contador);
  let abertos = 0, ultimo = Date.now(), modelos = 0;   // espera o elenco e os objetos terminarem de chegar: medir antes disso conta uma sala vazia
  const conta = (r, n) => { if (/\.glbz?(\?|$)/.test(r.url())) { abertos += n; ultimo = Date.now(); if (n > 0) modelos++; } };
  pg.on("request", (r) => conta(r, 1)); pg.on("requestfinished", (r) => conta(r, -1)); pg.on("requestfailed", (r) => conta(r, -1));
  await pg.goto(`http://localhost:${port}${url}&reduzir=1`, { waitUntil: "load", timeout: 180000 });
  await pg.waitForSelector("[data-pronto]", { state: "attached", timeout: 120000 });
  const limite = Date.now() + Number(process.env.ESPERA ?? 60000), quieto = 6000;
  const falta = () => pg.evaluate(() => Number(document.querySelector("[data-pronto]")?.dataset.faltam ?? 0));   // salas que o jogo ainda não montou
  while (Date.now() < limite && (abertos > 0 || Date.now() - ultimo < quieto || (await falta()))) await pg.waitForTimeout(500);
  if (abertos > 0 || Date.now() - ultimo < quieto || (await falta())) console.error(`${nome}: ${abertos} modelos ainda chegando depois do limite; aumente ESPERA`);
  await pg.evaluate(() => { window.__quadros.length = 0; }); await pg.waitForFunction((n) => window.__quadros.length > n, JANELA, { timeout: 60000 });
  const qs = await pg.evaluate((n) => window.__quadros.slice(1, n + 1), JANELA), media = (k) => Math.round(qs.reduce((a, x) => a + x[k], 0) / qs.length), pico = (k) => Math.round(Math.max(...qs.map((x) => x[k])));   // o primeiro quadro pode ter vindo pela metade
  console.log(JSON.stringify({ rotulo, nome, modelos, chamadas: media(0), triangulos: media(1), picoChamadas: pico(0), picoTriangulos: pico(1) }));
  await pg.close();
}
await b.close();
