import { CLICKS, SECTIONS, STEPS, type RecentEvent } from "./observability";

const br = (v: number, digits: number) => v.toLocaleString("pt-BR", { minimumFractionDigits: digits, maximumFractionDigits: digits });
export const percent = (v: number | null | undefined) => (v == null ? "—" : `${br(v, Number.isInteger(v) ? 0 : 1)}%`);

export function duration(seconds: number | null | undefined): string {
  if (seconds == null) return "—";
  const s = Math.round(seconds), m = Math.floor(s / 60);
  return m ? `${m} min ${String(s % 60).padStart(2, "0")} s` : `${s} s`;
}

/** Variação em relação ao período anterior; nula quando não há com o que comparar. */
export const delta = (now: number | null | undefined, before: number | null | undefined) => (before ? (100 * ((now ?? 0) - before)) / before : null);

export function ago(iso: string, now = Date.now()): string {
  const s = Math.max(0, (now - Date.parse(iso)) / 1000);
  if (s < 60) return "agora";
  if (s < 3600) return `há ${Math.floor(s / 60)} min`;
  if (s < 86_400) return `há ${Math.floor(s / 3600)} h`;
  return new Date(iso).toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" });
}

const CONTINENT: Record<string, string> = { America: "América", Europe: "Europa", Africa: "África", Asia: "Ásia", Australia: "Austrália", Pacific: "Pacífico", Atlantic: "Atlântico", Indian: "Índico", Antarctica: "Antártida" };
const CITY: Record<string, string> = { "Sao Paulo": "São Paulo", Belem: "Belém", Cuiaba: "Cuiabá", Maceio: "Maceió", Araguaina: "Araguaína", Santarem: "Santarém", Eirunepe: "Eirunepé", Lisbon: "Lisboa", "New York": "Nova York", London: "Londres" };
/** "America/Sao_Paulo" → "São Paulo (América)": é o fuso do aparelho, não a localização. */
export function region(tz: string | null | undefined): string {
  if (!tz || tz === "?") return "Não informada";
  const [continent = "", ...rest] = tz.split("/");
  if (!rest.length) return tz;
  const city = rest.at(-1)!.replace(/_/g, " ");
  return `${CITY[city] ?? city} (${CONTINENT[continent] ?? continent})`;
}

export function language(code: string): string {
  if (code === "?" || !code) return "Não informado";
  try { const n = new Intl.DisplayNames("pt-BR", { type: "language" }).of(code) ?? code; return n[0]!.toUpperCase() + n.slice(1); } catch { return code; }
}

export const device = (k: string | null) => (k === "desktop" ? "Computador" : k === "mobile" ? "Celular" : k === "tablet" ? "Tablet" : "Não identificado");
const section = Object.fromEntries(SECTIONS), step = Object.fromEntries(STEPS);
export const sectionLabel = (k: string) => section[k] ?? k;
export const stepLabel = (k: string) => step[k] ?? k;
export const clickLabel = (k: string) => CLICKS[k] ?? k;

const EVENT: Record<string, string> = { pageview: "Abriu a página", section: "Chegou à seção", click: "Clicou", form_submit: "Começou uma partida", etapa: "Avançou no jogo", leave: "Saiu ou minimizou" };
export const eventLabel = (e: string) => EVENT[e] ?? e;
export const eventDetail = (e: RecentEvent) => {
  const t = e.target ?? "";
  return e.event === "section" ? sectionLabel(t) : e.event === "click" ? clickLabel(t) : e.event === "etapa" ? stepLabel(t) : e.event === "form_submit" ? "" : e.path ?? "";
};
