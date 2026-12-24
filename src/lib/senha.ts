/** Sem caracteres que se confundem ao ditar ou copiar à mão (0/O, 1/l/I). */
const LETRAS = "ABCDEFGHJKMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789";

/** Senha aleatória (~92 bits) em quatro blocos, ex.: `h7Kq-Wm3x-…`. */
export function gerarSenha(): string {
  let s = "";
  while (s.length < 16) for (const b of crypto.getRandomValues(new Uint8Array(32))) if (b < LETRAS.length * 4 && s.length < 16) s += LETRAS[b % LETRAS.length]; // descarta o excesso para não favorecer letras
  return s.match(/.{4}/g)!.join("-");
}
