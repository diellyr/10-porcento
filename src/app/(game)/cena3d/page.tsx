"use client";
import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import * as THREE from "three";
import { CHARACTERS } from "@/game/content/characters";
import type { CharId, Emotion } from "@/game/engine/types";
import FaceScene from "@/game/ui/three/FaceScene";
import { retratosPrecisos } from "@/game/ui/art/retratosPrecisos";
import { makeRenderer } from "@/game/ui/three/common";
import { montarRetrato, pesosDe, type Pesos } from "@/game/ui/three/retrato3d";

type Fabrica = (id: string, quadros: Array<[Emotion, number] | Pesos>, largura: number, altura: number) => Promise<string[]>;

/** Fábrica dos retratos: tools/blender/retratos.mjs chama window.retratar(...) e grava as imagens dos cartões e do modo 2D. */
function useFabrica() {
  useEffect(() => {
    const canvas = document.createElement("canvas"), folha = document.createElement("canvas"), g = folha.getContext("2d")!; let r: THREE.WebGLRenderer | null = null;
    const w = window as unknown as { retratar: Fabrica; retratosPrecisos: typeof retratosPrecisos }; w.retratosPrecisos = retratosPrecisos;
    w.retratar = async (id, quadros, l, a) => {
      r ??= makeRenderer(canvas, "alta"); r.setPixelRatio(2); r.setSize(l, a, false); folha.width = l; folha.height = a; g.imageSmoothingQuality = "high";
      const ret = await montarRetrato(id, r, 2048); ret.enquadrar(l, a); const saida: string[] = [];
      for (const q of quadros) { ret.congelar(Array.isArray(q) ? pesosDe(q[0], q[1]) : (q as Pesos)); ret.desenhar(); g.clearRect(0, 0, l, a); g.drawImage(canvas, 0, 0, l, a); saida.push(folha.toDataURL("image/webp", 0.8)); }
      ret.soltar(); return saida;
    };
    return () => { r?.dispose(); };
  }, []);
}

/** Galeria (só desenvolvimento) dos bustos das conversas: ?c=joana,celia&e=feliz&f=1 */
function G() {
  useFabrica();
  const sp = useSearchParams(); const e = (sp.get("e") ?? "neutro") as Emotion; const f = sp.get("f") === "1"; const q = (sp.get("q") ?? "alta") as "alta";
  const [, setX] = useState(0);
  const ids = (sp.get("c") ?? "guardiao").split(",").filter(Boolean);
  if (sp.get("c") === "nenhum") return <p>fábrica de retratos</p>;
  return <div className="grid h-dvh w-full" style={{ gridTemplateColumns: `repeat(${Math.min(ids.length, 4)}, 1fr)`, background: "linear-gradient(#fff,#ffeccc)" }}>{ids.map((id) => <div key={id} className="h-full min-h-0"><FaceScene id={id} emocao={e} falando={f} qualidade={q} reduzir={sp.get("r") === "1"} nivel={() => 0.3 + 0.25 * Math.sin(performance.now() / 90)} onFail={() => setX(1)} nome={CHARACTERS[id as CharId]?.nome ?? id} /></div>)}</div>;
}
export default function Page() { return <Suspense><G /></Suspense>; }
