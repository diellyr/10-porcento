import { beforeEach, describe, expect, it, vi } from "vitest";
import { AppError } from "@/server/core/errors";
import { DEV_IDS, MemoryAccounts } from "@/server/dev/memory";
import { AccountService } from "@/server/services/accounts";

const state = { user: null as null | { id: string; email: string | null; superadmin?: boolean }, role: null as null | "user" | "admin" };
const calls: string[] = [];
let accounts = new MemoryAccounts();

vi.mock("@/server/auth", () => {
  const requireAdmin = async () => {
    if (!state.user) throw new AppError("UNAUTHENTICATED", "sem sessão", 401);
    if (state.role !== "admin") throw new AppError("FORBIDDEN", "não é admin", 403);
    return state.user;
  };
  return {
    requireAdmin,
    requireSuperadmin: async () => { const a = await requireAdmin(); if (!a.superadmin) throw new AppError("NOT_FOUND", "endereço inexistente", 404); return a; },
    getSessionUser: async () => state.user,
  };
});
vi.mock("@/server/container", () => ({
  container: () => ({
    admin: {
      list: async () => { calls.push("list"); return []; },
      adapterOptions: () => [],
      setEnabled: async (slug: string, enabled: boolean) => { calls.push(`toggle:${slug}:${enabled}`); return { slug, enabled }; },
      setCredential: async (slug: string) => { calls.push(`cred:${slug}`); return { slug }; },
      testConnection: async () => { throw new AppError("INTERNAL", "stack: segredo interno db://user:pw@host"); },
    },
    registry: { audit: async () => undefined, listAudit: async (_n: number, mask: { hidden: string[]; reveal: boolean }) => { calls.push(`auditoria:${mask.hidden.length}:${mask.reveal}`); return []; } },
    accounts, accountAdmin: new AccountService({ accounts, registry: { audit: async (e) => { calls.push(`audit:${e.action}`); } } }),
  }),
}));

import { GET as listSources } from "@/app/api/admin/sources/route";
import { POST as toggle } from "@/app/api/admin/sources/[slug]/toggle/route";
import { PUT as putCredential } from "@/app/api/admin/sources/[slug]/credential/route";
import { POST as testSource } from "@/app/api/admin/sources/[slug]/test/route";
import { GET as users, PATCH as setRole, POST as createUser } from "@/app/api/admin/users/route";
import { PATCH as editUser } from "@/app/api/admin/users/[id]/route";
import { GET as audit } from "@/app/api/admin/audit/route";
import { resetRateLimits } from "@/server/rate-limit";

const req = (url: string, init?: RequestInit) => new Request(`http://localhost${url}`, { ...init, headers: { host: "localhost", ...(init?.headers as Record<string, string>) } });
const slug = (s: string) => ({ params: Promise.resolve({ slug: s }) });

beforeEach(() => { state.user = null; state.role = null; calls.length = 0; accounts = new MemoryAccounts(); resetRateLimits(); });

