"use client";
import * as THREE from "three";
import { Suspense, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useSearchParams } from "next/navigation";
import { CONV_BY_ID } from "@/game/content/conversations";
import { LEVELS } from "@/game/content/levels";
import { LOCATIONS } from "@/game/content/locations";
import { fictionalScenario } from "@/game/content/scenario";
import { apply } from "@/game/engine/rules";
import type { CharId, LocationId } from "@/game/engine/types";
import { SALAS3D } from "@/game/ui/three/fichas";
import { World3D, type Estudio, type Modo } from "@/game/ui/three/World3D";
import { gabineteDoNivel, type WorldDyn } from "@/game/ui/three/world";
import { ROOMS, ROOM_D, ROOM_W, WALL_H, roomsDoNivel } from "@/game/ui/three/world-data";

/**
 * Estúdio das fotos do modo 2D (tools/cenas2d/fotografar.mjs): a mesma cena 3D do jogo, um quadro por pedido, com o estado das
 * salas imposto de fora. Só existe em desenvolvimento.
 */
interface Pedido { sala: LocationId; modo: Modo; qualidade: number; dyn: Partial<WorldDyn> }
type Ponto = [number, number];
const NEUTRO: Partial<WorldDyn> = { filaNivel: 0, estoqueNivel: 3, melhoria: 0, luxo: 0, degradacao: 0, equipe: 0, obra: false, filaMin: 0, people: [] };

function roteiro(nivel: number) {
  const L = LEVELS[nivel]!, casos = Array.from({ length: L.ultimo - L.primeiro + 1 }, (_, i) => L.primeiro + i);
  return L.locais.map((sala) => {
    const pessoas = new Map<string, { hotspot: string; quem: CharId }>();
    for (const h of LOCATIONS[sala].hotspots) if (h.kind === "pessoa") for (const e of h.entradas) if (e.casos.some((c) => casos.includes(c))) { const quem = CONV_BY_ID[e.ref]?.who as CharId | undefined; if (quem) pessoas.set(`${h.id}|${quem}`, { hotspot: h.id, quem }); }
    return { sala, gabinete: gabineteDoNivel(nivel) === sala, pessoas: [...pessoas.values()] };
  });
}

