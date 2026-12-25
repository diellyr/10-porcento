"use client";
import { useSearchParams } from "next/navigation";
import { Suspense, useMemo } from "react";
import { LEVELS } from "@/game/content/levels";
import { fictionalScenario } from "@/game/content/scenario";
import { apply } from "@/game/engine/rules";
import { worldView } from "@/game/engine/scoring";
import type { GameState, LocationId } from "@/game/engine/types";
import { UpaMap } from "@/game/ui/art/UpaMap";
import { GameScene } from "@/game/ui/GameScene";

/**
 * Galeria do modo 2D: as cenas com os botões do jogo. ?nivel=1 · ?l=sala (uma só) · ?caso=3 · ?mapa=1 · e os números que mudam a sala:
 * qualidade, fila, estoque, equipe, patrimonio, obra=1. Só existe em desenvolvimento (ou com GAME_GALLERY=1).
 */
function G() {
  const sp = useSearchParams(), num = (k: string, d: number) => Number(sp.get(k) ?? d), nivel = num("nivel", 1), L = LEVELS[nivel]!, so = sp.get("l");
  const s = useMemo(() => {
    const r = apply(null, "g", { type: "start", playerName: "Teste", avatar: "av1", scenario: fictionalScenario("2026-01-01T00:00:00.000Z"), seed: 7, gameId: "cenarios" }).state, n = (k: string, d: number) => Number(sp.get(k) ?? d);
    return { ...r, nivel, caso: n("caso", L.primeiro), pub: { ...r.pub, qualidade: n("qualidade", 85), acesso: n("qualidade", 85), filaMin: n("fila", 30), estoqueDias: n("estoque", 20), equipe: n("equipe", 70) }, personal: { ...r.personal, patrimonio: n("patrimonio", 0) }, decisions: sp.get("obra") ? [{ id: "d5", optionId: "corrigir-cronograma" }] : [] } as unknown as GameState;
  }, [sp, nivel, L]);
  if (sp.get("mapa")) return <div className="mx-auto max-w-[1000px] p-4" id="mapa"><UpaMap atual={(so as LocationId) ?? L.inicial} nivel={nivel} locais={L.locais} obraConcluida={worldView({ ...s, caso: 7 }).obraConcluida} nome={s.scenario.unidade} onSelect={() => undefined} pins={Object.fromEntries(L.locais.map((l, i) => [l, { novo: i % 4, objetivo: l === (sp.get("alvo") ?? L.locais[1]) }]))} /></div>;
  return <div className="space-y-4 p-4">{L.locais.filter((l) => !so || so === l).map((l: LocationId) => <div key={l} id={`cena-${l}`} className="mx-auto max-w-[1280px]"><GameScene s={{ ...s, location: l }} onPick={() => undefined} reduzir /></div>)}</div>;
}
export default function Page() { return <Suspense><G /></Suspense>; }
