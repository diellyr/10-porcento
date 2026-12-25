import { z } from "zod";
import ptBR from "zod/v4/locales/pt-BR.js";
import { MAX_FILE_ROWS, MAX_ROWS_PER_CHUNK } from "./csv-import";

/** Validação do que a tela de importação envia. Fica fora de `csv-import.ts` porque aquele arquivo também vai para o navegador, e o zod não precisa ir junto. */
const ImportRowSchema = z.object({
  ente_tipo: z.string().max(40).optional().nullable(),
  ente_codigo: z.string().min(1).max(40),
  ano: z.number().int().min(1990).max(new Date().getUTCFullYear() + 1),
  periodo: z.number().int().min(0).max(12).optional().nullable(),
  metrica: z.string().max(60).optional().nullable(),
  categoria_tipo: z.string().max(40).optional().nullable(),
  categoria_codigo: z.string().max(80).optional().nullable(),
  categoria_rotulo: z.string().max(300).optional().nullable(),
  valor: z.number(),
});
export type ImportRow = z.infer<typeof ImportRowSchema>;
const { localeError: error } = ptBR();
/** Confere uma linha; o motivo da recusa sai em português porque aparece na tela de importação. */
export const conferirLinha = (raw: unknown) => ImportRowSchema.safeParse(raw, { error });

export const ChunkSchema = z.object({ rows: z.array(z.unknown()).min(1).max(MAX_ROWS_PER_CHUNK) });

export const StartSchema = z.object({
  dataset: z.string().min(1).max(80),
  filename: z.string().min(1).max(200),
  totalRows: z.number().int().min(1).max(MAX_FILE_ROWS),
});
