"use client";
import { useCallback, useEffect, useState } from "react";
import { Button, Card, Notice, Skeleton } from "@/components/ui/primitives";
import { adminFetch, AdminApiError } from "@/lib/admin-fetch";
import { formatNumber } from "@/lib/format";
import { SECTIONS, STEPS, type Count, type ObservabilitySummary } from "@/lib/observability";
import { ago, clickLabel, delta, device, duration, eventDetail, eventLabel, language, percent, region, sectionLabel, stepLabel } from "@/lib/observability-format";
import { BarCard, ChartCard, COLORS, DataTable, Empty, HeatCard, Tile, TimelineCard, TipProvider } from "./charts";

const PERIODS = [["24h", "Últimas 24 h"], ["7d", "7 dias"], ["30d", "30 dias"], ["90d", "90 dias"]] as const;
type Period = (typeof PERIODS)[number][0];
const KEY = "obs-period";

/** Na ordem do catálogo, com zero onde ninguém chegou: o funil precisa mostrar também as etapas vazias. */
const inOrder = (order: ReadonlyArray<readonly [string, string]>, counts: Count[]) => order.map(([k]) => ({ k, n: counts.find((c) => c.k === k)?.n ?? 0 }));

export function Panel() {
  const [period, setPeriod] = useState<Period | null>(null);
  const [data, setData] = useState<ObservabilitySummary | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [stamp, setStamp] = useState("");
  const [tz, setTz] = useState(""); // só no navegador: o fuso do servidor é outro
  useEffect(() => {
    let p: string | null = null;
    try { p = sessionStorage.getItem(KEY); } catch { /* sem armazenamento */ }
    setTz(Intl.DateTimeFormat().resolvedOptions().timeZone || "America/Sao_Paulo");
    setPeriod(PERIODS.find(([k]) => k === p)?.[0] ?? "7d");
  }, []);

  const load = useCallback(async (p: Period, alive: () => boolean) => {
    setLoading(true);
    try {
      const d = await adminFetch<ObservabilitySummary>(`/api/observabilidade?${new URLSearchParams({ periodo: p, fuso: tz })}`);
      if (!alive()) return;
      setData(d); setError(null); setStamp(new Date().toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit", second: "2-digit" }));
    } catch (e) {
      if (!alive()) return;
      const status = e instanceof AdminApiError ? e.status : undefined;
      if (status === 401) return window.location.assign("/login?next=/observabilidade");
      if (status === 403) return window.location.assign("/login/mfa?next=/observabilidade");
      setError(status === 429 ? "Muitas atualizações seguidas. Espere um minuto." : "Não foi possível atualizar agora. Os números abaixo são da última atualização.");
    }
    setLoading(false);
  }, [tz]);
  useEffect(() => {
    if (!period) return;
    let alive = true;
    const run = () => void load(period, () => alive);
    run();
    const t = setInterval(() => { if (document.visibilityState === "visible") run(); }, 60_000);
    return () => { alive = false; clearInterval(t); };
  }, [period, load]);
  const choose = (p: Period) => { setPeriod(p); try { sessionStorage.setItem(KEY, p); } catch { /* só não lembra a escolha */ } };

  return (
    <TipProvider>
      <div className="mb-5 flex flex-wrap items-end justify-between gap-3">
        <div><h1 className="text-2xl font-bold tracking-tight">Observabilidade</h1><p className="mt-1 text-sm text-ink-3">Quem acessa o site, de onde vem e até onde chega no jogo.</p></div>
        <div className="flex flex-wrap items-center gap-2">
          <div role="group" aria-label="Período" className="flex flex-wrap rounded-lg border border-line bg-surface p-1">
            {PERIODS.map(([k, label]) => <button key={k} type="button" aria-pressed={period === k} onClick={() => choose(k)} className={`min-h-9 rounded-md px-3 text-sm font-medium ${period === k ? "bg-primary text-white" : "text-ink-2 hover:bg-surface-2"}`}>{label}</button>)}
          </div>
          <Button variant="secondary" disabled={loading} onClick={() => period && void load(period, () => true)}>Atualizar</Button>
        </div>
      </div>
      {error && <div className="mb-4"><Notice tone="bad">{error}</Notice></div>}
      {!data ? !error && <div className="grid gap-4"><Skeleton className="h-40" /><Skeleton className="h-72" /><Skeleton className="h-72" /></div> : <Summary d={data} loading={loading} />}
      <p className="mt-6 max-w-4xl text-sm text-ink-3" role="status">{stamp && `Atualizado às ${stamp}; atualiza sozinho a cada minuto.`}</p>
      <p className="mt-1 max-w-4xl text-sm text-ink-3">Coleta anônima, com um código aleatório por navegador: sem cookies e sem guardar endereço IP nem dados pessoais. Quem ativa “Não rastrear”, usa bloqueador ou navega sem JavaScript não é contado; por isso os números são um piso. A região vem do fuso horário do aparelho, não da localização. {tz && `Horários no seu fuso: ${region(tz)}.`}</p>
      <details className="mt-3 max-w-4xl text-sm text-ink-2">
        <summary className="cursor-pointer font-medium text-primary">O que cada número significa</summary>
        <dl className="mt-2 grid gap-2 [&_dt]:font-medium [&_dt]:text-ink">
          <div><dt>Visitantes únicos</dt><dd>Navegadores diferentes. A mesma pessoa no celular e no computador conta duas vezes.</dd></div>
          <div><dt>Sessões</dt><dd>Visitas. Depois de 30 minutos parada, a próxima atividade conta como outra sessão.</dd></div>
          <div><dt>Tempo médio</dt><dd>Tempo com o site à vista na tela, por sessão. Aba escondida não conta.</dd></div>
          <div><dt>Taxa de rejeição</dt><dd>Sessões que abriram uma só página, não rolaram e não clicaram em nada. Quanto menor, melhor.</dd></div>
          <div><dt>Conversão</dt><dd>De cada 100 sessões, em quantas começou uma partida.</dd></div>
        </dl>
      </details>
    </TipProvider>
  );
}

function Summary({ d, loading }: { d: ObservabilitySummary; loading: boolean }) {
  const k = d.kpis, p = d.prev, used = d.events / d.events_max;
  return (
    <div className={`grid gap-4 transition-opacity ${loading ? "opacity-60" : ""}`} aria-busy={loading}>
      {used >= 0.8 && <Notice tone="warn"><strong className="font-semibold">Espaço dos acessos em {percent(Math.round(used * 100))}.</strong> {used >= 1 ? "Novos acessos deixaram de ser gravados" : "Ao chegar em 100%, novos acessos deixam de ser gravados"} para proteger o banco do site. Peça para apagar os registros mais antigos.</Notice>}
      {!d.recent.length && <Notice>Nenhum acesso registrado ainda. A contagem começa quando alguém abrir o site publicado.</Notice>}
      <div className="grid gap-4 lg:grid-cols-[15rem_1fr]">
        <Card className="p-4 sm:p-5">
          <p className="flex items-center gap-2 text-xs font-medium text-ink-3"><i aria-hidden className="size-2 rounded-full bg-ok motion-safe:animate-pulse" />No site agora</p>
          <p className="tabular mt-1 text-5xl font-bold">{formatNumber(d.live)}</p>
          <p className="mt-1 text-sm text-ink-3">{d.live === 1 ? "sessão ativa" : "sessões ativas"} nos últimos 5 minutos</p>
          {d.live_devices.length > 0 && <ul className="mt-3 flex flex-wrap gap-1.5">{d.live_devices.map((x) => <li key={x.k} className="rounded-full border border-line px-2.5 py-1 text-xs text-ink-2">{device(x.k)}: {formatNumber(x.n)}</li>)}</ul>}
        </Card>
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 xl:grid-cols-5">
          <Tile label="Visitantes únicos" value={formatNumber(k.visitors)} change={delta(k.visitors, p.visitors)} spark={d.timeline.map((t) => t.visitors)} color={COLORS.visitors} />
          <Tile label="Visualizações" value={formatNumber(k.pageviews)} change={delta(k.pageviews, p.pageviews)} spark={d.timeline.map((t) => t.pageviews)} color={COLORS.pageviews} />
          <Tile label="Sessões" value={formatNumber(k.sessions)} change={delta(k.sessions, p.sessions)} />
          <Tile label="Novos visitantes" value={formatNumber(k.new_visitors)} change={delta(k.new_visitors, p.new_visitors)} />
          <Tile label="Tempo médio por sessão" value={duration(k.avg_duration_s)} change={delta(k.avg_duration_s, p.avg_duration_s)} />
          <Tile label="Taxa de rejeição" value={percent(k.bounce_rate)} change={delta(k.bounce_rate, p.bounce_rate)} upIsGood={false} />
          <Tile label="Cliques em “QUERO MEUS 10%!”" value={formatNumber(k.cta_clicks)} change={delta(k.cta_clicks, p.cta_clicks)} />
          <Tile label="Partidas começadas" value={formatNumber(k.form_submits)} change={delta(k.form_submits, p.form_submits)} />
          <Tile label="Conversão em partida" value={percent(k.conversion)} change={delta(k.conversion, p.conversion)} />
        </div>
      </div>
      <div className="grid gap-4 lg:grid-cols-2 2xl:grid-cols-3">
        <TimelineCard points={d.timeline} bucket={d.bucket} />
        <HeatCard cells={d.heatmap} />
        <BarCard title="Funil do jogo" sub="Visitantes que chegaram a cada etapa da campanha" items={inOrder(STEPS, d.steps)} label={stepLabel} unit="visitantes" total={k.visitors} />
        <BarCard title="Até onde a página inicial é lida" sub="Sessões que chegaram a cada parte, de cima para baixo" items={inOrder(SECTIONS, d.sections)} label={sectionLabel} unit="sessões" total={k.sessions} />
        <BarCard title="Páginas mais vistas" sub="Jogo e portal Brasil Fiscal" items={d.pages} unit="visualizações" total={k.pageviews} />
        <BarCard title="De onde vêm as visitas" sub="Site de origem, ou utm_source do link, na primeira página" items={d.referrers} unit="sessões" />
        <BarCard title="Cliques" sub="Botões e links mais usados" items={d.clicks} label={clickLabel} unit="cliques" />
        <BarCard title="Aparelhos" sub="Sessões por tipo de aparelho" items={d.devices} label={device} unit="sessões" />
        <BarCard title="Navegadores" sub="Sessões por navegador" items={d.browsers} unit="sessões" />
        <BarCard title="Sistemas" sub="Sessões por sistema operacional" items={d.os} unit="sessões" />
        <BarCard title="Tamanho de tela" sub="Largura da tela do aparelho" items={d.screens} unit="sessões" />
        <BarCard title="Regiões" sub="Visitantes pelo fuso horário do aparelho" items={d.regions} label={region} unit="visitantes" />
        <BarCard title="Idioma do navegador" sub="Idioma configurado no aparelho" items={d.browser_lang} label={language} unit="sessões" />
        <ChartCard wide title="Atividade recente" sub="Os últimos 25 registros">
          {!d.recent.length ? <Empty>Nada por aqui ainda.</Empty> : (
            <div className="overflow-x-auto" tabIndex={0} role="region" aria-label="Tabela: Atividade recente">
              <DataTable head={["Quando", "O que aconteceu", "Detalhe", "Aparelho", "Região"]} rows={d.recent.map((e) => [ago(e.at), eventLabel(e.event), eventDetail(e) || "—", [device(e.device), e.browser].filter(Boolean).join(" · "), region(e.tz)])} />
            </div>
          )}
        </ChartCard>
      </div>
    </div>
  );
}
