import type { Metadata } from "next";
import Link from "next/link";
import { notFound, redirect } from "next/navigation";
import { DevBanner } from "@/components/dev-banner";
import { Panel } from "@/components/observability/panel";
import { Wordmark } from "@/components/ui/brand";
import { Notice } from "@/components/ui/primitives";
import { getSessionUser, isAdminSession } from "@/server/auth";
import { observabilityAccess } from "@/server/observability";

export const dynamic = "force-dynamic";
export const metadata: Metadata = { title: "Observabilidade", robots: { index: false, follow: false } };

/** Acessos ao site, para as contas autorizadas. Quem decide é o banco; para as demais contas esta página não existe. */
export default async function Page() {
  const access = await observabilityAccess();
  if (access === "sem-sessao") redirect("/login?next=/observabilidade");
  if (access === "mfa") redirect("/login/mfa?next=/observabilidade");
  if (access !== "sim") notFound();
  const link = "rounded-lg px-3 py-2 text-sm font-medium text-ink-2 hover:bg-surface-2";
  return (
    <>
      <DevBanner />
      <header className="border-b border-line bg-surface">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-2 px-4 py-3 sm:px-6">
          <Wordmark />
          <nav aria-label="Atalhos" className="flex flex-wrap gap-1">
            {(await isAdminSession()) && <Link href="/admin" className={link}>Administração</Link>}
            <Link href="/jogo" className={link}>Abrir o jogo</Link>
            <Link href="/" className={link}>Ver o site</Link>
          </nav>
        </div>
      </header>
      <main id="conteudo" className="mx-auto max-w-7xl p-4 sm:p-6">
        {!(await getSessionUser())?.mfa && (
          <div className="mb-5"><Notice>
            A senha ainda basta para abrir este painel. Com a verificação em duas etapas, só entra quem tem o seu celular.{" "}
            <Link href="/login/mfa?next=/observabilidade" className="font-semibold underline">Ligar agora</Link>
          </Notice></div>
        )}
        <Panel />
      </main>
    </>
  );
}