describe("permissões das rotas administrativas", () => {
  it("sem sessão ⇒ 401 e nada é executado", async () => {
    const r = await listSources(req("/api/admin/sources"));
    expect(r.status).toBe(401);
    expect(calls).toEqual([]);
  });
  it("usuário comum ⇒ 403 em leitura e em TODAS as mutações", async () => {
    state.user = { id: "u", email: "u@x.com" }; state.role = "user";
    expect((await listSources(req("/api/admin/sources"))).status).toBe(403);
    expect((await toggle(req("/x", { method: "POST", body: JSON.stringify({ enabled: false }) }), slug("siconfi"))).status).toBe(403);
    expect((await putCredential(req("/x", { method: "PUT", body: JSON.stringify({ value: "12345678" }) }), slug("siconfi"))).status).toBe(403);
    expect((await users(req("/x"))).status).toBe(403);
    expect(calls).toEqual([]);
  });
  it("administrador ⇒ 200, sem cache e com audit/ação executada", async () => {
    state.user = { id: "a", email: "a@x.com" }; state.role = "admin";
    const r = await listSources(req("/api/admin/sources"));
    expect(r.status).toBe(200);
    expect(r.headers.get("cache-control")).toBe("no-store");
    const t = await toggle(req("/x", { method: "POST", body: JSON.stringify({ enabled: false }) }), slug("siconfi"));
    expect(t.status).toBe(200);
    expect(calls).toEqual(["list", "toggle:siconfi:false"]);
  });
  it("valida entrada (zod) ⇒ 400", async () => {
    state.user = { id: "a", email: "a@x.com" }; state.role = "admin";
    expect((await toggle(req("/x", { method: "POST", body: JSON.stringify({ enabled: "sim" }) }), slug("siconfi"))).status).toBe(400);
    expect((await putCredential(req("/x", { method: "PUT", body: JSON.stringify({ value: "x" }) }), slug("portal-transparencia"))).status).toBe(400);
  });
  it("mutação com Origin de outro site ⇒ 403 (CSRF)", async () => {
    state.user = { id: "a", email: "a@x.com" }; state.role = "admin";
    const r = await toggle(req("/x", { method: "POST", headers: { origin: "https://evil.example" }, body: JSON.stringify({ enabled: false }) }), slug("siconfi"));
    expect(r.status).toBe(403);
    expect(calls).toEqual([]);
  });
  it("erros internos mostram detalhe técnico só para admin; mensagem pública é genérica", async () => {
    state.user = { id: "a", email: "a@x.com" }; state.role = "admin";
    const r = await testSource(req("/x", { method: "POST" }), slug("siconfi"));
    const body = await r.json();
    expect(r.status).toBe(500);
    expect(body.error.message).toBe("Algo deu errado do nosso lado. Tente novamente em instantes.");
    expect(body.error.technical).toMatch(/segredo interno/);
  });
  it("rate limit das rotas admin ⇒ 429", async () => {
    state.user = { id: "a", email: "a@x.com" }; state.role = "admin";
    let last = 0;
    for (let i = 0; i < 31; i++) last = (await testSource(req("/x", { method: "POST" }), slug("siconfi"))).status;
    expect(last).toBe(429);
  });
});

describe("contas: o que cada administrador alcança", () => {
  const como = (superadmin: boolean) => { state.role = "admin"; state.user = superadmin ? { id: DEV_IDS.ti, email: null, superadmin: true } : { id: DEV_IDS.admin, email: "dev@local" }; };
  const json = (method: string, body: unknown) => req("/api/admin/users", { method, body: JSON.stringify(body) });
  const conta = (id: string) => ({ params: Promise.resolve({ id }) });
  const nova = { email: "Nova@Local ", password: "Senha-provisoria-1" };

  it("administrador comum: vê a lista sem o TI e sem os dados extras, e não cria, não troca senha nem desativa (404)", async () => {
    como(false);
    const lista = await (await users(req("/api/admin/users"))).json();
    expect(lista.manage).toBeUndefined();
    expect(lista.total).toBe(5);
    expect(lista.users.map((u: { id: string }) => u.id)).not.toContain(DEV_IDS.ti);
    expect(Object.keys(lista.users[0]).sort()).toEqual(["createdAt", "disabled", "email", "id", "role"]);
    expect(JSON.stringify(await (await users(req("/api/admin/users?busca=suporte"))).json())).not.toContain("suporte");
    expect((await createUser(json("POST", nova))).status).toBe(404);
    for (const body of [{ disabled: true }, { password: "Outra-senha-22" }]) expect((await editUser(json("PATCH", body), conta(DEV_IDS.comum))).status).toBe(404);
    expect(accounts.rows).toHaveLength(6);
    expect(calls).toEqual([]);
  });
  it("superadmin: também não se vê, e cria, troca senha, desativa e reativa", async () => {
    como(true);
    const lista = await (await users(req("/api/admin/users"))).json();
    expect(lista).toMatchObject({ manage: true, total: 5, summary: { all: 5, admins: 1, activeAdmins: 1, disabled: 1 } });
    expect(JSON.stringify(lista)).not.toContain("suporte@local");
    expect(lista.users.find((u: { id: string }) => u.id === DEV_IDS.comum)).toMatchObject({ playerName: "Marina", confirmed: true });
    const criada = await createUser(json("POST", nova));
    expect(await criada.json()).toMatchObject({ email: "nova@local" });
    expect((await editUser(json("PATCH", { password: "Outra-senha-22" }), conta(DEV_IDS.comum))).status).toBe(200);
    expect((await editUser(json("PATCH", { disabled: true }), conta(DEV_IDS.comum))).status).toBe(200);
    expect((await accounts.get(DEV_IDS.comum))?.disabled).toBe(true);
    expect((await (await users(req("/api/admin/users?situacao=desativadas"))).json()).total).toBe(2);
    expect((await editUser(json("PATCH", { disabled: false }), conta(DEV_IDS.comum))).status).toBe(200);
    expect(calls).toEqual(["audit:user.created", "audit:user.password_reset", "audit:user.disabled", "audit:user.enabled"]);
  });
  it("ninguém age sobre o superadmin, nem ele mesmo por aqui; pedido malformado ⇒ 400", async () => {
    for (const s of [false, true]) { como(s); expect((await setRole(json("PATCH", { id: DEV_IDS.ti, role: "user" }))).status).toBe(404); }
    expect((await editUser(json("PATCH", { disabled: true }), conta(DEV_IDS.ti))).status).toBe(404);
    expect((await editUser(json("PATCH", { disabled: true, password: "x" }), conta(DEV_IDS.comum))).status).toBe(400);
    expect((await editUser(json("PATCH", { disabled: true }), conta("nao-e-uuid"))).status).toBe(400);
    expect((await createUser(json("POST", { ...nova, role: "superadmin" }))).status).toBe(400);
    expect((await editUser(req("/x", { method: "PATCH", headers: { origin: "https://evil.example" }, body: JSON.stringify({ disabled: true }) }), conta(DEV_IDS.comum))).status).toBe(403);
    expect(calls).toEqual([]);
  });
  it("na auditoria só o superadmin reconhece as próprias ações", async () => {
    como(false); await audit(req("/x")); como(true); await audit(req("/x"));
    expect(calls).toEqual(["auditoria:1:false", "auditoria:1:true"]);
  });
  it("consultar a lista não gasta o limite por minuto das alterações", async () => {
    como(true);
    for (let i = 0; i < 40; i++) await users(req("/api/admin/users"));
    expect((await createUser(json("POST", nova))).status).toBe(200);
  });
});

