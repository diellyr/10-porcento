"use client";
import { LOCATIONS } from "@/game/content/locations";
import type { LocationId } from "@/game/engine/types";
import { comPlaca } from "../comPlaca";
import { CENAS, arquivoDaCena, recorteDaSala } from "./cena";

export interface MapPin { novo: number; objetivo: boolean }

/** Mapa do nível: vista aérea das salas, fotografada na cena 3D. Os botões são HTML (teclado e toque), recortados no contorno de cada sala. */
export function UpaMap({ atual, pins, onSelect, nome, nivel, locais, obraConcluida = false }: { atual: LocationId; pins: Partial<Record<LocationId, MapPin>>; onSelect: (l: LocationId) => void; nome: string; nivel: number; locais: readonly LocationId[]; obraConcluida?: boolean }) {
  const foto = nivel === 1 && obraConcluida ? "1-pronto" : String(nivel), m = CENAS.mapas[foto]!;
  return (
    <div className="@container relative isolate w-full select-none overflow-hidden rounded-[18px] bg-[#7f9558]" style={{ aspectRatio: "1400 / 868" }}>
      <img src={arquivoDaCena(`mapa-${foto}`, m.v)} alt={`Vista aérea: ${nome}`} draggable={false} decoding="async" className="absolute inset-0 h-full w-full" />
      {locais.map((k) => {
        const { area, placa: [x, y] } = m.salas[k]!, pin = pins[k] ?? { novo: 0, objetivo: false }, aqui = atual === k;
        return (
          <div key={k} className="group contents">
            <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden className={`pointer-events-none absolute inset-0 h-full w-full transition-opacity duration-150 group-hover:opacity-100 group-has-[:focus-visible]:opacity-100 ${aqui ? "opacity-90" : "opacity-0"}`}>
              <polygon points={area.map((p) => p.join(",")).join(" ")} fill="#fff" fillOpacity={aqui ? 0 : 0.16} stroke={aqui ? "#2a5be0" : "#fff"} strokeWidth={aqui ? 4 : 3} strokeLinejoin="round" vectorEffect="non-scaling-stroke" />
            </svg>
            <button type="button" onClick={() => onSelect(k)} aria-label={`${comPlaca(LOCATIONS[k].nome, k)}${aqui ? " (você está aqui)" : ""}${pin.objetivo ? ", objetivo atual" : ""}${pin.novo ? `, ${pin.novo} novidade(s)` : ""}`}
              className="absolute border-0 bg-transparent p-0 outline-none" style={recorteDaSala(area)} />
            {/* a placa fica sempre no mesmo ponto; no mapa estreito os avisos por extenso cobririam as vizinhas: bastam a placa azul e o 📍 */}
            <span aria-hidden className="pointer-events-none absolute z-10 -translate-x-1/2 -translate-y-1/2" style={{ left: `${x}%`, top: `${y}%` }}>
              <span data-placa className={`flex items-center gap-1 whitespace-nowrap rounded-full border-2 border-white px-1.5 py-px text-[10px] font-extrabold leading-tight shadow-lg @md:px-2 @md:text-xs @3xl:border-[3px] @3xl:px-3 @3xl:py-1 @3xl:text-sm ${aqui ? "bg-[color:var(--g-blue)] text-white" : "bg-white"}`}>
                {pin.objetivo && <span className="@3xl:hidden">📍</span>}{LOCATIONS[k].curto}{pin.novo > 0 && <span className="grid size-3.5 place-items-center rounded-full bg-[color:var(--g-orange)] text-[9px] text-white @md:size-4 @md:text-[10px] @3xl:size-6 @3xl:text-xs">{pin.novo}</span>}
              </span>
              <span className="absolute left-1/2 top-full mt-1 hidden -translate-x-1/2 flex-col items-center gap-1 whitespace-nowrap text-xs @3xl:flex">
                {aqui && <span data-placa className="rounded-full bg-[color:var(--g-blue)] px-2.5 py-0.5 font-bold text-white">Você está aqui</span>}
                {pin.objetivo && <span data-placa className="rounded-full bg-[color:var(--g-yellow)] px-2 py-0.5 font-extrabold text-[color:var(--g-ink)]">📍 Caso</span>}
              </span>
            </span>
          </div>
        );
      })}
    </div>
  );
}
