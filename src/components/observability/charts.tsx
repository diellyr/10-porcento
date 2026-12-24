"use client";
import { createContext, useContext, useEffect, useId, useLayoutEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { Card } from "@/components/ui/primitives";
import { formatNumber } from "@/lib/format";
import { percent } from "@/lib/observability-format";
import type { Count, ObservabilitySummary } from "@/lib/observability";

/** Azul e laranja do projeto, validados para fundo branco (contraste e daltonismo) com o verificador da skill dataviz. */
export const COLORS = { visitors: "#1a46d4", pageviews: "#d97706" } as const;
const BAR = COLORS.visitors;
/** Mapa de calor: um matiz só, do claro ao escuro. */
const HEAT = { lo: [222, 230, 252], hi: [18, 47, 145] } as const;
const heat = (t: number) => `rgb(${HEAT.lo.map((lo, i) => Math.round(lo + (HEAT.hi[i]! - lo) * t)).join(" ")})`;

/* ───────── dica ao passar o mouse ───────── */
interface Row { value: string; label: string; color?: string }
interface Tip { x: number; y: number; title?: string; rows: Row[] }
const TipContext = createContext<(t: Tip | null) => void>(() => undefined);

export function TipProvider({ children }: { children: ReactNode }) {
  const [tip, setTip] = useState<Tip | null>(null);
  const box = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    const el = box.current;
    if (!el || !tip) return;
    el.style.left = `${Math.max(8, Math.min(innerWidth - el.offsetWidth - 8, tip.x + 14))}px`;
    el.style.top = `${Math.max(8, Math.min(innerHeight - el.offsetHeight - 8, tip.y + 14))}px`;
  }, [tip]);
  return (
    <TipContext.Provider value={setTip}>
      {children}
      {tip && (
        <div ref={box} aria-hidden className="pointer-events-none fixed z-50 min-w-36 max-w-72 rounded-lg border border-line bg-surface px-3 py-2 text-sm text-ink shadow-lg">
          {tip.title && <p className="mb-1 break-words text-xs text-ink-3">{tip.title}</p>}
          {tip.rows.map((r) => <p key={r.label} className="flex items-center gap-2">{r.color && <i className="size-2.5 shrink-0 rounded-sm" style={{ background: r.color }} />}<b className="tabular">{r.value}</b><span className="text-ink-2">{r.label}</span></p>)}
        </div>
      )}
    </TipContext.Provider>
  );
}

/* ───────── cartão com a tabela equivalente ───────── */
export interface Table { head: string[]; rows: string[][] }
export const DataTable = ({ head, rows }: Table) => (
  <table className="w-full text-left text-sm">
    <thead className="text-xs text-ink-3"><tr>{head.map((h) => <th key={h} scope="col" className="whitespace-nowrap px-2 py-1.5 font-medium">{h}</th>)}</tr></thead>
    <tbody>{rows.map((r, i) => <tr key={i} className="border-t border-line">{r.map((c, j) => <td key={j} className="tabular px-2 py-1.5">{c}</td>)}</tr>)}</tbody>
  </table>
);

export function ChartCard({ title, sub, wide, table, children }: { title: string; sub: string; wide?: boolean; table?: Table; children: ReactNode }) {
  const [open, setOpen] = useState(false);
  const id = useId();
  return (
    <Card className={`min-w-0 p-4 sm:p-5 ${wide ? "lg:col-span-2 2xl:col-span-3" : ""}`}>
      <section aria-labelledby={id}>
        <div className="flex items-start justify-between gap-3">
          <div className="min-w-0"><h2 id={id} className="font-semibold">{title}</h2><p className="mt-0.5 text-sm text-ink-3">{sub}</p></div>
          {table && <button type="button" aria-expanded={open} onClick={() => setOpen(!open)} className="min-h-8 shrink-0 text-sm font-medium text-primary hover:underline">{open ? "Ver gráfico" : "Ver tabela"}</button>}
        </div>
        <div className="mt-4">{open && table ? <div className="max-h-96 overflow-auto" tabIndex={0} role="region" aria-label={`Tabela: ${title}`}><DataTable {...table} /></div> : children}</div>
      </section>
    </Card>
  );
}
export const Empty = ({ children = "Sem dados no período." }: { children?: ReactNode }) => <p className="rounded-lg border border-dashed border-line px-4 py-8 text-center text-sm text-ink-3">{children}</p>;

