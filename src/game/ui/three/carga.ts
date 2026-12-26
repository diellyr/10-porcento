"use client";
/**
 * Download com medida de quanto já chegou, para a barra "Carregando a sala…".
 * A conta usa o tamanho que o servidor informa. Sem ele (ou se o arquivo vier comprimido pela rede), a barra só anda quando o arquivo termina.
 */
const cargas = new Map<string, { veio: number; total: number }>();

export async function baixar(url: string): Promise<Uint8Array<ArrayBuffer>> {
  const r = await fetch(url); if (!r.ok) { cargas.delete(url); throw new Error(`${url}: ${r.status}`); }
  const c = { veio: 0, total: r.headers.get("content-encoding") ? 0 : Number(r.headers.get("content-length")) || 0 }; cargas.set(url, c);
  if (!c.total || !r.body) { const b = new Uint8Array(await r.arrayBuffer()); c.veio = c.total = b.length; return b; }
  const partes: Uint8Array[] = [], leitor = r.body.getReader(); let n = 0;
  try { for (let p = await leitor.read(); !p.done; p = await leitor.read()) { partes.push(p.value); n += p.value.length; c.veio = Math.min(n, c.total); } }
  catch (e) { cargas.delete(url); throw e; }                                    // a rede caiu no meio: a nova tentativa começa do zero
  const b = new Uint8Array(n); let i = 0; for (const p of partes) { b.set(p, i); i += p.length; } c.veio = c.total = n; return b;
}

/** Quanto do conjunto já chegou, de 0 a 1. Arquivo que ainda não começou conta como "um arquivo médio" que falta. */
export function quantoChegou(urls: readonly string[]): number {
  const tem = urls.flatMap((u) => { const c = cargas.get(u); return c?.total ? [c] : []; }); if (!tem.length) return 0;
  const total = tem.reduce((s, c) => s + c.total, 0), medio = total / tem.length; return tem.reduce((s, c) => s + c.veio, 0) / (total + medio * (urls.length - tem.length));
}

/**
 * Espera a tarefa enquanto o download dela anda. Para de esperar (e a tarefa continua sozinha) se ele ficar `ms` parado ou se aparecer algo mais urgente.
 * Página travada não é download parado: um aparelho lento passa segundos montando a cena, sem ver o que a rede trouxe. Por isso cada volta olha primeiro o avanço e conta, no máximo, 1 s.
 */
export async function enquantoAnda(tarefa: Promise<unknown>, quanto: () => number, ms: number, urgente: () => boolean = () => false): Promise<void> {
  let acabou = false, maior = 0, parado = 0, antes = performance.now(); const fim = tarefa.then(() => { acabou = true; });
  while (!acabou && !urgente() && parado < ms) {
    await Promise.race([fim, new Promise((ok) => { setTimeout(ok, 250); })]);
    const n = quanto(), agora = performance.now(); parado = n > maior ? 0 : parado + Math.min(1000, agora - antes); maior = Math.max(maior, n); antes = agora;
  }
}
