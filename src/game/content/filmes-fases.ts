import type { Filme } from "./filmes";

/**
 * Os vídeos de cada fase: a posse, quando ela começa, e a festa, quando termina.
 * A festa é a mesma para todo resultado; o que muda é a última fala, já com a foto na parede, que não deixa a conta passar em branco.
 * tools/filmes/trilha.py lê daqui o instante de cada fala: uma por linha, com `id` e `t` no começo.
 */
const posse: Filme["letreiros"] = (s) => [{ de: 7.15, ate: 10.3, rotulo: "Posse", texto: s.player.nome, detalhe: s.scenario.unidade.split(" (")[0]! }];
const festa: Filme["letreiros"] = (s) => [{ de: 10.8, ate: 15.75, rotulo: `Fim da fase ${s.nivel}`, texto: `${s.player.nome} e equipe`, ...(s.ending ? { detalhe: s.ending.titulo } : {}) }];

export const FILMES_DAS_FASES: Record<string, Omit<Filme, "id">> = {
  "posse-1": {
    titulo: "A posse na UPA", descricao: "Vídeo: a equipe da UPA aplaude, você assina o termo de posse e ergue o documento, com chuva de papel picado.", dura: 10.3, letreiros: posse,
    falas: [
      { id: "n1", t: 0.5, quem: "joana", emocao: "feliz", texto: "Atenção, senha número um: posse da nova gestão da UPA!" },
      { id: "n2", t: 5.85, quem: "celia", emocao: "feliz", texto: "Assinou, assumiu. Daqui pra frente, eu anoto tudo." },
    ],
  },
  "festa-1": {
    titulo: "A festa da fase 1", descricao: "Vídeo: no pátio da UPA, falta uma fatia no bolo e Toninho está com ela na mão. Todo mundo dança e posa para a foto.", dura: 15.75, letreiros: festa,
    falas: [
      { id: "n1", t: 0.45, quem: "celia", emocao: "irônico", texto: "Falta um pedaço no bolo. Exatos dez por cento." },
      { id: "n2", t: 4.12, quem: "toninho", emocao: "preocupado", texto: "É a taxa de degustação." },
      { id: "n3", t: 7.7, quem: "joana", emocao: "feliz", texto: "Olha a foto! Todo mundo junto!" },
      { id: "n4a", t: 10.8, quem: "joana", emocao: "feliz", so: "boa", texto: "Primeira fase concluída, com a conta fechada!" },
      { id: "n4b", t: 10.8, quem: "celia", emocao: "serio", so: "desvio", texto: "A foto ficou ótima. A conta do que sumiu continua aberta." },
      { id: "n4c", t: 10.8, quem: "joana", emocao: "irônico", so: "fraca", texto: "O bolo saiu melhor que os números. Na próxima a gente acerta." },
    ],
  },
};
