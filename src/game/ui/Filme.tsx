"use client";
import { useCallback, useEffect, useMemo, useReducer, useRef, useState } from "react";
import { audio, type Trilha } from "../audio/AudioManager";
import { CHARACTERS } from "../content/characters";
import { arquivoDoFilme, falasDoFilme, filmeDe, videoDoFilme, type FilmeId, type Formato } from "../content/filmes";
import type { GameState } from "../engine/types";
import { FictionBadge, onColor } from "./atoms";
import { useGame } from "./store";

/** Com movimento reduzido (no jogo ou no aparelho) ou economia de dados, o vídeo só baixa e só começa se a pessoa pedir. */
const soSePedir = (reduzir: boolean) => reduzir || matchMedia("(prefers-reduced-motion: reduce)").matches || !!(navigator as Navigator & { connection?: { saveData?: boolean } }).connection?.saveData;

/**
 * O arquivo é baixado inteiro antes de começar: os arquivos estáticos da Cloudflare não respondem a pedidos parciais, e sem isso o iPhone não toca vídeo.
 * Assim ele também não para no meio e não sai do tempo da narração.
 */
interface Baixa { arquivo: Blob | null; parte: number; erro: boolean; ouvir: Set<() => void> }
const baixas = new Map<string, Baixa>();
function baixar(id: FilmeId, avatar: string, formato: Formato): Baixa {
  const chave = `${id}/${avatar}.${formato}`, ja = baixas.get(chave);
  if (ja && !ja.erro) return ja;
  const b: Baixa = { arquivo: null, parte: 0, erro: false, ouvir: new Set() }, avisar = () => b.ouvir.forEach((f) => f());
  baixas.set(chave, b);
  void (async () => {
    const a = videoDoFilme(id, avatar, formato); if (!a) throw new Error(`filme: falta ${chave}`);
    const r = await fetch(a.url); if (!r.ok || !r.body) throw new Error(`filme: ${r.status}`);
    const partes: BlobPart[] = [], leitor = r.body.getReader(); let n = 0;
    for (;;) { const { done, value } = await leitor.read(); if (done) break; partes.push(value); n += value.length; b.parte = Math.min(1, n / a.bytes); avisar(); }
    b.arquivo = new Blob(partes, { type: `video/${formato}` });
  })().catch(() => { b.erro = true; }).finally(avisar);
  return b;
}

/**
 * Como entregar o vídeo ao navegador, uma forma depois da outra. O MP4 (H.264) toca em quase todo aparelho; o WebM é a reserva de quem não tem H.264.
 * O WebKit do Linux se perde lendo um vídeo por `blob:`; com o mesmo arquivo em `data:`, toca.
 */
const formas = (): Array<[Formato, "blob" | "data"]> =>
  document.createElement("video").canPlayType('video/mp4; codecs="avc1.64001f"') ? [["mp4", "blob"], ["mp4", "data"], ["webm", "blob"]] : [["webm", "blob"], ["webm", "data"]];

/** Adianta o vídeo enquanto a pessoa ainda lê as consequências, conversa ou responde às perguntas do começo. */
export function prepararFilme(id: FilmeId, avatar: string, reduzir: boolean) {
  const formato = formas()[0]![0]; if (soSePedir(reduzir) || baixas.has(`${id}/${avatar}.${formato}`)) return;
  baixar(id, avatar, formato);
  for (const n of ["musica.mp3", "efeitos.mp3"]) { const a = arquivoDoFilme(id, n); if (a) void fetch(a.url).catch(() => undefined); }
}

const passar = (ms: number) => new Promise<void>((r) => setTimeout(r, ms));

/**
 * Toca um filme em tela cheia. A imagem é muda: narração, trilha, legendas e letreiros seguem o relógio do vídeo.
 * Quando o vídeo não começa sozinho, a pessoa escolhe assistir, ler o que é dito ou continuar.
 */
