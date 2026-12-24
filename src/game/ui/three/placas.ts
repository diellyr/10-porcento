/** Arrumação dos botões sobre a cena 3D (em pixels da área da cena). Sem three.js nem DOM: conferida em tests/unit/placas.test.ts. */
export interface Caixa { x0: number; y0: number; x1: number; y1: number }
export interface Botao { x: number; y: number; w: number; h: number }

const FOLGA = 4;
export const caixaDe = (b: Botao): Caixa => ({ x0: b.x - b.w / 2, y0: b.y - b.h / 2, x1: b.x + b.w / 2, y1: b.y + b.h / 2 });

/**
 * Lugar livre mais perto de onde o botão deveria ficar (x, y = centro): inteiro dentro da tela e sem encostar em nenhum
 * obstáculo. O ótimo está sempre no cruzamento das bordas dos obstáculos, por isso basta testar esses pontos. Se não houver
 * lugar, o botão fica onde estava, só preso à tela.
 */
export function encaixar(b: Botao, obst: readonly Caixa[], larg: number, alt: number): { x: number; y: number } {
  const a = b.w / 2, c = b.h / 2, preso = (v: number, m: number, t: number) => Math.max(m + FOLGA, Math.min(t - m - FOLGA, v));
  const x = preso(b.x, a, larg), y = preso(b.y, c, alt);
  const livre = (cx: number, cy: number) => {
    if (cx - a < FOLGA - 0.01 || cx + a > larg - FOLGA + 0.01 || cy - c < FOLGA - 0.01 || cy + c > alt - FOLGA + 0.01) return false;
    for (const o of obst) if (cx + a > o.x0 && cx - a < o.x1 && cy + c > o.y0 && cy - c < o.y1) return false;
    return true;
  };
  if (livre(x, y)) return { x, y };
  const xs = [x], ys = [y]; let melhor = { x, y }, menor = Infinity;
  for (const o of obst) { xs.push(o.x0 - a - FOLGA, o.x1 + a + FOLGA); ys.push(o.y0 - c - FOLGA, o.y1 + c + FOLGA); }
  for (const cx of xs) for (const cy of ys) { const d = (cx - x) ** 2 + (cy - y) ** 2; if (d < menor && livre(cx, cy)) { menor = d; melhor = { x: cx, y: cy }; } }
  return melhor;
}
