"use client";
import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useRef, useState } from "react";
import * as THREE from "three";
import { personagemPiloto, type PersonagemPiloto } from "@/game/ui/three/blender";
import { ambienteHDRI } from "@/game/ui/three/realismo";

const ANIMS = ["Parado", "Falando", "Comemorar", "Derrota", "Andar", "Coletar", "Sentado", "Susto", "Interagir"];
const EXPR: Record<string, Record<string, number>> = {
  Satisfação: { sorriso: 0.6 }, Ganância: { sorriso: 1, iris_grande: 1, cifrao: 1, olhos_abertos: 0.8, sobrancelha_surpresa: 0.4 }, Alegria: { sorriso: 1, boca_aberta: 0.6, olhos_abertos: 0.3 },
  Raiva: { sobrancelha_raiva: 1, boca_triste: 0.6 }, Surpresa: { sobrancelha_surpresa: 1, boca_aberta: 1, olhos_abertos: 1 }, Medo: { sobrancelha_medo: 1, boca_triste: 0.9, boca_aberta: 0.5, olhos_abertos: 0.9 },
  Piscar: { piscar: 1, sorriso: 0.6 },
};

/** Galeria (só desenvolvimento): o personagem piloto no three.js do jogo, com cada animação e expressão. */
function G() {
  const sp = useSearchParams();
  const host = useRef<HTMLDivElement>(null);
  const pers = useRef<PersonagemPiloto[]>([]);
  const [anim, setAnim] = useState(sp.get("a") ?? "Parado");
  const [expr, setExpr] = useState(sp.get("e") ?? "Satisfação");
  useEffect(() => {
    const el = host.current!; let vivo = true;
    const r = new THREE.WebGLRenderer({ antialias: true }); r.setPixelRatio(Math.min(2, devicePixelRatio)); r.outputColorSpace = THREE.SRGBColorSpace;
    r.toneMapping = THREE.ACESFilmicToneMapping; r.shadowMap.enabled = true;
    r.domElement.style.cssText = "position:absolute;inset:0;width:100%;height:100%"; el.appendChild(r.domElement); // fora do fluxo: em telas 2x o canvas não estica o próprio pai
    const scene = new THREE.Scene(); scene.background = new THREE.Color(0x2a2333);
    const cam = new THREE.PerspectiveCamera(30, 1, 0.1, 50);
    const vista = sp.get("v") ?? "frente";
    const P: Record<string, [number, number, number, number]> = { frente: [0, 1.05, 4.6, 0.95], lado: [4.6, 1.05, 0, 0.95], costas: [0, 1.05, -4.6, 0.95], rosto: [0.25, 1.78, 1.25, 1.72], busto: [0.25, 1.78, 1.25, 1.72], tres: [2.2, 1.4, 3.8, 0.95] };
    const nomes = (sp.get("m") ?? "gestor").split(","); // ?m=a,b,c põe vários lado a lado
    const [x, y, z, ty] = P[vista] ?? P.frente!;
    // enquadra pela altura real do modelo: o rosto fica centrado (o osso Head está na altura do nariz) e ninguém tem a cabeça cortada
    const enquadrar = (alt: number, cab: number) => {
      if (vista === "rosto" || vista === "busto") { const b = vista === "busto" ? 1.75 : 1, f = ((alt - cab) / 0.27) * b, c = cab + (alt - cab) * (b > 1 ? -0.35 : 0.06); cam.position.set(x * f, c + 0.05 * f, z * f); cam.lookAt(0, c, 0); return; }
      const f = Math.max(1, alt / 1.82) * (1 + 0.32 * (nomes.length - 1)); cam.position.set(x * f, ty + (y - ty) * f + (Math.max(1, alt / 1.82) - 1) * 0.9, z * f); cam.lookAt(0, ty * Math.max(1, alt / 1.82), 0);
    };
    enquadrar(1.8, 1.44);
    void ambienteHDRI(r, scene, 0.6);
    const sol = new THREE.DirectionalLight(0xffe2c0, 2.4); sol.position.set(-2, 4, 3); sol.castShadow = true; sol.shadow.bias = -0.0005; sol.shadow.normalBias = 0.03; sol.shadow.mapSize.set(2048, 2048); scene.add(sol);
    scene.add(new THREE.HemisphereLight(0xdde4ff, 0x40303a, 0.5));
    const chao = new THREE.Mesh(new THREE.CircleGeometry(4, 64), new THREE.MeshStandardMaterial({ color: 0x3a3142, roughness: 0.6 })); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; scene.add(chao);
    const ps = nomes.map((n, i) => { const q = personagemPiloto(1, n); q.grupo.position.x = (i - (nomes.length - 1) / 2) * 1.2; scene.add(q.grupo); return q; }); pers.current = ps;
    const p = { atualizar: (dt: number) => ps.forEach((q) => q.atualizar(dt)), animacoes: () => (ps.every((q) => q.animacoes().length) ? ps[0]!.animacoes() : []) };
    let medido = false;
    const medir = () => { if (medido || !p.animacoes().length) return; medido = true; scene.updateMatrixWorld(true); let alt = 0, cab = 0; for (const q of ps) { const h = new THREE.Box3().setFromObject(q.grupo, true).max.y; if (h > alt) { alt = h; cab = q.grupo.getObjectByName("Head")?.getWorldPosition(new THREE.Vector3()).y ?? h - 0.36; } } enquadrar(alt, cab); el.dataset.altura = alt.toFixed(2); };
    const tam = () => { r.setSize(el.clientWidth, el.clientHeight, false); cam.aspect = el.clientWidth / el.clientHeight; cam.updateProjectionMatrix(); };
    tam(); const ro = new ResizeObserver(tam); ro.observe(el);
    let ant = performance.now(), quadros = 0, t0 = ant;
    // ?quadro=1: o tempo só avança por window.passo(segundos), para fotografar/gravar cada instante sem depender da velocidade da máquina
    const manual = sp.get("quadro") === "1";
    if (manual) (window as unknown as { passo: (dt: number) => void }).passo = (dt) => { p.atualizar(dt); medir(); r.render(scene, cam); };
    const loop = (t: number) => { if (!vivo) return; if (!manual) p.atualizar(Math.min(0.05, (t - ant) / 1000)); ant = t; medir(); r.render(scene, cam); quadros++; if (t - t0 > 1000) { el.dataset.fps = String(quadros); quadros = 0; t0 = t; el.dataset.anims = p.animacoes().join(","); } requestAnimationFrame(loop); };
    requestAnimationFrame(loop); el.dataset.pronto = "1";
    return () => { vivo = false; ro.disconnect(); r.dispose(); r.domElement.remove(); };
  }, [sp]);
  useEffect(() => { pers.current.forEach((q) => q.animar(anim)); }, [anim]);
  useEffect(() => { pers.current.forEach((q) => q.expressao(EXPR[expr] ?? {})); }, [expr]);
  return (
    <div className="game grid min-h-dvh grid-rows-[1fr_auto] bg-[#1b1622]">
      <div ref={host} className="relative min-h-[60dvh] w-full" />
      <div className="flex flex-wrap gap-1.5 p-2">
        {ANIMS.map((a) => <button key={a} className={`g-btn sm ${anim === a ? "" : "ghost"}`} onClick={() => setAnim(a)}>{a}</button>)}
        <span className="mx-2 border-l border-white/30" />
        {Object.keys(EXPR).map((e) => <button key={e} className={`g-btn sm ${expr === e ? "orange" : "ghost"}`} onClick={() => setExpr(e)}>{e}</button>)}
      </div>
    </div>
  );
}
export default function Page() { return <Suspense><G /></Suspense>; }
