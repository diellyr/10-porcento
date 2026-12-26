"use client";
import Link from "next/link";
import dynamic from "next/dynamic";
import { qualidadeFinal } from "./three/support";
import { useEffect, useMemo, useState } from "react";
import { audio } from "../audio/AudioManager";
import { encerramento } from "../content/encerramento";
import { filmeDoComeco, filmeDoFim } from "../content/filmes";
import { LEVELS, levelOf, nivelDe } from "../content/levels";
import { NIVEL_MAX } from "../content/niveis";
import { viaPromocao } from "../engine/endings";
import { brl, brlShort } from "../engine/money";
import { buildReport } from "../engine/report";
import { worldView } from "../engine/scoring";
import type { GameState } from "../engine/types";
import { Cena } from "./art/Cena";
import { Dialogue } from "./Dialogue";
import { Filme, prepararFilme } from "./Filme";
import { ClassChip, FictionBadge, Meter } from "./atoms";
import { SettingsPanel } from "./panels";
import { ReportView } from "./ReportView";
import { ResultCard } from "./ResultCard";
import { useGame } from "./store";

/** o "antes e depois" mostra só a sala */
const NINGUEM = {};

const Coroacao = dynamic(() => import("./three/Coroacao"), { ssr: false });

/** Cinemática do final Imperador (3D); com 3D desligado, nada é mostrado além do texto. */
function CoroacaoFinal({ avatar }: { avatar: string }) {
  const { settings } = useGame();
  const [q, setQ] = useState<ReturnType<typeof qualidadeFinal> | null>(null);
  useEffect(() => { setQ(qualidadeFinal(settings.qualidade3d)); }, [settings.qualidade3d]);
  if (!q || q === "2d") return null;
  return <Coroacao avatar={avatar} qualidade={q} reduzir={settings.reduzirMovimento} />;
}