function G() {
  const sp = useSearchParams(), nivel = Number(sp.get("nivel") ?? 1), larg = Number(sp.get("w") ?? 1600), alt = Number(sp.get("h") ?? 900);
  const [e, setE] = useState<Pedido>(() => ({ sala: LEVELS[nivel]!.inicial, modo: "sala", qualidade: 85, dyn: NEUTRO }));
  const est = useRef<Estudio | null>(null), atual = useRef(e); atual.current = e;
  const s = useMemo(() => { const r = apply(null, "cenas", { type: "start", playerName: "Teste", avatar: "av1", scenario: fictionalScenario("2026-01-01T00:00:00.000Z"), seed: 7, gameId: "cenas2d" }).state; return { ...r, nivel, caso: LEVELS[nivel]!.primeiro } as typeof r; }, [nivel]);
  const sala = useMemo(() => ({ ...s, location: e.sala, pub: { ...s.pub, qualidade: e.qualidade } }), [s, e.sala, e.qualidade]);
  const aoMontar = useCallback((c: Estudio) => { est.current = c; }, []);
  useEffect(() => {
    const v = new THREE.Vector3(), tela = (x: number, y: number, z: number): Ponto => { v.set(x, y, z).project(est.current!.cam); return [+(v.x * 0.5 + 0.5).toFixed(4), +(-v.y * 0.5 + 0.5).toFixed(4)]; };
    // O que apareceu de um pedido para o outro. "Fantasma": deixa de ser desenhado, mas continua fazendo sombra; a diferença entre
    // as duas fotos separa o objeto (opaco) da sombra dele (que escurece o que houver embaixo).
    const visto = new Set<string>(), trocados = new Map<THREE.Mesh, THREE.Material | THREE.Material[]>(), nada = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false });
    const emCena = () => {
      const [dyn, gente, ...extras] = est.current!.world.vivos(), out: Array<[string, THREE.Object3D]> = [];
      for (const o of [...gente!.children, ...extras]) if (o.visible) out.push([o.uuid, o]);
      for (const o of dyn!.children) if (!o.userData.proprio) o.children.forEach((c, i) => out.push([`luxo${i}`, c]));
      return out;
    };
    const fabrica = {
      marcar: () => { visto.clear(); for (const [k] of emCena()) visto.add(k); },
      fantasma: (liga: boolean) => {
        for (const [m, mat] of trocados) m.material = mat; trocados.clear(); if (!liga) return 0;
        for (const [k, o] of emCena()) if (!visto.has(k)) o.traverse((x) => { const m = x as THREE.Mesh, mat = m.material as THREE.MeshBasicMaterial | undefined; if (m.isMesh && !(mat?.isMeshBasicMaterial && mat.transparent)) { trocados.set(m, m.material); m.material = nada; } });
        return trocados.size;
      },
      /** Televisão da espera de uma cor só: comparando duas cores se vê o que passa na frente dela. */
      tv: (cor: string | null) => { for (const o of est.current!.world.vivos()[0]!.children as THREE.Mesh[]) if (o.userData.proprio) { o.userData.tela ??= o.material; o.material = cor ? new THREE.MeshBasicMaterial({ color: cor }) : o.userData.tela; } },
      roteiro: () => roteiro(nivel),
      pedir: (p: Partial<Pedido>) => setE((a) => ({ ...a, ...p, dyn: { ...NEUTRO, ...(p.dyn ?? {}) } })),
      pronto: () => !!est.current && est.current.world.faltam() === 0 && est.current.world.chegando() === 0,
      foto: (vezes = 1) => { for (let i = 0; i < vezes; i++) est.current!.desenhar(); return est.current!.canvas.toDataURL("image/png"); },
      /** Onde cada coisa ficou na última foto (0 a 1, da esquerda e do alto). */
      medidas: () => {
        const { world } = est.current!, a = atual.current, id = a.sala, r = ROOMS[id];
        if (a.modo === "mapa") return { salas: Object.fromEntries(roomsDoNivel(nivel).map((q) => { const cantos = (h: number) => [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, j]) => tela(q.cx + (i! * ROOM_W) / 2, h, q.cz + (j! * ROOM_D) / 2)); return [q.id, { chao: cantos(0), topo: cantos(WALL_H), placa: tela(q.cx, 3.4, q.cz) }]; })) };
        const pontos: Record<string, Ponto> = {}, pessoas: Record<string, { marca: Ponto; pe: number }> = {}, rostos: number[][] = [];
        for (const h of LOCATIONS[id].hotspots) if (h.kind !== "pessoa") { const p = world.anchor(id, h.id); pontos[h.id] = tela(p.x, p.y, p.z); }
        for (const p of a.dyn.people ?? []) { const q = world.anchor(id, p.hotspotId); pessoas[p.hotspotId] = { marca: tela(q.x, world.altura(p.hotspotId) + 0.45, q.z), pe: tela(q.x, 0, q.z)[1] }; }
        world.cabecas(id, (x, topo, z) => { const [cx, y0] = tela(x, topo + 0.04, z), [, y1] = tela(x, topo - 0.46, z); rostos.push([cx, y0, y1, tela(x, 0, z)[1]]); });   // rosto (centro, alto e queixo) e pés
        const t = id === "recepcao" ? SALAS3D.recepcao!.tv! : null, tv = t ? [[-1, 1], [1, 1], [1, -1], [-1, -1]].map(([i, j]) => tela(r.cx + t[0]! + (i! * t[3]!) / 2, t[1]! + (j! * t[4]!) / 2, r.cz + t[2]!)) : undefined;
        return { pontos, pessoas, rostos, tv };
      },
    };
    (window as unknown as { __cena: typeof fabrica }).__cena = fabrica;
  }, [nivel]);
  return (
    <div id="cena" style={{ width: larg, height: alt }}>
      <style>{`#cena > div { width: ${larg}px !important; height: ${alt}px !important; max-height: none !important; min-height: 0 !important; aspect-ratio: auto !important; border-radius: 0 !important; }`}</style>
      <World3D s={sala} hs={[]} q="alta" modo={e.modo} foco={null} pins={{} as never} onPick={() => undefined} onGoRoom={() => undefined} onModo={() => undefined} reduzir onFail={() => undefined} dynFixo={e.dyn} aoMontar={aoMontar} />
    </div>
  );
}
export default function Page() { return <Suspense><G /></Suspense>; }
