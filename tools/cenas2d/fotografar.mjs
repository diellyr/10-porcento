// Fotografa as salas 3D do jogo para o modo 2D: o fundo de cada sala e, por cima dele, uma foto para cada personagem e cada
// estado (fila, falta de remédio, obra entregue, luxo…). Quem recorta as diferenças e monta as camadas é recortar.py.
//   node tools/cenas2d/fotografar.mjs http://localhost:3120 <pasta das fotos> [nível ou sala …]      (servidor de desenvolvimento ligado)
// ambiente: DPR (1,5: fotografa maior e reduz depois), MAPA=1 (só as vistas aéreas), SO=nome (só esta foto de cada sala)
import { mkdirSync, writeFileSync } from "node:fs";
import { chromium } from "playwright";

const [url, pasta, ...pedidos] = process.argv.slice(2), E = process.env, DPR = +(E.DPR || 1.5);
const niveis = pedidos.filter((x) => /^\d$/.test(x)).map(Number), salas = pedidos.filter((x) => !/^\d$/.test(x));

/**
 * Estados que mudam a aparência de cada sala. `sobre`: foto com que esta é comparada (sem isso, o fundo). `troca`: uma coisa sai e
 * outra entra (não só acrescenta), então não há como separar a sombra.
 */
const luxo = [1, 2, 3].map((n) => ({ nome: `luxo${n}`, sobre: n > 1 ? `luxo${n - 1}` : undefined, dyn: { luxo: n } }));
const obra = { nome: "obra", troca: true, dyn: { obra: true } }, carrao = { nome: "carrao", troca: true, dyn: { luxo: 2 } };
const ESTADOS = {
  recepcao: [{ nome: "degradado", dyn: { degradacao: 2 } }, { nome: "melhoria", dyn: { melhoria: 2 } }, ...[1, 2, 3, 4].map((n) => ({ nome: `fila${n}`, sobre: n > 1 ? `fila${n - 1}` : undefined, dyn: { filaNivel: n } })), obra, carrao],
  farmacia: [{ nome: "falta", troca: true, dyn: { estoqueNivel: 0 } }, { nome: "degradado", dyn: { degradacao: 2 } }],
  enfermagem: [{ nome: "degradado", dyn: { degradacao: 2 } }, { nome: "melhoria", dyn: { melhoria: 2 } }, { nome: "equipe1", dyn: { equipe: 1 } }, { nome: "equipe2", sobre: "equipe1", dyn: { equipe: 2 } }],
  patio: [carrao], "patio-pronto": [{ ...carrao, dyn: { luxo: 2, obra: true } }], cofre: [obra, carrao],
  secretaria: [{ nome: "melhoria", dyn: { melhoria: 2 } }], ubs: [{ nome: "melhoria", dyn: { melhoria: 2 } }],
};
/** Tudo ao mesmo tempo: a foto que recortar.py compara com as camadas empilhadas (PROVA=1). */
const PROVA = { recepcao: { degradacao: 2, filaNivel: 4 }, farmacia: { degradacao: 2, estoqueNivel: 0 }, enfermagem: { degradacao: 2, equipe: 2 }, patio: { luxo: 2 }, "patio-pronto": { luxo: 2 }, secretaria: { melhoria: 2, luxo: 3 }, ubs: { melhoria: 2 } };
const pausa = (ms) => new Promise((ok) => setTimeout(ok, ms));

