import { beforeEach, describe, expect, it, vi } from "vitest";
import { erroDeLogin } from "@/lib/use-conta";
import { gerarSenha } from "@/lib/senha";
import { DEV_IDS, MemoryAccounts } from "@/server/dev/memory";
import { SupabaseAccountRepository } from "@/server/repositories/supabase/accounts";
import { AccountService } from "@/server/services/accounts";

const TI = { id: DEV_IDS.ti, email: null, superadmin: true }, ADMIN = { id: DEV_IDS.admin, email: "dev@local" };
let repo: MemoryAccounts, log: any[], svc: AccountService;
beforeEach(() => { repo = new MemoryAccounts(); log = []; svc = new AccountService({ accounts: repo, registry: { audit: async (e) => { log.push(e); } } }); });

describe("AccountService", () => {
  it("cria conta normalizando o e-mail; aceita nome@local e recusa o que não é e-mail ou senha curta/longa demais", async () => {
    const { id } = await svc.create(TI, { email: "  Joana@LOCAL ", password: "12345678", role: "user" });
    expect(await repo.get(id)).toMatchObject({ email: "joana@local", role: "user", disabled: false });
    const { id: chefe } = await svc.create(TI, { email: "chefe@exemplo.com.br", password: gerarSenha(), role: "admin" });
    expect((await repo.get(chefe))?.role).toBe("admin");
    for (const email of ["", "joana", "@local", "a b@local", "a@", "a@-x.com", "a@x..com", `${"a".repeat(250)}@x.com`]) await expect(svc.create(TI, { email, password: "12345678", role: "user" }), email).rejects.toMatchObject({ kind: "VALIDATION" });
    await expect(svc.create(TI, { email: "x@local", password: "1234567", role: "user" })).rejects.toMatchObject({ kind: "VALIDATION" });
    await expect(svc.create(TI, { email: "x@local", password: "ã".repeat(37), role: "user" })).rejects.toMatchObject({ kind: "VALIDATION" }); // 74 bytes
    await expect(svc.create(TI, { email: "JOANA@local", password: "12345678", role: "user" })).rejects.toMatchObject({ kind: "VALIDATION", message: expect.stringMatching(/Já existe/) });
  });
  it("a senha nunca vai para a auditoria", async () => {
    const { id } = await svc.create(TI, { email: "x@local", password: "segredo-123", role: "user" });
    await svc.setPassword(TI, id, "segredo-456"); await svc.setDisabled(TI, id, true); await svc.setDisabled(TI, id, true); await svc.setDisabled(TI, id, false);
    expect(log.map((e) => e.action)).toEqual(["user.created", "user.password_reset", "user.disabled", "user.enabled"]); // repetir o mesmo estado não registra de novo
    expect(JSON.stringify(log)).not.toContain("segredo");
    expect(log.every((e) => e.actorId === DEV_IDS.ti && e.actorEmail === null)).toBe(true);
  });
  it("o último administrador ativo não é rebaixado por outro administrador; o superadmin pode", async () => {
    await expect(svc.setRole(ADMIN, DEV_IDS.admin, "user")).rejects.toMatchObject({ kind: "VALIDATION" });
    await svc.setRole(ADMIN, DEV_IDS.comum, "admin");
    await repo.setDisabled(DEV_IDS.comum, true); // administrador desativado não conta como "outro administrador"
    await expect(svc.setRole(ADMIN, DEV_IDS.admin, "user")).rejects.toMatchObject({ kind: "VALIDATION" });
    await svc.setRole(ADMIN, DEV_IDS.comum, "user"); // rebaixar quem já está desativado não ameaça ninguém
    await svc.setRole(TI, DEV_IDS.admin, "user");
    expect((await repo.get(DEV_IDS.admin))?.role).toBe("user");
  });
  it("o superadmin não existe para nenhuma operação", async () => {
    for (const run of [() => svc.setRole(ADMIN, DEV_IDS.ti, "user"), () => svc.setPassword(TI, DEV_IDS.ti, "12345678"), () => svc.setDisabled(TI, DEV_IDS.ti, true), () => svc.setPassword(TI, "00000000-0000-4000-8000-0000000000ff", "12345678")])
      await expect(run()).rejects.toMatchObject({ kind: "NOT_FOUND" });
    expect(log).toEqual([]);
  });
});

