"use client";
import { Suspense, useMemo, useState } from "react";
import { useSearchParams } from "next/navigation";
import { fictionalScenario } from "@/game/content/scenario";
import { apply } from "@/game/engine/rules";
import type { LocationId } from "@/game/engine/types";
import { activeHotspots } from "@/game/ui/GameScene";
import { World3D, type Modo } from "@/game/ui/three/World3D";

function G() {
  const sp = useSearchParams();
  const [modo, setModo] = useState<Modo>((sp.get("modo") as Modo) || "mapa");
  const [loc, setLoc] = useState<LocationId>((sp.get("l") as LocationId) || (sp.get("nivel") === "2" ? "secretaria" : "recepcao"));
  const nivel = Number(sp.get("nivel") ?? 1);
  const caso = Number(sp.get("caso") ?? (nivel === 2 ? 11 : 1));
  const s = useMemo(() => {
    const r = apply(null, "g-start", { type: "start", playerName: "Teste", avatar: "av1", scenario: fictionalScenario("2026-01-01T00:00:00.000Z"), seed: 7, gameId: "galeria-mundo3d" });
    const pat = sp.get("patrimonio"); // galeria: simula o patrimônio fictício para ver a ostentação
    const fila = sp.get("fila"), qualidade = sp.get("qualidade"); // galeria: simula a UPA depois das melhorias (espera em minutos, qualidade 0–100)
    const pub = { ...r.state.pub, ...(fila ? { filaMin: Number(fila) } : {}), ...(qualidade ? { qualidade: Number(qualidade), estoqueDias: Number(sp.get("estoque") ?? 21) } : {}) };
    if (sp.get("equipe")) pub.equipe = Number(sp.get("equipe"));
    return { ...r.state, pub, nivel, location: loc, caso, ...(pat ? { personal: { ...r.state.personal, patrimonio: Number(pat) } } : {}), ...(sp.get("obra") ? { decisions: [{ id: "d5", optionId: "corrigir-cronograma" }] } : {}) } as typeof r.state;   // obra=1 (e caso > 6): sala de observação entregue
  }, [loc, caso, nivel, sp]);
  const hs = activeHotspots(s);
  const pins = Object.fromEntries((["recepcao", "farmacia", "enfermagem", "administracao", "cofre", "patio", "secretaria", "planejamento", "prefeitura", "camara", "ubs"] as LocationId[]).map((k, i) => [k, { novo: i % 3, objetivo: k === "farmacia" }])) as Record<LocationId, { novo: number; objetivo: boolean }>;
  return <div className="mx-auto max-w-[1200px] p-3"><World3D s={s} hs={hs} q={(sp.get("q") as "alta" | "media" | "baixa") || "alta"} modo={modo} foco={sp.get("foco")} pins={pins} onPick={() => undefined} onGoRoom={(l) => { setLoc(l); setModo("sala"); }} onModo={setModo} reduzir={sp.get("reduzir") === "1"} fixarEfeitos={sp.get("efeitos") === "fixos"} onFail={() => undefined} /></div>;
}
export default function Page() { return <Suspense><G /></Suspense>; }
