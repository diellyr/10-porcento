import type { Emotion } from "../../engine/types";
import FICHAS from "./retratos.json";

/**
 * Retratos do elenco: imagens geradas a partir dos mesmos modelos 3D das conversas (tools/blender/retratos.mjs).
 * Valem para os cartões, o mapa 2D e para quem joga sem WebGL. Onde não houver imagem, o jogo usa o desenho vetorial.
 */
export interface FichaRetrato { /** muda quando as imagens mudam (evita cache antigo) */ v: string; emo: string[]; /** emoções que também têm o quadro de boca aberta */ fala: string[] }
export const RETRATOS = FICHAS as Readonly<Record<string, FichaRetrato | undefined>>;

/** Nome do arquivo sem acento. */
export const nomeEmocao = (e: Emotion) => (e === "irônico" ? "ironico" : e);
export const caminhoRetrato = (id: string, e: Emotion, fala = false) => `/jogo/retratos/${id}-${nomeEmocao(e)}${fala ? "-fala" : ""}.webp`;

export function retratoDe(id: string | undefined, e: Emotion): { imagem: string; fala: string | null } | null {
  const f = id ? RETRATOS[id] : undefined; if (!f) return null;
  const emo: Emotion = f.emo.includes(nomeEmocao(e)) ? e : "neutro"; if (!f.emo.includes(nomeEmocao(emo))) return null;
  return { imagem: `${caminhoRetrato(id!, emo)}?v=${f.v}`, fala: f.fala.includes(nomeEmocao(emo)) ? `${caminhoRetrato(id!, emo, true)}?v=${f.v}` : null };
}
