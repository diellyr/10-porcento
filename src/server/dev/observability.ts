import { SECTIONS, STEPS, type ObservabilitySummary } from "@/lib/observability";

/** Acessos inventados para ver o painel sem banco (modo de desenvolvimento, com o aviso de dados fictícios na tela). Mesmo formato de `analytics_summary`. */
export function devSummary({ from, to, tz }: { from: Date; to: Date; tz: string }): ObservabilitySummary {
  const days = Math.round((to.getTime() - from.getTime()) / 86_400_000), bucket = days <= 2 ? "hour" : "day";
  const wave = (i: number) => 0.55 + 0.45 * Math.abs(Math.sin(i * 1.7) * Math.cos(i * 0.6));
  const n = bucket === "hour" ? days * 24 : days, size = bucket === "hour" ? 3_600_000 : 86_400_000;
  const timeline = Array.from({ length: n }, (_, i) => {
    const t = new Date(from.getTime() + (i + 1) * size).toLocaleString("sv-SE", { timeZone: tz }).replace(" ", "T"), visitors = Math.round((bucket === "hour" ? 9 : 120) * wave(i));
    return { t: bucket === "hour" ? `${t.slice(0, 13)}:00` : `${t.slice(0, 10)}T00:00`, visitors, pageviews: Math.round(visitors * (2.1 + wave(i + 3))) };
  });
  const pageviews = timeline.reduce((a, p) => a + p.pageviews, 0), visitors = Math.round(timeline.reduce((a, p) => a + p.visitors, 0) * 0.8), sessions = Math.round(visitors * 1.25);
  const split = (total: number, parts: Record<string, number>) => Object.entries(parts).map(([k, f]) => ({ k, n: Math.round(total * f) }));
  const falling = (list: ReadonlyArray<readonly [string, string]>, total: number, factor: number) => list.map(([k], i) => ({ k, n: Math.round(total * factor ** i) }));
  const kpis = { pageviews, visitors, sessions, avg_duration_s: 254, bounce_rate: 31.4, cta_clicks: Math.round(sessions * 0.46), form_submits: Math.round(sessions * 0.38), conversion: 36.2, new_visitors: Math.round(visitors * 0.72) };
  return {
    bucket, tz, events: 12_840, events_max: 500_000, kpis,
    prev: { ...kpis, pageviews: Math.round(pageviews * 0.86), visitors: Math.round(visitors * 0.9), sessions: Math.round(sessions * 0.93), avg_duration_s: 268, bounce_rate: 33.9, cta_clicks: Math.round(kpis.cta_clicks * 0.8), form_submits: kpis.form_submits, conversion: 38.8, new_visitors: 0 },
    timeline,
    heatmap: Array.from({ length: 7 * 24 }, (_, i) => ({ d: Math.floor(i / 24) + 1, h: i % 24, n: Math.round(30 * Math.max(0, Math.sin(((i % 24) - 6) / 5.8)) * wave(i)) })).filter((c) => c.n),
    pages: split(pageviews, { "/": 0.41, "/jogo": 0.33, "/brasil-fiscal": 0.09, "/elenco": 0.06, "/municipios": 0.04, "/entrar": 0.03, "/municipios/3541000": 0.02, "/glossario": 0.01 }),
    steps: falling(STEPS, visitors * 0.7, 0.72), sections: falling(SECTIONS, sessions * 0.92, 0.84),
    devices: split(sessions, { mobile: 0.71, desktop: 0.25, tablet: 0.04 }),
    browsers: split(sessions, { Chrome: 0.58, Safari: 0.23, "Samsung Internet": 0.09, Edge: 0.06, Firefox: 0.04 }),
    os: split(sessions, { Android: 0.52, iOS: 0.21, Windows: 0.18, macOS: 0.05, Linux: 0.04 }),
    browser_lang: split(sessions, { "pt-BR": 0.93, "en-US": 0.04, "pt-PT": 0.02, es: 0.01 }),
    referrers: split(sessions, { Direto: 0.44, "instagram.com": 0.24, whatsapp: 0.17, "google.com": 0.11, "t.co": 0.04 }),
    regions: split(visitors, { "America/Sao_Paulo": 0.74, "America/Bahia": 0.09, "America/Fortaleza": 0.07, "America/Manaus": 0.05, "America/Cuiaba": 0.03, "Europe/Lisbon": 0.02 }),
    screens: split(sessions, { "< 480 px": 0.69, "480–767 px": 0.03, "768–1023 px": 0.05, "1024–1439 px": 0.09, "≥ 1440 px": 0.14 }),
    clicks: split(kpis.cta_clicks, { cta: 0.86, compartilhar: 0.31, "nova-partida": 0.27, continuar: 0.22, "cta-fim": 0.14, elenco: 0.12, conhecer: 0.1, instalar: 0.05 }),
    live: 4, live_devices: [{ k: "mobile", n: 3 }, { k: "desktop", n: 1 }],
    recent: ([["ping", null, 0], ["pageview", null, 1], ["click", "cta", 2], ["form_submit", "partida", 4], ["etapa", "decisao-1", 9], ["section", "elenco", 14], ["click", "compartilhar", 31], ["leave", null, 65], ["etapa", "fase-1", 190]] as const).filter(([e]) => e !== "ping")
      .map(([event, target, min]) => ({ at: new Date(to.getTime() - min * 60_000).toISOString(), event, target, path: "/jogo", device: min % 2 ? "mobile" : "desktop", browser: "Chrome", tz: "America/Sao_Paulo" })),
  };
}
