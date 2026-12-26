import { describe, expect, it } from "vitest";
import { createLimiter } from "@/lib/limiter";

describe("limite de tarefas ao mesmo tempo", () => {
  it("nunca passa do máximo, respeita a ordem e não trava quando uma falha", async () => {
    const run = createLimiter(3), ordem: number[] = []; let agora = 0, pico = 0;
    const tarefa = (i: number) => run(async () => {
      ordem.push(i); agora++; pico = Math.max(pico, agora);
      await new Promise((r) => setTimeout(r, i % 2 ? 3 : 1)); agora--;
      if (i === 4) throw new Error("falhou"); return i;
    });
    const r = await Promise.allSettled(Array.from({ length: 12 }, (_, i) => tarefa(i)));
    expect(pico).toBe(3); expect(ordem).toEqual(Array.from({ length: 12 }, (_, i) => i));
    expect(r.map((x) => (x.status === "fulfilled" ? x.value : "falhou"))).toEqual([0, 1, 2, 3, "falhou", 5, 6, 7, 8, 9, 10, 11]);
    expect(await run(async () => "ok")).toBe("ok");
  });
});
