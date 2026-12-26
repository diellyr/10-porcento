import { LIMIARES } from "../engine/endings";
import { brlShort } from "../engine/money";
import type { CharId, Emotion, GameState } from "../engine/types";
import { levelOf, nivelDe } from "./levels";
import type { ConvNode, ConversationDef } from "./types";

/**
 * Conversas de encerramento das sete fases.
 * As frases são fixas de propósito: cada uma tem a sua gravação (`fim.<nome>`). O que muda de uma partida para outra (nome, números)
 * vai em `dados`, as etiquetas mostradas no cartão da fala. Pôr um número dentro da frase traz de volta a voz do navegador.
 */
export const FALAS_DO_FIM = {
  /* reconhecimento */
  upa1: ["celia", "feliz", "Voltei à Upa só para ver. Contei a fila no relógio e anotei tudo no meu caderno. Pode conferir."],
  upa2: ["celia", "feliz", "A Rosângela e o Davi conseguiram a bombinha no mesmo dia. Ele dormiu a noite inteira, pela primeira vez em meses."],
  upa3: ["celia", "serio", "A Joana me mostrou a equipe preparada e um estoque que sabe o que falta antes de acabar. Isso não depende de você estar aqui."],
  upa4: ["celia", "feliz", "Sua passagem pela administração terminou. O serviço que você ajudou a melhorar continua."],
  upa5: ["celia", "irônico", "A Secretaria quer conversar com você sobre um cargo maior. Providencie água."],
  sec1: ["lucia", "feliz", "Trouxe por escrito a espera por consulta com especialista. A população já viu o número, e a Câmara também."],
  sec2: ["lucia", "serio", "Você decidiu com dados, pediu o dinheiro pelo caminho legal e prestou contas sem esconder falhas. É raro e é o que sustenta uma gestão."],
  sec3: ["celia", "feliz", "Eu estava na primeira fila da audiência. Saí com o caderno cheio — e com menos desconfiança."],
  sec4: ["lucia", "irônico", "Há cargos regionais e estaduais de olho em quem consegue isso com a casa em ordem. Providencie água."],
  con1: ["sonia", "feliz", "Balanço do ciclo, lido em voz alta: qualidade, acesso e confiança, um por um. Decisões com dados, registro e prestação de contas."],
  con2: ["sonia", "irônico", "A Secretaria Estadual de Saúde perguntou por você. Providencie água."],
  est1: ["iara", "feliz", "Perguntei quem decidiu, com base em quê e quanto custou. As três respostas vieram por escrito."],
  est2: ["iara", "irônico", "Há um convite para dirigir um órgão federal. Providencie água."],
  fed1: ["pedro", "feliz", "Consta nos autos: o que foi prometido, o que foi pago e o que chegou. Desta vez, os três combinam."],
  fed2: ["pedro", "irônico", "Consta também um convite para o Ministério da Saúde. Providencie água."],
  min1: ["augusto", "feliz", "Já ouvi todas as desculpas desta casa. De você, ouvi números, com fonte e prestação de contas."],
  min2: ["augusto", "irônico", "O próximo passo é disputar a Presidência da República. Providencie água."],
  /* presidência */
  pre1: ["celia", "feliz", "Quarenta anos de conselho de saúde e nunca tinha visto isto: uma gestão que mostra o que deu certo e o que não deu."],
  pre2: ["augusto", "serio", "O mandato foi cumprido com prioridade, fonte de recursos e prestação de contas. Nenhuma decisão boa apagou o que veio antes — e nenhuma falha foi escondida."],
  pre3: ["bento", "feliz", "O Caderno de Gestão tem agora um capítulo por nível. A pergunta que fica: qual dessas ideias você levaria para a vida real?"],
  /* imperador */
  imp1: ["estevao", "feliz", "Vossa Majestade! A coroa é pesada, mas o recibo é leve — de um lado só."],
  imp2: ["ana", "serio", "Interrompo a cerimônia. Os desvios estão todos no arquivo, cada um com data, valor e identificador."],
  imp3: ["guardiao", "irônico", "O livro não esquece. Os amigos, sim — desapareceram junto com o saldo."],
  imp4: ["ana", "neutro", "A coroação aparente termina aqui: responsabilização, perda do cargo e de bens. É uma regra da ficção, informada desde o início — não uma previsão sobre casos reais."],
  imp5: ["ana", "neutro", "A coroação aparente termina aqui: responsabilização e perda do cargo. É uma regra da ficção, informada desde o início — não uma previsão sobre casos reais."],
  /* responsabilização, níveis 1 e 2 */
  aud1: ["ana", "neutro", "A auditoria consolidou os registros do ciclo. Cada decisão está no arquivo, com valor, data e identificador."],
  aud2: ["ana", "serio", "Houve valores retirados da execução, e os serviços pagaram a conta: aparece na qualidade e aparece no acesso."],
  aud3: ["guardiao", "irônico", "O livro não esquece. E os amigos repentinos, curiosamente, desapareceram junto com o saldo."],
  aud4: ["ana", "neutro", "Houve investigação, oportunidade de defesa e julgamento fictício. O desfecho desta campanha, informado desde o início, é a responsabilização: perda do cargo e de bens."],
  aud5: ["ana", "neutro", "Houve investigação, oportunidade de defesa e julgamento fictício. O desfecho desta campanha, informado desde o início, é a responsabilização: perda do cargo."],
  aud6: ["ana", "neutro", "A restituição foi registrada como novo evento. Ela não apaga os desvios, mas altera o epílogo: a apuração reconheceu a colaboração."],
  aud7: ["ana", "neutro", "Nenhuma restituição foi registrada. Ela teria alterado o epílogo, sem apagar os desvios."],
  aud8: ["ana", "serio", "Isto é uma regra da ficção, não uma previsão sobre casos reais. Você pode rever cada decisão e jogar de novo com outro caminho."],
  /* responsabilização, níveis 3 a 6 */
  res1: ["ana", "neutro", "Auditoria do ciclo concluída: houve valores retirados da execução, e os serviços pagaram a conta."],
  res2: ["ana", "serio", "Há quem queira ver você num cargo maior, por conexões — mas o arquivo vai junto, e a responsabilização só foi adiada."],
  res3: ["ana", "serio", "O desfecho desta campanha, informado desde o início, é a responsabilização. Você pode rever cada decisão e jogar de novo com outro caminho."],
  /* gestão insuficiente */
  ins1: ["bento", "neutro", "Você não desviou nada — isso conta. Mas os resultados ficaram abaixo do mínimo da campanha."],
  ins2: ["bento", "feliz", "Gestão insuficiente não é crime: é um convite para revisar. Abra o Caderno, veja onde o conceito foi aprendido mas não aplicado, e tente de novo."],
  ins3: ["bento", "neutro", "E lembre: gastar mais pode ser o certo, desde que haja prova da necessidade."],
  eleicao: ["bento", "neutro", "Na eleição simulada, faltaram votos para chegar à metade. Ajuste a estratégia e dispute de novo."],
  confianca: ["bento", "neutro", "O que mais pesou foi a confiança das pessoas, abaixo do mínimo. Mostre as contas, inclusive as ruins."],
  acesso: ["bento", "neutro", "O que mais pesou foi o acesso, abaixo do mínimo: o serviço existe, mas ainda não chega a todos que precisam."],
  qualidade: ["bento", "neutro", "O que mais pesou foi a qualidade, abaixo do mínimo: o atendimento acontece, mas nem sempre resolve."],
  legado: ["bento", "neutro", "O que mais pesou foi o legado, abaixo do mínimo: o que melhorou ainda não se sustenta depois que você sair."],
  /* má administração com a passagem livre: o Toninho traz a nomeação */
  ton1: ["toninho", "irônico", "Responsabilização é do cargo antigo, chefe. No novo, a posse é amanhã. Só aviso uma coisa: o arquivo vai junto na mudança."],
  ton2: ["toninho", "irônico", "Resultado abaixo do mínimo? Deixa comigo, chefe. Abriu vaga num cargo maior e ninguém lá pediu para ver o relatório. É a famosa queda para cima."],
} as const satisfies Record<string, readonly [CharId, Emotion, string]>;

