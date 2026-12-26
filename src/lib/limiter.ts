/** No máximo `max` tarefas ao mesmo tempo; as outras esperam a vez, na ordem em que chegaram. */
export function createLimiter(max: number) {
  let running = 0;
  const waiting: Array<() => void> = [];
  return async function run<T>(job: () => Promise<T>): Promise<T> {
    if (running >= max) await new Promise<void>((go) => waiting.push(go)); // a vez de quem termina passa direto para o próximo
    else running++;
    try { return await job(); } finally { const next = waiting.shift(); if (next) next(); else running--; }
  };
}
