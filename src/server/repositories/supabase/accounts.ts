/* eslint-disable @typescript-eslint/no-explicit-any */
import type { SupabaseClient } from "@supabase/supabase-js";
import { AppError } from "../../core/errors";
import type { Account, AccountFilter, AccountList, IAccountRepository, Role } from "../../core/interfaces";
import { must } from "./client";

/** Função ainda inexistente no banco (migração 0012 não aplicada). */
const MISSING_FUNCTION = new Set(["PGRST202", "42883"]);
/** O Supabase Auth desativa por prazo; 100 anos é o "sem prazo" recomendado. */
const FOREVER = "876000h";

/** Contas no Supabase: login e senha pela Admin API do Auth; papéis e listagem pelo banco. */
export class SupabaseAccountRepository implements IAccountRepository {
  constructor(private db: SupabaseClient) {}

  /** Enquanto a 0012 não estiver aplicada, `before` mantém o painel funcionando como antes (sem superadmin nem contas desativadas). */
  private async rpc<T>(name: string, args: Record<string, unknown>, before: () => Promise<T>): Promise<T> {
    const r = await this.db.rpc(name, args);
    if (r.error && MISSING_FUNCTION.has(r.error.code)) return before();
    return must(r, name) as T;
  }

  async get(id: string): Promise<Account | null> {
    const r = await this.rpc<any>("admin_conta", { p_user: id }, async () => must(await this.db.from("profiles").select("id,email,role").eq("id", id).maybeSingle(), "conta"));
    return r ? { id: r.id, email: r.email ?? null, role: r.role, superadmin: r.superadmin === true, disabled: r.desativada === true } : null;
  }

  async list(o: { search?: string; filter?: AccountFilter; limit: number; offset?: number }): Promise<AccountList> {
    const r = await this.rpc<any>("admin_listar_contas", { p_busca: o.search ?? null, p_situacao: o.filter ?? "todas", p_limite: o.limit, p_inicio: o.offset ?? 0 }, async () => {
      const all = must(await this.db.from("profiles").select("id,email,role,created_at").order("created_at", { ascending: false }).limit(200), "contas") as any[];
      const isAdmin = (x: any) => x.role === "admin", admins = all.filter(isAdmin).length, text = o.search?.trim().toLowerCase() ?? "", from = o.offset ?? 0;
      const rows = all.filter((x) => (x.email ?? "").toLowerCase().includes(text) && (o.filter === "administradores" ? isAdmin(x) : o.filter !== "desativadas"));
      return { total: rows.length, resumo: { todas: all.length, administradores: admins, administradores_ativos: admins, desativadas: 0 }, contas: rows.slice(from, from + o.limit) };
    });
    return {
      total: r.total,
      summary: { all: r.resumo.todas, admins: r.resumo.administradores, activeAdmins: r.resumo.administradores_ativos, disabled: r.resumo.desativadas },
      accounts: (r.contas as any[]).map((c) => ({
        id: c.id, email: c.email ?? null, role: c.role, createdAt: c.created_at, lastSignInAt: c.last_sign_in_at ?? null,
        confirmed: c.confirmada !== false, disabled: c.desativada === true, playerName: c.jogador ?? null,
      })),
    };
  }

  async hiddenIds(): Promise<string[]> {
    return (await this.rpc<string[] | null>("admin_contas_ocultas", {}, async () => [])) ?? [];
  }

  async setRole(id: string, role: Role) {
    must(await this.db.from("profiles").update({ role }).eq("id", id), "papel da conta");
  }

  async create(o: { email: string; password: string }) {
    const { data, error } = await this.db.auth.admin.createUser({ email: o.email, password: o.password, email_confirm: true });
    if (error || !data.user) throw authError(error, "criar conta");
    return { id: data.user.id };
  }

  async setPassword(id: string, password: string) {
    const { error } = await this.db.auth.admin.updateUserById(id, { password });
    if (error) throw authError(error, "trocar senha");
  }

  async setDisabled(id: string, disabled: boolean) {
    const { error } = await this.db.auth.admin.updateUserById(id, { ban_duration: disabled ? FOREVER : "none" });
    if (error) throw authError(error, disabled ? "desativar conta" : "reativar conta");
  }
}

/** Traduz os erros previstos do Supabase Auth; o resto continua sendo erro interno. */
function authError(e: { code?: string; message?: string } | null, what: string): AppError {
  switch (e?.code) {
    case "email_exists": case "user_already_exists": return new AppError("VALIDATION", "Já existe uma conta com este e-mail.");
    case "validation_failed": case "email_address_invalid": return new AppError("VALIDATION", "Este e-mail não é aceito pelo serviço de login.");
    case "weak_password": return new AppError("VALIDATION", "O serviço de login recusou esta senha por ser fraca. Use “Gerar senha” ou escolha uma mais longa.");
    case "user_not_found": return new AppError("NOT_FOUND", "Esta conta não existe mais.");
    default: return new AppError("INTERNAL", `${what}: ${e?.message ?? "sem resposta do serviço de login"}`);
  }
}