/* ───────── barras horizontais (uma série) ───────── */
interface BarProps { title: string; sub: string; items: Count[]; label?: (k: string) => string; unit: string; /** base do percentual (padrão: a soma das barras) */ total?: number }

export function BarCard({ title, sub, items, label = (k) => k, unit, total }: BarProps) {
  const tip = useContext(TipContext);
  const sum = total ?? items.reduce((a, b) => a + b.n, 0), max = Math.max(...items.map((i) => i.n), 0);
  const share = (n: number) => percent(sum ? Math.round((1000 * n) / sum) / 10 : 0);
  return (
    <ChartCard title={title} sub={sub} table={max ? { head: ["Item", unit[0]!.toUpperCase() + unit.slice(1), "%"], rows: items.map((i) => [label(i.k), formatNumber(i.n), share(i.n)]) } : undefined}>
      {!max ? <Empty /> : (
        <ul className="grid gap-1" onPointerLeave={() => tip(null)}>
          {items.map((i) => (
            <li key={i.k} className="grid grid-cols-[minmax(6rem,40%)_1fr] items-center gap-3 rounded-md px-1 py-1 text-sm hover:bg-surface-2"
              onPointerMove={(e) => tip({ x: e.clientX, y: e.clientY, title: label(i.k), rows: [{ value: `${formatNumber(i.n)} ${unit}`, label: `${share(i.n)} do total`, color: BAR }] })}>
              <span className="line-clamp-2 leading-snug text-ink-2 [overflow-wrap:anywhere]">{label(i.k)}</span>
              <span className="flex min-w-0 items-center gap-2">
                <i className="block h-3.5 shrink-0 rounded-r-[4px]" style={{ background: BAR, width: i.n ? `max(3px, calc((100% - 3.5rem) * ${i.n / max}))` : 0 }} />
                <b className="tabular text-[0.8rem] font-semibold">{formatNumber(i.n)}</b>
              </span>
            </li>
          ))}
        </ul>
      )}
    </ChartCard>
  );
}

/* ───────── visitas no tempo ───────── */
const when = (t: string, o: Intl.DateTimeFormatOptions) => new Date(`${t}Z`).toLocaleString("pt-BR", { ...o, timeZone: "UTC" }); // `t` já é a hora local de quem olha
const SERIES = [{ key: "visitors", label: "Visitantes únicos" }, { key: "pageviews", label: "Visualizações" }] as const;

/** 1, 2 ou 5 × potência de 10: marcas redondas no eixo. */
export function niceStep(raw: number): number {
  if (raw <= 1) return 1;
  const p = 10 ** Math.floor(Math.log10(raw)), f = raw / p;
  return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * p;
}

