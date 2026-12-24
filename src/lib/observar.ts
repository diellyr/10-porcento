/**
 * Coleta anônima de acessos (skill "observabilidade"): sem cookies, sem IP e sem dados pessoais — um código aleatório por navegador e outro
 * por sessão (renovado após 30 min parado). Grava direto no Supabase, onde o visitante só consegue inserir (migração 0013).
 * Respeita "Não rastrear"/GPC e ignora robôs. Nunca lança erro nem atrasa a página: é tudo ou nada em silêncio.
 * Para testar com navegador automatizado: localStorage.setItem("obs-track-test", "1").
 */
const URL_BASE = process.env.NEXT_PUBLIC_SUPABASE_URL;
const CHAVE = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;
const PARADO = 30 * 60_000;
const ROBO = /bot|crawl|spider|headless|lighthouse/i;
/** Telas de administração e de login ficam de fora: contam-se visitantes, não quem cuida do site. */
const FORA = /^\/(admin|login|observabilidade)(\/|$)/;

type Extra = Partial<Record<"target" | "referrer" | "utm_source", string>> & { value?: number };

/** Aparelho, navegador e sistema a partir do user agent (só rótulos; o texto original não é guardado). */
export function identificar(ua: string, toques = 0) {
  const mac = /Macintosh/.test(ua), ipad = /iPad/.test(ua) || (mac && toques > 1);
  return {
    device: ipad || /Tablet|Android(?!.*Mobile)/i.test(ua) ? "tablet" : /Mobi|iPhone|iPod|Android/i.test(ua) ? "mobile" : "desktop",
    browser: /Edg(e|A|iOS)?\//.test(ua) ? "Edge" : /OPR\/|Opera/.test(ua) ? "Opera" : /SamsungBrowser/.test(ua) ? "Samsung Internet"
      : /Firefox|FxiOS/.test(ua) ? "Firefox" : /Chrome|CriOS/.test(ua) ? "Chrome" : /Safari/.test(ua) ? "Safari" : "Outro",
    os: /Windows/.test(ua) ? "Windows" : /iPhone|iPod/.test(ua) ? "iOS" : ipad ? "iPadOS" : mac ? "macOS" : /Android/.test(ua) ? "Android"
      : /CrOS/.test(ua) ? "ChromeOS" : /Linux/.test(ua) ? "Linux" : "Outro",
  };
}

/** Fora do ar (nulo) quando não há o que ou não se deve coletar. */
interface Coletor { visita(): void; evento(nome: string, extra?: Extra): void }
let coletor: Coletor | null | undefined;

function criar(): Coletor | null {
  const nav = navigator as Navigator & { globalPrivacyControl?: boolean };
  let forcado = false;
  try { forcado = localStorage.getItem("obs-track-test") === "1"; } catch { /* armazenamento bloqueado */ }
  if (!URL_BASE || !CHAVE || nav.doNotTrack === "1" || nav.globalPrivacyControl || ((nav.webdriver || ROBO.test(nav.userAgent)) && !forcado)) return null;

  const id = () => (typeof crypto.randomUUID === "function" ? crypto.randomUUID() : `x${Date.now().toString(36)}${Math.random().toString(36).slice(2, 12)}`);
  const visitante = (() => { try { const v = localStorage.getItem("obs-vid") ?? id(); localStorage.setItem("obs-vid", v); return v; } catch { return id(); } })();
  // A sessão vale para a aba inteira, inclusive entre recarregamentos; sem sessionStorage, vale enquanto a página estiver aberta.
  const memoria: Record<string, string> = {};
  const ler = (k: string) => { try { return sessionStorage.getItem(k); } catch { return memoria[k] ?? null; } };
  const gravar = (k: string, v: string) => { memoria[k] = v; try { sessionStorage.setItem(k, v); } catch { /* idem */ } };
  let visivelDesde = document.visibilityState === "visible" ? Date.now() : 0;
  /** Devolve a sessão atual, abrindo outra se a pessoa ficou mais de 30 min parada. */
  const sessao = () => {
    let s = ler("obs-sid");
    if (!s || Date.now() - Number(ler("obs-sid-at")) > PARADO) { s = id(); gravar("obs-sid", s); gravar("obs-ms", "0"); if (visivelDesde) visivelDesde = Date.now(); }
    gravar("obs-sid-at", String(Date.now()));
    return s;
  };

  const { device, browser, os } = identificar(navigator.userAgent, navigator.maxTouchPoints);
  let tz = ""; try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone ?? ""; } catch { /* sem fuso */ }
  const tela = Math.min(10_000, Math.round(window.screen?.width || window.innerWidth || 0));
  let origem = ""; try { const r = new URL(document.referrer); if (r.host !== location.host) origem = r.host.replace(/^www\./, ""); } catch { /* sem origem */ }
  const campanha = new URLSearchParams(location.search).get("utm_source") ?? "";

  const evento: Coletor["evento"] = (nome, extra = {}) => {
    // Se o banco recusar a primeira gravação (ex.: tabela ainda não criada), esta sessão não insiste: nada de erros repetidos no navegador.
    if (ler("obs-off") || FORA.test(location.pathname)) return;
    const linha = {
      event: nome, visitor_id: visitante, session_id: sessao(), path: location.pathname.slice(0, 300), browser_lang: (navigator.language || "").slice(0, 20),
      device, browser, os, screen_w: tela, tz: tz.slice(0, 60),
      ...extra, ...(extra.target && { target: extra.target.slice(0, 60) }),
    };
    fetch(`${URL_BASE.replace(/\/$/, "")}/rest/v1/analytics_events`, {
      method: "POST", keepalive: true, headers: { apikey: CHAVE, "Content-Type": "application/json", Prefer: "return=minimal" }, body: JSON.stringify(linha),
    }).then((r) => { if (!r.ok) gravar("obs-off", "1"); }, () => { /* sem rede ou bloqueado: tenta no próximo evento */ });
  };

  let primeira = true;
  const visita = () => {
    evento("pageview", primeira ? { ...(origem && { referrer: origem.slice(0, 200) }), ...(campanha && { utm_source: campanha.slice(0, 80) }) } : {});
    primeira = false;
  };

  // Tempo com a página à vista, somado ao longo da sessão; vai junto quando a pessoa sai ou minimiza.
  const guardarTempo = () => {
    if (!visivelDesde) return;
    const ms = Number(ler("obs-ms")) + Date.now() - visivelDesde;
    visivelDesde = 0; gravar("obs-ms", String(ms));
    evento("leave", { value: Math.min(86_400_000, Math.round(ms)) });
  };
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "hidden") return guardarTempo();
    visivelDesde = Date.now();
    if (Date.now() - Number(ler("obs-sid-at")) > PARADO) visita(); // voltou depois de muito tempo: é uma visita nova
  });
  window.addEventListener("pagehide", guardarTempo);
  window.setInterval(() => { if (document.visibilityState === "visible") evento("ping"); }, 60_000); // "no site agora"
  document.addEventListener("click", (e) => {
    const alvo = (e.target as Element | null)?.closest?.("[data-track]")?.getAttribute("data-track");
    if (alvo) evento("click", { target: alvo });
  }, true);
  return { visita, evento };
}

const ativo = () => { if (coletor === undefined && typeof window !== "undefined") coletor = criar(); return coletor; };

/** Página aberta (chamado a cada troca de rota). */
export const registrarVisita = () => { try { ativo()?.visita(); } catch { /* a coleta nunca atrapalha a página */ } };
export const registrar = (nome: "section" | "etapa" | "form_submit", target: string) => { try { ativo()?.evento(nome, { target }); } catch { /* idem */ } };
