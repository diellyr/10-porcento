import fs from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { LEVELS } from "@/game/content/levels";
import { LOCATIONS } from "@/game/content/locations";
import { fictionalScenario } from "@/game/content/scenario";
import { apply } from "@/game/engine/rules";
import type { WorldView } from "@/game/engine/scoring";
import type { GameState, LocationId } from "@/game/engine/types";
import { CENAS, aparece, climaDaCena, montarCena, perspectiva, quemPodeEstar, recorteDaSala, type Ponto } from "@/game/ui/art/cena";
import { activeHotspots, arrumarBotoes, presentPeople } from "@/game/ui/GameScene";
import { MODELOS, lerModelo } from "../fixtures/modelos";

/** Modo 2D: as fotos das salas (tools/cenas2d) têm de acompanhar o conteúdo do jogo — sala, personagem ou ponto novo pede foto nova. */
const RAIZ = process.cwd(), PASTA = path.join(RAIZ, "public/jogo/cenas");
const niveis = Object.values(LEVELS), salas = niveis.flatMap((l) => l.locais.map((sala) => ({ nivel: l.nivel, sala, casos: Array.from({ length: l.ultimo - l.primeiro + 1 }, (_, i) => l.primeiro + i) })));
const mundo = (w: Partial<WorldView> = {}): WorldView => ({ filaNivel: 0, estoqueNivel: 3, luxoNivel: 0, degradacao: 0, melhoria: 0, equipeNivel: 0, obraConcluida: false, ...w });
const TUDO: WorldView[] = [mundo(), mundo({ obraConcluida: true, melhoria: 2, equipeNivel: 2, luxoNivel: 3 }), mundo({ filaNivel: 4, estoqueNivel: 0, degradacao: 2, luxoNivel: 1, equipeNivel: 1 })];
const base = apply(null, "t", { type: "start", playerName: "Teste", avatar: "av1", scenario: fictionalScenario("2026-01-01T00:00:00.000Z"), seed: 7, gameId: "cenas" }).state;

