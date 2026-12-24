"use client";
import * as THREE from "three";
import { useEffect, useMemo, useRef } from "react";
import { CHARACTERS } from "../../content/characters";
import { CONV_BY_ID } from "../../content/conversations";
import { LOCATIONS } from "../../content/locations";
import { worldView } from "../../engine/scoring";
import { audio } from "../../audio/AudioManager";
import type { CharId, GameState, LocationId } from "../../engine/types";
import type { ActiveHotspot } from "../GameScene";
import { addEnvironment, disposeTree, makeRenderer, startLoop } from "./common";
import { disposeMats } from "./lowpoly";
import type { Quality } from "./support";
import { buildWorld, type World, type WorldDyn } from "./world";
import { ambienteHDRI } from "./realismo";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { GTAOPass } from "three/examples/jsm/postprocessing/GTAOPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { BokehPass } from "three/examples/jsm/postprocessing/BokehPass.js";
import { ShaderPass } from "three/examples/jsm/postprocessing/ShaderPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import { SMAAPass } from "three/examples/jsm/postprocessing/SMAAPass.js";
import { Grade } from "./estudo/render";
import { caixaDe, encaixar, type Caixa } from "./placas";
import { ROOMS, roomsDoNivel } from "./world-data";

export type Modo = "mapa" | "sala";
export interface RoomPin { novo: number; objetivo: boolean }
const ICON: Record<string, string> = { novo: "🔍", visto: "✓", porta: "➜", mesa: "🖋️", pessoa: "💬", "pessoa-feita": "✓" };

interface Props {
  s: GameState; hs: ActiveHotspot[]; q: Quality; modo: Modo; foco: string | null; pins: Record<LocationId, RoomPin>;
  onPick: (a: ActiveHotspot) => void; onGoRoom: (l: LocationId) => void; onModo: (m: Modo) => void; reduzir: boolean; onFail: () => void;
  /** só para capturas/diagnóstico: não desliga os efeitos de luz mesmo com fps baixo */
  fixarEfeitos?: boolean;
}

/** Quem está em cada sala neste caso (todas as salas, para aparecerem na visão geral). */
function peopleAll(s: GameState): WorldDyn["people"] {
  const out: WorldDyn["people"] = [];
  for (const room of Object.keys(LOCATIONS) as LocationId[]) for (const h of LOCATIONS[room].hotspots) {
    if (h.kind !== "pessoa") continue;
    const e = h.entradas.find((x) => x.casos.includes(s.caso)); const c = e ? CONV_BY_ID[e.ref] : null;
    if (c) out.push({ room, hotspotId: h.id, char: c.who as CharId, look: CHARACTERS[c.who as CharId].look, label: CHARACTERS[c.who as CharId].nome });
  }
  return out;
}

