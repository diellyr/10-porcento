import fs from "node:fs";
import path from "node:path";
import zlib from "node:zlib";

export const MODELOS = path.join(process.cwd(), "public/jogo/3d");
/** Lê um modelo do jogo; os das salas (.glbz) ficam guardados com gzip. */
export const lerModelo = (arquivo: string): Buffer => { const b = fs.readFileSync(arquivo); return arquivo.endsWith(".glbz") ? zlib.gunzipSync(b) : b; };
/** Versão anotada na ficha: o crc32 do arquivo como ele é baixado. */
export const versao = (arquivo: string): string => zlib.crc32(fs.readFileSync(arquivo)).toString(16).padStart(8, "0");