describe("cenas do modo 2D", () => {
  it("toda sala tem foto, lugar para cada botão e recorte de cada personagem que pode estar nela", () => {
    expect(salas).toHaveLength(36); const falta: string[] = [];
    for (const { sala } of salas) for (const id of sala === "patio" ? ["patio", "patio-pronto"] : [sala]) {
      const f = CENAS.salas[id]; if (!f) { falta.push(id); continue; }
      for (const h of LOCATIONS[sala].hotspots) if (h.kind !== "pessoa" && !f.pontos[h.id]) falta.push(`${id}: ${h.id}`);
      for (const [ponto, quem] of quemPodeEstar(sala)) { const p = f.pessoas[ponto]?.[quem]; if (!p?.c || !p.rosto) falta.push(`${id}: ${quem} em ${ponto}`); }
    }
    expect(falta).toEqual([]);
  });
  it("os botões caem dentro da imagem, e cada rosto tem alto e queixo", () => {
    for (const [id, f] of Object.entries(CENAS.salas)) {
      const marcas = [...Object.values(f!.pontos), ...Object.values(f!.pessoas).flatMap((p) => Object.values(p).map((q) => q!.marca))];
      for (const [x, y] of marcas) { expect(x, id).toBeGreaterThan(0); expect(x, id).toBeLessThan(100); expect(y, id).toBeGreaterThan(-6); expect(y, id).toBeLessThan(104); }
      for (const [, topo, queixo] of [...f!.rostos, ...Object.values(f!.pessoas).flatMap((p) => Object.values(p).map((q) => q!.rosto))]) expect(queixo, id).toBeGreaterThan(topo);
    }
  });
  it("todo arquivo citado existe, e nenhum sobrou na pasta", () => {
    const usa = new Set<string>(); for (const [id, f] of Object.entries(CENAS.salas)) { usa.add(id); for (const c of [...(f!.tv ? [f!.tv.frente] : []), ...Object.values(f!.estados).flatMap((e) => e.c), ...Object.values(f!.pessoas).flatMap((p) => Object.values(p).map((q) => q!.c))]) usa.add(`${id}.${c[0]}`); }
    for (const n of Object.keys(CENAS.mapas)) usa.add(`mapa-${n}`);
    expect(fs.readdirSync(PASTA).map((a) => a.replace(/\.webp$/, "")).sort()).toEqual([...usa].sort());
  });
  it("tudo o que a sala 3D mostra ou esconde também foi fotografado", () => {
    const falta: string[] = [];
    for (const { sala } of salas) for (const id of sala === "patio" ? ["patio", "patio-pronto"] : [sala]) {
      const b = lerModelo(path.join(MODELOS, `salas/${id}.glbz`)), nos = (JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString()) as { nodes: Array<{ name: string }> }).nodes.map((n) => n.name);
      for (const [no, estado] of [["x_melhoria", "melhoria"], ["x_degradado", "degradado"], ["x_falta", "falta"], ["x_luxo", "luxo1"], ["x_carrao", "carrao"]] as const) if (nos.includes(no) && !CENAS.salas[id]?.estados[estado]) falta.push(`${id}: ${estado}`);
    }
    expect(falta).toEqual([]);
  });
  it("cada estado aparece nos mesmos limites da cena 3D", () => {
    const w = mundo({ filaNivel: 2, equipeNivel: 1, luxoNivel: 2, estoqueNivel: 1, degradacao: 1 });
    expect(["fila1", "fila2", "fila3", "equipe1", "equipe2", "luxo2", "luxo3", "carrao", "falta", "degradado", "melhoria", "obra"].filter((e) => aparece(e, w))).toEqual(["fila1", "fila2", "equipe1", "luxo2", "carrao", "falta"]);
    const nomes = new Set(Object.values(CENAS.salas).flatMap((f) => Object.keys(f!.estados))); for (const n of nomes) expect(TUDO.some((m) => aparece(n, m)), n).toBe(true);
  });
  it("em todos os casos, nenhum botão encobre outro nem tapa o rosto de alguém", () => {
    const erros = new Set<string>(), bate = (a: number[], b: number[]) => a[0]! < b[2]! - 0.5 && a[2]! > b[0]! + 0.5 && a[1]! < b[3]! - 0.5 && a[3]! > b[1]! + 0.5;
    for (const { nivel, sala, casos } of salas) for (const caso of casos) for (const w of TUDO) for (const larg of [760, 1290]) {
      const s = { ...base, nivel, location: sala, caso } as GameState, hs = activeHotspots(s), cena = montarCena(sala, w, presentPeople(s)), alt = (larg * 9) / 16;
      const tam = (id: string) => { const a = hs.find((x) => x.h.id === id)!; return a.estado === "porta" ? { w: 48 + LOCATIONS[a.ref as LocationId].curto.length * 8.4, h: 36 } : { w: 44, h: 44 }; }, lugar = arrumarBotoes(hs, cena, tam, larg, alt);
      const caixas = hs.map((a): [string, number[]] => { const [x, y] = lugar[a.h.id]!, t = tam(a.h.id); return [a.h.id, [x - t.w / 2, y - t.h / 2, x + t.w / 2, y + t.h / 2]]; });
      const rostos = cena.rostos.map(([cx, y0, y1]) => { const m = (((y1 - y0) / 100) * alt) * 0.5, x = (cx / 100) * larg; return [x - m, (y0 / 100) * alt, x + m, (y1 / 100) * alt]; });
      caixas.forEach(([id, c], i) => { for (const [outro, d] of caixas.slice(i + 1)) if (bate(c, d)) erros.add(`${sala}, caso ${caso}, ${larg}px: ${id} sobre ${outro}`); for (const r of rostos) if (bate(c, r)) erros.add(`${sala}, caso ${caso}, ${larg}px: ${id} no rosto de alguém`); });
    }
    expect([...erros]).toEqual([]);
  });
  it("todo nível tem vista aérea, com todas as salas dele", () => {
    for (const l of niveis) { const m = CENAS.mapas[String(l.nivel)]; expect(m?.v, `nível ${l.nivel}`).toBeTruthy(); expect(Object.keys(m!.salas).sort()).toEqual([...l.locais].sort()); for (const s of Object.values(m!.salas)) expect(s.area.length).toBeGreaterThan(3); }
    expect(Object.keys(CENAS.mapas["1-pronto"]!.salas)).toHaveLength(6);
  });
  it("no mapa, o centro da caixa de cada botão cai na própria sala, e só nela", () => {
    const dentro = ([x, y]: Ponto, a: readonly Ponto[]) => a.reduce((r, [x1, y1], i) => { const [x2, y2] = a[(i + 1) % a.length]!; return (y1 > y) !== (y2 > y) && x < ((x2 - x1) * (y - y1)) / (y2 - y1) + x1 ? !r : r; }, false);
    for (const [n, m] of Object.entries(CENAS.mapas)) for (const [sala, { area }] of Object.entries(m!.salas)) {
      const c = recorteDaSala(area), v = (s: string) => parseFloat(s), centro: Ponto = [v(c.left) + v(c.width) / 2, v(c.top) + v(c.height) / 2];
      expect(Object.entries(m!.salas).filter(([, o]) => dentro(centro, o.area)).map(([k]) => k), `mapa ${n}`).toEqual([sala]);
      expect(c.clipPath.match(/-?[\d.]+(?=%)/g)!.map(Number).every((k) => k >= 0 && k <= 100)).toBe(true);
    }
  });
  it("o painel da espera encaixa nos quatro cantos da televisão", () => {
    const q: Ponto[] = [[413, 73], [508, 121], [507, 220], [416, 168]], m = perspectiva(512, 256, q).slice(9, -1).split(",").map(Number) as number[];
    [[0, 0], [512, 0], [512, 256], [0, 256]].forEach(([x, y], i) => { const w = m[3]! * x! + m[7]! * y! + m[15]!; expect((m[0]! * x! + m[4]! * y! + m[12]!) / w).toBeCloseTo(q[i]![0], 1); expect((m[1]! * x! + m[5]! * y! + m[13]!) / w).toBeCloseTo(q[i]![1], 1); });
  });
  it("a luz esfria conforme a qualidade cai", () => {
    expect(climaDaCena(85)).toBe("rgb(255 255 255)"); const [r, , b] = climaDaCena(30).match(/\d+/g)!.map(Number); expect(r!).toBeLessThan(b!); expect(b!).toBeLessThan(255);
  });
});
