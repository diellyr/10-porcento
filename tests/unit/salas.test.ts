import fs from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { LEVELS } from "@/game/content/levels";
import { fictionalScenario } from "@/game/content/scenario";
import { apply } from "@/game/engine/rules";
import type { GameState, LocationId } from "@/game/engine/types";
import { presentPeople } from "@/game/ui/GameScene";
import { SALAS3D } from "@/game/ui/three/fichas";
import { LUGAR_DO_GESTOR, figurantesDoNivel } from "@/game/ui/three/figurantes";
import { externo } from "@/game/ui/three/salas3d";
import { gabineteDoNivel } from "@/game/ui/three/world";
import { MODELOS } from "../fixtures/modelos";
import { ANCHORS } from "@/game/ui/three/world-data";

/**
 * Quem está em cada sala 3D, em todos os casos dos sete níveis: ninguém dentro de um móvel, ninguém no lugar de outro
 * e, na câmera padrão, ninguém com a cara tapada. Os móveis vêm da planta que o Blender escreve junto com cada sala
 * (tools/blender/salas/ocupacao.json): o que existe entre 16 cm e 1,5 m do chão, em quadrados de 10 cm.
 */
const PLANTA = JSON.parse(fs.readFileSync(path.join(process.cwd(), "tools/blender/salas/ocupacao.json"), "utf8")) as Record<string, string[]>;
const PASSO = 0.1, X0 = -4.8, Z0 = -3.5;

/** Distância (até 1 m) do ponto ao móvel mais próximo. */
function folga(sala: string, x: number, z: number): number {
  let menor = 1; const g = PLANTA[sala]!, i0 = Math.floor((x - X0) / PASSO), k0 = Math.floor((z - Z0) / PASSO);
  for (let k = k0 - 10; k <= k0 + 10; k++) for (let i = i0 - 10; i <= i0 + 10; i++) {
    if (g[k]?.[i] !== "#") continue;
    const dx = Math.max(X0 + i * PASSO - x, 0, x - X0 - (i + 1) * PASSO), dz = Math.max(Z0 + k * PASSO - z, 0, z - Z0 - (k + 1) * PASSO); menor = Math.min(menor, Math.hypot(dx, dz));
  }
  return menor;
}

interface Pessoa { nome: string; x: number; z: number; papel: "fala" | "gestor" | "pe" | "sentado" | "deitado" | "andando" }
const base = apply(null, "t", { type: "start", playerName: "Teste", avatar: "av1", scenario: fictionalScenario("2026-01-01T00:00:00.000Z"), seed: 7, gameId: "salas" }).state;
function pessoas(nivel: number, sala: LocationId, caso: number): Pessoa[] {
  const s = { ...base, nivel, location: sala, caso } as GameState;
  const l: Pessoa[] = Object.entries(presentPeople(s)).map(([ponto, quem]) => ({ nome: quem, x: ANCHORS[ponto]![0], z: ANCHORS[ponto]![2], papel: "fala" }));
  for (const f of figurantesDoNivel(nivel, LEVELS[nivel]!.locais, 5)) if (f.sala === sala) l.push({ nome: f.id, x: f.x, z: f.z, papel: f.pose ?? "pe" });
  if (gabineteDoNivel(nivel) === sala) { const [x, z] = LUGAR_DO_GESTOR(nivel, sala); l.push({ nome: "gestor", x, z, papel: "gestor" }); }
  return l;
}
const salas = Object.entries(LEVELS).flatMap(([n, l]) => l.locais.map((sala) => ({ nivel: Number(n), sala, casos: Array.from({ length: l.ultimo - l.primeiro + 1 }, (_, i) => l.primeiro + i) })));

