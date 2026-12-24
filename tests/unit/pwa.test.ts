import { existsSync, readFileSync, statSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { buildCsp } from "@/lib/security-headers";

type Manifest = { name: string; short_name: string; display: string; start_url: string; lang: string; icons?: Array<{ src: string; sizes: string; purpose?: string }>; shortcuts?: Array<{ icons?: Array<{ src: string }> }> };
const load = (f: string) => JSON.parse(readFileSync(`public/${f}`, "utf8")) as Manifest;

describe.each(["meus-10.webmanifest", "brasil-fiscal.webmanifest"])("PWA (%s)", (file) => {
  const m = load(file);

  it("manifesto tem o essencial para ser instalável", () => {
    expect(m.name).toBeTruthy();
    expect(m.short_name!.length).toBeLessThanOrEqual(15);
    expect(m.display).toBe("standalone");
    expect(m.start_url).toBeTruthy();
    expect(m.lang).toBe("pt-BR");
    const sizes = (m.icons ?? []).map((i) => `${i.sizes}:${i.purpose}`);
    expect(sizes).toContain("192x192:any");
    expect(sizes).toContain("512x512:any");
    expect(sizes).toContain("512x512:maskable");
  });

  it("todos os ícones e atalhos do manifesto existem em public/", () => {
    const files = [...(m.icons ?? []), ...(m.shortcuts ?? []).flatMap((s) => s.icons ?? [])].map((i) => `public${i.src}`);
    for (const f of files) {
      expect(existsSync(f), f).toBe(true);
      expect(statSync(f).size).toBeGreaterThan(500);
    }
    expect(existsSync("public/icons/apple-touch-icon.png") && existsSync("public/icons/meus10-apple-touch.png")).toBe(true);
    expect(existsSync("public/offline.html")).toBe(true);
  });

  it("service worker nunca guarda API, admin, login nem páginas", () => {
    const sw = readFileSync("public/sw.js", "utf8");
    for (const area of ["/api/", "/admin", "/login"]) expect(sw).toContain(area.replaceAll("/", "\\/"));
    expect(sw).toMatch(/req\.mode === "navigate"[\s\S]*caches\.match\(OFFLINE_URL\)/);
    expect(sw).not.toMatch(/cache\.put\(req[^;]*navigate/);
  });

  it("service worker manda os envios direto à rede (senão se perde o tempo de visita registrado na saída)", async () => {
    const ouvintes: Record<string, (e: unknown) => void> = {}, rotas: unknown[] = [], esperas: Promise<unknown>[] = [];
    const cache = { addAll: async () => undefined };
    const self = { addEventListener: (n: string, f: (e: unknown) => void) => { ouvintes[n] = f; }, skipWaiting: async () => undefined, location: { origin: "https://site" }, clients: { claim: async () => undefined } };
    new Function("self", "caches", readFileSync("public/sw.js", "utf8"))(self, { open: async () => cache, keys: async () => [] });
    ouvintes.install!({ addRoutes: async (r: unknown) => { rotas.push(r); throw new Error("navegador recusou a regra"); }, waitUntil: (p: Promise<unknown>) => esperas.push(p) });
    expect(rotas).toEqual([{ condition: { requestMethod: "POST" }, source: "network" }]);
    ouvintes.install!({ waitUntil: (p: Promise<unknown>) => esperas.push(p) }); // navegador sem suporte: instala do mesmo jeito
    expect(esperas).toHaveLength(3);
    await expect(Promise.all(esperas)).resolves.toBeDefined();
  });

  it("a CSP permite apenas worker e manifesto da própria origem", () => {
    const csp = buildCsp({ production: true });
    expect(csp).toContain("worker-src 'self'");
    expect(csp).toContain("manifest-src 'self'");
  });
});
