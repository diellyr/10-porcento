import type { LocationId } from "../../engine/types";
import { LOC_INFO } from "../../content/niveis";
import type { Tema } from "../../content/niveis/tipos";

/**
 * Quem dá vida às salas além dos personagens com nome: pacientes, equipe, servidores e gente passando no corredor.
 * Só posição e modelo (public/jogo/3d/elenco/fig_*-sala.glb); não falam nem mexem em nada do jogo.
 * Sentados: x e z são o centro da cadeira ou da maca que já existe na sala.
 */
export interface Figurante { id: string; sala: LocationId | null; x: number; z: number; yaw: number; pose?: "sentado" | "deitado" | "andando"; /** corredor: até onde vai */ ate?: number; /** altura do assento, quando não é a cadeira comum */ assento?: number }

const P = Math.PI;
const f = (id: string, sala: string | null, x: number, z: number, yaw = 0, pose?: Figurante["pose"]): Figurante => ({ id: `fig_${id}`, sala: sala as LocationId | null, x, z, yaw, pose });
/** Pelo corredor central, entre os bancos e os vasos. */
const anda = (id: string, de: number, ate: number): Figurante => ({ id: `fig_${id}`, sala: null, x: de, z: 0.56, yaw: 0, pose: "andando", ate });

const FILA = ["senhora", "rapaz", "moca", "senhor", "paciente", "operario"];

function upa(fila: number): Figurante[] {
  return [
    ...FILA.slice(0, Math.min(6, 1 + fila)).map((id, i) => ({ ...f(id, "recepcao", -4.0 + i * 1.25, 2.3, P, "sentado"), assento: 0.48 })),
    f("crianca", "recepcao", -4.25, 0.95, 2.5), f("servidor", "recepcao", -4.2, -1.9, 0.5),
    f("enfermeiro", "enfermagem", -2.2, 1.7, -1.2), f("enfermeira", "enfermagem", 2.2, -1.5, 0, "sentado"), f("paciente", "enfermagem", -3.6, -1.7, P / 2, "deitado"),
    f("enfermeira", "farmacia", -1.4, -1.6, 2.6), f("servidora", "farmacia", 0.6, 1.9, P, "sentado"),
    f("servidor", "cofre", 0.2, 1.7, P, "sentado"), f("servidora", "cofre", -2.4, -2.2, 0.6),
    f("senhor", "administracao", -1.2, 1.0, P, "sentado"),
    f("enfermeiro", "patio", -4.2, 1.4, 1.2), f("operario", "patio", 3.6, 1.6, -2.3),
    anda("moca", -13.0, -8.4), anda("rapaz", 1.4, 6.6), anda("senhora", 8.4, 12.9),
  ];
}

function secretaria(): Figurante[] {
  return [
    f("servidora", "secretaria", -1.2, 1.0, P, "sentado"), f("servidor", "planejamento", 0.2, -1.4, 0, "sentado"), f("servidora", "planejamento", -2.6, 1.7, -1.4),
    f("senhor", "prefeitura", 1.8, 1.2, P, "sentado"),
    f("servidor", "camara", -3.4, 2.2, P, "sentado"), f("moca", "camara", 3.2, 2.2, P, "sentado"), f("senhora", "camara", -3.4, 1.2, P, "sentado"),
    f("senhora", "ubs", -3.2, 2.2, P, "sentado"), f("rapaz", "ubs", -1.9, 2.2, P, "sentado"), f("enfermeira", "ubs", 3.0, 0.7, -1.5), f("enfermeiro", "ubs", -0.6, -2.4, 0, "sentado"),
    anda("moca", -13.0, -8.4), anda("operario", 1.4, 6.6),
  ];
}

/** Níveis 3 a 7: a sala é montada pelo tema, então quem está nela também. */
const POR_TEMA: Record<Tema, (sala: string, i: number) => Figurante[]> = {
  gabinete: (s, i) => [f(i % 2 ? "servidor" : "servidora", s, -3.5, -1.5, 0.7)],
  dados: (s, i) => [f(i % 2 ? "servidora" : "servidor", s, 0.2, -1.4, 0, "sentado"), f("servidora", s, -3.3, 1.9, -2.2)].slice(0, i % 2 ? 1 : 2),
  plenario: (s) => [f("senhor", s, -3.4, 2.2, P, "sentado"), f("moca", s, 3.2, 2.2, P, "sentado"), f("servidor", s, -3.4, 1.2, P, "sentado")],
  hospital: (s) => [f("senhora", s, -3.2, 2.4, P, "sentado"), f("rapaz", s, 0.7, 2.4, P, "sentado"), f("enfermeira", s, -0.6, -2.4, 0, "sentado"), f("paciente", s, 3.4, -1.7, P / 2, "deitado")],
  obra: (s) => [f("operario", s, -2.8, 0.6, 1.0)],
  reuniao: (s, i) => [f("servidor", s, -2.2, -1.3, 0, "sentado"), f(i % 2 ? "moca" : "senhor", s, 2.2, -1.3, 0, "sentado")],
};

/** `fila`: faixa da espera na UPA (0 a 5); muda quantos pacientes aguardam sentados. */
export function figurantesDoNivel(nivel: number, salas: readonly string[], fila: number): Figurante[] {
  if (nivel <= 1) return upa(fila);
  if (nivel === 2) return secretaria();
  return [...salas.flatMap((s, i) => { const l = LOC_INFO[s]; return l ? POR_TEMA[l.spec.tema](s, i) : []; }), anda("moca", -13.0, -8.4), anda("rapaz", 1.4, 6.6), anda("senhor", 8.4, 12.9)];
}

/** Onde o Gestor (o jogador) fica na própria sala: ao lado da mesa. Coordenadas da sala, giro em radianos. */
export const LUGAR_DO_GESTOR = (nivel: number): [number, number, number] => (nivel <= 1 ? [1.7, 0.6, 0.3] : nivel === 7 ? [3.6, 0.1, 0.1] : [2.9, 0.2, 0.25]);   // nível 7: cabeceira da mesa do comitê
