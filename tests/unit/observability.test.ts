import { readdirSync, readFileSync, statSync } from "node:fs";
import path from "node:path";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { niceStep } from "@/components/observability/charts";
import { marco } from "@/game/ui/marcos";
import { CLICKS, SECTIONS, STEPS } from "@/lib/observability";
import { ago, delta, device, duration, eventDetail, language, percent, region } from "@/lib/observability-format";
import { identificar } from "@/lib/observar";
import { devSummary } from "@/server/dev/observability";

const fontes = (dir: string): string[] => readdirSync(dir).flatMap((f) => { const p = path.join(dir, f); return statSync(p).isDirectory() ? fontes(p) : /\.tsx?$/.test(f) ? [p] : []; });
const codigo = fontes("src").map((f) => readFileSync(f, "utf8")).join("\n");
const nomes = (re: RegExp) => new Set([...codigo.matchAll(re)].map((m) => m[1]!));

describe("catálogo", () => {
  it("todo elemento marcado no site tem nome no painel, e nada no catálogo ficou sem uso", () => {
    expect([...nomes(/data-track-section="([^"]+)"/g)].sort()).toEqual(SECTIONS.map(([k]) => k).sort());
    expect([...nomes(/(?:data-track|rastreio)="([^"]+)"/g)].sort()).toEqual(Object.keys(CLICKS).sort());
  });
  it("todos os nomes cabem na coluna do banco (60 caracteres)", () => {
    for (const k of [...Object.keys(CLICKS), ...SECTIONS.map(([x]) => x), ...STEPS.map(([x]) => x)]) expect(k.length).toBeLessThanOrEqual(60);
  });
  it("marcos da campanha: partida, primeira decisão e fim de cada fase", () => {
    const s = (nivel: number, phase: string, decisoes: number) => ({ nivel, phase, decisions: Array(decisoes).fill({}) }) as any;
    const chaves = STEPS.map(([k]) => k);
    expect(marco({ type: "start" } as any, null, s(1, "quiz", 0))).toBe("partida");
    expect(marco({ type: "decide" } as any, s(1, "jogando", 0), s(1, "jogando", 1))).toBe("decisao-1");
    expect(marco({ type: "decide" } as any, s(1, "jogando", 1), s(1, "jogando", 2))).toBeNull();
    expect(marco({ type: "decide" } as any, s(2, "jogando", 0), s(2, "jogando", 1))).toBeNull();
    for (const n of [1, 7]) { expect(marco({ type: "decide" } as any, s(n, "jogando", 5), s(n, "encerrada", 6))).toBe(`fase-${n}`); expect(chaves).toContain(`fase-${n}`); }
    expect(marco({ type: "go" } as any, s(1, "encerrada", 6), s(1, "encerrada", 6))).toBeNull(); // rever o relatório não conta de novo
  });
});

describe("identificar", () => {
  const casos: Array<[string, string, number, string, string, string]> = [
    ["Android", "Mozilla/5.0 (Linux; Android 14; SM-A546E) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Mobile Safari/537.36", 5, "mobile", "Chrome", "Android"],
    ["Samsung", "Mozilla/5.0 (Linux; Android 14; SM-S911B) AppleWebKit/537.36 (KHTML, like Gecko) SamsungBrowser/25.0 Chrome/121.0.0.0 Mobile Safari/537.36", 5, "mobile", "Samsung Internet", "Android"],
    ["tablet Android", "Mozilla/5.0 (Linux; Android 13; SM-X700) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36", 5, "tablet", "Chrome", "Android"],
    ["iPhone", "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1", 5, "mobile", "Safari", "iOS"],
    ["Chrome no iPhone", "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/130.0 Mobile/15E148 Safari/604.1", 5, "mobile", "Chrome", "iOS"],
    ["iPad (se diz Mac)", "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Safari/605.1.15", 5, "tablet", "Safari", "iPadOS"],
    ["Mac", "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Safari/605.1.15", 0, "desktop", "Safari", "macOS"],
    ["Edge no Windows", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36 Edg/130.0.0.0", 0, "desktop", "Edge", "Windows"],
    ["Firefox no Linux", "Mozilla/5.0 (X11; Linux x86_64; rv:132.0) Gecko/20100101 Firefox/132.0", 0, "desktop", "Firefox", "Linux"],
    ["vazio", "", 0, "desktop", "Outro", "Outro"],
  ];
  it.each(casos)("%s", (_n, ua, toques, d, b, os) => { expect(identificar(ua, toques)).toEqual({ device: d, browser: b, os }); });
});

describe("formatação do painel", () => {
  it("números, tempo e variação", () => {
    expect([percent(31.4), percent(50), percent(null)]).toEqual(["31,4%", "50%", "—"]);
    expect([duration(9), duration(254), duration(3600), duration(null)]).toEqual(["9 s", "4 min 14 s", "60 min 00 s", "—"]);
    expect([delta(110, 100), delta(0, 4), delta(5, 0), delta(null, 2)]).toEqual([10, -100, null, -100]);
    const agora = Date.parse("2026-12-24T12:00:00Z");
    expect(["11:59:40", "11:55:00", "09:00:00"].map((h) => ago(`2026-12-24T${h}Z`, agora))).toEqual(["agora", "há 5 min", "há 3 h"]);
    expect([0.3, 1, 3, 7, 12, 60, 230].map(niceStep)).toEqual([1, 1, 5, 10, 20, 100, 500]);
  });
  it("nomes em português, com reserva para o que não estiver na lista", () => {
    expect([region("America/Sao_Paulo"), region("America/Argentina/Buenos_Aires"), region("UTC"), region("?")]).toEqual(["São Paulo (América)", "Buenos Aires (América)", "UTC", "Não informada"]);
    expect([language("pt-BR"), language("?"), language("idioma inválido")]).toEqual(["Português (Brasil)", "Não informado", "idioma inválido"]);
    expect([device("mobile"), device(null)]).toEqual(["Celular", "Não identificado"]);
    const e = { at: "", target: null, path: "/jogo", device: null, browser: null, tz: null };
    expect([eventDetail({ ...e, event: "click", target: "cta" }), eventDetail({ ...e, event: "click", target: "novo-botao" }), eventDetail({ ...e, event: "pageview" }), eventDetail({ ...e, event: "form_submit", target: "partida" })]).toEqual(["QUERO MEUS 10%!", "novo-botao", "/jogo", ""]);
  });
  it("os dados fictícios de desenvolvimento têm o formato do banco", () => {
    const to = new Date("2026-12-24T15:00:00Z");
    for (const [d, bucket, n] of [[1, "hour", 24], [7, "day", 7], [90, "day", 90]] as const) {
      const s = devSummary({ from: new Date(to.getTime() - d * 86_400_000), to, tz: "America/Sao_Paulo" });
      expect(s.bucket).toBe(bucket); expect(s.timeline).toHaveLength(n);
      expect(s.timeline.at(-1)!.t).toBe(bucket === "hour" ? "2026-12-24T12:00" : "2026-12-24T00:00");
      expect(new Set(s.timeline.map((t) => t.t)).size).toBe(n);
    }
  });
});

describe("coletor", () => {
  type Loja = Record<string, string>;
  const loja = (o: Loja) => ({ getItem: (k: string) => o[k] ?? null, setItem: (k: string, v: string) => { o[k] = v; } });
  let ouvintes: Record<string, (e?: any) => void>, enviados: any[], pedidos: any[], doc: any, local: Loja, aba: Loja, status: number;

  async function abrir(o: { ua?: string; nav?: object; path?: string; search?: string; referrer?: string } = {}) {
    vi.resetModules();
    ouvintes = {};
    const ouvir = (n: string, f: () => void) => { ouvintes[n] = f; };
    doc = { visibilityState: "visible", referrer: o.referrer ?? "", addEventListener: ouvir };
    vi.stubGlobal("document", doc);
    vi.stubGlobal("location", { pathname: o.path ?? "/", search: o.search ?? "", host: "site.test" });
    vi.stubGlobal("navigator", { userAgent: o.ua ?? "Mozilla/5.0 (iPhone) Safari/604.1", maxTouchPoints: 5, language: "pt-BR", ...o.nav });
    vi.stubGlobal("localStorage", loja(local)); vi.stubGlobal("sessionStorage", loja(aba));
    vi.stubGlobal("window", { screen: { width: 390 }, addEventListener: ouvir, setInterval: (f: () => void) => { ouvintes.ping = f; } });
    vi.stubGlobal("fetch", (url: string, init: any) => { pedidos.push({ url, ...init }); enviados.push(JSON.parse(init.body)); return Promise.resolve({ ok: status < 300 }); });
    return import("@/lib/observar");
  }
  beforeEach(() => {
    vi.useFakeTimers({ toFake: ["Date"], now: new Date("2026-12-24T12:00:00Z") });
    process.env.NEXT_PUBLIC_SUPABASE_URL = "https://banco.test/"; process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY = "chave-publica";
    enviados = []; pedidos = []; local = {}; aba = {}; status = 201;
  });
  afterEach(() => { vi.useRealTimers(); vi.unstubAllGlobals(); });
  const passar = (min: number) => vi.setSystemTime(Date.now() + min * 60_000);

  it("envia só a chave pública e rótulos; origem e campanha vão apenas na primeira página", async () => {
    const o = await abrir({ referrer: "https://www.instagram.com/p/abc?x=1", search: "?utm_source=whatsapp&nome=Fulano" });
    o.registrarVisita(); o.registrarVisita();
    expect(pedidos[0]).toMatchObject({ url: "https://banco.test/rest/v1/analytics_events", method: "POST", keepalive: true });
    expect(Object.keys(pedidos[0].headers).sort()).toEqual(["Content-Type", "Prefer", "apikey"]);
    expect(enviados[0]).toMatchObject({ event: "pageview", path: "/", referrer: "instagram.com", utm_source: "whatsapp", device: "mobile", browser: "Safari", screen_w: 390 });
    expect(JSON.stringify(enviados)).not.toMatch(/Fulano|Mozilla|\/p\/abc/);
    expect(enviados[1]).not.toHaveProperty("referrer"); expect(enviados[1]).not.toHaveProperty("utm_source");
    expect(enviados[1].visitor_id).toBe(enviados[0].visitor_id); expect(enviados[1].session_id).toBe(enviados[0].session_id);
  });
  it("não coleta com “Não rastrear”, GPC, robô ou navegador automatizado; nem sem Supabase configurado", async () => {
    for (const c of [{ nav: { doNotTrack: "1" } }, { nav: { globalPrivacyControl: true } }, { nav: { webdriver: true } }, { ua: "Mozilla/5.0 (compatible; Googlebot/2.1)" }]) { (await abrir(c)).registrarVisita(); (await abrir(c)).registrar("etapa", "jogo"); }
    delete process.env.NEXT_PUBLIC_SUPABASE_URL; (await abrir()).registrarVisita();
    expect(enviados).toEqual([]);
    expect(local).toEqual({}); // nem o código do visitante é criado
  });
  it("administração, login e o próprio painel ficam de fora", async () => {
    for (const p of ["/admin", "/admin/usuarios", "/login", "/login/mfa", "/observabilidade"]) (await abrir({ path: p })).registrarVisita();
    expect(enviados).toEqual([]);
    (await abrir({ path: "/administracao-publica" })).registrarVisita();
    expect(enviados).toHaveLength(1);
  });
  it("mede o tempo só com a página à vista e abre outra sessão depois de 30 minutos parada", async () => {
    const o = await abrir(); o.registrarVisita();
    passar(2); doc.visibilityState = "hidden"; ouvintes.visibilitychange!();
    expect(enviados.at(-1)).toMatchObject({ event: "leave", value: 120_000 });
    passar(5); doc.visibilityState = "visible"; ouvintes.visibilitychange!(); // 5 min escondida não contam nem abrem visita
    passar(1); ouvintes.pagehide!();
    expect(enviados.at(-1)).toMatchObject({ event: "leave", value: 180_000 });
    const antes = enviados.at(-1).session_id;
    doc.visibilityState = "hidden"; passar(31); doc.visibilityState = "visible"; ouvintes.visibilitychange!();
    expect(enviados.at(-1)).toMatchObject({ event: "pageview" }); expect(enviados.at(-1).session_id).not.toBe(antes);
    passar(1); ouvintes.pagehide!();
    expect(enviados.at(-1).value).toBe(60_000); // o tempo recomeça na sessão nova
    expect(enviados.at(-1).visitor_id).toBe(enviados[0].visitor_id);
  });
  it("clique só conta em elemento marcado", async () => {
    await abrir().then((o) => o.registrarVisita());
    ouvintes.click!({ target: { closest: () => ({ getAttribute: () => "cta" }) } }); ouvintes.click!({ target: { closest: () => null } }); ouvintes.click!({ target: null });
    expect(enviados.slice(1)).toMatchObject([{ event: "click", target: "cta" }]);
  });
  it("se o banco recusar, para pelo resto da sessão e nunca lança erro", async () => {
    status = 404;
    const o = await abrir(); o.registrarVisita(); await Promise.resolve(); await Promise.resolve();
    o.registrarVisita(); o.registrar("etapa", "jogo");
    expect(enviados).toHaveLength(1);
    vi.stubGlobal("sessionStorage", undefined); vi.stubGlobal("fetch", () => { throw new Error("bloqueado"); });
    expect(() => o.registrar("etapa", "jogo")).not.toThrow();
  });
});
