import { AVATARS, CHARACTERS } from "../../content/characters";
import { CONVERSATIONS } from "../../content/conversations";
import type { Emotion } from "../../engine/types";

// Fica fora de retratos.ts de propósito: importa todas as conversas, e a página inicial não pode carregar esse texto.

/** Tudo o que o jogo pede: a lista que a fábrica gera e que o teste confere. */
export function retratosPrecisos(): Record<string, { emo: Emotion[]; fala: Emotion[] }> {
  const r: Record<string, { emo: Set<Emotion>; fala: Set<Emotion> }> = {}, de = (id: string) => (r[id] ??= { emo: new Set(), fala: new Set() });
  for (const id of Object.keys(CHARACTERS)) if (id !== "voce") for (const e of ["neutro", "feliz", "irônico", "irritado"] as const) de(id).emo.add(e);   // página do elenco e cartões
  for (const c of CONVERSATIONS) for (const n of Object.values(c.nodes)) if (n.who !== "voce") { de(n.who).emo.add(n.emo); de(n.who).fala.add(n.emo); }
  for (const a of AVATARS) for (const e of ["neutro", "feliz", "triste"] as const) de(a.id).emo.add(e);
  for (const e of ["neutro", "feliz", "irônico"] as const) de("gestor").emo.add(e);
  return Object.fromEntries(Object.entries(r).map(([id, x]) => [id, { emo: [...x.emo], fala: [...x.fala] }]));
}