const b = await chromium.launch({ executablePath: E.PW_CHROMIUM_PATH || undefined, args: ["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] }), t0 = Date.now(); let ruins = 0;
for (const nivel of niveis.length ? niveis : [1, 2, 3, 4, 5, 6, 7]) {
  const mapa = !!E.MAPA, [w, h] = mapa ? [1400, 868] : [1600, 900], pg = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: DPR }), erros = [];
  pg.on("pageerror", (e) => erros.push(String(e).slice(0, 200))); pg.on("console", (m) => { if (["error", "warning"].includes(m.type()) && !/favicon|DevTools|GPU stall|swiftshader/i.test(m.text())) erros.push(m.text().slice(0, 200)); });
  let abertos = 0; const conta = (k) => (r) => { if (/\.(glbz?|webp|png|jpg|hdr)(\?|$)/.test(r.url())) abertos += k; }; pg.on("request", conta(1)); pg.on("requestfinished", conta(-1)); pg.on("requestfailed", conta(-1));
  await pg.goto(`${url}/cenas2d?nivel=${nivel}&w=${w}&h=${h}`, { waitUntil: "load", timeout: 120_000 });
  const chegou = async () => { do { await pausa(150); await pg.waitForFunction(() => window.__cena?.pronto(), null, { timeout: 400_000, polling: 200 }); } while (abertos > 0); await pausa(60); };
  /** `sombra`: tira também a foto só com a sombra do que entrou desde a foto de referência (nome~). */
  const foto = async (pasta, nome, pedido, { vezes = 1, sombra = false } = {}) => {
    if (E.SO && nome !== E.SO && nome !== "base") return null; const t1 = Date.now(), salvar = async (n, v = 1) => { const png = await pg.evaluate((k) => window.__cena.foto(k), v); mkdirSync(pasta, { recursive: true }); writeFileSync(`${pasta}/${n}.png`, Buffer.from(png.split(",")[1], "base64")); };
    await pg.evaluate((p) => window.__cena.pedir(p), pedido); await chegou(); await salvar(nome, vezes); const medidas = await pg.evaluate(() => window.__cena.medidas()); let pecas = 0;
    if (sombra) { pecas = await pg.evaluate(() => window.__cena.fantasma(true)); await salvar(`${nome}~`); await pg.evaluate(() => window.__cena.fantasma(false)); if (!pecas) erros.push("nada entrou em cena"); }
    if (erros.length) ruins++; console.log(`${pasta.split("/").pop()}/${nome} ${((Date.now() - t1) / 1000).toFixed(1)}s${sombra ? ` ${pecas} peças` : ""}${erros.length ? " ERROS " + erros.splice(0).join(" | ") : ""}`); return medidas;
  };
  const marcar = () => pg.evaluate(() => window.__cena.marcar());
  await pg.waitForFunction(() => window.__cena, null, { timeout: 120_000 }); await chegou(); const lista = await pg.evaluate(() => window.__cena.roteiro());
  if (mapa) {
    for (const [nome, dyn] of [[`mapa-${nivel}`, {}], ...(nivel === 1 ? [["mapa-1-pronto", { obra: true }]] : [])]) { const m = await foto(`${pasta}/${nome}`, "base", { modo: "mapa", dyn: { equipe: 2, filaNivel: 2, ...dyn } }, { vezes: 6 }); if (m) writeFileSync(`${pasta}/${nome}/medidas.json`, JSON.stringify(m)); }
    await pg.close(); continue;
  }
  for (const { sala, gabinete, pessoas } of lista) for (const versao of sala === "patio" ? ["patio", "patio-pronto"] : [sala]) {
    if (salas.length && !salas.includes(versao)) continue; const dir = `${pasta}/${versao}`, fixo = versao === "patio-pronto" ? { obra: true } : {}, ficha = { nivel, sala, fotos: {} };
    // o primeiro quadro depois de trocar de sala refaz as sombras; o segundo já é o definitivo
    const m = await foto(dir, "base", { sala, modo: "sala", dyn: fixo }, { vezes: 2 }); if (m) ficha.base = m; await marcar();
    if (m?.tv && !E.SO) for (const [nome, cor] of [["tv-preta", "#000000"], ["tv-cinza", "#808080"], ["", null]]) { const png = await pg.evaluate((c) => { window.__cena.tv(c); return window.__cena.foto(); }, cor); if (nome) writeFileSync(`${dir}/${nome}.png`, Buffer.from(png.split(",")[1], "base64")); }
    for (const { hotspot, quem } of pessoas) { const nome = `${hotspot.replace(/.*:/, "")}+${quem}`, x = await foto(dir, nome, { sala, dyn: { ...fixo, people: [{ room: sala, hotspotId: hotspot, char: quem, label: quem }] } }, { sombra: true }); if (x) ficha.fotos[nome] = { hotspot, quem, ...x.pessoas[hotspot], rostos: x.rostos }; }
    for (const { nome, sobre, troca, dyn } of [...(ESTADOS[versao] ?? []), ...(gabinete ? luxo : [])]) {
      if (!sobre) { await pg.evaluate((p) => window.__cena.pedir(p), { sala, dyn: fixo }); await chegou(); await marcar(); }   // volta ao fundo; quem se soma ao anterior continua dele
      const x = await foto(dir, nome, { sala, dyn }, { sombra: !troca }); if (x) ficha.fotos[nome] = { sobre, troca, rostos: x.rostos }; await marcar();
    }
    if (E.PROVA) await foto(dir, "prova", { sala, dyn: { ...fixo, ...(PROVA[versao] ?? (gabinete ? { luxo: 3 } : {})), people: [...new Map(pessoas.map((p) => [p.hotspot, p])).values()].map((p) => ({ room: sala, hotspotId: p.hotspot, char: p.quem, label: p.quem })) } });
    if (!E.SO) writeFileSync(`${dir}/medidas.json`, JSON.stringify(ficha));
  }
  await pg.close();
}
await b.close(); console.log("fim", ((Date.now() - t0) / 1000).toFixed(0) + "s", ruins ? `${ruins} com erro` : "sem erros");
