import { CONVERSATIONS } from "../content/conversations";
import type { Ctx } from "../content/types";
import type { CharId, Emotion } from "../engine/types";

/** Uma fala do jogo com o texto que aparece na legenda. */
export interface Fala { id: string; quem: CharId; emocao: Emotion; texto: string }

/** Fala do botão "Testar voz", nas Configurações. */
export const FALA_DE_TESTE: Fala = { id: "teste", quem: "joana", emocao: "serio", texto: "Teste de voz: a Upa recebeu cento e trinta mil reais para o estoque." };

const contas = (desviado: number) => ({ state: { personal: { desviado } } }) as unknown as Ctx;
/** Falas que mudam conforme a partida: cada versão tem a sua gravação, `<conversa>.<nó>.<versão>`. */
const VERSOES: Record<string, Record<string, Ctx>> = { "guardiao-final.g2": { limpo: contas(0), desvio: contas(1) } };

/** Todas as falas dos personagens, na ordem das conversas. É a lista que os gravadores e os testes usam. */
export function falasDoJogo(): Fala[] {
  const falas = CONVERSATIONS.flatMap((c) => Object.entries(c.nodes).flatMap(([no, n]): Fala[] => {
    if (n.who === "voce") return [];
    const id = `${c.id}.${no}`, base = { quem: n.who, emocao: n.emo }, t = n.text;
    if (typeof t === "string") return [{ id, ...base, texto: t }];
    const versoes = VERSOES[id]; if (!versoes) throw new Error(`Fala calculada na hora sem versões gravadas: ${id}`);
    return Object.entries(versoes).map(([v, ctx]) => ({ id: `${id}.${v}`, ...base, texto: t(ctx) }));
  }));
  return [...falas, FALA_DE_TESTE];
}
