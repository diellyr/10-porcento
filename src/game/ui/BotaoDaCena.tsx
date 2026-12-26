import { LOCATIONS } from "../content/locations";
import type { LocationId } from "../engine/types";
import { comPlaca } from "./comPlaca";
import type { ActiveHotspot } from "./GameScene";

const ICON: Record<ActiveHotspot["estado"], string> = { novo: "🔍", visto: "✓", porta: "➜", mesa: "🖋️", pessoa: "💬", "pessoa-feita": "✓" };

/** Botão sobre a cena, igual no 3D e no 2D. Quem o coloca no lugar é a cena (`style`). `pulsa`: chama a atenção para o que ainda não foi visto. */
export function BotaoDaCena({ a, onPick, guardar, style, pulsa = false }: { a: ActiveHotspot; onPick: (a: ActiveHotspot) => void; guardar?: (n: HTMLButtonElement | null) => void; style?: React.CSSProperties; pulsa?: boolean }) {
  const visto = a.estado === "visto" || a.estado === "pessoa-feita", porta = a.estado === "porta";
  return (
    <button ref={guardar} type="button" onClick={() => onPick(a)} data-hotspot={a.h.id} data-estado={a.estado} style={style} aria-label={`${porta ? comPlaca(a.rotulo, a.ref as LocationId) : a.rotulo}${visto ? " (já visto)" : ""}`} title={a.rotulo}
      className={`pointer-events-auto absolute left-0 top-0 ${porta ? "flex h-9 items-center gap-1 whitespace-nowrap px-3 text-sm" : "grid size-11 place-items-center text-xl"} rounded-full border-[3px] border-white font-extrabold shadow-lg ${visto ? "bg-[color:var(--g-green)] text-white" : porta ? "bg-[color:var(--g-blue)] text-white" : a.estado === "mesa" ? "bg-[color:var(--g-yellow)]" : "bg-[color:var(--g-orange)] text-white"}`}>
      <span aria-hidden>{a.estado === "novo" ? a.h.icone : ICON[a.estado]}</span>{porta && <span aria-hidden>{LOCATIONS[a.ref as LocationId].curto}</span>}
      {pulsa && !visto && !porta && <span aria-hidden className="pointer-events-none absolute -inset-[3px] rounded-full border-2 border-[color:var(--g-orange)]" style={{ animation: "g-ring 1.8s infinite" }} />}
    </button>
  );
}
