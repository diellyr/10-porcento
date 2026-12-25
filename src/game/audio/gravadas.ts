/**
 * Falas gravadas: `vozes.json` diz, para cada arquivo de public/audio/vozes, de que legenda ele é e a versão do arquivo.
 * A gravação só toca se a legenda for a mesma de quando foi gravada: a voz nunca diz uma coisa e a tela outra.
 */
export type Gravadas = Record<string, [legenda: string, arquivo: string]>;

/** Impressão curta de um texto (FNV-1a de 32 bits). */
export function impressao(texto: string): string {
  let h = 0x811c9dc5;
  for (let i = 0; i < texto.length; i++) { h ^= texto.charCodeAt(i); h = Math.imul(h, 0x01000193); }
  return (h >>> 0).toString(16).padStart(8, "0");
}

/** Endereço da gravação desta fala (com a versão do arquivo), ou null quando não há ou a legenda mudou. */
export function enderecoDaFala(g: Gravadas, id: string, legenda: string): string | null {
  const t = impressao(legenda), nome = g[id]?.[0] === t ? id : Object.keys(g).find((k) => k.startsWith(`${id}.`) && k.lastIndexOf(".") === id.length && g[k]![0] === t);
  return nome ? `/audio/vozes/${nome}.mp3?v=${g[nome]![1]}` : null;
}