export type FalaDoFim = keyof typeof FALAS_DO_FIM;
type Dados = NonNullable<ConvNode["dados"]>;

/** Indicadores abaixo do mínimo, do que mais faltou para o que menos faltou. */
function abaixoDoMinimo(s: GameState): Array<{ fala: FalaDoFim; dado: Dados[number] }> {
  const m = (fala: FalaDoFim, nome: string, valor: number, minimo: number) => ({ fala, falta: (minimo - valor) / minimo, dado: [nome, `${valor.toFixed(0)} (mínimo ${minimo})`] as Dados[number] });
  const medidas = [
    m("confianca", "Confiança", s.attrs.confianca, LIMIARES.confianca), m("acesso", "Acesso", s.pub.acesso, LIMIARES.acesso),
    m("qualidade", "Qualidade", s.pub.qualidade, LIMIARES.qualidade), m("legado", "Legado", s.ending!.legado, LIMIARES.legado),
  ].filter((x) => x.falta > 0).sort((a, b) => b.falta - a.falta);
  const el = s.eleicao, perdeu = nivelDe(s) >= 7 && el && !el.venceu;
  return [...(perdeu ? [{ fala: "eleicao" as const, dado: ["Votos", `${el.pct.toFixed(1).replace(".", ",")}% (precisava de 50%)`] as Dados[number] }] : []), ...medidas];
}

