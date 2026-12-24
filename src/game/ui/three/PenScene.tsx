"use client";
import * as THREE from "three";
import { useEffect, useRef } from "react";
import { clamp01, disposeTree, ease, lerp, makeRenderer, startLoop } from "./common";
import { maoCaneta, type MaoCaneta } from "./maoCaneta";
import { montarMesa, PH, PW, type MesaCaneta } from "./mesaCaneta";
import { ambienteHDRI } from "./realismo";
import type { Quality } from "./support";

export interface PenSceneProps { gesto: "assinar" | "recusar" | "esclarecer" | "parecer"; papel: string; nome: string; avatar: string; qualidade: Quality; reduzir: boolean; onDone: () => void; onFail: () => void; onSfx: (n: "pen" | "stamp" | "paper" | "click") => void; congelar?: number }

/**
 * Assinatura inventada, sempre a mesma para o mesmo nome: laços de letra cursiva (altos, baixos e a inicial grande) e um floreio no fim.
 * Pontos a distâncias iguais, em palmos, contados da linha do documento: x para a direita e y para cima.
 */
export function signaturePath(nome: string): Array<[number, number]> {
  const palavras = (nome.normalize("NFD").replace(/[^\p{L} ]/gu, "").trim() || "Assina").toLowerCase().split(/ +/), usar = [palavras[0]!.slice(0, 5), ...(palavras.length > 1 ? [palavras[palavras.length - 1]!.slice(0, 4)] : [])];
  const pts: Array<[number, number]> = []; let x = 0; const total = usar.join("").length;
  /** um laço: sobe pela direita e volta pela esquerda (ou desce, quando a altura é negativa) */
  const laco = (alt: number, larg: number, volta: number) => { for (let i = 0; i < 26; i++) { const f = (i / 26) * Math.PI * 2, y = (alt * (1 - Math.cos(f))) / 2; pts.push([x + (larg * f) / (Math.PI * 2) + volta * Math.sin(f) + y * 0.42, y]); } x += larg; };
  let n = 0; usar.forEach((w, k) => { if (k) laco(0.012, 0.13, 0); Array.from(w).forEach((c, i) => {
    const v = 1 - 0.3 * (n++ / total), j = 0.88 + ((c.charCodeAt(0) * 7 + i * 5) % 9) * 0.03;
    if (i === 0) { laco(0.33 * j, 0.15, 0.085); laco(0.1 * j, 0.09, 0.03); } else if ("bdfhklt".includes(c)) laco(0.23 * v * j, 0.085, 0.042); else { laco(0.095 * v * j, "mw".includes(c) ? 0.12 : 0.085, 0.034); if ("gjpqyz".includes(c)) laco(-0.14 * j, 0.06, 0.036); }
  }); });
  const escala = Math.min(1.25, 1.32 / x), fim = x * escala; for (const q of pts) { q[0] *= escala; q[1] = q[1] * Math.min(1.1, escala) + 0.02 + (0.05 * q[0]) / 1.3; }
  const e = pts[pts.length - 1]!; const floreio = new THREE.CatmullRomCurve3([[e[0], e[1]], [e[0] + 0.1, e[1] + 0.02], [e[0] + 0.15, e[1] - 0.045], [fim * 0.62, -0.045], [fim * 0.16, -0.05], [fim * 0.08, -0.022], [fim * 0.3, -0.012], [fim * 0.98, -0.066]].map(([a, b]) => new THREE.Vector3(a, b, 0)), false, "centripetal");
  const linha = [...pts.map((_, i) => { let a = 0, b = 0, m = 0; for (let k = -2; k <= 2; k++) { const q = pts[i + k]; if (q) { a += q[0]; b += q[1]; m++; } } return new THREE.Vector3(a / m, b / m, 0); }), ...floreio.getPoints(60).slice(1)];
  const ac = [0]; for (let i = 1; i < linha.length; i++) ac.push(ac[i - 1]! + linha[i]!.distanceTo(linha[i - 1]!));
  const N = 520, r: Array<[number, number]> = []; for (let i = 0, k = 1; i < N; i++) { const d = (ac[ac.length - 1]! * i) / (N - 1); while (k < ac.length - 1 && ac[k]! < d) k++; const u = (d - ac[k - 1]!) / Math.max(1e-9, ac[k]! - ac[k - 1]!); r.push([lerp(linha[k - 1]!.x, linha[k]!.x, u), lerp(linha[k - 1]!.y, linha[k]!.y, u)]); }
  return r;
}

