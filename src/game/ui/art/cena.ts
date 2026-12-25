import { CONV_BY_ID } from "@/game/content/conversations";
import { LOCATIONS } from "@/game/content/locations";
import type { WorldView } from "@/game/engine/scoring";
import type { CharId, LocationId } from "@/game/engine/types";
import FICHAS from "./cenas.json";

/**
 * Cenas do modo 2D: fotos das próprias salas 3D (tools/cenas2d). Cada sala tem um fundo e camadas recortadas — uma por personagem
 * e uma por coisa que muda (fila, falta de remédio, luxo…). Aqui se decide o que aparece; tudo em % da imagem, que é 16:9.
 */
export type Ponto = [number, number];
/** final do nome do arquivo, esquerda, alto, largura, altura e linha dos pés: quem tem os pés mais embaixo está mais perto e fica na frente */
type Camada = [string, number, number, number, number, number];
/** centro, alto e queixo: os botões não cobrem o rosto de ninguém */
export type Rosto = [number, number, number];
export interface FichaCena {
  /** muda quando alguma foto muda (evita cópia antiga guardada no navegador) */ v: string;
  pontos: Record<string, Ponto>; pessoas: Record<string, Partial<Record<CharId, { marca: Ponto; rosto: Rosto; c: Camada }>>>;
  estados: Record<string, { c: Camada[]; rostos?: Rosto[] }>; rostos: Rosto[]; /** painel de espera: os cantos da tela e o que passa na frente dela */ tv?: { cantos: [Ponto, Ponto, Ponto, Ponto]; frente: Camada };
}
export interface FichaMapa { v: string; salas: Record<string, { area: Ponto[]; placa: Ponto }> }
export const CENAS = FICHAS as unknown as { salas: Readonly<Record<string, FichaCena | undefined>>; mapas: Readonly<Record<string, FichaMapa | undefined>> };

export const arquivoDaCena = (nome: string, v: string) => `/jogo/cenas/${nome}.webp?v=${v}`;
/** O pátio tem duas versões: com a sala de observação em obra e com ela entregue. */
export const salaDaCena = (l: LocationId, obraConcluida: boolean): string => (l === "patio" && obraConcluida ? "patio-pronto" : l);

/** O que foi fotografado neste estado aparece agora? São os mesmos limites da cena 3D (three/world.ts). */
export function aparece(estado: string, w: WorldView): boolean {
  const n = Number(/\d$/.exec(estado)?.[0] ?? 0);
  switch (estado.replace(/\d$/, "")) {
    case "fila": return w.filaNivel >= n;
    case "equipe": return w.equipeNivel >= n;
    case "luxo": return w.luxoNivel >= n;
    case "melhoria": return w.melhoria > 0;
    case "degradado": return w.degradacao > 1;
    case "falta": return w.estoqueNivel <= 1;
    case "carrao": return w.luxoNivel > 1;
    case "obra": return w.obraConcluida;
    default: return false;
  }
}

export interface CamadaDaCena { id: string; url: string; x: number; y: number; w: number; h: number; pe: number; pessoa: boolean }
export interface CenaMontada { fundo: string; camadas: CamadaDaCena[]; rostos: Rosto[]; marcas: Record<string, Ponto>; tv?: { cantos: readonly Ponto[]; frente: CamadaDaCena } }

/** Fundo, camadas na ordem de empilhar, rostos e lugar de cada botão. */
export function montarCena(l: LocationId, w: WorldView, pessoas: Partial<Record<string, CharId>>): CenaMontada {
  const sala = salaDaCena(l, w.obraConcluida), f = CENAS.salas[sala]!, camadas: CamadaDaCena[] = [], rostos = [...f.rostos], marcas = { ...f.pontos };
  const ler = ([fim, x, y, larg, alt, pe]: Camada, pessoa = false): CamadaDaCena => ({ id: fim, url: arquivoDaCena(`${sala}.${fim}`, f.v), x, y, w: larg, h: alt, pe, pessoa });
  for (const [nome, e] of Object.entries(f.estados)) if (aparece(nome, w)) { for (const c of e.c) camadas.push(ler(c)); rostos.push(...(e.rostos ?? [])); }
  for (const [ponto, quem] of Object.entries(pessoas)) { const p = quem && f.pessoas[ponto]?.[quem]; if (p) { camadas.push(ler(p.c, true)); marcas[ponto] = p.marca; rostos.push(p.rosto); } }
  return { fundo: arquivoDaCena(sala, f.v), camadas: camadas.sort((a, b) => a.pe - b.pe), rostos, marcas, tv: f.tv && { cantos: f.tv.cantos, frente: ler(f.tv.frente) } };
}

/** Todas as pessoas que um ponto da sala pode ter, em qualquer caso. */
export const quemPodeEstar = (l: LocationId): Array<[string, CharId]> => LOCATIONS[l].hotspots.flatMap((h) => (h.kind === "pessoa" ? h.entradas.flatMap((e): Array<[string, CharId]> => { const c = CONV_BY_ID[e.ref]; return c ? [[h.id, c.who as CharId]] : []; }) : []));

/** Clima da gestão: com qualidade alta a foto fica como é; conforme ela cai, a luz esfria e baixa. Cor medida em fotos da cena 3D com qualidade 25. */
const FRIO: [number, number, number] = [222, 229, 246];
export function climaDaCena(qualidade: number): string {
  const k = 1 - Math.max(0, Math.min(1, (qualidade - 25) / 60)); return `rgb(${FRIO.map((c) => Math.round(255 + (c - 255) * k)).join(" ")})`;
}

/** matrix3d que leva o retângulo 0,0–w,h aos quatro cantos dados (sentido horário, do alto à esquerda), em pixels. */
export function perspectiva(w: number, h: number, q: readonly Ponto[]): string {
  const [[x0, y0], [x1, y1], [x2, y2], [x3, y3]] = q as [Ponto, Ponto, Ponto, Ponto], dx1 = x1 - x2, dx2 = x3 - x2, dy1 = y1 - y2, dy2 = y3 - y2, sx = x0 - x1 + x2 - x3, sy = y0 - y1 + y2 - y3, det = dx1 * dy2 - dx2 * dy1;
  const g = (sx * dy2 - dx2 * sy) / det, k = (dx1 * sy - sx * dy1) / det, a = x1 - x0 + g * x1, b = x3 - x0 + k * x3, d = y1 - y0 + g * y1, e = y3 - y0 + k * y3;
  return `matrix3d(${[a / w, d / w, 0, g / w, b / h, e / h, 0, k / h, 0, 0, 1, 0, x0, y0, 0, 1].map((n) => +n.toFixed(8)).join(",")})`;
}

/** Botão no contorno de uma sala: caixa justa (o centro dela cai na própria sala, que é onde leitor de tela e comando de voz tocam) e o recorte. */
export function recorteDaSala(area: readonly Ponto[]): { left: string; top: string; width: string; height: string; clipPath: string } {
  const xs = area.map((p) => p[0]), ys = area.map((p) => p[1]), x = Math.min(...xs), y = Math.min(...ys), w = Math.max(...xs) - x, h = Math.max(...ys) - y, n = (v: number) => `${+v.toFixed(2)}%`;
  return { left: n(x), top: n(y), width: n(w), height: n(h), clipPath: `polygon(${area.map(([a, b]) => `${n(((a - x) / w) * 100)} ${n(((b - y) / h) * 100)}`).join(", ")})` };
}
