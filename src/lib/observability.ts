/** Catálogo da observabilidade: os nomes curtos gravados no banco e o que o painel mostra. A ordem das listas é a ordem na tela. */

/** `data-track-section` da página inicial, de cima para baixo. */
export const SECTIONS: ReadonlyArray<readonly [string, string]> = [
  ["topo", "Abertura"], ["como-funciona", "Dois mundos, uma caneta"], ["caneta", "A caneta é de verdade"], ["ciclo", "Como cada caso funciona"],
  ["trajetos", "Os dois caminhos"], ["elenco", "Quem você vai encontrar"], ["dados", "Dados reais e recursos"], ["status", "O que já dá para jogar"],
];

/** `data-track`. Nomes que começam com `cta` somam no indicador da chamada principal. */
export const CLICKS: Readonly<Record<string, string>> = {
  cta: "QUERO MEUS 10%!", "cta-fim": "Jogar a campanha da UPA", "nova-partida": "Nova partida", continuar: "Continuar", configuracoes: "Configurações",
  compartilhar: "Compartilhar", conhecer: "Conhecer o jogo", entrar: "Entrar / perfil", instalar: "Instalar atalho", elenco: "Elenco", "brasil-fiscal": "Brasil Fiscal",
};

/** Marcos da campanha; `partida` é também a conversão do site. */
export const STEPS: ReadonlyArray<readonly [string, string]> = [
  ["jogo", "Abriu o jogo"], ["partida", "Começou uma partida"], ["decisao-1", "Tomou a 1ª decisão"],
  ...[1, 2, 3, 4, 5, 6, 7].map((n) => [`fase-${n}`, `Terminou a fase ${n}`] as const),
];

export interface Count { k: string; n: number }
export interface Kpis {
  pageviews: number; visitors: number; sessions: number; avg_duration_s: number | null; bounce_rate: number | null;
  cta_clicks: number; form_submits: number; conversion: number | null; new_visitors: number;
}
export interface RecentEvent { at: string; event: string; target: string | null; path: string | null; device: string | null; browser: string | null; tz: string | null }
/** Resposta de `analytics_summary` (migração 0013). */
export interface ObservabilitySummary {
  bucket: "hour" | "day"; tz: string; events: number; events_max: number;
  kpis: Kpis; prev: Kpis;
  /** `t` já no fuso pedido, sem deslocamento ("2026-12-24T14:00") */
  timeline: Array<{ t: string; pageviews: number; visitors: number }>;
  /** `d`: 1 = segunda … 7 = domingo */
  heatmap: Array<{ d: number; h: number; n: number }>;
  pages: Count[]; steps: Count[]; devices: Count[]; browsers: Count[]; os: Count[]; browser_lang: Count[]; referrers: Count[];
  regions: Count[]; screens: Count[]; sections: Count[]; clicks: Count[];
  live: number; live_devices: Count[]; recent: RecentEvent[];
}