type Gesto = PenSceneProps["gesto"];
interface Ponto { x: number; z: number; h: number; down: boolean; /** força do traço */ peso?: number; mark?: "stamp"; /** carimbo: 0 fora do quadro, 1 encostado no papel */ batida?: number }
interface Plano { dur: number; at: (t: number) => Ponto }

/** Plano de movimento por gesto: ponta da pena sobre a mesa (em palmos) e altura. `vTexto` é onde termina o texto do documento (0 a 1). */
function planoDe(gesto: Gesto, sig: Array<[number, number]>, vTexto: number): Plano {
  type P = { x: number; z: number };
  const no = (u: number, v: number): P => ({ x: (u - 0.5) * PW, z: (v - 0.5) * PH }), entre = (a: P, b: P, k: number): P => ({ x: lerp(a.x, b.x, k), z: lerp(a.z, b.z, k) });
  const riscar = (q: P, peso = 1): Ponto => ({ ...q, h: 0, down: true, peso }), saltar = (a: P, b: P, k: number, alt: number): Ponto => ({ ...entre(a, b, ease(k)), h: alt * Math.sin(k * Math.PI), down: false });
  /** ritmo de quem escreve: arranca e freia depressa, velocidade constante no meio */
  const ritmo = (k: number) => { const r = 0.12, v = 1 / (1 - r); return k < r ? (v * k * k) / (2 * r) : k > 1 - r ? 1 - (v * (1 - k) * (1 - k)) / (2 * r) : v * (k - r / 2); };
  const parte = (p: number, a: number, b: number) => clamp01((p - a) / (b - a));
  const x0 = -0.7, z0 = (0.8 - 0.5) * PH;   // a assinatura começa sobre a linha do documento
  const assina = (p: number): P => { const k = clamp01(ritmo(p)) * (sig.length - 1), i = Math.min(sig.length - 2, Math.floor(k)), a = sig[i]!, b = sig[i + 1]!; return { x: x0 + lerp(a[0], b[0], k - i), z: z0 - lerp(a[1], b[1], k - i) }; };
  const x1 = no(0.2, 0.17), x2 = no(0.8, 0.7), x3 = no(0.8, 0.17), x4 = no(0.2, 0.7);
  const s1 = no(0.08, vTexto), s2 = no(0.56, vTexto), c = no(0.8, vTexto + 0.13), interroga = new THREE.CatmullRomCurve3([[-0.17, 0.1], [-0.13, 0.25], [0.03, 0.33], [0.18, 0.22], [0.12, 0.06], [0.01, -0.04], [0, -0.17]].map(([a, b]) => new THREE.Vector3(c.x + a!, 0, c.z - b!)), false, "centripetal"), pt = { x: c.x, z: c.z + 0.29 };
  const acao: Record<Gesto, (p: number) => Ponto> = {
    assinar: (p) => riscar(assina(p)),
    parecer: (p) => ({ ...riscar(assina(parte(p, 0, 0.75))), down: p < 0.75, h: 0.05 * ease(parte(p, 0.76, 0.84)), mark: p > 0.85 ? "stamp" : undefined, batida: p < 0.85 ? parte(p, 0.7, 0.85) ** 2 : 1 - ease(parte(p, 0.88, 1)) }),
    recusar: (p) => (p < 0.42 ? riscar(entre(x1, x2, ease(p / 0.42)), 1.7) : p < 0.58 ? saltar(x2, x3, (p - 0.42) / 0.16, 0.22) : riscar(entre(x3, x4, ease((p - 0.58) / 0.42)), 1.7)),
    esclarecer: (p) => {
      if (p < 0.36) return riscar(entre(s1, s2, ritmo(p / 0.36))); const q0 = interroga.getPointAt(0), q1 = interroga.getPointAt(1);
      if (p < 0.5) return saltar(s2, q0, (p - 0.36) / 0.14, 0.2); if (p < 0.84) return riscar(interroga.getPointAt(ritmo((p - 0.5) / 0.34)), 1.4);
      if (p < 0.92) return saltar(q1, pt, (p - 0.84) / 0.08, 0.07); const a = parte(p, 0.92, 1) * Math.PI * 4; return riscar({ x: pt.x + Math.cos(a) * 0.012, z: pt.z + Math.sin(a) * 0.012 }, 1.6);
    },
  };
  const agir = acao[gesto], casa = { x: 1.1, z: 1.3, h: 1 }, ini = agir(0), fim = agir(1), firme = gesto === "recusar";
  const T = { espera: 0.45, chega: 0.95, hesita: firme ? 0.9 : 0.45, age: { assinar: 2.3, recusar: 1.4, esclarecer: 2.4, parecer: 2.8 }[gesto], sai: 0.7 }, t1 = T.espera, t2 = t1 + T.chega, t3 = t2 + T.hesita, t4 = t3 + T.age, dur = t4 + T.sai;
  return { dur, at: (t) => {
    if (t < t1) return { ...casa, down: false };
    if (t < t2) { const k = ease((t - t1) / T.chega); return { ...entre(casa, ini, k), h: lerp(casa.h, 0.2, k) + Math.sin(k * Math.PI) * 0.25, down: false }; }
    // paira um instante antes de encostar; ao recusar, hesita mais
    if (t < t3) { const k = (t - t2) / T.hesita, s = Math.sin(k * Math.PI), w = (firme ? 0.035 : 0.018) * s; return { x: ini.x + Math.sin(t * 9) * w, z: ini.z + Math.cos(t * 7) * w, h: 0.2 * (1 - ease(clamp01((k - 0.7) / 0.3))) + (firme ? 0.12 : 0.05) * s, down: false }; }
    if (t < t4) return agir((t - t3) / T.age);
    const k = ease(clamp01((t - t4) / T.sai)); return { ...entre(fim, casa, k), h: lerp(fim.h, casa.h, k), down: false };
  } };
}