/** Falas do encerramento desta partida, na ordem, com os números que cada uma mostra. `livre`: seguiu de fase sem cumprir os critérios. */
export function rotaDoFim(s: GameState, livre: boolean): Array<[FalaDoFim, Dados?]> {
  const e = s.ending!, L = levelOf(s), nv = nivelDe(s), f = L.rotulos.fila;
  const quem: Dados = [["Gestão de", s.player.nome]];
  const fila: Dados = [[`${f.nome} no começo`, `${Math.round(L.inicio.filaMin)}${f.un}`], [`${f.nome} hoje`, `${Math.round(s.pub.filaMin)}${f.un}`]];
  const tres: Dados = [["Qualidade", `${Math.round(s.pub.qualidade)}`], ["Acesso", `${Math.round(s.pub.acesso)}`], ["Confiança", `${Math.round(s.attrs.confianca)}`]];
  const desvios: Dados = [["Desvios registrados", `${s.decisions.filter((d) => d.deliberado).length}`], ["Total (simulado)", brlShort(s.personal.desviado)]];
  const bens: Dados = e.bensPerdidos > 0 ? [["Bens perdidos (simulado)", brlShort(e.bensPerdidos)]] : [];
  switch (e.id) {
    case "presidencia": return [["pre1", [...quem, ...fila]], ["pre2", tres], ["pre3"]];
    case "imperador": return [["imp1", quem], ["imp2", desvios], ["imp3"], bens.length ? ["imp4", bens] : ["imp5"]];
    case "reconhecimento":
      if (nv === 1) return [["upa1", [...quem, ...fila]], ["upa2"], ["upa3"], ["upa4"], ...(e.promocao.elegivel || livre ? [["upa5"] as [FalaDoFim]] : [])];
      if (nv === 2) return [["sec1", [...quem, ...fila]], ["sec2", tres], ["sec3"], ["sec4"]];
      return (({ 3: [["con1", [...quem, ...tres]], ["con2"]], 4: [["est1", [...quem, ...tres]], ["est2"]], 5: [["fed1", [...quem, ...tres]], ["fed2"]] } as Record<number, Array<[FalaDoFim, Dados?]>>)[nv]) ?? [["min1", [...quem, ...tres]], ["min2"]];
    case "responsabilizacao": {
      const fim: Array<[FalaDoFim, Dados?]> = livre ? [["ton1"]] : [];
      if (nv >= 3) return [["res1", [...quem, ...desvios]], [e.promocao.viaRede ? "res2" : "res3", bens], ...fim];
      return [["aud1", quem], ["aud2", [...desvios, ...tres.slice(0, 2)]], ["aud3"], bens.length ? ["aud4", bens] : ["aud5"], e.reparado ? ["aud6", [["Devolvido (simulado)", brlShort(s.personal.restituido)]]] : ["aud7"], ["aud8"], ...fim];
    }
    case "gestao-insuficiente": {
      const falta = abaixoDoMinimo(s), dados = falta.map((x) => x.dado);
      return [["ins1", [...quem, ...dados]], ["ins2"], falta.length && nv >= 3 ? [falta[0]!.fala, [falta[0]!.dado]] : ["ins3"], ...(livre ? [["ton2"] as [FalaDoFim]] : [])];
    }
    case "balanco-parcial": return [];   // encerrou no meio: vai direto para o balanço
  }
}

/** A cena de encerramento como conversa do jogo, ou null quando não há cena. */
export function encerramento(s: GameState, livre: boolean): ConversationDef | null {
  const rota = rotaDoFim(s, livre); if (!rota.length) return null;
  const nodes = Object.fromEntries(rota.map(([k, dados], i): [string, ConvNode] => { const [who, emo, text] = FALAS_DO_FIM[k]; return [k, { who, emo, text, next: rota[i + 1]?.[0], ...(dados?.length ? { dados } : {}) }]; }));
  return { id: "fim", caso: 99, location: levelOf(s).inicial, who: FALAS_DO_FIM[rota[0]![0]][0], titulo: "Encerramento", start: rota[0]![0], nodes };
}
