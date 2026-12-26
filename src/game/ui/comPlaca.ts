import { LOCATIONS } from "../content/locations";
import type { LocationId } from "../engine/types";

/** Nome para leitor de tela e comando de voz: contém sempre o texto escrito na placa da sala (WCAG 2.5.3, "rótulo no nome"). */
export function comPlaca(nome: string, sala: LocationId): string {
  const { curto } = LOCATIONS[sala], n = (t: string) => t.toLocaleLowerCase("pt-BR");
  return n(nome).includes(n(curto)) ? nome : `${nome}, ${curto}`;
}
