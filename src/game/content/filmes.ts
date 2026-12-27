import { brlShort } from "../engine/money";
import type { CharId, Emotion, GameState } from "../engine/types";
import arquivos from "./filmes.json";
import { FILMES_DAS_FASES } from "./filmes-fases";

/**
 * Os vídeos do jogo. Aqui, os dois do fim da carreira: a vitória na Presidência (sem nenhum desvio) e a prisão pela Polícia Federal (final “imperador”).
 * A posse e a festa de cada fase estão em filmes-fases.ts.
 * A imagem é um arquivo por avatar, feito em tools/filmes, sem som nem texto. Narração, trilha, legendas e letreiros entram por cima, no tempo de cada cena.
 */
export type FilmeId = "vitoria" | "prisao" | `posse-${number}` | `festa-${number}`;
/** Como a fase terminou, para a fala que muda: com reconhecimento, com desvio registrado ou sem chegar ao mínimo (na última: `eleita` quando ganhou a eleição e mesmo assim ficou abaixo). */
export type Desfecho = "boa" | "desvio" | "fraca" | "eleita";
/** `so`: a fala só entra nesse desfecho. */
export interface FalaDoFilme { id: string; t: number; quem: CharId; emocao: Emotion; texto: string; so?: Desfecho }
/** Faixa de texto sobre a imagem, como a de um telejornal. Os números da partida ficam aqui: as falas são gravadas e não mudam. */
export interface Letreiro { de: number; ate: number; rotulo: string; texto: string; detalhe?: string }
export interface Filme { id: FilmeId; titulo: string; descricao: string; dura: number; falas: FalaDoFilme[]; letreiros: (s: GameState) => Letreiro[] }

const FINAIS: Record<string, Filme> = {
  vitoria: {
    id: "vitoria", titulo: "A posse", descricao: "Vídeo: a apuração na televisão, a festa na praça e a posse no palácio.", dura: 28.6,
    falas: [
      { id: "n1", t: 0.5, quem: "claudio", emocao: "serio", texto: "Boa noite. Com cem por cento das urnas apuradas, o Brasil já tem resultado." },
      { id: "n2", t: 7.2, quem: "claudio", emocao: "feliz", texto: "Venceu a campanha que explicou o como: de onde sai o dinheiro e aonde ele chega." },
      { id: "n3", t: 14.6, quem: "augusto", emocao: "feliz", texto: "A faixa pesa pouco. O que pesa é a fila. Boa sorte, e preste contas." },
      { id: "n4", t: 22.0, quem: "celia", emocao: "feliz", texto: "Parabéns! Agora é trabalhar. Eu continuo de olho, com o caderno na mão." },
    ],
    letreiros: (s) => [
      { de: 7.6, ate: 13.9, rotulo: "Eleição presidencial", texto: `${s.player.nome} venceu a eleição`, ...(s.eleicao ? { detalhe: `${s.eleicao.pct.toFixed(1).replace(".", ",")}% dos votos` } : {}) },
      { de: 14.9, ate: 20.9, rotulo: "Palácio presidencial", texto: `Posse de ${s.player.nome}` },
      { de: 25.0, ate: 28.6, rotulo: "Presidência da República", texto: s.player.nome, detalhe: "Nenhum desvio registrado na carreira" },
    ],
  },
  prisao: {
    id: "prisao", titulo: "A operação", descricao: "Vídeo: a Polícia Federal chega ao palácio, interrompe a coroação e leva quem estava no trono.", dura: 27.0,
    falas: [
      { id: "n1", t: 0.5, quem: "claudio", emocao: "serio", texto: "Interrompemos a programação. A Polícia Federal acaba de chegar ao palácio." },
      { id: "n2", t: 7.55, quem: "pedro", emocao: "serio", texto: "Bom dia. Consta um mandado em seu nome. A coroa fica, você vem com a gente." },
      { id: "n3", t: 13.6, quem: "toninho", emocao: "preocupado", texto: "Eu? Nem conheço. Só vim entregar a marmita." },
      { id: "n4", t: 17.5, quem: "claudio", emocao: "serio", texto: "Da coroa à viatura, foram doze minutos." },
      { id: "n5", t: 22.0, quem: "guardiao", emocao: "irônico", texto: "A coroa ficou no chão. A conta ficou no livro." },
    ],
    letreiros: (s) => [
      { de: 0.9, ate: 6.5, rotulo: "Plantão", texto: "Polícia Federal chega ao palácio" },
      { de: 17.6, ate: 21.8, rotulo: "Plantão", texto: `${s.player.nome}: do trono para a viatura`, detalhe: `Desvios registrados: ${brlShort(s.personal.desviado)}` },
      { de: 23.4, ate: 27.0, rotulo: "Livro de contas", texto: `Desvios: ${brlShort(s.personal.desviado)}`, ...(s.ending?.bensPerdidos ? { detalhe: `Bens perdidos: ${brlShort(s.ending.bensPerdidos)}` } : {}) },
    ],
  },
};

export const FILMES = { ...FINAIS, ...Object.fromEntries(Object.entries(FILMES_DAS_FASES).map(([id, f]) => [id, { id: id as FilmeId, ...f }])) } as Record<FilmeId, Filme>;
export const filmeDe = (id: FilmeId): Filme => FILMES[id]!;

export const desfechoDaFase = (s: GameState): Desfecho => (s.ending?.id === "reconhecimento" || s.ending?.id === "presidencia" ? "boa" : s.ending?.id === "responsabilizacao" || s.ending?.id === "imperador" ? "desvio" : s.nivel === 7 && s.eleicao?.venceu ? "eleita" : "fraca");
/** As falas desta partida, na ordem. */
export const falasDoFilme = (id: FilmeId, s: GameState) => { const d = desfechoDaFase(s); return filmeDe(id).falas.filter((x) => !x.so || x.so === d); };

/** `filmes.json` é escrito por tools/filmes/montar.py: versão e tamanho de cada arquivo de public/jogo/filmes. */
const A = arquivos as unknown as Record<FilmeId, Record<string, [versao: string, bytes: number]>>;
export type Formato = "webm" | "mp4";
export function arquivoDoFilme(id: FilmeId, nome: string): { url: string; bytes: number } | null {
  const a = A[id]?.[nome]; return a ? { url: `/jogo/filmes/${id}/${nome}?v=${a[0]}`, bytes: a[1] } : null;
}
/** O vídeo da fase, se ela já tem um. */
const daFase = (id: FilmeId): FilmeId | null => (FILMES[id] && A[id]?.["av1.mp4"] ? id : null);
/** Quando a fase começa: a posse. */
export const filmeDoComeco = (nivel: number) => daFase(`posse-${nivel}`);
/** O vídeo que esta partida merece, ou null: os dois desfechos da última fase têm vídeo próprio; toda fase terminada tem festa. */
export function filmeDoFim(s: GameState): FilmeId | null {
  return s.ending?.id === "presidencia" ? "vitoria" : s.ending?.id === "imperador" ? "prisao" : s.phase === "encerrada" && s.ending ? daFase(`festa-${s.nivel}`) : null;
}
/** O vídeo com o personagem que a pessoa escolheu. A reserva em WebM só existe com o primeiro avatar. */
export const videoDoFilme = (id: FilmeId, avatar: string, formato: Formato) => arquivoDoFilme(id, `${avatar}.${formato}`) ?? arquivoDoFilme(id, `av1.${formato}`);
