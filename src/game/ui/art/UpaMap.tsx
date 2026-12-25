"use client";
import { LOCATIONS } from "@/game/content/locations";
import type { LocationId } from "@/game/engine/types";
import { CENAS, arquivoDaCena, recorteDaSala } from "./cena";

export interface MapPin { novo: number; objetivo: boolean }

/** Mapa do nível: vista aérea das salas, fotografada na cena 3D. Os botões são HTML (teclado e toque), recortados no contorno de cada sala. */
export function UpaMap({ atual, pins, onSelect, nome, nivel, locais, obraConcluida = false }: { atual: LocationId; pins: Partial<Record<LocationId, MapPin>>; onSelect: (l: LocationId) => void; nome: string; nivel: number; locais: readonly LocationId[]; obraConcluida?: boolean }) {
  const foto = nivel === 1 && obraConcluida ? "1-pronto" : String(nivel), m = CENAS.mapas[foto]!;
  return (
    <div className="relative w-full select-none overflow-hidden rounded-[18px] bg-[#7f9558]" style={{ aspectRatio: "1400 / 868" }}>
      <img src={arquivoDaCena(`mapa-${foto}`, m.v)} alt={`Vista aérea: ${nome}`} draggable={false} decoding="async" className="absolute inset-0 h-full w-full" />
      {locais.map((k) => {
        const { area, placa: [x, y] } = m.salas[k]!, pin = pins[k] ?? { novo: 0, objetivo: false }, aqui = atual === k;
        return (
          <div key={k} className="group contents">
            <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden className={`pointer-events-none absolute inset-0 h-full w-full transition-opacity duration-150 group-hover:opacity-100 group-has-[:focus-visible]:opacity-100 ${aqui ? "opacity-90" : "opacity-0"}`}>
              <polygon points={area.map((p) => p.join(",")).join(" ")} fill="#fff" fillOpacity={aqui ? 0 : 0.16} stroke={aqui ? "#2a5be0" : "#fff"} strokeWidth={aqui ? 4 : 3} strokeLinejoin="round" vectorEffect="non-scaling-stroke" />
            </svg>
            <button type="button" onClick={() => onSelect(k)} aria-label={`${LOCATIONS[k].nome}${aqui ? " (você está aqui)" : ""}${pin.objetivo ? ", objetivo atual" : ""}${pin.novo ? `, ${pin.novo} novidade(s)` : ""}`}
              className="absolute border-0 bg-transparent p-0 outline-none" style={recorteDaSala(area)} />
            <span aria-hidden className="pointer-events-none absolute flex -translate-x-1/2 -translate-y-1/2 flex-col items-center gap-0.5 sm:gap-1" style={{ left: `${x}%`, top: `${y}%` }}>
              <span className={`flex items-center gap-1 whitespace-nowrap rounded-full border-2 bg-white px-1.5 py-0.5 text-[10px] font-extrabold leading-tight shadow-lg sm:border-[3px] sm:px-3 sm:py-1 sm:text-sm ${aqui ? "border-[color:var(--g-blue)]" : "border-white"}`}>
                {LOCATIONS[k].curto}{pin.novo > 0 && <span className="grid size-4 place-items-center rounded-full bg-[color:var(--g-orange)] text-[10px] text-white sm:size-6 sm:text-xs">{pin.novo}</span>}
              </span>
              {aqui && <span className="whitespace-nowrap rounded-full bg-[color:var(--g-blue)] px-1.5 text-[9px] font-bold text-white sm:px-2.5 sm:py-0.5 sm:text-xs">Você está aqui</span>}
              {pin.objetivo && <span className="whitespace-nowrap rounded-full bg-[color:var(--g-yellow)] px-1.5 text-[9px] font-extrabold text-[color:var(--g-ink)] sm:px-2 sm:py-0.5 sm:text-xs">📍 Caso</span>}
            </span>
          </div>
        );
      })}
    </div>
  );
}
