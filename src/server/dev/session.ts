import { cookies } from "next/headers";
import type { SessionUser } from "../auth";
import { DEV_IDS } from "./memory";

/** Cookie que escolhe a conta no modo de desenvolvimento com fixtures: `admin` (padrão), `ti`, `dono`, `comum` ou `ninguem`. */
export const DEV_ACCOUNT_COOKIE = "bf-dev-conta";
const EMAIL = { admin: "dev@local", ti: "suporte@local", dono: "dono@exemplo.com", comum: "marina@exemplo.com" } as const;

/** Só é chamado com DEV_FIXTURES_ENABLED() (nunca em produção). Fora de uma requisição (testes) vale o administrador. */
export async function devAccount(): Promise<keyof typeof EMAIL | null> {
  let v: string | undefined;
  try { v = (await cookies()).get(DEV_ACCOUNT_COOKIE)?.value; } catch { /* fora de uma requisição */ }
  if (v === "ninguem") return null;
  return v === "ti" || v === "dono" || v === "comum" ? v : "admin";
}

export async function devSessionUser(): Promise<SessionUser | null> {
  const a = await devAccount();
  return a && { id: DEV_IDS[a], email: EMAIL[a] };
}