import { errorResponse, isZodError } from "@/server/http-api";
import { ActionLogSchema } from "@/game/engine/schema";
import { isBadPlacePath } from "@/middleware";

describe("regressões encontradas pelo E2E", () => {
  it("erro do zod é reconhecido mesmo vindo de outra cópia do módulo (antes virava 500)", () => {
    class ZodError extends Error { name = "ZodError"; issues = [{ path: ["cnpj"], message: "x" }]; }
    expect(isZodError(new ZodError("x"))).toBe(true);
    expect(isZodError(new Error("x"))).toBe(false);
    expect(isZodError({ name: "ZodError" })).toBe(false);
    expect(isZodError(null)).toBe(false);
  });
  it("lista muito maior que o limite é recusada de uma vez, sem conferir item por item (esgotava a memória do servidor)", () => {
    expect(ActionLogSchema.safeParse(Array(20_000).fill(0)).error?.issues).toHaveLength(1);
  });
  it("erro previsto criado por outra cópia do módulo mantém o código e a mensagem (antes virava 500)", async () => {
    vi.resetModules();
    const outra = (await import("@/server/core/errors")).AppError;
    expect(outra).not.toBe(AppError);
    const r = errorResponse(new outra("VALIDATION", "Já existe uma conta com este e-mail."), true);
    expect(r.status).toBe(400);
    expect((await r.json()).error).toMatchObject({ code: "VALIDATION", technical: "Já existe uma conta com este e-mail." });
    expect(new outra("NOT_FOUND", "x") instanceof AppError).toBe(true);
    for (const e of [new Error("x"), null, "x", { name: "AppError", kind: "NOT_FOUND" }]) expect(e instanceof (AppError as any)).toBe(false);
  });
  it("middleware: só caminhos de local mal formados viram 404", () => {
    for (const p of ["/municipios/abc", "/municipios/123", "/municipios/35410009", "/estados/xyz", "/estados/s", "/municipios/ab-c"]) expect(isBadPlacePath(p), p).toBe(true);
    for (const p of ["/municipios/3541000", "/municipios/3541000/", "/estados/sp", "/estados/SP", "/municipios", "/estados", "/admin"]) expect(isBadPlacePath(p), p).toBe(false);
  });
});
