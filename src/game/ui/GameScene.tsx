"use client";
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { CONV_BY_ID } from "../content/conversations";
import { LOCATIONS, type HotspotLayout } from "../content/locations";
import { worldView } from "../engine/scoring";
import type { CharId, GameState, LocationId } from "../engine/types";
import { Cena } from "./art/Cena";
import { CENAS, arquivoDaCena, montarCena, salaDaCena, type Ponto } from "./art/cena";
import { BotaoDaCena } from "./BotaoDaCena";
import { caixaDe, encaixar, type Botao, type Caixa } from "./three/placas";

export interface ActiveHotspot { h: HotspotLayout; ref: string; rotulo: string; estado: "novo" | "visto" | "porta" | "mesa" | "pessoa" | "pessoa-feita" }

export function activeHotspots(s: GameState): ActiveHotspot[] {
  const out: ActiveHotspot[] = [];
  for (const h of LOCATIONS[s.location].hotspots) {
    const e = h.entradas.find((x) => x.casos.includes(s.caso));
    if (!e) continue;
    let estado: ActiveHotspot["estado"];
    if (h.kind === "porta") estado = "porta";
    else if (h.kind === "mesa") estado = "mesa";
    else if (h.kind === "pessoa") estado = s.talked[e.ref] ? "pessoa-feita" : "pessoa";
    else estado = s.clues[e.ref] ? "visto" : "novo";
    out.push({ h, ref: e.ref, rotulo: e.rotulo, estado });
  }
  return out;
}

export function presentPeople(s: GameState): Record<string, CharId> {
  const out: Record<string, CharId> = {};
  for (const a of activeHotspots(s)) if (a.h.kind === "pessoa") { const c = CONV_BY_ID[a.ref]; if (c) out[a.h.id] = c.who; }
  return out;
}

/**
 * Lugar de cada botão sobre a foto, em pixels: o de quem fala fica sobre a cabeça; os de objetos e as placas das portas dão
 * espaço, sem cobrir o rosto de ninguém (a mesma arrumação da cena 3D).
 */
export function arrumarBotoes(hs: readonly ActiveHotspot[], cena: Pick<ReturnType<typeof montarCena>, "marcas" | "rostos">, tamanho: (id: string) => { w: number; h: number }, larg: number, alt: number): Record<string, Ponto> {
  const px = ([x, y]: Ponto): Ponto => [(x / 100) * larg, (y / 100) * alt], ordem = { pessoa: 0, pista: 1, mesa: 1, porta: 2 }, out: Record<string, Ponto> = {};
  const ocupado: Caixa[] = cena.rostos.map(([cx, topo, queixo]) => { const [x, y0] = px([cx, topo]), y1 = (queixo / 100) * alt, meia = (y1 - y0) * 0.55; return { x0: x - meia, y0, x1: x + meia, y1 }; });
  for (const { h } of [...hs].sort((a, b) => ordem[a.h.kind] - ordem[b.h.kind])) {
    const m = cena.marcas[h.id]; if (!m) continue; const [x, y] = px(m), b: Botao = { x, y, ...tamanho(h.id) }, q = encaixar(b, ocupado, larg, alt); ocupado.push(caixaDe({ ...b, ...q })); out[h.id] = [q.x, q.y];
  }
  return out;
}

/** Cena do modo 2D: a sala fotografada, com botões para toque, clique e teclado. Em telas estreitas ela rola para os lados. */
export function GameScene({ s, onPick, reduzir }: { s: GameState; onPick: (a: ActiveHotspot) => void; reduzir: boolean }) {
  const rolo = useRef<HTMLDivElement>(null), quadro = useRef<HTMLDivElement>(null), botoes = useRef(new Map<string, HTMLButtonElement>());
  const world = useMemo(() => worldView(s), [s]), hs = useMemo(() => activeHotspots(s), [s]), pessoas = useMemo(() => presentPeople(s), [s]);
  const cena = useMemo(() => montarCena(s.location, world, pessoas), [s.location, world, pessoas]), [lugar, setLugar] = useState<Record<string, Ponto>>({});

  useLayoutEffect(() => {
    const el = quadro.current!; let vivo = true;
    const arrumar = () => { if (vivo && el.clientWidth) setLugar(arrumarBotoes(hs, cena, (id) => ({ w: botoes.current.get(id)?.offsetWidth ?? 44, h: botoes.current.get(id)?.offsetHeight ?? 44 }), el.clientWidth, el.clientHeight)); };
    arrumar(); const ro = new ResizeObserver(arrumar); ro.observe(el); void document.fonts?.ready.then(arrumar);   // a letra definitiva muda a largura das placas
    return () => { vivo = false; ro.disconnect(); };
  }, [cena, hs]);
  // no celular, começa pelo meio da sala
  useEffect(() => { const r = rolo.current; if (r) r.scrollLeft = (r.scrollWidth - r.clientWidth) / 2; }, [s.location]);
  // as salas para onde as portas levam vêm antes, para a troca ser imediata
  const vizinhas = hs.filter((a) => a.estado === "porta").map((a) => a.ref).join();
  useEffect(() => {
    if ((navigator as Navigator & { connection?: { saveData?: boolean } }).connection?.saveData) return;
    const t = setTimeout(() => { for (const l of vizinhas.split(",").filter(Boolean)) { const n = salaDaCena(l as LocationId, world.obraConcluida), f = CENAS.salas[n]; if (f) new Image().src = arquivoDaCena(n, f.v); } }, 1200); return () => clearTimeout(t);
  }, [vizinhas, world.obraConcluida]);

  return (
    <div ref={rolo} className="relative overflow-x-auto overflow-y-hidden rounded-[14px] [scrollbar-width:thin]" tabIndex={-1}>
      <div ref={quadro} className="relative aspect-video w-full min-w-[760px] select-none overflow-hidden" key={s.location}>
        <div className={reduzir ? "absolute inset-0" : "g-surge absolute inset-0"}><Cena location={s.location} world={world} pessoas={pessoas} filaMin={s.pub.filaMin} qualidade={s.pub.qualidade} reduzir={reduzir} /></div>
        {hs.map((a) => { const p = lugar[a.h.id]; return (
          <BotaoDaCena key={a.h.id} a={a} onPick={onPick} pulsa={!reduzir} guardar={(n) => { if (n) botoes.current.set(a.h.id, n); else botoes.current.delete(a.h.id); }} style={p ? { transform: `translate(${p[0]}px, ${p[1]}px) translate(-50%, -50%)` } : { visibility: "hidden" }} />
        ); })}
      </div>
    </div>
  );
}
