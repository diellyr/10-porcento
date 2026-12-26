import { describe, expect, it } from "vitest";
import { LOCATIONS } from "@/game/content/locations";
import type { LocationId } from "@/game/engine/types";
import { comPlaca } from "@/game/ui/comPlaca";
import { caixaDe, encaixar, type Botao } from "@/game/ui/three/placas";

const bate = (a: Botao, b: Botao) => { const p = caixaDe(a), q = caixaDe(b); return p.x1 > q.x0 && p.x0 < q.x1 && p.y1 > q.y0 && p.y0 < q.y1; };

describe("botões sobre a cena 3D", () => {
  it("fica onde está quando o lugar é livre", () => {
    expect(encaixar({ x: 100, y: 100, w: 44, h: 44 }, [{ x0: 200, y0: 200, x1: 260, y1: 260 }], 800, 500)).toEqual({ x: 100, y: 100 });
  });
  it("sai pelo lado mais curto quando há algo por baixo", () => {
    const b = { x: 110, y: 100, w: 44, h: 44 }, outro = { x: 90, y: 98, w: 44, h: 44 }, r = encaixar(b, [caixaDe(outro)], 800, 500);
    expect(bate({ ...b, ...r }, outro)).toBe(false); expect(r).toEqual({ x: 138, y: 100 });
  });
  it("nunca fica cortado pela borda da tela", () => {
    const r = encaixar({ x: 5, y: 640, w: 160, h: 36 }, [], 390, 500); expect(r).toEqual({ x: 84, y: 478 });
  });
  it("desvia de vários obstáculos ao mesmo tempo e continua na tela", () => {
    const obst = [{ x: 200, y: 200, w: 60, h: 60 }, { x: 250, y: 210, w: 60, h: 60 }, { x: 150, y: 190, w: 60, h: 60 }], b = { x: 200, y: 205, w: 120, h: 36 };
    const r = encaixar(b, obst.map(caixaDe), 390, 420); for (const o of obst) expect(bate({ ...b, ...r }, o)).toBe(false);
    expect(r.x - 60).toBeGreaterThanOrEqual(4); expect(r.x + 60).toBeLessThanOrEqual(386);
  });
  it("sem nenhum lugar livre, fica onde estava em vez de sumir", () => {
    expect(encaixar({ x: 50, y: 50, w: 44, h: 44 }, [{ x0: 0, y0: 0, x1: 100, y1: 100 }], 100, 100)).toEqual({ x: 50, y: 50 });
  });
  it("toda porta tem nome curto para a placa, e placas da mesma sala não repetem nome", () => {
    for (const l of Object.values(LOCATIONS)) {
      const nomes = l.hotspots.filter((h) => h.kind === "porta").map((h) => LOCATIONS[h.entradas[0]!.ref as LocationId].curto);
      expect(new Set(nomes).size, l.id).toBe(nomes.length); for (const n of nomes) expect(n.length, `${l.id} → ${n}`).toBeLessThanOrEqual(16);
    }
  });
});

describe("nome falado das portas e salas", () => {
  const n = (t: string) => t.toLocaleLowerCase("pt-BR");
  it("contém sempre o texto escrito na placa (quem usa comando de voz fala o que lê)", () => {
    for (const [id, l] of Object.entries(LOCATIONS)) {
      expect(n(comPlaca(l.nome, id as LocationId)), id).toContain(n(l.curto));
      for (const h of l.hotspots.filter((x) => x.kind === "porta")) for (const e of h.entradas) expect(n(comPlaca(e.rotulo, e.ref as LocationId)), `${id} → ${e.ref}`).toContain(n(LOCATIONS[e.ref as LocationId].curto));
    }
  });
  it("não repete a placa quando o nome já a contém", () => {
    expect(comPlaca("Ir à farmácia", "farmacia")).toBe("Ir à farmácia");
    expect(comPlaca("Ir à administração", "administracao")).toBe("Ir à administração, Gabinete");
  });
});
