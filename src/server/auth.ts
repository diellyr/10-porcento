import { createServerClient } from "@supabase/ssr";
import { cookies } from "next/headers";
import { AppError } from "./core/errors";
import { container } from "./container";
import { DEV_FIXTURES_ENABLED } from "./dev/fixtures";
import { devSessionUser } from "./dev/session";
import { decideMfa, mfaRequired, type MfaDecision } from "./mfa";

/** `superadmin`: conta técnica que administra as outras e não aparece para ninguém. `mfa`: tem verificação em duas etapas ligada. */
export interface SessionUser { id: string; email: string | null; superadmin?: boolean; mfa?: boolean }

export function supabaseEnv() {
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
  const key = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;
  if (!url || !key) throw new AppError("INTERNAL", "NEXT_PUBLIC_SUPABASE_URL / NEXT_PUBLIC_SUPABASE_ANON_KEY não configuradas");
  return { url, key };
}

/** Cliente com a sessão de quem está acessando (chave pública + cookies): o banco aplica as permissões DESTA pessoa. */
export async function sessionClient() {
  const { url, key } = supabaseEnv();
  const store = await cookies();
  return createServerClient(url, key, { cookies: { getAll: () => store.getAll(), setAll: () => { /* leitura apenas; o middleware renova a sessão */ } } });
}

/** Estado do segundo fator da sessão atual (ok / precisa verificar / precisa cadastrar). */
export async function getMfaDecision(): Promise<MfaDecision> {
  if (DEV_FIXTURES_ENABLED() || !mfaRequired()) return "ok";
  const sb = await sessionClient();
  const { data } = await sb.auth.mfa.getAuthenticatorAssuranceLevel();
  return decideMfa({ required: true, currentLevel: data?.currentLevel ?? null, nextLevel: data?.nextLevel ?? null });
}

/**
 * Usuário autenticado via cookie de sessão, VALIDADO no servidor do Supabase Auth (getUser, nunca getSession).
 * Conta desativada (banida no Auth) ou com a senha trocada pelo administrador deixa de ter sessão aqui na hora.
 */
export async function getSessionUser(): Promise<SessionUser | null> {
  if (DEV_FIXTURES_ENABLED()) return devSessionUser(); // somente modo dev com fixtures
  const { data } = await (await sessionClient()).auth.getUser();
  return data.user ? { id: data.user.id, email: data.user.email ?? null, mfa: !!data.user.factors?.some((f) => f.status === "verified") } : null;
}

/**
 * O papel vem SEMPRE do banco (profiles.role), nunca do token ou do cliente.
 * O superadmin sai daqui SEM e-mail: tudo o que ele faz é registrado pelo id, e o e-mail nunca chega a telas de outras contas.
 */
export async function requireAdmin(): Promise<SessionUser> {
  const user = await getSessionUser();
  if (!user) throw new AppError("UNAUTHENTICATED", "sem sessão", 401);
  const account = await container().accounts.get(user.id);
  if (account?.role !== "admin" || account.disabled) throw new AppError("FORBIDDEN", `usuário ${user.id} não é admin`, 403);
  const mfa = await getMfaDecision();
  if (mfa !== "ok") throw new AppError("MFA_REQUIRED", `administrador ${user.id} sem sessão AAL2 (${mfa})`, 403);
  return account.superadmin ? { id: user.id, email: null, superadmin: true } : user;
}

/** Para qualquer outro administrador a resposta é a mesma de um endereço que não existe. */
export async function requireSuperadmin(): Promise<SessionUser> {
  const actor = await requireAdmin();
  if (!actor.superadmin) throw new AppError("NOT_FOUND", "endereço inexistente", 404);
  return actor;
}

export async function isAdminSession(): Promise<boolean> {
  try { await requireAdmin(); return true; } catch { return false; }
}
