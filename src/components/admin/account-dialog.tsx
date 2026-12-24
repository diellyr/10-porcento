"use client";
import { useEffect, useRef, useState } from "react";
import { Button, Notice } from "@/components/ui/primitives";
import { adminFetch, AdminApiError } from "@/lib/admin-fetch";
import { gerarSenha } from "@/lib/senha";
import { supabaseBrowser } from "@/lib/supabase-browser";

/** `own` = o superadmin trocando a própria senha: a conta dele não está na lista e pode não ter um e-mail que receba mensagens. */
export type AccountTask = { kind: "create" } | { kind: "password"; id: string; email: string | null } | { kind: "own" };

const inp = "h-11 w-full rounded-lg border border-line bg-surface px-3 text-sm";
/** Mensagem útil para quem administra: o detalhe técnico das validações já vem em português do servidor. */
export const accountError = (e: unknown) => (e instanceof AdminApiError ? ((e.status === 400 || e.status === 404) && e.technical) || e.message : e instanceof Error ? e.message : String(e));

const TITLE = { create: "Criar usuário", password: "Trocar a senha", own: "Trocar a minha senha" };

export function AccountDialog({ task, onDone, onClose }: { task: AccountTask; onDone: () => void; onClose: () => void }) {
  const box = useRef<HTMLDialogElement>(null);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [admin, setAdmin] = useState(false);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [saved, setSaved] = useState<{ email: string | null; password: string } | null>(null);
  const [copied, setCopied] = useState(false);
  useEffect(() => { box.current?.showModal(); }, []);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true); setErr(null);
    try {
      let who: string | null = null;
      if (task.kind === "create") who = (await adminFetch<{ email: string }>("/api/admin/users", { method: "POST", body: { email, password, role: admin ? "admin" : "user" } })).email;
      else if (task.kind === "password") { await adminFetch(`/api/admin/users/${task.id}`, { method: "PATCH", body: { password } }); who = task.email; }
      else {
        const { error } = await supabaseBrowser().auth.updateUser({ password });
        if (error) throw new Error(error.code === "same_password" ? "A nova senha precisa ser diferente da atual." : "Não foi possível trocar a senha agora. Saia, entre de novo e tente outra vez.");
      }
      setSaved({ email: who, password }); onDone();
    } catch (e2) { setErr(accountError(e2)); }
    setBusy(false);
  };

  return (
    <dialog ref={box} onClose={onClose} aria-labelledby="conta-titulo" className="m-auto w-[min(28rem,calc(100vw-2rem))] rounded-2xl border border-line bg-surface p-5 text-ink shadow-xl backdrop:bg-black/40 sm:p-6">
      <h2 id="conta-titulo" className="text-xl font-semibold">{TITLE[task.kind]}</h2>
      {task.kind === "password" && <p className="mt-1 break-words text-sm text-ink-2">{task.email ?? task.id}</p>}
      {saved ? (
        <div className="mt-4 space-y-4">
          <Notice tone="ok">{task.kind === "create" ? "Conta criada: já pode entrar." : task.kind === "own" ? "Senha trocada. Use a nova a partir de agora." : "Senha trocada. As sessões abertas dessa conta foram encerradas."}</Notice>
          {task.kind !== "own" && (<>
            <dl className="space-y-1 rounded-lg bg-surface-2 p-3 text-sm">
              <div className="flex gap-2"><dt className="text-ink-3">E-mail</dt><dd className="min-w-0 break-words font-medium">{saved.email}</dd></div>
              <div className="flex gap-2"><dt className="text-ink-3">Senha</dt><dd className="min-w-0 break-all font-mono font-medium">{saved.password}</dd></div>
            </dl>
            <p className="text-sm text-ink-3">Esta senha só aparece agora. Envie-a à pessoa por um canal seguro.</p>
          </>)}
          <div className="flex flex-wrap justify-end gap-2">
            {task.kind !== "own" && <Button type="button" variant="secondary" onClick={() => void navigator.clipboard.writeText(`${saved.email}\n${saved.password}`).then(() => setCopied(true), () => setCopied(false))}>{copied ? "Copiado" : "Copiar"}</Button>}
            <Button type="button" onClick={() => box.current?.close()}>Concluir</Button>
          </div>
        </div>
      ) : (
        <form onSubmit={submit} className="mt-4 space-y-4">
          {task.kind === "create" && <label className="block text-sm"><span className="mb-1 block text-ink-2">E-mail</span><input className={inp} type="email" autoComplete="off" required value={email} onChange={(e) => setEmail(e.target.value)} /></label>}
          <div className="text-sm">
            <label htmlFor="conta-senha" className="mb-1 block text-ink-2">{task.kind === "create" ? "Senha inicial" : "Nova senha"}</label>
            <div className="flex gap-2">
              <input id="conta-senha" className={`${inp} font-mono`} type="text" autoComplete="off" autoCapitalize="none" spellCheck={false} required minLength={8} value={password} onChange={(e) => setPassword(e.target.value)} />
              <Button type="button" variant="secondary" className="shrink-0" onClick={() => setPassword(gerarSenha())}>Gerar senha</Button>
            </div>
            <p className="mt-1 text-xs text-ink-3">Mínimo de 8 caracteres.{task.kind === "password" && " A pessoa sai de todos os aparelhos e entra de novo com a nova senha."}</p>
          </div>
          {task.kind === "create" && <label className="flex items-start gap-2 text-sm"><input type="checkbox" className="mt-0.5 size-4" checked={admin} onChange={(e) => setAdmin(e.target.checked)} /><span>Administrador<span className="block text-xs text-ink-3">Acessa este painel. Sem marcar, é uma conta comum de jogador.</span></span></label>}
          {err && <Notice tone="bad">{err}</Notice>}
          <div className="flex flex-wrap justify-end gap-2">
            <Button type="button" variant="secondary" onClick={() => box.current?.close()}>Cancelar</Button>
            <Button type="submit" disabled={busy}>{busy ? "Salvando…" : task.kind === "create" ? "Criar conta" : "Trocar senha"}</Button>
          </div>
        </form>
      )}
    </dialog>
  );
}
