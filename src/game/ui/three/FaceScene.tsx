"use client";
import * as THREE from "three";
import { useEffect, useRef } from "react";
import type { Emotion } from "../../engine/types";
import { disposeTree, makeRenderer, startLoop } from "./common";
import { montarRetrato, type Retrato } from "./retrato3d";
import type { Quality } from "./support";

export interface FaceSceneProps { /** personagem (ou avatar) do elenco */ id: string; nome: string; emocao: Emotion; falando: boolean; qualidade: Quality; reduzir: boolean; nivel: () => number; /** primeiro quadro desenhado: o retrato por baixo já pode sair */ onPronto?: () => void; onFail: () => void }

/** Busto 3D animado da conversa (WebGL). Se o aparelho ou o arquivo falhar, avisa o chamador, que mantém o retrato 2D do mesmo personagem. */
export default function FaceScene(p: FaceSceneProps) {
  const host = useRef<HTMLDivElement>(null);
  const live = useRef(p); live.current = p;
  const fpsEl = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    const el = host.current!; let renderer: THREE.WebGLRenderer, vivo = true, ret: Retrato | null = null, parar = () => {};
    const canvas = document.createElement("canvas"); canvas.style.cssText = "width:100%;height:100%;display:block;touch-action:none"; canvas.setAttribute("aria-hidden", "true"); el.appendChild(canvas);
    try { renderer = makeRenderer(canvas, p.qualidade); } catch { canvas.remove(); live.current.onFail(); return; }
    const ptr = { x: 0, y: 0 }; const move = (e: PointerEvent) => { const r = el.getBoundingClientRect(); ptr.x = Math.max(-1, Math.min(1, ((e.clientX - r.left) / r.width - 0.5) * 2)); ptr.y = Math.max(-1, Math.min(1, -((e.clientY - r.top) / r.height - 0.5) * 2)); };
    window.addEventListener("pointermove", move);
    const lost = (e: Event) => { e.preventDefault(); if (vivo) live.current.onFail(); }; canvas.addEventListener("webglcontextlost", lost);
    const resize = () => { const w = el.clientWidth || 300, h = el.clientHeight || 300; renderer.setSize(w, h, false); ret?.enquadrar(w, h); };
    const ro = new ResizeObserver(resize); ro.observe(el);
    montarRetrato(p.id, renderer, p.qualidade === "alta" ? 2048 : 1024).then((r) => {
      if (!vivo) { r.soltar(); return; }
      ret = r; resize(); let primeiro = true;
      parar = startLoop(p.qualidade, (dt) => {
        const c = live.current; r.atualizar({ emocao: c.emocao, falando: c.falando, nivel: c.falando ? c.nivel() : 0, olhar: ptr, reduzir: c.reduzir }, dt); r.desenhar();
        if (primeiro) { primeiro = false; el.dataset.pronto = "1"; live.current.onPronto?.(); }
      }, (fps) => { if (fpsEl.current) fpsEl.current.textContent = String(fps); el.dataset.fps = String(fps); });
    }).catch(() => { if (vivo) live.current.onFail(); });
    return () => {
      vivo = false; parar(); ro.disconnect(); window.removeEventListener("pointermove", move); canvas.removeEventListener("webglcontextlost", lost);
      if (ret) { disposeTree(ret.cena); ret.soltar(); } renderer.dispose(); renderer.forceContextLoss(); canvas.remove(); delete el.dataset.pronto;
    };
  }, [p.id, p.qualidade]);
  return (
    <div ref={host} className="h-full w-full" role="img" aria-label={`${p.nome}: busto 3D animado, expressão ${p.emocao}`}>
      <span ref={fpsEl} className="sr-only" />
    </div>
  );
}
