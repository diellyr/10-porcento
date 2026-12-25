import { afterEach, expect, it, vi } from "vitest";

const pedidos: Array<{ id: string; chega: () => void }> = [];
vi.mock("three/examples/jsm/loaders/GLTFLoader.js", () => ({
  GLTFLoader: class { setMeshoptDecoder() { return this; } loadAsync(url: string) { return new Promise((ok) => { pedidos.push({ id: /elenco\/([\w-]+)-sala/.exec(url)![1]!, chega: () => ok({ scene: { traverse: () => undefined }, animations: [], parser: { json: {}, getDependency: async () => null } }) }); }); } },
}));
vi.mock("@/game/ui/three/leve", () => ({ lerLeves: async () => undefined, usarLeve: () => undefined, sombraLeve: () => undefined }));
import { carregarElenco, segurarElenco, soltarElenco } from "@/game/ui/three/elenco3d";

const vez = async () => { for (let i = 0; i < 12; i++) await Promise.resolve(); return pedidos.map((p) => p.id); };
afterEach(() => { pedidos.length = 0; });

it("enquanto a sala do jogador baixa, só vem quem está nela; depois vêm os outros, quatro por vez", async () => {
  const velha = {}, nova = {}; segurarElenco(velha); segurarElenco(nova);   // a cena foi recriada (qualidade trocada, por exemplo)
  for (const [id, prio] of [["joana", 10], ["celia", 0], ["toninho", 10], ["fig_moca", 1], ["gestor", 10], ["bento", 10], ["nelson", 10]] as const) void carregarElenco(id, "sala", () => prio);
  expect(await vez()).toEqual(["celia", "fig_moca"]);
  pedidos.forEach((p) => p.chega()); expect(await vez()).toHaveLength(2);
  soltarElenco(velha); expect(await vez()).toHaveLength(2);                 // a cena descartada não solta a fila da nova
  soltarElenco(nova); expect((await vez()).slice(2)).toEqual(["joana", "toninho", "gestor", "bento"]);
  pedidos[2]!.chega(); expect((await vez()).at(-1)).toBe("nelson");
});
