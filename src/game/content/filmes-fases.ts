import type { Filme } from "./filmes";

/**
 * Os vídeos de cada fase: a posse, quando ela começa, e a festa, quando termina.
 * Na fase 7, no lugar da posse vem o lançamento da candidatura: a posse de verdade é o vídeo da vitória.
 * A festa é a mesma para todo resultado; o que muda é a última fala, já com a foto na parede, que não deixa a conta passar em branco.
 * tools/filmes/trilha.py lê daqui o instante de cada fala: uma por linha, com `id` e `t` no começo.
 */
const posse: Filme["letreiros"] = (s) => [{ de: 7.15, ate: 10.3, rotulo: "Posse", texto: s.player.nome, detalhe: s.scenario.unidade.split(" (")[0]! }];
const candidatura: Filme["letreiros"] = (s) => posse(s).map((l) => ({ ...l, rotulo: "Candidatura" }));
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
  "posse-5": {
    titulo: "A posse na agência federal", descricao: "Vídeo: na diretoria da agência, a caneta é presa por uma corrente a uma bola de ferro. Você assina três vias num traço só, e Cecília vem atrás com um carimbo em cada mão.", dura: 10.3, letreiros: posse,
    falas: [
      { id: "n1", t: 0.5, quem: "cecilia", emocao: "feliz", texto: "São três vias, dois carimbos e um país esperando." },
      { id: "n2", t: 5.85, quem: "pedro", emocao: "irônico", texto: "Qualquer dúvida, é só perguntar. Eu pergunto de volta." },
    ],
  },
  "festa-5": {
    titulo: "A festa da fase 5", descricao: "Vídeo: no almoxarifado nacional, o bolo tem três vias e nota de empenho, e Toninho leva a fatia que falta na empilhadeira. Todo mundo dança, e a foto também sai em três vias.", dura: 15.75, letreiros: festa,
    falas: [
      { id: "n1", t: 0.45, quem: "celia", emocao: "irônico", texto: "Bolo com nota de empenho, e dez por cento a menos." },
      { id: "n2", t: 4.12, quem: "toninho", emocao: "preocupado", texto: "É retenção na fonte." },
      { id: "n3", t: 7.7, quem: "cecilia", emocao: "feliz", texto: "Foto, em três vias!" },
      { id: "n4a", t: 10.8, quem: "cecilia", emocao: "feliz", so: "boa", texto: "Quinta fase concluída, carimbada nas três vias!" },
      { id: "n4b", t: 10.8, quem: "celia", emocao: "serio", so: "desvio", texto: "Pode sorrir. A auditoria também está tirando foto." },
      { id: "n4c", t: 10.8, quem: "cecilia", emocao: "irônico", so: "fraca", texto: "O bolo foi aprovado. Os números voltaram com ressalva." },
    ],
  },
  "posse-6": {
    titulo: "A posse no ministério", descricao: "Vídeo: no gabinete do ministério, uma fila de senhas cai de dentro da pasta da Saúde. Você assina com uma caneta do tamanho de um remo, e a ministra da Fazenda abraça o cofre.", dura: 10.3, letreiros: posse,
    falas: [
      { id: "n1", t: 0.5, quem: "augusto", emocao: "feliz", texto: "A pasta é sua. A fila que vem dentro dela, também." },
      { id: "n2", t: 5.85, quem: "helena", emocao: "irônico", texto: "Parabéns pela pasta. O cofre continua comigo." },
    ],
  },
  "festa-6": {
    titulo: "A festa da fase 6", descricao: "Vídeo: na casa do governo, o bolo chega em cima de um caminhão, e Toninho está com a fatia que falta atrás da cortina. Todo mundo dança, e o deputado Gonçalo entra na frente da foto.", dura: 15.75, letreiros: festa,
    falas: [
      { id: "n1", t: 0.45, quem: "celia", emocao: "irônico", texto: "Esse bolo veio de caminhão. E faltam dez por cento." },
      { id: "n2", t: 4.12, quem: "toninho", emocao: "preocupado", texto: "Foi contingenciado." },
      { id: "n3", t: 7.7, quem: "goncalo", emocao: "feliz", texto: "Foto! A base aliada sai na frente!" },
      { id: "n4a", t: 10.8, quem: "helena", emocao: "feliz", so: "boa", texto: "Sexta fase concluída. Até a Fazenda sorriu!" },
      { id: "n4b", t: 10.8, quem: "celia", emocao: "serio", so: "desvio", texto: "Essa foto vai pro álbum da gente. E pro processo também." },
      { id: "n4c", t: 10.8, quem: "helena", emocao: "irônico", so: "fraca", texto: "A festa coube no orçamento. O resultado, ainda não." },
    ],
  },
  "posse-7": {
    titulo: "O lançamento da candidatura", descricao: "Vídeo: no comitê, Vivian joga fora uma promessa sem fonte. Você assina o compromisso num painel de vidro, e Cláudio Veiga chega com um arquivo cheio de perguntas.", dura: 10.3, letreiros: candidatura,
    falas: [
      { id: "n1", t: 0.5, quem: "vivian", emocao: "feliz", texto: "Candidatura no ar! Promessa sem fonte fica lá fora." },
      { id: "n2", t: 5.85, quem: "claudio", emocao: "serio", texto: "Boa noite. As perguntas já estão prontas." },
    ],
  },
  "festa-7": {
    titulo: "A festa da fase 7", descricao: "Vídeo: na praça, o bolo da carreira tem sete andares, e falta uma fatia em todos: Toninho está com ela dentro de uma urna. Todo mundo dança, e Vivian tira uma selfie com gente de todas as fases.", dura: 15.75, letreiros: festa,
    falas: [
      { id: "n1", t: 0.45, quem: "celia", emocao: "irônico", texto: "Último bolo da carreira. Adivinha quanto falta." },
      { id: "n2", t: 4.12, quem: "toninho", emocao: "preocupado", texto: "É pesquisa de boca… de bolo." },
      { id: "n3", t: 7.7, quem: "vivian", emocao: "feliz", texto: "Última foto da campanha!" },
      { id: "n4a", t: 10.8, quem: "vivian", emocao: "feliz", so: "fraca", texto: "Faltou voto, sobrou bolo. Faz parte." },
      { id: "n4b", t: 10.8, quem: "vivian", emocao: "irônico", so: "eleita", texto: "O voto veio. O resultado ficou devendo." },
    ],
  },
};
