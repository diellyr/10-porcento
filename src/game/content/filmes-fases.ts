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
  "posse-2": {
    titulo: "A posse na prefeitura", descricao: "Vídeo: na prefeitura, a caneta da posse chega numa almofada e é maior do que a mão. Você assina e ergue o termo, e Dona Célia aparece com um caderno mais grosso.", dura: 10.3, letreiros: posse,
    falas: [
      { id: "n1", t: 0.5, quem: "lucia", emocao: "feliz", texto: "A caneta da Secretaria é maior. A verba, nem tanto." },
      { id: "n2", t: 5.85, quem: "celia", emocao: "irônico", texto: "Caneta maior, caderno mais grosso. Trouxe os dois." },
    ],
  },
  "festa-2": {
    titulo: "A festa da fase 2", descricao: "Vídeo: no quintal da UBS, falta uma fatia no bolo, e Toninho está com ela atrás de um jaleco no varal. Todo mundo dança e posa para a foto, e alguém pisca.", dura: 15.75, letreiros: festa,
    falas: [
      { id: "n1", t: 0.45, quem: "celia", emocao: "irônico", texto: "Outro bolo. Outros dez por cento a menos." },
      { id: "n2", t: 4.12, quem: "toninho", emocao: "preocupado", texto: "É a contrapartida do município." },
      { id: "n3", t: 7.7, quem: "edu", emocao: "feliz", texto: "Foto! Quem piscar volta pra fila!" },
      { id: "n4a", t: 10.8, quem: "lucia", emocao: "feliz", so: "boa", texto: "Segunda fase concluída, e a conta bateu!" },
      { id: "n4b", t: 10.8, quem: "celia", emocao: "serio", so: "desvio", texto: "Na foto coube todo mundo. O que sumiu não coube." },
      { id: "n4c", t: 10.8, quem: "rita", emocao: "irônico", so: "fraca", texto: "A festa andou mais rápido que a fila. Dá pra melhorar." },
    ],
  },
  "posse-3": {
    titulo: "A posse no consórcio", descricao: "Vídeo: uma ambulância de brinquedo passa pelas bandeirinhas de três cidades na mesa redonda. Você assina e ergue o termo de posse enquanto ela vai embora.", dura: 10.3, letreiros: posse,
    falas: [
      { id: "n1", t: 0.5, quem: "sonia", emocao: "feliz", texto: "Três prefeitos, uma ambulância e, enfim, alguém pra somar." },
      { id: "n2", t: 5.85, quem: "osvaldo", emocao: "feliz", texto: "Assino embaixo. E empurro a ambulância, se precisar." },
    ],
  },
  "festa-3": {
    titulo: "A festa da fase 3", descricao: "Vídeo: na garagem das ambulâncias, falta uma fatia no bolo, e Toninho está com ela dentro de uma pilha de pneus. Todo mundo dança e posa para a foto.", dura: 15.75, letreiros: festa,
    falas: [
      { id: "n1", t: 0.45, quem: "celia", emocao: "irônico", texto: "Três cidades, um bolo e dez por cento a menos." },
      { id: "n2", t: 4.12, quem: "toninho", emocao: "preocupado", texto: "É o rateio do consórcio." },
      { id: "n3", t: 7.7, quem: "heitor", emocao: "feliz", texto: "Foto rápida! Tenho plantão!" },
      { id: "n4a", t: 10.8, quem: "sonia", emocao: "feliz", so: "boa", texto: "Terceira fase concluída: três cidades e uma conta só!" },
      { id: "n4b", t: 10.8, quem: "celia", emocao: "serio", so: "desvio", texto: "Três cidades na foto, e a mesma conta em aberto." },
      { id: "n4c", t: 10.8, quem: "sonia", emocao: "irônico", so: "fraca", texto: "O bolo chegou. O resto da entrega ficou na estrada." },
    ],
  },
  "posse-4": {
    titulo: "A posse no gabinete estadual", descricao: "Vídeo: no gabinete estadual, a caneta tem base de pedra, como estátua. Você assina o termo, mas a assinatura não cabe no papel e continua pela mesa.", dura: 10.3, letreiros: posse,
    falas: [
      { id: "n1", t: 0.5, quem: "teodoro", emocao: "feliz", texto: "Agora é o estado inteiro. Cuidado pra não assinar a mesa." },
      { id: "n2", t: 5.85, quem: "iara", emocao: "irônico", texto: "O Tribunal de Contas deseja boa sorte. E os recibos." },
    ],
  },
  "festa-4": {
    titulo: "A festa da fase 4", descricao: "Vídeo: no canteiro de obras, o bolo tem forma de prédio e falta uma fatia: Toninho come do alto do andaime, com colher de pedreiro. A dança e a foto são em cima do cimento fresco.", dura: 15.75, letreiros: festa,
    falas: [
      { id: "n1", t: 0.45, quem: "celia", emocao: "irônico", texto: "O bolo cresceu. O sumiço cresceu junto." },
      { id: "n2", t: 4.12, quem: "toninho", emocao: "preocupado", texto: "É a reserva técnica." },
      { id: "n3", t: 7.7, quem: "leandro", emocao: "feliz", texto: "Foto! Cuidado com o cimento fresco!" },
      { id: "n4a", t: 10.8, quem: "leandro", emocao: "feliz", so: "boa", texto: "Quarta fase concluída, com nota de cada tijolo!" },
      { id: "n4b", t: 10.8, quem: "celia", emocao: "serio", so: "desvio", texto: "Foto bonita. O Tribunal de Contas pediu uma cópia." },
      { id: "n4c", t: 10.8, quem: "leandro", emocao: "irônico", so: "fraca", texto: "O bolo ficou pronto no prazo. Já é um começo." },
    ],
  },
};
