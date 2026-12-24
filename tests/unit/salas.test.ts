import fs from "node:fs";
import path from "node:path";
import ts from "typescript";
import { describe, expect, it } from "vitest";
import { LEVELS } from "@/game/content/levels";
import { LOC_INFO } from "@/game/content/niveis";
import { fictionalScenario } from "@/game/content/scenario";
import { apply } from "@/game/engine/rules";
import type { GameState, LocationId } from "@/game/engine/types";
import { presentPeople } from "@/game/ui/GameScene";
import { LUGAR_DO_GESTOR, figurantesDoNivel } from "@/game/ui/three/figurantes";
import { gabineteDoNivel } from "@/game/ui/three/world";
import { ANCHORS } from "@/game/ui/three/world-data";

/**
 * Quem está em cada sala 3D, em todos os casos dos sete níveis: ninguém dentro de um móvel, ninguém no lugar de outro
 * e, na câmera padrão, ninguém com a cara tapada. Os móveis são lidos da própria montagem das salas (world.ts), com
 * funções de mentira no lugar das que criam malhas: assim o teste acompanha qualquer mudança de mobília.
 */
interface Movel { nome: string; x: number; z: number; w: number; d: number }
const fonte = fs.readFileSync(path.join(process.cwd(), "src/game/ui/three/world.ts"), "utf8");
const montagem = ts.transpile(`${fonte.slice(fonte.indexOf("  function propsTema("), fonte.indexOf("  /** Junta as peças fixas"))}\nreturn { props };`, { target: ts.ScriptTarget.ES2022 });

/** `realismo`: qualidade Média ou Alta; sem ele (Baixa), três salas têm outra mobília. As pessoas são as mesmas. */
function moveis(sala: string, realismo = true): Movel[] {
  const lista: Movel[] = [];
  const por = (nome: string, x: number, z: number, w: number, d: number, giro = 0) => { const deLado = Math.abs(Math.sin(giro)) > 0.7; lista.push({ nome, x, z, w: deLado ? d : w, d: deLado ? w : d }); };
  const nada = (): never => new Proxy((() => undefined) as unknown as object, { get: (_t, k) => (k === Symbol.toPrimitive ? () => 0 : nada()), apply: () => nada(), set: () => true } as ProxyHandler<object>) as never;
  const pecas: Record<string, unknown> = {
    desk: (_g: unknown, x: number, z: number, w = 2.2, d = 1, _cor = "", giro = 0) => por("mesa", x, z, w, d, giro),
    chair: (_g: unknown, x: number, z: number) => por("cadeira", x, z, 0.56, 0.56),
    shelf: (_g: unknown, x: number, z: number, w = 2.4, giro = 0) => por("estante", x, z, w, 0.45, giro),
    sofa: (_g: unknown, x: number, z: number, giro = 0) => por("sofá", x, z, 2.1, 0.95, giro),
    bed: (_g: unknown, x: number, z: number, giro = 0) => por("maca", x, z, 1, 2.1, giro),
    cabinet: (_g: unknown, x: number, z: number, giro = 0, _cor = "", w = 0.9) => por("armário", x, z, w, 0.6, giro),
    plant: (_g: unknown, x: number, z: number, s = 1) => por("planta", x, z, 0.8 * s, 0.8 * s), tree: (_g: unknown, x: number, z: number, s = 1) => por("árvore", x, z, s, s),
    boxPile: (_g: unknown, x: number, z: number) => por("caixas", x, z, 1.1, 0.9), cone3: (_g: unknown, x: number, z: number) => por("cone", x, z, 0.46, 0.46), ambulance: (_g: unknown, x: number, z: number) => por("ambulância", x, z, 3.6, 1.6),
    box: (_g: unknown, w: number, _h: number, d: number, _cor: string, x: number, y: number, z: number) => { if (y < 0.6 && w > 0.2 && d > 0.2) por("caixa", x, z, w, d); },
    cyl: (_g: unknown, r: number, h: number, _cor: string, x: number, y: number, z: number) => { if (y < 0.6 && h > 0.5) por("poste", x, z, r * 2, r * 2); return nada(); },
    // gabinete da UPA (realismo.ts) e cofre do Blender: medidas dos próprios modelos
    gabineteRealista: () => { por("mesa", 0.4, -0.6, 3, 1.3); por("sofá", 3.4, 2.35, 2.1, 0.95); por("cadeira", -1.2, 1, 0.6, 0.6); por("cadeira", 0.4, -1.7, 0.7, 0.7); },
    cofreBlender: () => { por("cofre", 3, -2.55, 1.9, 1.6); return nada(); },
    safe: (_g: unknown, x: number, z: number) => por("cofre", x, z, 1.7, 1),
    ...Object.fromEntries(["bandeira", "monitor", "papers", "board", "sign", "ball", "blob", "cone", "assetEstatico"].map((n) => [n, nada])),
    THREE: { Group: function () { return nada(); } }, LOC_INFO, ROOMS: {}, ROOM_LIST: [], roomsDoNivel: () => [], realismo, nivel: 1, cofre: null, reduzirMov: false,
  };
  const { props } = (new Function("pecas", `with (pecas) { ${montagem} }`) as (p: unknown) => { props: (id: string, g: unknown) => void })(pecas);
  props(sala, { add() {}, rotation: {}, position: { set() {} } }); return lista;
}

