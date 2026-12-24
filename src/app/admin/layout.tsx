import Link from "next/link";
import { redirect } from "next/navigation";
import type { Metadata } from "next";
import { AdminNav } from "@/components/admin/nav";
import { Wordmark } from "@/components/ui/brand";
import { Notice } from "@/components/ui/primitives";
import { DevBanner } from "@/components/dev-banner";
import { container } from "@/server/container";
import { getMfaDecision, getSessionUser } from "@/server/auth";
import { observabilityAccess } from "@/server/observability";

export const dynamic = "force-dynamic";
export const metadata: Metadata = { title: { default: "Administração", template: "%s · Admin Brasil Fiscal" }, robots: { index: false, follow: false } };

/** Controle de acesso no servidor: sessão válida E papel admin vindo do banco. */
export default async function AdminLayout({ children }: { children: React.ReactNode }) {
  const user = await getSessionUser().catch(() => null);
  if (!user) redirect("/login?next=/admin");
  const [account, access] = await Promise.all([Promise.resolve().then(() => container().accounts.get(user.id)).catch(() => "sem-resposta" as const), observabilityAccess()]);
  const observability = access === "sim" || access === "mfa";
  if (account === "sem-resposta" || account?.role !== "admin" || account.disabled) {
    return (
      <main className="grid min-h-dvh place-items-center px-4">
        <div className="max-w-md space-y-3">
          {account !== "sem-resposta" ? <Notice tone="bad"><strong>Acesso restrito.</strong> Sua conta ({user.email}) não tem permissão de administrador.</Notice>
            : process.env.SUPABASE_SERVICE_ROLE_KEY ? <Notice tone="warn"><strong>Não foi possível conferir a sua conta agora.</strong> O banco de dados não respondeu. Tente de novo em instantes.</Notice>
            : <Notice tone="warn"><strong>A administração ainda não foi configurada neste site.</strong> Falta cadastrar na Cloudflare as variáveis secretas (guia de implantação, passo 5.3). <a href="/api/health" className="font-semibold underline">Ver o que falta</a></Notice>}
          <p className="text-sm">
            {observability && <><Link href="/observabilidade" className="font-semibold text-primary hover:underline">Abrir a observabilidade</Link> · </>}
            <Link href="/login?next=/admin" className="font-semibold text-primary hover:underline">Entrar com outra conta</Link> · <Link href="/" className="text-primary hover:underline">Voltar ao site</Link>
          </p>
        </div>
      </main>
    );
  }
  if ((await getMfaDecision().catch(() => "enroll")) !== "ok") redirect("/login/mfa?next=/admin");
  return (
    <>
    <DevBanner />
    <div className="min-h-dvh bg-bg lg:grid lg:grid-cols-[240px_1fr]">
      <aside className="border-b border-line bg-surface lg:min-h-dvh lg:border-b-0 lg:border-r">
        <div className="flex items-center justify-between gap-3 px-4 py-3 lg:block lg:px-5 lg:py-5">
          <Wordmark />
          <p className="hidden truncate text-xs text-ink-3 lg:mt-3 lg:block">{user.email}</p>
        </div>
        <AdminNav observability={observability} />
      </aside>
      <main id="conteudo" className="min-w-0 p-4 sm:p-6 lg:p-8">{children}</main>
    </div>
    </>
  );
}
