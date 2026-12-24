import FICHAS from "./salas.json";

/** O que cada sala nova (tools/blender/salas → fazer.py) informa ao jogo. Coordenadas da sala, em metros; parede do fundo em z = −3,36. */
export interface FichaSala {
  /** muda quando o arquivo muda (evita cópia antiga guardada no navegador) */ v: string; porta?: "N" | "S";
  /** pontos clicáveis que mudaram de lugar em relação ao padrão (sem o prefixo da sala) */ pontos?: Record<string, [number, number, number]>;
  /** lugares [x, z] de quem fala, na ordem em que o local os declara */ pessoas?: number[][];
  /** lugares [x, z, giro?, altura do assento?] dos figurantes, na ordem de figurantes.ts */ figurantes?: number[][];
  /** lugar [x, z, giro?] do Gestor na própria sala */ gestor?: number[];
  /** objetos de ostentação [x, y, z, giro]: troféu, maleta, dinheiro, dinheiro, maleta, trono, dinheiro */ luxo?: number[][];
  /** televisão com a espera [x, y, z, largura, altura] */ tv?: number[];
  /** janelas por onde o sol entra (parede oeste): [z, largura, altura, peitoril] */ sol?: number[][];
  /** 0 a 1: quanto a luz aparece no ar; sala clara quase não mostra */ feixe?: number;
  /** ao ar livre: sem paredes */ aberta?: 1;
}
export const SALAS3D = FICHAS as unknown as Readonly<Record<string, FichaSala | undefined>>;
