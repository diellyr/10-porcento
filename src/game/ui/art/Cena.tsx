"use client";
import { useEffect, useMemo, useRef, useState } from "react";
import { LOCATIONS } from "@/game/content/locations";
import type { WorldView } from "@/game/engine/scoring";
import type { CharId, LocationId } from "@/game/engine/types";
import { TELA_ESPERA, desenharEspera } from "../telaEspera";
import { climaDaCena, montarCena, perspectiva, type CamadaDaCena, type Ponto } from "./cena";

/** O número da espera, ao vivo, na televisão que aparece na foto. */
function TelaDeEspera({ cantos, minutos }: { cantos: readonly Ponto[]; minutos: number }) {
  const tela = useRef<HTMLCanvasElement>(null), [t, setT] = useState("");
  useEffect(() => { const g = tela.current?.getContext("2d"); if (g) desenharEspera(g, minutos); }, [minutos]);
  useEffect(() => {
    const pai = tela.current!.parentElement!, medir = () => setT(perspectiva(TELA_ESPERA.w, TELA_ESPERA.h, cantos.map(([x, y]): Ponto => [(x / 100) * pai.clientWidth, (y / 100) * pai.clientHeight])));
    medir(); const ro = new ResizeObserver(medir); ro.observe(pai); return () => ro.disconnect();
  }, [cantos]);
  return <canvas ref={tela} width={TELA_ESPERA.w} height={TELA_ESPERA.h} className="absolute left-0 top-0 max-w-none origin-top-left" style={{ transform: t, visibility: t ? "visible" : "hidden" }} />;
}

const Recorte = ({ c, respira = false }: { c: CamadaDaCena; respira?: boolean }) => (
  <img src={c.url} alt="" draggable={false} decoding="async" className="absolute max-w-none" style={{ left: `${c.x}%`, top: `${c.y}%`, width: `${c.w}%`, height: `${c.h}%`, transformOrigin: "50% 100%", animation: respira ? "g-respira 3.6s ease-in-out infinite" : undefined }} />
);

/** Cenário de uma sala no modo 2D: a foto da sala 3D e, por cima, quem está nela e o que mudou (ver cena.ts). Ocupa o quadro 16:9 em que está. */
export function Cena({ location, world, pessoas, filaMin, qualidade, reduzir = true }: { location: LocationId; world: WorldView; pessoas: Partial<Record<string, CharId>>; filaMin: number; qualidade: number; reduzir?: boolean }) {
  const c = useMemo(() => montarCena(location, world, pessoas), [location, world, pessoas]), [chegou, setChegou] = useState(""), pronta = chegou === c.fundo;
  return (
    <div role="img" aria-label={`Cenário: ${LOCATIONS[location].nome}`} className="absolute inset-0 overflow-hidden bg-[#7f9558]">
      <img src={c.fundo} alt="" draggable={false} decoding="async" fetchPriority="high" onLoad={() => setChegou(c.fundo)} ref={(n) => { if (n?.complete && n.naturalWidth && !pronta) setChegou(c.fundo); }} className="absolute inset-0 h-full w-full" />
      {pronta ? <>
        {c.tv && <><TelaDeEspera cantos={c.tv.cantos} minutos={filaMin} /><Recorte c={c.tv.frente} /></>}
        {c.camadas.map((k) => <Recorte key={k.id} c={k} respira={k.pessoa && !reduzir} />)}
      </> : <p className="absolute bottom-2 left-2 rounded-full bg-white/85 px-3 py-1 text-xs font-bold">carregando a sala…</p>}
      <div className="absolute inset-0 mix-blend-multiply" style={{ background: climaDaCena(qualidade) }} />
    </div>
  );
}
