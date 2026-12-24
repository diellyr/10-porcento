import { getSessionUser, sessionClient } from "./auth";
import { AppError } from "./core/errors";
import { DEV_FIXTURES_ENABLED } from "./dev/fixtures";
import { devSummary } from "./dev/observability";
import { devAccount } from "./dev/session";
import type { ObservabilitySummary } from "@/lib/observability";

/** `mfa`: a conta é autorizada, mas tem verificação em duas etapas e ainda não a fez nesta sessão. */
export type ObservabilityAccess = "sim" | "mfa" | "nao" | "sem-sessao";

/** Só as contas autorizadas uma a uma veem a observabilidade; quem decide é o banco (migração 0013), com a sessão da própria pessoa. Qualquer falha nega. */
export async function observabilityAccess(): Promise<ObservabilityAccess> {
  if (DEV_FIXTURES_ENABLED()) { const a = await devAccount(); return a === null ? "sem-sessao" : a === "dono" || a === "ti" ? "sim" : "nao"; }
  try {
    if (!(await getSessionUser())) return "sem-sessao";
    const { data, error } = await (await sessionClient()).rpc("observabilidade_acesso");
    return !error && (data === "sim" || data === "mfa") ? data : "nao";
  } catch { return "sem-sessao"; }
}

export async function observabilitySummary(p: { from: Date; to: Date; tz: string }): Promise<ObservabilitySummary> {
  const access = await observabilityAccess();
  if (access === "sem-sessao") throw new AppError("UNAUTHENTICATED", "sem sessão", 401);
  if (access === "mfa") throw new AppError("MFA_REQUIRED", "falta o segundo fator nesta sessão", 403);
  if (access !== "sim") throw new AppError("NOT_FOUND", "endereço inexistente", 404); // para as outras contas, isto não existe
  if (DEV_FIXTURES_ENABLED()) return devSummary(p);
  const { data, error } = await (await sessionClient()).rpc("analytics_summary", { p_from: p.from.toISOString(), p_to: p.to.toISOString(), p_tz: p.tz });
  if (error) throw new AppError(error.code === "42501" ? "NOT_FOUND" : "INTERNAL", `analytics_summary: ${error.message}`);
  return data as ObservabilitySummary;
}