export function TimelineCard({ points, bucket }: { points: ObservabilitySummary["timeline"]; bucket: "hour" | "day" }) {
  const long = (t: string) => when(t, bucket === "hour" ? { weekday: "short", day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" } : { weekday: "short", day: "2-digit", month: "2-digit", year: "numeric" });
  return (
    <ChartCard wide title="Visitas ao longo do tempo" sub={bucket === "hour" ? "Por hora" : "Por dia"} table={{ head: ["Período", ...SERIES.map((s) => s.label)], rows: points.map((p) => [long(p.t), formatNumber(p.visitors), formatNumber(p.pageviews)]) }}>
      <ul className="mb-2 flex flex-wrap gap-4 text-sm text-ink-2">{SERIES.map((s) => <li key={s.key} className="flex items-center gap-2"><i className="h-[3px] w-4 rounded" style={{ background: COLORS[s.key] }} />{s.label}</li>)}</ul>
      <Lines points={points} short={(t) => when(t, bucket === "hour" ? { hour: "2-digit", minute: "2-digit" } : { day: "2-digit", month: "2-digit" })} long={long} />
    </ChartCard>
  );
}

function Lines({ points, short, long }: { points: ObservabilitySummary["timeline"]; short: (t: string) => string; long: (t: string) => string }) {
  const tip = useContext(TipContext);
  const wrap = useRef<HTMLDivElement>(null);
  const [W, setW] = useState(0);
  const [at, setAt] = useState<number | null>(null);
  useEffect(() => { const ro = new ResizeObserver(([e]) => setW(Math.floor(e!.contentRect.width))); ro.observe(wrap.current!); return () => ro.disconnect(); }, []);
  const H = 240, last = points.length - 1;
  const step = niceStep(Math.max(1, ...points.map((p) => Math.max(p.pageviews, p.visitors))) / 4);
  const top = Math.max(step, Math.ceil(Math.max(0, ...points.map((p) => Math.max(p.pageviews, p.visitors))) / step) * step);
  const m = { l: 14 + 7 * formatNumber(top).length, r: 20, t: 10, b: 26 };
  const iw = Math.max(1, W - m.l - m.r), ih = H - m.t - m.b;
  const x = (i: number) => m.l + (last ? (i * iw) / last : iw / 2), y = (v: number) => m.t + ih - (v / top) * ih;
  const every = Math.max(1, Math.ceil(points.length / Math.max(2, Math.floor(iw / 64))));
  const path = (k: (typeof SERIES)[number]["key"]) => points.map((p, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(p[k]).toFixed(1)}`).join("");
  const leave = () => { setAt(null); tip(null); };
  const move = (e: React.PointerEvent<SVGRectElement>) => {
    const r = e.currentTarget.getBoundingClientRect(), i = Math.max(0, Math.min(last, Math.round(((e.clientX - r.left) / r.width) * last)));
    setAt(i);
    tip({ x: e.clientX, y: e.clientY, title: long(points[i]!.t), rows: SERIES.map((s) => ({ value: formatNumber(points[i]![s.key]), label: s.label, color: COLORS[s.key] })) });
  };
  const peak = points.reduce((a, p) => (p.visitors > a.visitors ? p : a), points[0] ?? { t: "", visitors: 0, pageviews: 0 });
  return (
    <div ref={wrap} className="h-60">
      {W > 0 && points.length > 0 && (
        <svg width={W} height={H} role="img" aria-label={peak.visitors ? `Maior movimento: ${long(peak.t)}, com ${formatNumber(peak.visitors)} visitantes. Use “Ver tabela” para todos os valores.` : "Nenhuma visita no período."}>
          {Array.from({ length: Math.round(top / step) + 1 }, (_, i) => i * step).map((v) => (
            <g key={v}><line x1={m.l} x2={W - m.r} y1={y(v)} y2={y(v)} stroke="var(--color-line)" /><text x={m.l - 8} y={y(v) + 4} textAnchor="end" fontSize="11" fill="var(--color-ink-3)">{formatNumber(v)}</text></g>
          ))}
          {points.map((p, i) => (last - i) % every === 0 && <text key={p.t} x={x(i)} y={H - 6} textAnchor="middle" fontSize="11" fill="var(--color-ink-3)">{short(p.t)}</text>)}
          <path d={`${path("pageviews")}L${x(last)},${y(0)}L${x(0)},${y(0)}Z`} fill={COLORS.pageviews} opacity="0.08" />
          {[...SERIES].reverse().map((s) => (
            <g key={s.key}><path d={path(s.key)} fill="none" stroke={COLORS[s.key]} strokeWidth="2" strokeLinejoin="round" strokeLinecap="round" />
              <circle cx={x(at ?? last)} cy={y(points[at ?? last]![s.key])} r="4" fill={COLORS[s.key]} stroke="var(--color-surface)" strokeWidth="2" /></g>
          ))}
          {at !== null && <line x1={x(at)} x2={x(at)} y1={m.t} y2={m.t + ih} stroke="var(--color-ink-3)" strokeOpacity="0.5" />}
          <rect x={m.l} y={m.t} width={iw} height={ih} fill="transparent" onPointerMove={move} onPointerLeave={leave} />
        </svg>
      )}
    </div>
  );
}

/* ───────── dia × hora ───────── */
const DAYS = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"];

export function HeatCard({ cells }: { cells: ObservabilitySummary["heatmap"] }) {
  const tip = useContext(TipContext);
  const grid = useMemo(() => { const g = DAYS.map(() => Array<number>(24).fill(0)); for (const c of cells) g[c.d - 1]![c.h] = c.n; return g; }, [cells]);
  const peak = cells.reduce<(typeof cells)[number] | null>((a, c) => (!a || c.n > a.n ? c : a), null);
  const at = (d: number, h: number) => `${DAYS[d]}, ${h}h–${h + 1}h`;
  return (
    <ChartCard wide title="Horários de maior movimento" sub={peak ? `Visualizações por dia da semana e hora. Pico: ${at(peak.d - 1, peak.h)}.` : "Visualizações por dia da semana e hora"}
      table={peak ? { head: ["Dia", ...Array.from({ length: 24 }, (_, h) => `${h}h`)], rows: grid.map((r, d) => [DAYS[d]!, ...r.map(String)]) } : undefined}>
      {!peak ? <Empty /> : (
        <>
          <div role="img" aria-label={`Pico: ${at(peak.d - 1, peak.h)}, com ${formatNumber(peak.n)} visualizações. Use “Ver tabela” para todos os valores.`} className="grid grid-cols-[2rem_repeat(24,minmax(0,1fr))] gap-[2px] sm:gap-[3px]" onPointerLeave={() => tip(null)}>
            <span />
            {Array.from({ length: 24 }, (_, h) => <span key={h} className="whitespace-nowrap text-[0.65rem] text-ink-3">{h % 3 === 0 ? `${h}h` : ""}</span>)}
            {grid.map((row, d) => [
              <span key={`d${d}`} className="self-center text-xs text-ink-2">{DAYS[d]}</span>,
              ...row.map((n, h) => <span key={`${d}-${h}`} className="h-5 rounded-[3px] sm:h-6" style={{ background: n ? heat(0.12 + 0.88 * (n / peak.n)) : "var(--color-surface-2)" }}
                onPointerMove={(e) => tip({ x: e.clientX, y: e.clientY, title: at(d, h), rows: [{ value: formatNumber(n), label: n === 1 ? "visualização" : "visualizações" }] })} />),
            ])}
          </div>
          <p className="mt-3 flex items-center justify-end gap-2 text-xs text-ink-3">menos<i className="h-2 w-28 rounded" style={{ background: `linear-gradient(90deg, ${heat(0.12)}, ${heat(1)})` }} />mais</p>
        </>
      )}
    </ChartCard>
  );
}

/* ───────── indicador com comparação ───────── */
export function Tile({ label, value, change, upIsGood = true, spark, color }: { label: string; value: string; change: number | null; upIsGood?: boolean; spark?: number[]; color?: string }) {
  const flat = change === null || Math.abs(change) < 0.05, up = (change ?? 0) > 0, good = up === upIsGood;
  const max = Math.max(1, ...(spark ?? []));
  const pts = spark && spark.length > 1 ? spark.map((v, i) => [(i * 116) / (spark.length - 1) + 2, 26 - (v / max) * 22] as const) : null;
  return (
    <Card className="flex min-w-0 flex-col p-4">
      <p className="text-xs font-medium text-ink-3">{label}</p>
      <p className="tabular mt-1 text-2xl font-bold text-ink">{value}</p>
      <p className="mt-1 text-xs text-ink-2">
        {change === null ? "sem período anterior" : flat ? "igual ao período anterior" : <><span aria-hidden className={good ? "text-ok" : "text-bad"}>{up ? "▲" : "▼"}</span><span className="sr-only">{up ? "subiu" : "caiu"}</span> {percent(Math.abs(change) < 10 ? Math.round(Math.abs(change) * 10) / 10 : Math.round(Math.abs(change)))} vs. período anterior</>}
      </p>
      {pts && <svg aria-hidden viewBox="0 0 120 30" preserveAspectRatio="none" className="mt-2 h-7 w-full"><polyline points={pts.map((p) => p.map((n) => n.toFixed(1)).join(",")).join(" ")} fill="none" stroke={color} strokeWidth="1.5" strokeLinejoin="round" vectorEffect="non-scaling-stroke" /></svg>}
    </Card>
  );
}