export default function PenScene(p: PenSceneProps) {
  const host = useRef<HTMLDivElement>(null);
  const live = useRef(p); live.current = p;
  useEffect(() => {
    const el = host.current!;
    const canvas = document.createElement("canvas"); canvas.style.cssText = "width:100%;height:100%;display:block"; canvas.setAttribute("aria-hidden", "true"); el.appendChild(canvas);
    let renderer: THREE.WebGLRenderer;
    try { renderer = makeRenderer(canvas, p.qualidade); } catch { p.onFail(); return; }
    renderer.setClearColor(0x1b2340, 1); renderer.toneMappingExposure = 1.0;
    const scene = new THREE.Scene(); scene.background = new THREE.Color("#1a1420");
    const cam = new THREE.PerspectiveCamera(36, 1, 0.1, 60), foco = new THREE.Vector3(0.35, 0, 0.75), olho = new THREE.Vector3(0.6, 4.3, 4.35);
    const vista = new URLSearchParams(location.search).get("cam");   // só na galeria de desenvolvimento
    if (vista === "lado") { olho.set(-3.2, 1.3, 1.2); foco.set(0.3, 0.4, 1); } else if (vista === "perto") { olho.set(0.5, 1.9, 2.9); foco.set(0.2, 0.25, 1.1); } else if (vista === "topo") { olho.set(0.5, 5.5, 1.5); foco.set(0.3, 0, 1); }
    cam.position.copy(olho); cam.lookAt(foco);

    // luminária à esquerda (a sombra da mão não cai sobre o que se escreve), luz fria da janela e contorno por trás
    const sombra = p.qualidade === "alta" ? 2048 : p.qualidade === "media" ? 1024 : 0;
    const lamp = new THREE.SpotLight(0xffe2b4, 105, 20, 0.6, 0.7, 1.6); lamp.position.set(-3.4, 6, 1.4); lamp.target.position.set(0.4, 0, 0.8); lamp.castShadow = sombra > 0; if (sombra) { lamp.shadow.mapSize.set(sombra, sombra); lamp.shadow.bias = -0.0003; lamp.shadow.normalBias = 0.012; lamp.shadow.radius = 5; lamp.shadow.camera.near = 2; lamp.shadow.camera.far = 14; } scene.add(lamp, lamp.target);
    const janela = new THREE.DirectionalLight(0xa9c2ff, 0.75); janela.position.set(4, 3, 2); scene.add(janela);
    const contorno = new THREE.DirectionalLight(0xffd9a8, 1.1); contorno.position.set(1.5, 2.6, -4); scene.add(contorno);

    const ponta = new THREE.Vector3(), calma = new THREE.Vector3(); let plan: Plano = { dur: 1, at: () => ({ x: 0, z: 0, h: 1, down: false }) };
    let mesa: MesaCaneta | null = null, mao: MaoCaneta | null = null, semAmbiente = () => {}, vivo = true, elapsed = 0, drawn = 0, sfxPen = false, stampT = -1, done = false;
    const falhar = () => { if (vivo) live.current.onFail(); };
    Promise.all([montarMesa(scene, p.papel, p.nome, p.gesto === "parecer"), maoCaneta(p.avatar), ambienteHDRI(renderer, scene, 0.42)]).then(([m, h, fim]) => {
      if (!vivo) { fim(); return; } mesa = m; mao = h; semAmbiente = fim; scene.add(h.raiz); plan = planoDe(p.gesto, signaturePath(p.nome), m.folha.fimTexto);
      // sem movimento: mostra o resultado final e conclui
      if (p.reduzir) elapsed = plan.dur; else if (p.congelar !== undefined) elapsed = p.congelar; riscar(Math.min(elapsed, plan.dur)); el.dataset.pronto = "1";
    }, falhar);

    /** desenha tudo o que foi percorrido desde a última chamada, em passos curtos */
    const riscar = (ate: number) => {
      const passos = Math.max(1, Math.ceil((ate - drawn) / 0.0025));
      for (let i = 1; i <= passos; i++) { const q = plan.at(drawn + ((ate - drawn) * i) / passos); mesa!.folha.riscar(q.x, q.z, q.down, q.peso); }
      drawn = ate;
    };
    /** média do caminho em volta de t: por onde vai a mão enquanto os dedos fazem as letras */
    const suave = (t: number) => { let x = 0, z = 0, s = 0; for (let k = -5; k <= 5; k++) { const w = Math.exp(-(k * k) / 12), q = plan.at(Math.max(0, Math.min(plan.dur, t + k * 0.04))); x += q.x * w; z += q.z * w; s += w; } calma.set(x / s, 0, z / s); };

    const resize = () => { const w = el.clientWidth || 600, h = el.clientHeight || 400; renderer.setSize(w, h, false); const emPe = w / h < 0.9; cam.aspect = w / h; cam.fov = emPe ? 52 : 36; if (!vista) { cam.position.x = emPe ? 0.32 : olho.x; cam.lookAt(emPe ? 0.18 : foco.x, foco.y, foco.z); } cam.updateProjectionMatrix(); };
    resize(); const ro = new ResizeObserver(resize); ro.observe(el);

    const stop = startLoop(p.qualidade, (dt) => {
      if (!mesa || !mao) { renderer.render(scene, cam); return; }
      if (p.congelar === undefined) elapsed += dt;
      const t = Math.min(elapsed, plan.dur), s = plan.at(t); if (p.congelar === undefined) riscar(t);
      if (s.down && !sfxPen) { sfxPen = true; live.current.onSfx("pen"); }
      suave(t); ponta.set(s.x, 0.013 + s.h, s.z); mao.posar(ponta, calma);
      mesa.carimbo(s.batida ?? 0);
      if (s.mark === "stamp" && stampT < 0) { stampT = elapsed; live.current.onSfx("stamp"); mesa.folha.carimbar(); }
      cam.position.y = olho.y - (stampT >= 0 ? 0.1 * Math.exp(-(elapsed - stampT) * 9) : 0);
      renderer.render(scene, cam);
      if (elapsed >= plan.dur + 0.3 && !done && p.congelar === undefined) { done = true; live.current.onDone(); }
    }, (fps) => { el.dataset.fps = String(fps); });
    const lost = (e: Event) => { e.preventDefault(); falhar(); }; canvas.addEventListener("webglcontextlost", lost);
    return () => { vivo = false; stop(); ro.disconnect(); canvas.removeEventListener("webglcontextlost", lost); disposeTree(scene); semAmbiente(); renderer.dispose(); renderer.forceContextLoss(); canvas.remove(); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  return <div ref={host} className="h-full w-full" role="img" aria-label="Cena 3D: braço, mão e caneta sobre a mesa de trabalho" />;
}
