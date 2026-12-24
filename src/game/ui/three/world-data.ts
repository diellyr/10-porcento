import type { LocationId } from "../../engine/types";
import { LEVELS } from "../../content/levels";
import { LOCATIONS } from "../../content/locations";
import { LOC_INFO } from "../../content/niveis";
import { SLOTS, buildAnchors } from "../../content/niveis/layout";
import { SALAS3D } from "./fichas";

/** Planta do prédio (unidade ≈ 1 m): três salas ao norte do corredor (porta ao sul) e duas ou três ao sul (porta ao norte). */
export interface RoomDef { id: LocationId; cx: number; cz: number; door: "N" | "S" }
export const ROOM_W = 9.6, ROOM_D = 7, WALL_H = 2.9, WALL_T = 0.28;

const sala = (id: string, cx: number, cz: number): RoomDef => ({ id: id as LocationId, cx, cz, door: cz < 0 ? "S" : "N" });
/** Níveis 1 e 2: as salas ocupam as mesmas posições da grade; cada nível só monta as suas. */
const ROOMS_BASE = Object.fromEntries([
  sala("farmacia", -10, -4.5), sala("enfermagem", 0, -4.5), sala("administracao", 10, -4.5), sala("recepcao", -10, 4.5), sala("patio", 0, 4.5), sala("cofre", 10, 4.5),
  sala("planejamento", -10, -4.5), sala("secretaria", 0, -4.5), sala("prefeitura", 10, -4.5), sala("ubs", -10, 4.5), sala("camara", 10, 4.5),
].map((r) => [r.id, r]));
/** Níveis 3 a 7: posição pela ordem do local no nível. */
const ROOMS_NX = Object.fromEntries(Object.values(LOC_INFO).map(({ spec, slot }) => [spec.id, sala(spec.id, SLOTS[slot]!.cx, SLOTS[slot]!.cz)]));
export const ROOMS = { ...ROOMS_BASE, ...ROOMS_NX } as Record<LocationId, RoomDef>;
/** Salas construídas em cada nível da carreira. */
export const ROOMS_POR_NIVEL: Record<number, LocationId[]> = Object.fromEntries(Object.values(LEVELS).map((l) => [l.nivel, l.locais]));
export const roomsDoNivel = (nivel: number): RoomDef[] => (ROOMS_POR_NIVEL[nivel] ?? ROOMS_POR_NIVEL[1]!).map((id) => ROOMS[id]);