export function Filme({ id, s, onFim }: { id: FilmeId; s: GameState; onFim: () => void }) {
  const { settings, setSettings } = useGame();
  const f = filmeDe(id), avatar = s.player.avatar, letras = useMemo(() => f.letreiros(s), [f, s]), [falas] = useState(() => falasDoFilme(id, s));
  const [quer, setQuer] = useState(() => !soSePedir(settings.reduzirMovimento)), [lista] = useState(formas), [n, setN] = useState(0), [formato, modo] = lista[n] ?? [];
  const [vez, tentar] = useReducer((x: number) => x + 1, 0), [, mudou] = useReducer((x: number) => x + 1, 0), [url, setUrl] = useState<string | null>(null);
  const baixa = useMemo(() => (quer && formato ? baixar(id, avatar, formato) : null), [quer, id, avatar, formato, vez]), arquivo = baixa?.arquivo, falhou = !formato || !!baixa?.erro;
  useEffect(() => { if (!baixa) return; baixa.ouvir.add(mudou); mudou(); return () => { baixa.ouvir.delete(mudou); }; }, [baixa]);
  useEffect(() => {
    if (!arquivo) return;
    if (modo === "blob") { const u = URL.createObjectURL(arquivo); setUrl(u); return () => { setUrl(null); URL.revokeObjectURL(u); }; }
    const l = new FileReader(); l.onload = () => setUrl(String(l.result)); l.readAsDataURL(arquivo); return () => { l.onload = null; setUrl(null); };
  }, [arquivo, modo]);

  const caixa = useRef<HTMLDivElement>(null), video = useRef<HTMLVideoElement>(null), barra = useRef<HTMLSpanElement>(null);
  const trilha = useRef<Trilha | null>(null), som = useRef<Promise<void> | null>(null), falada = useRef(-1), ate = useRef(0), volta = useRef(false), acabou = useRef(false);
  const [tocando, setTocando] = useState(false), [comecou, setComecou] = useState(false), [pedeToque, setPedeToque] = useState(false), [fala, setFala] = useState(-1), [letra, setLetra] = useState(-1);

  const acabar = useCallback(() => { if (acabou.current) return; acabou.current = true; onFim(); }, [onFim]);
  /** Fim da imagem. Se a última fala começou atrasada (aparelho ou internet lentos), o último quadro espera por ela, até 1,5 segundo. */
  const acabouImagem = useCallback(() => {
    const v = video.current, limite = performance.now() + 1500;
    const ver = () => { if (video.current !== v) return; if (audio.falando && performance.now() < limite) setTimeout(ver, 50); else acabar(); };
    ver();
  }, [acabar]);
  const acertarSom = useCallback(() => { const v = video.current, t = trilha.current; if (!v || !t || v.paused) return; const p = t.posicao(); if (p === null || Math.abs(p - v.currentTime) > 0.12) t.tocar(v.currentTime); }, []);
  /** Esta forma não serviu: passa para a próxima, do ponto em que estava. */
  const naoTocou = useCallback(() => { setTocando(false); setComecou(false); setN((x) => (x === n ? n + 1 : x)); }, [n]);
  const tocar = useCallback(async () => {
    const v = video.current; if (!v) return;
    if (document.hidden) { volta.current = true; return; }   // ficou pronto com a aba escondida: começa quando a pessoa voltar
    audio.unlock(); audio.congelar(false); v.muted = true; if (v.currentTime < ate.current - 0.5) v.currentTime = ate.current;
    const r = await Promise.race([v.play().then(() => "sim", (e: Error) => e.name), passar(5000).then(() => "calado")]);
    if (video.current !== v || r === "AbortError") return;   // saiu da tela, ou pausou antes de começar
    if (r === "sim") { setTocando(true); setComecou(true); setPedeToque(false); } else if (r === "NotAllowedError") setPedeToque(true); else naoTocou();   // com pouca bateria, por exemplo, o iPhone só começa com um toque
  }, [naoTocou]);
  const parar = useCallback(() => { video.current?.pause(); audio.congelar(true); setTocando(false); }, []);
  const parouSozinho = () => { if (!video.current?.ended) parar(); };   // o próprio aparelho também pode pausar: uma ligação, por exemplo

  // a trilha e a narração baixam junto com o vídeo
  useEffect(() => {
    if (!quer) return;
    let vivo = true; const m = arquivoDoFilme(id, "musica.mp3"), e = arquivoDoFilme(id, "efeitos.mp3");
    audio.unlock(); void audio.preparar(falas.map((x) => ({ id: `filme-${id}.${x.id}`, texto: x.texto })));
    som.current = m && e ? audio.trilha(m.url, e.url).then((t) => { if (vivo) { trilha.current = t; acertarSom(); } }) : null;
    return () => { vivo = false; trilha.current?.parar(); trilha.current = null; audio.stopVoice(); audio.congelar(false); };
  }, [quer, id, falas, acertarSom]);
  // com o vídeo pronto, espera a trilha por até 4 segundos e começa; se ela atrasar mais, entra no ponto certo
  useEffect(() => { if (!url) return; let vivo = true; void Promise.race([som.current, passar(4000)]).then(() => { if (vivo) void tocar(); }); return () => { vivo = false; }; }, [url, tocar]);
  // a cada quadro: quem fala agora, que letreiro aparece e quanto já passou
  useEffect(() => {
    if (!tocando) return;
    let q = 0;
    const passo = () => {
      const t = video.current?.currentTime ?? 0; let i = -1; ate.current = t; while (i + 1 < falas.length && falas[i + 1]!.t <= t) i++;
      const x = falas[i]; if (barra.current) barra.current.style.transform = `scaleX(${Math.min(1, t / f.dura)})`;
      if (x && i > falada.current) { falada.current = i; void audio.speak({ id: `filme-${id}.${x.id}`, texto: x.texto, voz: CHARACTERS[x.quem].voz, personagem: x.quem }); }
      setFala(x && t < x.t + 1.2 + x.texto.length / 11.5 ? i : -1); setLetra(letras.findIndex((l) => t >= l.de && t < l.ate)); q = requestAnimationFrame(passo);
    };
    q = requestAnimationFrame(passo); return () => cancelAnimationFrame(q);
  }, [tocando, f, falas, id, letras]);
  // trocou de aba ou de aplicativo: o filme espera
  useEffect(() => {
    const ver = () => { if (document.hidden) { if (tocando) { volta.current = true; parar(); } } else if (volta.current) { volta.current = false; void tocar(); } };
    document.addEventListener("visibilitychange", ver); return () => document.removeEventListener("visibilitychange", ver);
  }, [tocando, parar, tocar]);

  const tecla = (e: React.KeyboardEvent) => {
    if (e.key === "Escape") { e.stopPropagation(); acabar(); }
    else if (e.key === " " && e.target === caixa.current && (comecou || pedeToque)) { e.preventDefault(); if (tocando) parar(); else void tocar(); }
  };

  const cartaz = arquivoDoFilme(id, "cartaz.webp")?.url, mb = ((videoDoFilme(id, avatar, lista[0]![0])?.bytes ?? 0) / 1e6).toFixed(1).replace(".", ",");
  const x = falas[fala], c = x && CHARACTERS[x.quem], l = letras[letra], pct = Math.round((baixa?.parte ?? 0) * 100);
  const estado = falhou ? "falhou" : !quer ? "convite" : tocando ? "tocando" : comecou || pedeToque ? "parado" : "baixando";
  // o botão tocado pode sumir da tela: o foco volta para o filme, senão Esc e espaço deixam de valer
  useEffect(() => { if (!caixa.current?.contains(document.activeElement)) caixa.current?.focus(); }, [estado]);
  return (
    <div ref={caixa} className="mx-filme" role="dialog" aria-modal="true" aria-label={f.descricao} tabIndex={-1} onKeyDown={tecla} data-filme={id} data-estado={estado}>
      <div className="mx-filme-tela">
        {url ? <video ref={video} src={url} poster={cartaz} muted playsInline preload="auto" disablePictureInPicture aria-hidden onPlaying={acertarSom} onPause={parouSozinho} onEnded={acabouImagem} onError={naoTocou} /> : cartaz && <img src={cartaz} alt="" />}
        <FictionBadge className="mx-filme-ficcao" />
        {l && <div key={letra} className="mx-filme-letreiro"><span>{l.rotulo}</span><b>{l.texto}</b>{l.detalhe && <em>{l.detalhe}</em>}</div>}
        <span ref={barra} className="mx-filme-barra" aria-hidden />
      </div>
      {estado === "tocando" || (estado === "parado" && comecou)
        ? <p className="mx-filme-legenda" aria-live="polite">{x && c && <span><b style={{ background: c.cor, color: onColor(c.cor) }}>{c.nome}</b> {x.texto}</span>}</p>
        : (
          <div className="mx-filme-aviso">
            <h2>{f.titulo}</h2>
            {estado === "baixando" && <><p>Carregando o vídeo… {pct}%</p><div className="mx-filme-carga" role="progressbar" aria-label="Carregando o vídeo" aria-valuemin={0} aria-valuemax={100} aria-valuenow={pct}><span style={{ width: `${pct}%` }} /></div></>}
            {estado === "parado" && <button type="button" className="g-btn yellow" onClick={() => void tocar()}>▶ Assistir ao vídeo</button>}
            {estado === "falhou" && <><p>O vídeo não carregou. O resultado da partida não muda.</p><button type="button" className="g-btn yellow" onClick={() => { setN(0); tentar(); }}>🔁 Tentar de novo</button></>}
            {estado === "convite" && <>
              <p>Este momento tem um vídeo de {Math.round(f.dura)} segundos ({mb} MB).</p>
              <button type="button" className="g-btn yellow" onClick={() => { audio.unlock(); setQuer(true); }}>▶ Assistir ao vídeo</button>
              <details><summary>Ler o que é dito no vídeo</summary><ul>{falas.map((k) => <li key={k.id}><b>{CHARACTERS[k.quem].nome}:</b> {k.texto}</li>)}</ul></details>
            </>}
          </div>
        )}
      <div className="mx-filme-botoes">
        {comecou && url && <button type="button" onClick={() => { if (tocando) parar(); else void tocar(); }}>{tocando ? "⏸ Pausar" : "▶ Continuar"}</button>}
        {comecou && url && <button type="button" onClick={() => setSettings({ mudo: !settings.mudo })} aria-label={settings.mudo ? "Ligar o som" : "Desligar o som"}>{settings.mudo ? "🔇" : "🔊"}</button>}
        <button type="button" onClick={acabar}>{estado === "convite" || estado === "falhou" ? "Continuar sem o vídeo" : "Pular vídeo ⏭"}</button>
      </div>
      <p className="mx-filme-vire">Vire o celular para ver a imagem maior.</p>
    </div>
  );
}