interface Pessoa { nome: string; x: number; z: number; papel: "fala" | "gestor" | "pe" | "sentado" | "deitado" | "andando" }
const base = apply(null, "t", { type: "start", playerName: "Teste", avatar: "av1", scenario: fictionalScenario("2026-01-01T00:00:00.000Z"), seed: 7, gameId: "salas" }).state;
function pessoas(nivel: number, sala: LocationId, caso: number): Pessoa[] {
  const s = { ...base, nivel, location: sala, caso } as GameState;
  const l: Pessoa[] = Object.entries(presentPeople(s)).map(([ponto, quem]) => ({ nome: quem, x: ANCHORS[ponto]![0], z: ANCHORS[ponto]![2], papel: "fala" }));
  for (const f of figurantesDoNivel(nivel, LEVELS[nivel]!.locais, 5)) if (f.sala === sala) l.push({ nome: f.id, x: f.x, z: f.z, papel: f.pose ?? "pe" });
  if (gabineteDoNivel(nivel) === sala) { const [x, z] = LUGAR_DO_GESTOR(nivel); l.push({ nome: "gestor", x, z, papel: "gestor" }); }
  return l;
}
const salas = Object.entries(LEVELS).flatMap(([n, l]) => l.locais.map((sala) => ({ nivel: Number(n), sala, casos: Array.from({ length: l.ultimo - l.primeiro + 1 }, (_, i) => l.primeiro + i) })));

describe("pessoas nas salas 3D", () => {
  it("a montagem das salas é lida de verdade", () => {
    for (const { sala } of salas) { if (sala !== "recepcao") expect(moveis(sala).length, sala).toBeGreaterThan(3); expect(moveis(sala, false).length, `${sala} (qualidade Baixa)`).toBeGreaterThan(3); }
  });
  it("ninguém fica dentro de um móvel", () => {
    const erros = new Set<string>();
    for (const real of [true, false]) for (const { nivel, sala, casos } of salas) { const mobilia = moveis(sala, real); for (const c of casos) for (const p of pessoas(nivel, sala, c)) {
      if (p.papel === "sentado" || p.papel === "deitado" || p.papel === "andando") continue;
      for (const m of mobilia) { const d = Math.hypot(Math.max(0, Math.abs(p.x - m.x) - m.w / 2), Math.max(0, Math.abs(p.z - m.z) - m.d / 2)); if (d < 0.3) erros.add(`nível ${nivel}, ${sala}${real ? "" : " (Baixa)"}: ${p.nome} a ${d.toFixed(2)} m de ${m.nome}`); }
    } }
    expect([...erros]).toEqual([]);
  });
  it("ninguém ocupa o lugar de outro nem tapa o rosto de quem fala", () => {
    const erros = new Set<string>(), sx = Math.sin(0.62), cz = Math.cos(0.62);   // direção da câmera padrão (World3D)
    for (const { nivel, sala, casos } of salas) for (const c of casos) { const l = pessoas(nivel, sala, c); for (const a of l) for (const b of l) {
      if (a === b) continue; const dx = a.x - b.x, dz = a.z - b.z, frente = dx * sx + dz * cz, lado = Math.abs(dx * cz - dz * sx);
      if (Math.hypot(dx, dz) < 0.95) erros.add(`nível ${nivel}, ${sala}: ${a.nome} e ${b.nome} no mesmo lugar`);
      if (a.papel !== "sentado" && a.papel !== "deitado" && (b.papel === "fala" || b.papel === "gestor") && lado < 0.45 && frente > 0 && frente < (a.papel === "fala" ? 1.55 : 1)) erros.add(`nível ${nivel}, ${sala}: ${a.nome} tapa ${b.nome}`);
    } }
    expect([...erros]).toEqual([]);
  });
});