describe("salas 3D", () => {
  it("todas as salas do jogo e os dois lados de fora existem, com ficha, planta e arquivo", () => {
    expect(salas).toHaveLength(36);
    for (const id of [...salas.map((s) => s.sala), "patio-pronto", externo(5), externo(6)]) {
      expect(SALAS3D[id]?.v, id).toBeTruthy();
      expect(fs.existsSync(path.join(MODELOS, `salas/${id}.glbz`)), id).toBe(true);
    }
    for (const { sala } of salas) { expect(PLANTA[sala], sala).toHaveLength(70); expect(PLANTA[sala]!.join("").split("#").length, sala).toBeGreaterThan(100); }
  });
  it("a sala do jogador em cada nível tem lugar para os sete objetos de ostentação", () => {
    for (const n of Object.keys(LEVELS)) { const sala = gabineteDoNivel(Number(n))!; expect(SALAS3D[sala]?.luxo, `nível ${n}, ${sala}`).toHaveLength(7); }
  });
  it("todo ponto clicável fica dentro da sala", () => {
    for (const { sala } of salas) for (const p of Object.values(SALAS3D[sala]!.pontos ?? {})) { expect(Math.abs(p[0]), sala).toBeLessThan(4.8); expect(p[1], sala).toBeLessThan(2.9); expect(Math.abs(p[2]), sala).toBeLessThan(3.5); }
  });
});

describe("pessoas nas salas 3D", () => {
  it("ninguém fica dentro de um móvel; quem está sentado ou deitado tem onde", () => {
    const erros = new Set<string>();
    // o pátio tem duas plantas: com a sala de observação em obra e com ela entregue; as pessoas são as mesmas nas duas
    for (const { nivel, sala, casos } of salas) for (const c of casos) for (const p of pessoas(nivel, sala, c)) for (const planta of sala === "patio" ? ["patio", "patio-pronto"] : [sala]) {
      if (p.papel === "andando") continue; const d = folga(planta, p.x, p.z), apoiado = p.papel === "sentado" || p.papel === "deitado";
      if (apoiado ? d > 0.1 : d < 0.3) erros.add(`nível ${nivel}, ${planta}: ${p.nome} ${apoiado ? "sem assento por perto" : "encostado num móvel"} (${d.toFixed(2)} m)`);
    }
    expect([...erros]).toEqual([]);
  });
  it("a equipe da enfermagem aparece conforme o indicador, e o paciente continua lá", () => {
    const quem = (equipe: number) => figurantesDoNivel(1, LEVELS[1]!.locais, 0, equipe).filter((f) => f.sala === "enfermagem").map((f) => f.id).sort();
    expect(quem(0)).toEqual(["fig_paciente"]); expect(quem(1)).toEqual(["fig_enfermeira", "fig_paciente"]); expect(quem(2)).toEqual(["fig_enfermeira", "fig_enfermeiro", "fig_paciente"]);
    const lugar = (equipe: number, id: string) => { const f = figurantesDoNivel(1, LEVELS[1]!.locais, 0, equipe).find((x) => x.sala === "enfermagem" && x.id === id)!; return [f.x, f.z]; };
    expect(lugar(1, "fig_enfermeira")).toEqual(lugar(2, "fig_enfermeira"));   // chegar um colega não muda ninguém de lugar
  });
  it("ninguém ocupa o lugar de outro nem tapa o rosto de quem fala", () => {
    const erros = new Set<string>(), sx = Math.sin(0.62), cz = Math.cos(0.62);   // direção da câmera padrão (World3D)
    for (const { nivel, sala, casos } of salas) for (const c of casos) { const l = pessoas(nivel, sala, c); for (const a of l) for (const b of l) {
      if (a === b) continue; const dx = a.x - b.x, dz = a.z - b.z, frente = dx * sx + dz * cz, lado = Math.abs(dx * cz - dz * sx);
      if (Math.hypot(dx, dz) < (a.papel === "sentado" && b.papel === "sentado" ? 0.55 : 0.95)) erros.add(`nível ${nivel}, ${sala}: ${a.nome} e ${b.nome} no mesmo lugar`);
      if (a.papel !== "sentado" && a.papel !== "deitado" && (b.papel === "fala" || b.papel === "gestor") && lado < 0.45 && frente > 0 && frente < (a.papel === "fala" ? 1.55 : 1)) erros.add(`nível ${nivel}, ${sala}: ${a.nome} tapa ${b.nome}`);
    } }
    expect([...erros]).toEqual([]);
  });
});