/** Casa de bonecas da UPA em 3D: arraste para girar, role/pinça para aproximar; toque numa sala para entrar nela. */
export function World3D(p: Props) {
  const host = useRef<HTMLDivElement>(null);
  const live = useRef(p); live.current = p;
  const marks = useRef<Record<string, HTMLElement | null>>({});
  const badges = useRef<Record<string, HTMLElement | null>>({});
  const canto = useRef<HTMLDivElement>(null), legenda = useRef<HTMLParagraphElement>(null);
  const api = useRef<{ world: World; rot: (d: number) => void; zoom: (f: number) => void } | null>(null);
  const goal = useRef({ tx: 0, ty: 0, tz: 0, dist: 32, pol: 0.95, user: 1 });

  const nivel = p.s.nivel;
  const ROOM_LIST = useMemo(() => roomsDoNivel(nivel), [nivel]);
  const wv = useMemo(() => worldView(p.s), [p.s]);
  const people = useMemo(() => peopleAll(p.s), [p.s]);
  const dyn: WorldDyn = useMemo(() => ({ filaNivel: wv.filaNivel, estoqueNivel: wv.estoqueNivel, melhoria: wv.melhoria, luxo: wv.luxoNivel, degradacao: wv.degradacao, filaMin: p.s.pub.filaMin, people }), [wv.filaNivel, wv.estoqueNivel, wv.melhoria, wv.luxoNivel, wv.degradacao, p.s.pub.filaMin, people]);
  const dynKey = JSON.stringify([dyn.filaNivel, dyn.estoqueNivel, dyn.melhoria, dyn.luxo, dyn.degradacao, Math.round(dyn.filaMin), dyn.people.map((x) => x.hotspotId + x.label)]);

  useEffect(() => {
    const el = host.current!;
    const canvas = document.createElement("canvas"); canvas.style.cssText = "width:100%;height:100%;display:block;touch-action:none;cursor:grab"; canvas.setAttribute("aria-hidden", "true"); el.prepend(canvas);
    let renderer: THREE.WebGLRenderer;
    try { renderer = makeRenderer(canvas, p.q); } catch { p.onFail(); return; }
    // direção R2 (realista cinematográfico): materiais, HDRI, feixes de sol e efeitos de luz a partir da qualidade média;
    // na alta entram também oclusão ambiente e profundidade de campo
    const realismo = p.q !== "baixa", pos = realismo, alta = p.q === "alta";
    const ceu = realismo ? 0x2b2a3a : 0xcfe6ff;
    renderer.setClearColor(ceu, 1);
    if (realismo) { renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.98; }
    const scene = new THREE.Scene(); scene.fog = new THREE.Fog(ceu, 60, 120);
    const cam = new THREE.PerspectiveCamera(32, 1, 0.5, 200);
    let envOff = addEnvironment(renderer, scene, 0.25);
    if (realismo) void ambienteHDRI(renderer, scene, 0.32).then((off) => { envOff(); envOff = off; }).catch(() => undefined);
    const hemi = realismo ? new THREE.HemisphereLight(0xc9d4f0, 0x6a5040, 0.5) : new THREE.HemisphereLight(0xfff4e0, 0xa7b9d8, 0.95); scene.add(hemi);
    const key = new THREE.DirectionalLight(realismo ? 0xffd2a0 : 0xfff0d8, realismo ? 2.6 : 2.1); key.position.set(-14, 26, 16); key.castShadow = p.q !== "baixa";
    const sh = key.shadow; sh.mapSize.set(p.q === "alta" ? 2048 : 1024, p.q === "alta" ? 2048 : 1024); sh.camera.near = 5; sh.camera.far = 80; sh.camera.left = -24; sh.camera.right = 24; sh.camera.top = 18; sh.camera.bottom = -18; sh.bias = -0.0006; sh.normalBias = 0.04; sh.radius = 3;
    scene.add(key); scene.add(key.target);
    const rosto = new THREE.DirectionalLight(0xffe6d2, realismo ? 0.7 : 0); if (realismo) { scene.add(rosto); scene.add(rosto.target); }   // preenchimento do lado da câmera: os rostos não ficam na sombra
    const world = buildWorld(p.q, nivel, realismo); scene.add(world.root);
    let comp: EffectComposer | null = null; let bokeh: BokehPass | null = null; let posOff = false, lentas = 0, medidas = 0, quadroCalls = 0, quadroTris = 0, nQuadro = 0;
    renderer.shadowMap.autoUpdate = false; renderer.shadowMap.needsUpdate = true;
    if (pos) {
      const half = renderer.extensions.has("EXT_color_buffer_half_float") || renderer.extensions.has("EXT_color_buffer_float");
      comp = new EffectComposer(renderer, new THREE.WebGLRenderTarget(800, 450, { type: half ? THREE.HalfFloatType : THREE.UnsignedByteType }));
      comp.addPass(new RenderPass(scene, cam));
      if (alta) { const ao = new GTAOPass(scene, cam, 800, 450); ao.updateGtaoMaterial({ radius: 0.6, distanceExponent: 1, thickness: 1, scale: 1 }); ao.blendIntensity = 0.9; comp.addPass(ao); }
      comp.addPass(new UnrealBloomPass(new THREE.Vector2(800, 450), alta ? 0.18 : 0.22, 0.5, 0.92));
      if (alta) { bokeh = new BokehPass(scene, cam, { focus: 10, aperture: 0.0025, maxblur: 0.007 }); bokeh.enabled = false; comp.addPass(bokeh); }
      comp.addPass(new OutputPass());
      const grade = new ShaderPass(Grade); grade.uniforms.amount!.value = 0.75; grade.uniforms.vignette!.value = 0.32; grade.uniforms.warm!.value = 0.07; comp.addPass(grade);
      comp.addPass(new SMAAPass());
    }
    world.setSala(live.current.modo === "sala" ? live.current.s.location : null, live.current.reduzir);   // antes das pessoas: quem está na sala vista carrega primeiro
    world.setDynamic(dyn);

    // estado da câmera orbital
    const cur = { tx: 0, ty: 0, tz: 0, dist: 32, pol: 0.95, az: 0.62 };
    const g = goal.current;
    const place = () => { const sp = Math.sin(cur.pol); cam.position.set(cur.tx + cur.dist * sp * Math.sin(cur.az), cur.ty + cur.dist * Math.cos(cur.pol), cur.tz + cur.dist * sp * Math.cos(cur.az)); cam.lookAt(cur.tx, cur.ty, cur.tz); };
    const resize = () => { const w = el.clientWidth || 800, h = el.clientHeight || 450; renderer.setSize(w, h, false); comp?.setSize(w, h); cam.aspect = w / h; cam.updateProjectionMatrix(); };
    resize(); const ro = new ResizeObserver(resize); ro.observe(el);

    // entrada: arrastar gira; roda/pinça aproxima
    const ptrs = new Map<number, { x: number; y: number }>(); let pinch = 0; let moved = 0;
    const down = (e: PointerEvent) => { canvas.setPointerCapture(e.pointerId); ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY }); moved = 0; canvas.style.cursor = "grabbing"; if (ptrs.size === 2) { const [a, b] = [...ptrs.values()]; pinch = Math.hypot(a!.x - b!.x, a!.y - b!.y); } };
    const move = (e: PointerEvent) => {
      const prev = ptrs.get(e.pointerId); if (!prev) return;
      const dx = e.clientX - prev.x, dy = e.clientY - prev.y; ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY }); moved += Math.abs(dx) + Math.abs(dy);
      if (ptrs.size === 1) { cur.az -= dx * 0.0065; cur.pol = Math.max(0.5, Math.min(1.3, cur.pol - dy * 0.004)); g.pol = cur.pol; }
      else if (ptrs.size === 2) { const [a, b] = [...ptrs.values()]; const d = Math.hypot(a!.x - b!.x, a!.y - b!.y); if (pinch) g.user = Math.max(0.45, Math.min(1.7, g.user * (pinch / d))); pinch = d; }
    };
    const up = (e: PointerEvent) => { ptrs.delete(e.pointerId); pinch = 0; canvas.style.cursor = "grab"; void moved; };
    const wheel = (e: WheelEvent) => { e.preventDefault(); g.user = Math.max(0.45, Math.min(1.7, g.user * (e.deltaY > 0 ? 1.1 : 0.91))); };
    canvas.addEventListener("pointerdown", down); canvas.addEventListener("pointermove", move); canvas.addEventListener("pointerup", up); canvas.addEventListener("pointercancel", up); canvas.addEventListener("wheel", wheel, { passive: false });
    api.current = { world, rot: (d) => { cur.az += d; }, zoom: (f) => { g.user = Math.max(0.45, Math.min(1.7, g.user * f)); } };
    const lost = (e: Event) => { e.preventDefault(); live.current.onFail(); }; canvas.addEventListener("webglcontextlost", lost);

    const v = new THREE.Vector3();
    const project = (el2: HTMLElement | null | undefined, wp: THREE.Vector3, show: boolean, w: number, h: number) => {
      if (!el2) return; v.copy(wp).project(cam);
      if (!show || v.z > 1 || Math.abs(v.x) > 1.15 || Math.abs(v.y) > 1.15) { el2.style.visibility = "hidden"; return; }
      el2.style.visibility = "visible"; el2.style.transform = `translate(${(v.x * 0.5 + 0.5) * w}px, ${(-v.y * 0.5 + 0.5) * h}px) translate(-50%, -50%)`;
    };
    // Botões da sala: o de quem fala fica sobre a cabeça; os de objetos e as placas das portas dão espaço (ver placas.ts).
    let medida = new WeakMap<HTMLElement, { w: number; h: number }>(), fixos: Caixa[] = []; const desvios = new WeakMap<HTMLElement, { x: number; y: number }>();
    const tamanho = (b: HTMLElement) => { let m = medida.get(b); if (!m) { m = { w: b.offsetWidth, h: b.offsetHeight }; if (m.w) medida.set(b, m); } return m; };
    const arrumar = (hs: ActiveHotspot[], sala: LocationId, show: boolean, w: number, h: number, k: number) => {
      if (nQuadro % 30 === 1) { medida = new WeakMap(); fixos = [canto.current, legenda.current].flatMap((n) => (n ? [{ x0: n.offsetLeft - 4, y0: n.offsetTop - 4, x1: n.offsetLeft + n.offsetWidth + 4, y1: n.offsetTop + n.offsetHeight + 4 }] : [])); }
      const ocupado = [...fixos], ordem = { pessoa: 0, pista: 1, mesa: 1, porta: 2 } as Record<string, number>;
      if (show) world.cabecas(sala, (x, topo, z) => {
        v.set(x, topo + 0.04, z).project(cam); if (v.z > 1) return; const cx = (v.x * 0.5 + 0.5) * w, y0 = (-v.y * 0.5 + 0.5) * h;
        const y1 = (-v.set(x, topo - 0.46, z).project(cam).y * 0.5 + 0.5) * h, meia = (y1 - y0) * 0.55; ocupado.push({ x0: cx - meia, y0, x1: cx + meia, y1 });
      });
      for (const a of [...hs].sort((p1, p2) => (ordem[p1.h.kind] ?? 1) - (ordem[p2.h.kind] ?? 1))) {
        const b = marks.current[a.h.id]; if (!b) continue; const pessoa = a.h.kind === "pessoa", porta = a.h.kind === "porta";
        const wp = world.anchor(sala, a.h.id); if (pessoa) wp.y = world.altura(a.h.id) + 0.45; v.copy(wp).project(cam);
        if (!show || v.z > 1 || (!porta && (Math.abs(v.x) > 1.15 || Math.abs(v.y) > 1.15))) { b.style.visibility = "hidden"; desvios.delete(b); continue; }
        const m = tamanho(b), x = (v.x * 0.5 + 0.5) * w, y = (-v.y * 0.5 + 0.5) * h, q = encaixar({ x, y, ...m }, ocupado, w, h); ocupado.push(caixaDe({ ...q, ...m }));
        const d = desvios.get(b) ?? { x: q.x - x, y: q.y - y }; d.x += (q.x - x - d.x) * k; d.y += (q.y - y - d.y) * k; desvios.set(b, d);
        b.style.visibility = "visible"; b.style.transform = `translate(${x + d.x}px, ${y + d.y}px) translate(-50%, -50%)`;
      }
    };
    const keyWarm = new THREE.Color(0xfff0d8), keyCold = new THREE.Color(0xdfe6f2), tmp = new THREE.Color();
    let vy = 0, clock = 0;
    const stop = startLoop(p.q, (dt, t) => {
      const c = live.current; clock = t; const k = c.reduzir ? 1 : 1 - Math.exp(-dt * 3.6);
      cur.tx += (g.tx - cur.tx) * k; cur.ty += (g.ty - cur.ty) * k; cur.tz += (g.tz - cur.tz) * k;
      const asp = cam.aspect; const fit = asp < 1.6 ? Math.pow(1.6 / Math.max(0.5, asp), 0.85) : 1;
      cur.dist += (g.dist * fit * g.user - cur.dist) * k; if (!ptrs.size) cur.pol += (g.pol - cur.pol) * k * 0.6;
      // clima: gestão degradada deixa a luz fria e baixa; melhoria deixa quente e viva
      const mood = Math.max(0, Math.min(1, (live.current.s.pub.qualidade - 25) / 60)); tmp.copy(keyCold).lerp(keyWarm, mood); key.color.copy(tmp); if (realismo) { key.color.lerp(new THREE.Color(0xffc890), 0.6); key.intensity = 2.1 + mood * 0.8; hemi.intensity = 0.38 + mood * 0.2; } else { key.intensity = 1.7 + mood * 0.6; hemi.intensity = 0.8 + mood * 0.25; }
      // a câmera da conversa sobe a cena para o rosto ficar acima do cartão de diálogo
      const wantVy = c.foco ? el.clientHeight * 0.16 : 0; vy += (wantVy - vy) * k; if (Math.abs(vy) > 0.5 || wantVy) { cam.setViewOffset(el.clientWidth, el.clientHeight, 0, vy, el.clientWidth, el.clientHeight); } else cam.clearViewOffset();
      place(); world.updateWalls(cam.position, c.reduzir ? 1 : dt);
      if (!c.reduzir) world.animate(clock, c.foco, audio.level());
      world.setSala(c.modo === "sala" ? c.s.location : null, c.reduzir); world.tick(dt);
      if (realismo) { rosto.target.position.set(cur.tx, 0.8, cur.tz); rosto.position.set(cam.position.x, Math.min(cam.position.y, 7), cam.position.z); }
      key.target.position.set(cur.tx, 0, cur.tz); key.position.set(cur.tx - 14, realismo ? 15 : 26, cur.tz + (realismo ? 10 : 16));
      // sombras: câmera de sombra justa na sala atual (descarta as outras salas e dá mais nitidez) e mapa de sombras
      // recalculado a cada 4 quadros — quase tudo é estático; só figurantes andando e personagens balançando
      const ext = c.modo === "sala" ? 8.5 : 24;
      if (sh.camera.right !== ext) { sh.camera.left = -ext; sh.camera.right = ext; sh.camera.top = ext * 0.75; sh.camera.bottom = -ext * 0.75; sh.camera.updateProjectionMatrix(); renderer.shadowMap.needsUpdate = true; }
      if (++nQuadro % 4 === 0) renderer.shadowMap.needsUpdate = true;
      // contagem do quadro inteiro (todas as passadas): chamadas de desenho e triângulos, para diagnóstico
      renderer.info.autoReset = false; renderer.info.reset();
      if (comp) {
        // profundidade de campo só nas conversas (aproximação), com foco no rosto
        if (bokeh) { bokeh.enabled = !!c.foco; if (bokeh.enabled) { const a = world.anchor(c.s.location, c.foco!); a.y = 1.9; (bokeh.uniforms as unknown as { focus: { value: number } }).focus.value = cam.position.distanceTo(a); } }
        if (posOff) renderer.render(scene, cam); else comp.render();
      } else renderer.render(scene, cam);
      quadroCalls = renderer.info.render.calls; quadroTris = renderer.info.render.triangles;
      const w = el.clientWidth, h = el.clientHeight;
      arrumar(c.hs, c.s.location, c.modo === "sala", w, h, c.reduzir ? 1 : 1 - Math.exp(-dt * 12));
      for (const r of ROOM_LIST) project(badges.current[r.id], world.center(r.id).setY(3.4), c.modo === "mapa", w, h);
    }, (fps) => {
      el.dataset.fps = String(fps); el.dataset.calls = String(quadroCalls); el.dataset.tris = String(quadroTris);
      // na média, se o aparelho não aguentar os efeitos de luz (< 24 fps por 3 medições seguidas, ignorando os primeiros segundos de carga), eles são desligados
      if (comp && !alta && !posOff && !p.fixarEfeitos && ++medidas > 5) { lentas = fps < 24 ? lentas + 1 : 0; if (lentas >= 3) { posOff = true; el.dataset.pos = "off"; } }
    });
    el.dataset.pronto = "1";
    return () => { stop(); ro.disconnect(); canvas.removeEventListener("pointerdown", down); canvas.removeEventListener("pointermove", move); canvas.removeEventListener("pointerup", up); canvas.removeEventListener("pointercancel", up); canvas.removeEventListener("wheel", wheel); canvas.removeEventListener("webglcontextlost", lost); api.current = null; world.dispose(); comp?.dispose(); disposeTree(scene); disposeMats(); envOff(); renderer.dispose(); renderer.forceContextLoss(); canvas.remove(); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [p.q, nivel]);

  useEffect(() => { api.current?.world.setDynamic(dyn); /* eslint-disable-next-line react-hooks/exhaustive-deps */ }, [dynKey]);

  // objetivos da câmera: visão geral, sala atual ou rosto de quem está falando
  useEffect(() => {
    const g = goal.current; const w = api.current?.world; if (!w) return;
    g.user = 1;
    if (p.modo === "mapa") { Object.assign(g, { tx: 0, ty: 0, tz: 0, dist: 33, pol: 0.92 }); return; }
    const c = w.center(p.s.location);
    if (p.foco) { const a = w.anchor(p.s.location, p.foco); Object.assign(g, { tx: a.x, ty: 1.2, tz: a.z, dist: 6.4, pol: 1.08 }); }
    else Object.assign(g, { tx: c.x, ty: 0.7, tz: c.z, dist: 15.5, pol: 0.95 });
  }, [p.modo, p.s.location, p.foco]);

  const rot = (d: number) => api.current?.rot(d);
  const zoom = (f: number) => api.current?.zoom(f);
  const onKey = (e: React.KeyboardEvent) => {
    if (e.key === "ArrowLeft") { rot(-0.25); e.preventDefault(); } else if (e.key === "ArrowRight") { rot(0.25); e.preventDefault(); }
    else if (e.key === "+" || e.key === "=") zoom(0.88); else if (e.key === "-") zoom(1.14);
  };

  return (
    <div ref={host} className="relative aspect-[16/10] max-h-[72dvh] min-h-[320px] w-full select-none overflow-hidden rounded-[14px] outline-offset-2" tabIndex={0} role="group" aria-label={`Mapa 3D ${nivel === 1 ? "da UPA" : "das salas"}. Setas giram, mais e menos aproximam. Local atual: ${LOCATIONS[p.s.location].nome}.`} onKeyDown={onKey}>
      <div className="pointer-events-none absolute inset-0 overflow-hidden">
        {ROOM_LIST.map((r) => { const pin = p.pins[r.id] ?? { novo: 0, objetivo: false }; return (
          <button key={r.id} ref={(n) => { badges.current[r.id] = n; }} type="button" onClick={() => p.onGoRoom(r.id)} style={{ visibility: "hidden" }} aria-label={`Ir para ${LOCATIONS[r.id].nome}${pin.novo ? `, ${pin.novo} novidades` : ""}`}
            className={`pointer-events-auto absolute left-0 top-0 flex items-center gap-1.5 whitespace-nowrap rounded-full border-[3px] bg-white px-3 py-1.5 text-sm font-extrabold shadow-lg ${p.s.location === r.id ? "border-[color:var(--g-blue)]" : "border-white"}`}>
            <span aria-hidden>{pin.objetivo ? "⭐" : "🏥"}</span>{LOCATIONS[r.id].curto}{pin.novo > 0 && <span className="grid size-6 place-items-center rounded-full bg-[color:var(--g-orange)] text-xs text-white">{pin.novo}</span>}
          </button>
        ); })}
        {p.hs.map((a) => {
          const done = a.estado === "visto" || a.estado === "pessoa-feita";
          return (
            <button key={a.h.id} ref={(n) => { marks.current[a.h.id] = n; }} type="button" onClick={() => p.onPick(a)} data-hotspot={a.h.id} data-estado={a.estado} style={{ visibility: "hidden" }} aria-label={`${a.rotulo}${done ? " (já visto)" : ""}`} title={a.rotulo}
              className={`pointer-events-auto absolute left-0 top-0 ${a.estado === "porta" ? "flex h-9 items-center gap-1 whitespace-nowrap px-3 text-sm" : "grid size-11 place-items-center text-xl"} rounded-full border-[3px] border-white font-extrabold shadow-lg ${done ? "bg-[color:var(--g-green)] text-white" : a.estado === "porta" ? "bg-[color:var(--g-blue)] text-white" : a.estado === "mesa" ? "bg-[color:var(--g-yellow)]" : "bg-[color:var(--g-orange)] text-white"}`}>
              <span aria-hidden>{ICON[a.estado] === "🔍" ? a.h.icone : ICON[a.estado]}</span>{a.estado === "porta" && <span aria-hidden>{LOCATIONS[a.ref as LocationId].curto}</span>}
            </button>
          );
        })}
      </div>
      <div ref={canto} className="absolute right-2 top-2 flex flex-col gap-1.5">
        <button type="button" className="g-btn sm ghost" onClick={() => p.onModo(p.modo === "mapa" ? "sala" : "mapa")} aria-pressed={p.modo === "mapa"}>{p.modo === "mapa" ? "🔍 Entrar na sala" : (nivel === 1 ? "🗺️ Ver a UPA toda" : nivel === 2 ? "🗺️ Ver a Secretaria toda" : "🗺️ Ver o mapa todo")}</button>
        <div className="flex gap-1.5"><button type="button" className="g-btn sm ghost" onClick={() => rot(-0.4)} aria-label="Girar para a esquerda">↺</button><button type="button" className="g-btn sm ghost" onClick={() => rot(0.4)} aria-label="Girar para a direita">↻</button><button type="button" className="g-btn sm ghost" onClick={() => zoom(0.85)} aria-label="Aproximar">＋</button><button type="button" className="g-btn sm ghost" onClick={() => zoom(1.18)} aria-label="Afastar">－</button></div>
      </div>
      <p ref={legenda} className="pointer-events-none absolute bottom-2 left-2 rounded-full bg-white/85 px-3 py-1 text-xs font-bold" aria-hidden>{p.modo === "mapa" ? "Arraste para girar · role ou pince para aproximar · toque numa sala" : LOCATIONS[p.s.location].nome}</p>
    </div>
  );
}
void ROOMS;
