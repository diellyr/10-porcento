import { registrar } from "@/lib/observar";
import type { Action, GameState } from "../engine/types";

/** Marcos da campanha para a contagem anônima do site (nomes em `lib/observability`). O motor de regras não sabe que isto existe. */
export function marco(a: Action, antes: GameState | null, depois: GameState): string | null {
  if (a.type === "start") return "partida";
  if (depois.phase === "encerrada" && antes?.phase !== "encerrada") return `fase-${depois.nivel}`;
  if (a.type === "decide" && depois.nivel === 1 && depois.decisions.length === 1) return "decisao-1";
  return null;
}

export function registrarMarco(a: Action, antes: GameState | null, depois: GameState) {
  const m = marco(a, antes, depois);
  if (m) registrar(m === "partida" ? "form_submit" : "etapa", m); // começar uma partida é a conversão do site
}