/** Âncora 3D (coordenadas locais da sala: x, y, z) de cada ponto interativo; a posição de quem está presente vem daqui (y = 0 para pessoas). */
const ANCHORS_BASE: Record<string, [number, number, number]> = {
  // recepção
  "p-patio": [-0.9, 1.5, -3.2], "p-enfermagem": [0.9, 1.5, -3.2], celia: [-2.6, 0, 0.2], "pc-balcao": [1.6, 1.5, -1.3], quadro: [-2.4, 2.1, -3.2],
  // farmácia
  estante: [-3.3, 1.3, -2.2], "pc-consumo": [0.2, 1.5, 0.8], mural: [1.8, 2.0, -3.2], caixas: [3.6, 0.9, 1.6], "mesa-conf": [2.6, 1.3, -0.4], roberto: [2.6, 0, 1.9],
  "p-enf2": [-1.2, 0.5, 3.2], "p-adm2": [1.2, 0.5, 3.2],
  // enfermagem
  joana: [1.8, 0, 0.4], escala: [-2.0, 2.0, -3.2], monitor: [-3.4, 1.5, 1.0], leitos: [-3.6, 1.2, -1.8], "p-rec2": [-1.2, 0.5, 3.2], "p-far2": [1.2, 0.5, 3.2],
  // gabinete
  mesa: [0.4, 1.4, -0.6], toninho: [-3.2, 0, 1.2], juninho: [3.4, 0, 1.4], ana: [2.6, 0, -2.4], "roberto-adm": [-1.2, 0, 2.4], recado: [-2.2, 2.0, -3.2],
  memo: [1.2, 2.0, -3.2], "pc-adm": [-0.6, 1.5, -0.4], pasta: [1.6, 1.3, -0.4], "p-far3": [-1.2, 0.5, 3.2], "p-cofre": [1.2, 0.5, 3.2],
  // cofre
  guardiao: [0.2, 0, -0.9], livro: [-2.2, 1.4, 1.0], "cofre-porta": [3.2, 1.6, -2.9], "mesa-cofre": [0.4, 1.4, 0.4], bento: [-3.2, 0, 1.2], "p-adm4": [0, 1.9, -3.2],
  // pátio
  // nível 2 — secretaria
  "n2-mesa": [0.4, 1.4, -0.6], "n2-marlene": [-3.0, 0, 1.2], "n2-valdemar": [0.6, 0, 1.7], "n2-roberto": [-2.7, 0, 1.4], "n2-pc": [2.2, 1.5, -2.6], "n2-pasta": [1.6, 1.3, -0.4], "n2-recado": [-2.2, 2.0, -3.2],
  "n2-d-plan": [-2.4, 0.5, 3.2], "n2-d-pref": [-0.8, 0.5, 3.2], "n2-d-cam": [0.8, 0.5, 3.2], "n2-d-ubs": [2.4, 0.5, 3.2],
  // planejamento
  "n2-rita": [2.9, 0, 0.3], "n2-painel-mapa": [-2.0, 2.0, -3.2], "n2-painel-fila": [0.8, 2.0, -3.2], "n2-mesa-dados": [0.2, 1.3, -0.2], "n2-quadro-metas": [3.0, 2.0, -3.2], "n2-d-sec-p": [-1.2, 0.5, 3.2], "n2-d-ubs-p": [1.2, 0.5, 3.2],
  // prefeitura
  "n2-lucia": [0.4, 0, -1.7], "n2-guardiao": [-3.0, 0, 1.2], "n2-mesa-pref": [0.4, 1.3, -0.6], "n2-d-sec-r": [-1.2, 0.5, 3.2], "n2-d-cam-r": [1.2, 0.5, 3.2],
  // câmara
  "n2-nelson": [-2.4, 0, 0.1], "n2-cornelio": [2.4, 0, 0.1], "n2-celia": [-2.4, 0, 0.1], "n2-bento": [2.4, 0, 0.1], "n2-mesa-cam": [0, 1.3, 0.2], "n2-d-pref-c": [-1.2, 1.9, -3.2], "n2-d-sec-c": [1.2, 1.9, -3.2],
  // UBS
  "n2-edu": [1.8, 0, 0.4], "n2-balcao": [-0.6, 1.4, -1.4], "n2-d-sec-u": [-1.2, 1.9, -3.2], "n2-d-plan-u": [1.2, 1.9, -3.2],
  obra: [2.4, 1.6, -0.6], placa: [-0.6, 1.6, 0.6], cornelio: [-1.1, 0, 1.75], "p-rec3": [0, 1.9, -3.2],
};

export const ANCHORS: Record<string, [number, number, number]> = { ...ANCHORS_BASE, ...Object.assign({}, ...Object.values(LOC_INFO).map(({ spec, slot }) => buildAnchors(spec, slot))) };
// salas novas: os pontos e as pessoas acompanham os móveis de verdade (salas.json, escrito junto com cada sala)
for (const [sala, f] of Object.entries(SALAS3D)) {
  for (const [id, p] of Object.entries(f!.pontos ?? {})) ANCHORS[`${sala}:${id}` in ANCHORS ? `${sala}:${id}` : id] = p;
  if (f!.pessoas) LOCATIONS[sala as LocationId].hotspots.filter((h) => h.kind === "pessoa").forEach((h, i) => { const p = f!.pessoas![i]; if (p) ANCHORS[h.id] = [p[0]!, 0, p[1]!]; });
}
