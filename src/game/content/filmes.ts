import type { CharId, Emotion, GameState } from "../engine/types";

/**
 * Os dois vídeos do fim da carreira: a vitória na Presidência (sem nenhum desvio) e a prisão pela Polícia Federal (final “imperador”).
 * A imagem é um arquivo por avatar, feito em tools/filmes, sem som nem texto. Narração, trilha e legendas tocam por cima, no tempo de cada cena.
 */
export type FilmeId = "vitoria" | "prisao";
export interface FalaDoFilme { id: string; t: number; quem: CharId; emocao: Emotion; texto: string }
export interface Filme { id: FilmeId; titulo: string; descricao: string; falas: FalaDoFilme[] }

export const FILMES: Record<FilmeId, Filme> = {
  vitoria: {
    id: "vitoria", titulo: "A posse", descricao: "Vídeo: a apuração na televisão, a festa na praça e a posse no palácio.",
    falas: [
      { id: "n1", t: 0.5, quem: "claudio", emocao: "serio", texto: "Boa noite. Com cem por cento das urnas apuradas, o Brasil já tem resultado." },
      { id: "n2", t: 7.2, quem: "claudio", emocao: "feliz", texto: "Venceu a campanha que explicou o como: de onde sai o dinheiro e aonde ele chega." },
      { id: "n3", t: 14.6, quem: "augusto", emocao: "feliz", texto: "A faixa pesa pouco. O que pesa é a fila. Boa sorte, e preste contas." },
      { id: "n4", t: 22.0, quem: "celia", emocao: "feliz", texto: "Parabéns! Agora é trabalhar. Eu continuo de olho, com o caderno na mão." },
    ],
  },
  prisao: {
    id: "prisao", titulo: "A operação", descricao: "Vídeo: a Polícia Federal chega ao palácio, interrompe a coroação e leva quem estava no trono.",
    falas: [
      { id: "n1", t: 0.5, quem: "claudio", emocao: "serio", texto: "Interrompemos a programação. A Polícia Federal acaba de chegar ao palácio." },
      { id: "n2", t: 7.0, quem: "pedro", emocao: "serio", texto: "Bom dia. Consta um mandado em seu nome. A coroa fica, você vem com a gente." },
      { id: "n3", t: 13.4, quem: "toninho", emocao: "preocupado", texto: "Eu? Nem conheço. Só vim entregar a marmita." },
      { id: "n4", t: 17.5, quem: "claudio", emocao: "serio", texto: "Da coroa à viatura, foram doze minutos." },
      { id: "n5", t: 22.0, quem: "guardiao", emocao: "irônico", texto: "A coroa ficou no chão. A conta ficou no livro." },
    ],
  },
};

/** O vídeo que esta partida merece, ou null: só os dois desfechos da última fase têm vídeo. */
export function filmeDoFim(s: GameState): FilmeId | null {
  return s.ending?.id === "presidencia" ? "vitoria" : s.ending?.id === "imperador" ? "prisao" : null;
}