/** `espera`: as últimas consequências ainda estão abertas; a conversa e o vídeo só começam depois. */
export function Ending({ onExit, espera = false }: { onExit: () => void; espera?: boolean }) {
  const { state: st, close, dispatch, settings, momento } = useGame();
  const s = st!;
  const e = s.ending!;
  const nv = nivelDe(s), via = viaPromocao(e), exigir = settings.exigirBoaGestao;
  const haProxima = nv < NIVEL_MAX && s.phase === "encerrada", podeAvancar = haProxima && (via !== "livre" || !exigir);   // má administração só barra se a pessoa ligar a regra
  const [livreNaCena] = useState(podeAvancar && via === "livre");   // a cena não muda no meio se a regra for ligada depois
  const conv = useMemo(() => encerramento(s, livreNaCena), [s, livreNaCena]);
  const [config, setConfig] = useState(false);
  const filme = filmeDoFim(s);   // a vitória e a festa passam antes da conversa; a prisão, depois da coroação
  const [abre] = useState(() => filme === "vitoria" || (filme !== null && filme !== "prisao" && momento?.tipo === "fim"));   // ao rever uma partida, a festa fica no botão
  const [fase, setFase] = useState<"filme" | "cena" | "resultado">(abre ? "filme" : conv ? "cena" : "resultado"), [revendo, setRevendo] = useState(false);
  const [aba, setAba] = useState<"resumo" | "relatorio" | "cartao">("resumo");
  const bom = e.id === "reconhecimento" || e.id === "presidencia";
  useEffect(() => { if (filme) prepararFilme(filme, s.player.avatar, settings.reduzirMovimento); }, [filme, s.player.avatar, settings.reduzirMovimento]);
  // na tela de resultado, já baixa a posse da próxima fase
  const posse = podeAvancar ? filmeDoComeco(nv + 1) : null;
  useEffect(() => { if (posse && fase === "resultado") prepararFilme(posse, s.player.avatar, settings.reduzirMovimento); }, [posse, fase, s.player.avatar, settings.reduzirMovimento]);
  useEffect(() => { audio.music(fase === "filme" ? null : bom ? "final" : "tenso"); if (fase === "resultado") audio.sfx(bom ? "level" : "alert"); }, [bom, fase]);
  const report = useMemo(() => buildReport(s), [s]);
  const L = levelOf(s);
  const ini = L.inicio;
  const inicial = useMemo(() => worldView({ ...s, pub: { ...s.pub, qualidade: ini.qualidade, acesso: ini.acesso, equipe: ini.equipe, sustentabilidade: ini.sustentabilidade, filaMin: ini.filaMin, caixa: 0, estoqueDias: ini.estoqueDias }, personal: { ...s.personal, patrimonio: 18000 }, decisions: [], caso: L.primeiro }), [s, ini, L.primeiro]);
  const final = useMemo(() => worldView(s), [s]);

  if (espera) return null;
  if (fase === "filme" && filme) return <Filme id={filme} s={s} onFim={() => setFase(abre && conv && !revendo ? "cena" : "resultado")} />;
  const depoisDaCena = () => setFase(filme === "prisao" ? "filme" : "resultado");
  if (fase === "cena" && conv) return <Dialogue conv={conv} s={s} onFinish={depoisDaCena} onExit={depoisDaCena} />;
  const faltam = e.promocao.criterios.filter((c) => !c.ok);
  const proxima = podeAvancar
    ? <button className="g-btn green xl" onClick={() => { audio.sfx("level"); dispatch({ type: "promote", ...(exigir ? { exigirCriterios: true } : {}) }); }}>{via === "rede" ? "🕸️ Subir pelas conexões:" : "➡ Ir para a próxima fase:"} {LEVELS[nv + 1]!.cargo}</button>
    : null;
  return (
    <div className="mx-auto max-w-5xl space-y-3 p-2 sm:p-4">
      <header className="g-card g-pop p-4 text-center sm:p-6" style={{ borderColor: bom ? "var(--g-green)" : e.id === "responsabilizacao" ? "var(--g-red)" : "var(--g-yellow)" }}>
        {e.id === "imperador" && <div className="mb-3"><CoroacaoFinal avatar={s.player.avatar} /></div>}
        <p className="text-sm font-extrabold uppercase tracking-widest text-[color:var(--g-ink3)]">Encerramento local · {L.cargo}</p>
        <h1 className="mt-1 text-3xl font-bold sm:text-5xl">{bom ? "🏆" : e.id === "imperador" ? "👑" : e.id === "responsabilizacao" ? "⚖️" : e.id === "balanco-parcial" ? "🚩" : "🔁"} {e.titulo}</h1>
        {s.phase === "encerrada" && <div className="mt-4 flex flex-wrap justify-center gap-2">{podeAvancar && proxima}<button className="g-btn yellow" onClick={() => { if (window.confirm(`Jogar de novo a fase "${L.cargo}"? Ela recomeça do início e este resultado é descartado neste save (as fases anteriores ficam como estão).`)) { audio.sfx("click"); dispatch({ type: "replay" }); } }}>🔁 Jogar esta fase de novo</button></div>}
        {filme && <div className="mt-3 flex justify-center"><button type="button" className="g-btn ghost" onClick={() => { audio.unlock(); setRevendo(true); setFase("filme"); }}>🎬 Ver o vídeo</button></div>}
        <ul className="mx-auto mt-3 max-w-2xl text-left text-[color:var(--g-ink2)]">{e.motivos.map((m, i) => <li key={i} className="mt-1">• {m}</li>)}</ul>
        {haProxima && via === "livre" && (
          <div className="mx-auto mt-3 max-w-2xl rounded-2xl bg-[#fff6dd] p-3 text-left text-sm">
            <p>{podeAvancar ? <><b>Você pode seguir mesmo com este resultado.</b> Ficou abaixo do exigido para uma promoção por mérito: </> : <><b>Próxima fase bloqueada</b> ({LEVELS[nv + 1]!.cargo}), porque você ligou a regra “Exigir boa administração”. Falta: </>}{faltam.length ? faltam.map((c) => `${c.rotulo} (${c.detalhe})`).join("; ") : "terminar a fase com reconhecimento"}.{podeAvancar ? "" : " Revise o Caderno e jogue de novo, ou desligue a regra."}</p>
            <button type="button" className="g-btn sm ghost mt-2" onClick={() => setConfig(true)}>⚙️ {podeAvancar ? "Mudar esta regra" : "Abrir configurações"}</button>
          </div>
        )}
        <p className="mx-auto mt-3 max-w-2xl rounded-2xl bg-[#eef2fe] p-3 text-sm"><b>Atenção:</b> {nv >= 7 ? "este é o desfecho da carreira. Tudo é simulação: eleição, cargos, valores e finais são regras do jogo, não previsão sobre pessoas ou instituições reais." : `este é o encerramento do nível ${nv} de 7. Os finais nacionais — Imperador Supremo e Presidência — vêm no fim da carreira.`}</p>
      </header>
      <div role="tablist" className="flex flex-wrap justify-center gap-2">
        {([["resumo", "📊 Resultado"], ["relatorio", "📄 Relatório e plano"], ["cartao", "🖼️ Card de resultado"]] as const).map(([k, l]) => <button key={k} role="tab" aria-selected={aba === k} className={`g-btn ${aba === k ? "" : "ghost"}`} onClick={() => setAba(k)}>{l}</button>)}
      </div>
      {aba === "resumo" && (
        <>
          <section className="grid gap-3 md:grid-cols-2" aria-label="Antes e depois">
            {([["Antes", inicial, ini], ["Depois", final, s.pub]] as const).map(([t, w, m]) => (
              <figure key={t} className="g-card overflow-hidden"><div className="relative aspect-video"><Cena location={L.inicial} world={w} pessoas={NINGUEM} filaMin={m.filaMin} qualidade={m.qualidade} /></div><figcaption className="p-2 text-center font-bold">{t}: {L.rotulos.fila.nome.toLowerCase()} de {Math.round(m.filaMin)}{L.rotulos.fila.un} · {L.nivel === 1 ? "estoque" : "insumos"} {Math.round(m.estoqueDias)} dias</figcaption></figure>
            ))}
          </section>
          <section className="grid gap-3 md:grid-cols-2">
            <div className="g-card p-4"><h2 className="text-xl font-bold">🏥 Serviços e população</h2><div className="mt-2 grid grid-cols-2 gap-3">{report.servicos.map((x) => <Meter key={x.rotulo} icon="" label={x.rotulo} value={x.fim} max={x.unidade === " min" ? 150 : x.unidade === " dias" ? 20 : 100} unit={x.unidade} good={x.melhor === "maior" ? "up" : "down"} delta={x.fim - x.inicio} />)}</div></div>
            <div className="g-card p-4"><h2 className="text-xl font-bold">🧑‍💼 Você</h2><FictionBadge className="mt-1" />
              <dl className="mt-2 grid grid-cols-2 gap-2 text-sm"><div><dt className="font-bold">Pontuação de Poder</dt><dd className="text-2xl font-extrabold">{e.poder.toFixed(0)}</dd></div><div><dt className="font-bold">Índice de legado</dt><dd className="text-2xl font-extrabold">{e.legado.toFixed(0)}</dd></div>
                <div><dt className="font-bold">Índice de Trambicagem</dt><dd className="text-2xl font-extrabold">{e.trambicagem.toFixed(2).replace(".", ",")}%</dd></div><div><dt className="font-bold">Patrimônio final (fictício)</dt><dd className="text-2xl font-extrabold">{brlShort(e.patrimonioFinal)}</dd></div></dl>
              {e.bensPerdidos > 0 && <p className="mt-2 text-sm">Bruto antes da responsabilização: {brl(s.personal.patrimonio)} · bens perdidos: {brl(e.bensPerdidos)}. Riqueza antes da punição não é sucesso.</p>}
              <h3 className="mt-3 font-bold">Promoção</h3><p className="text-sm">{nv >= 7 ? "Você chegou ao topo da carreira: o que vale agora é o legado e o relatório." : e.promocao.elegivel || e.promocao.viaRede ? (nv < NIVEL_MAX ? `Critérios atendidos: convite para ${LEVELS[nv + 1]!.cargo} (nível ${nv + 1}).` : `Critérios atendidos: o convite para ${L.proximo ?? "o próximo cargo"} (nível ${nv + 1}) chega quando o próximo nível for publicado — em breve.`) : podeAvancar ? `Critérios não atendidos, mas a passagem está livre: dá para seguir para ${LEVELS[nv + 1]!.cargo} (nível ${nv + 1}).` : "Critérios não atendidos nesta campanha."}</p>
              <ul className="mt-1 text-sm">{e.promocao.criterios.map((c) => <li key={c.rotulo}>{c.ok ? "✔" : "✖"} {c.rotulo}: {c.detalhe}</li>)}</ul></div>
          </section>
          <section className="g-card p-4"><h2 className="text-xl font-bold">🏅 Conquistas</h2><p className="mt-1 text-sm">{s.achievements.length ? s.achievements.join(" · ") : "Nenhuma desta vez."}</p></section>
        </>
      )}
      {aba === "relatorio" && <ReportView report={report} />}
      {aba === "cartao" && <ResultCard s={s} />}
      <footer className="flex flex-wrap justify-center gap-2 pb-6">
        {proxima}
        {s.phase === "encerrada" && <button className="g-btn yellow" onClick={() => { if (window.confirm(`Jogar de novo a fase "${L.cargo}"? Ela recomeça do início e este resultado é descartado neste save (as fases anteriores ficam como estão).`)) { audio.sfx("click"); dispatch({ type: "replay" }); } }}>🔁 Jogar esta fase de novo</button>}
        <button className="g-btn orange" onClick={() => { close(); onExit(); }}>🏠 Menu principal</button>
        <Link href="/brasil-fiscal" className="g-btn ghost" target="_blank">📊 Brasil Fiscal ↗</Link>
        <span className="w-full text-center text-xs text-[color:var(--g-ink3)]">Jogue outra trajetória no mesmo cenário (<ClassChip c="estimativa" curto /> e dados congelados {s.scenario.hash}) para comparar decisões.</span>
      </footer>
      {config && <SettingsPanel onClose={() => setConfig(false)} />}
    </div>
  );
}
