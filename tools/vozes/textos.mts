/**
 * Lista as falas do jogo com o texto que a voz lê. uso: npx tsx tools/vozes/textos.mts saida.json
 * O texto da tela vem de src/game/content; `lido` é o mesmo texto com números e siglas por extenso (speechText) e a grafia que o
 * Chatterbox pt-BR pronuncia certo. A grafia só existe para a voz: a legenda do jogo não muda.
 */
import { writeFileSync } from "node:fs";
import { falasDoJogo } from "../../src/game/audio/falas";
import { speechText } from "../../src/game/audio/speech";
import { FILMES } from "../../src/game/content/filmes";

const GRAFIA: Array<[RegExp, string]> = [
  [/\b(as|das|nas|resolve o que não devia,) U B S\b/g, "$1 u bê ésses"], [/\bU B S\b/g, "u bê ésse"], [/\bO S\b/g, "ó ésse"], [/\bC N P J\b/g, "cê ene pê jota"], [/\btrês D\b/g, "três dê"], [/\bBloco B\b/g, "Bloco bê"], [/\bok\b/gi, "oquei"],
  [/\s*[—–]\s*/g, ", "], [/[‘’](?=[\p{L}])|(?<=[\p{L}!?.])[‘’]/gu, '"'], [/(?<=^|[\s(])'|'(?=$|[\s,.;:!?)])/g, '"'], [/…/g, "..."],
];
/** Falas em que a grafia geral não basta. */
const POR_FALA: Record<string, [string, string]> = { "n4-leandro-obra.i0": ["Medi ", "Medí "] };   // sem o acento, saía "mede"

export const paraVoz = (texto: string) => { let t = speechText(texto); for (const [de, para] of GRAFIA) t = t.replace(de, para); return t.replace(/ ,/g, ",").replace(/,\s*,/g, ","); };

/** Nos vídeos a fala tem hora para acabar: quando começa a próxima, ou no fim do filme (as que nunca tocam juntas não contam). publicar.py faz caber. */
const CABE = new Map(Object.values(FILMES).flatMap((f) => f.falas.map((x): [string, number] => [`filme-${f.id}.${x.id}`, Math.round((Math.min(f.dura, ...f.falas.map((y) => y.t).filter((t) => t > x.t)) - x.t - 0.08) * 100) / 100])));

const falas = falasDoJogo().map((f) => ({ ...f, lido: paraVoz(f.texto).replace(...(POR_FALA[f.id] ?? ["", ""])), ...(CABE.has(f.id) ? { cabe: CABE.get(f.id) } : {}) }));
const saida = process.argv[2];
if (saida) { writeFileSync(saida, JSON.stringify(falas, null, 1)); console.log(`${falas.length} falas, ${falas.reduce((s, f) => s + f.lido.length, 0)} letras`); }