describe("SupabaseAccountRepository", () => {
  const db = (over: object) => ({ rpc: vi.fn(async () => ({ data: null, error: { code: "PGRST202", message: "Could not find the function" } })), ...over }) as any;
  const tabela = (rows: any[]) => { const b: any = { select: () => b, eq: () => b, order: () => b, limit: async () => ({ data: rows, error: null }), maybeSingle: async () => ({ data: rows[0] ?? null, error: null }) }; return b; };

  it("sem a migração 0012 no banco, o painel continua funcionando como antes", async () => {
    const r = new SupabaseAccountRepository(db({ from: () => tabela([{ id: "a", email: "a@x", role: "admin", created_at: "2026-01-01" }]) }));
    expect(await r.get("a")).toEqual({ id: "a", email: "a@x", role: "admin", superadmin: false, disabled: false });
    expect(await r.list({ limit: 50 })).toMatchObject({ total: 1, summary: { all: 1, admins: 1, activeAdmins: 1, disabled: 0 } });
    expect(await r.hiddenIds()).toEqual([]);
  });
  it("sem a migração 0012, busca, filtro e páginas funcionam sobre as contas carregadas", async () => {
    const data = Array.from({ length: 120 }, (_, i) => ({ id: `u${i}`, email: i === 7 ? null : `Pessoa${i}@site.com`, role: i % 40 === 0 ? "admin" : "user", created_at: "2026-10-10T00:00:00Z" }));
    const limit = vi.fn(async () => ({ data, error: null })), repo = new SupabaseAccountRepository(db({ from: () => ({ select: () => ({ order: () => ({ limit }) }) }) }));
    expect(await repo.list({ limit: 50, offset: 100 })).toMatchObject({ total: 120, summary: { all: 120, admins: 3, activeAdmins: 3, disabled: 0 }, accounts: { length: 20, 0: { id: "u100" } } });
    expect((await repo.list({ limit: 50, search: " pessoa11" })).accounts.map((a) => a.id)).toEqual(["u11", "u110", "u111", "u112", "u113", "u114", "u115", "u116", "u117", "u118", "u119"]);
    expect((await repo.list({ limit: 50, filter: "administradores" })).total).toBe(3);
    expect((await repo.list({ limit: 50, filter: "desativadas" })).total).toBe(0);
    expect(limit).toHaveBeenCalledWith(200);
  });
  it("outro erro do banco não é confundido com a falta da migração", async () => {
    const r = new SupabaseAccountRepository(db({ rpc: async () => ({ data: null, error: { code: "42501", message: "permission denied" } }) }));
    await expect(r.get("a")).rejects.toMatchObject({ kind: "INTERNAL" });
  });
  it("traduz os erros do serviço de login e desativa sem prazo", async () => {
    const chamadas: unknown[] = []; let code: string | null = null;
    const resposta = () => (code ? { data: { user: null }, error: { code, message: "x" } } : { data: { user: { id: "n" } }, error: null });
    const r = new SupabaseAccountRepository(db({ auth: { admin: { createUser: async (o: unknown) => { chamadas.push(o); return resposta(); }, updateUserById: async (id: string, o: unknown) => { chamadas.push([id, o]); return resposta(); } } } }));
    expect(await r.create({ email: "n@local", password: "12345678" })).toEqual({ id: "n" });
    await r.setDisabled("n", true); await r.setDisabled("n", false);
    expect(chamadas).toEqual([{ email: "n@local", password: "12345678", email_confirm: true }, ["n", { ban_duration: "876000h" }], ["n", { ban_duration: "none" }]]);
    for (const [c, kind, msg] of [["email_exists", "VALIDATION", /Já existe/], ["weak_password", "VALIDATION", /fraca/], ["user_not_found", "NOT_FOUND", /não existe mais/], ["unexpected_failure", "INTERNAL", /trocar senha/]] as const) {
      code = c; await expect(r.setPassword("n", "12345678"), c).rejects.toMatchObject({ kind, message: expect.stringMatching(msg) });
    }
  });
});

describe("senha e mensagens de login", () => {
  it("gerarSenha: 16 caracteres sem ambíguos, em blocos, e nunca repete", () => {
    const todas = Array.from({ length: 300 }, gerarSenha);
    for (const s of todas) expect(s).toMatch(/^[A-HJ-NP-Za-km-z2-9]{4}(-[A-HJ-NP-Za-km-z2-9]{4}){3}$/);
    expect(new Set(todas).size).toBe(300);
  });
  it("só a conta desativada tem aviso próprio; o resto não revela se o e-mail existe", () => {
    expect(erroDeLogin({ code: "user_banned" })).toMatch(/desativada/);
    for (const e of [{ code: "invalid_credentials" }, { code: "email_not_confirmed" }, null, new Error("x")]) expect(erroDeLogin(e)).toBe("E-mail ou senha incorretos.");
  });
});
