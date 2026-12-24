"use client";
import { useEffect, useState } from "react";
import { AccountDialog, accountError, type AccountTask } from "@/components/admin/account-dialog";
import { AdminTitle } from "@/components/admin/ui";
import { Button, Card, Notice, Skeleton } from "@/components/ui/primitives";
import { adminFetch } from "@/lib/admin-fetch";
import { formatDateTime, formatNumber } from "@/lib/format";
import { useAdminData } from "@/lib/use-admin";
import type { AccountFilter, AccountRow } from "@/server/core/interfaces";

type U = Pick<AccountRow, "id" | "email" | "role" | "createdAt" | "disabled"> & Partial<AccountRow>;
interface Data { users: U[]; total: number; page: number; pageSize: number; summary: { all: number; admins: number; disabled: number }; manage?: true }

const badge = "rounded-full px-2.5 py-1 text-xs font-medium";

export default function Page() {
  const [text, setText] = useState(""), [search, setSearch] = useState("");
  const [filter, setFilter] = useState<AccountFilter>("todas"), [page, setPage] = useState(1);
  useEffect(() => { const t = setTimeout(() => { setSearch(text.trim()); setPage(1); }, 300); return () => clearTimeout(t); }, [text]);
  const { data, error, loading, reload } = useAdminData<Data>(`/api/admin/users?${new URLSearchParams({ busca: search, situacao: filter, pagina: String(page) })}`);
  const [task, setTask] = useState<AccountTask | null>(null);
  const [msg, setMsg] = useState<string | null>(null);

  const act = async (question: string, url: string, body: unknown) => {
    if (!confirm(question)) return;
    try { await adminFetch(url, { method: "PATCH", body }); setMsg(null); reload(); } catch (e) { setMsg(accountError(e)); }
  };
  const name = (u: U) => u.email ?? u.id;
  const setRole = (u: U) => act(`Alterar ${name(u)} para ${u.role === "admin" ? "usuário comum" : "administrador"}?`, "/api/admin/users", { id: u.id, role: u.role === "admin" ? "user" : "admin" });
  const setDisabled = (u: U) => act(
    u.disabled ? `Reativar ${name(u)}? A pessoa volta a entrar com a senha que já tinha.` : `Desativar ${name(u)}? A pessoa sai de todos os aparelhos e não consegue mais entrar. Nada é apagado e você pode reativar quando quiser.`,
    `/api/admin/users/${u.id}`, { disabled: !u.disabled });

  const filters: Array<[AccountFilter, string, number | undefined]> = [
    ["todas", "Todas", data?.summary.all], ["ativas", "Ativas", data ? data.summary.all - data.summary.disabled : undefined],
    ["desativadas", "Desativadas", data?.summary.disabled], ["administradores", "Administradores", data?.summary.admins],
  ];
  const last = data ? Math.max(1, Math.ceil(data.total / data.pageSize)) : 1;

  return (
    <>
      <AdminTitle title="Usuários">
        {data?.manage && (<><Button variant="secondary" onClick={() => setTask({ kind: "own" })}>Trocar a minha senha</Button><Button onClick={() => setTask({ kind: "create" })}>Criar usuário</Button></>)}
      </AdminTitle>
      {(error || msg) && <div className="mb-4"><Notice tone="bad">{error?.message ?? msg}</Notice></div>}
      <div className="mb-4 flex flex-wrap items-center gap-2">
        <input type="search" aria-label="Buscar por e-mail" placeholder={data?.manage ? "E-mail ou nome de jogador" : "Buscar por e-mail"} value={text} onChange={(e) => setText(e.target.value)} className="h-10 w-full rounded-lg border border-line bg-surface px-3 text-sm sm:w-72" />
        <div role="group" aria-label="Situação da conta" className="flex flex-wrap gap-1">
          {filters.map(([k, label, n]) => <button key={k} type="button" aria-pressed={filter === k} onClick={() => { setFilter(k); setPage(1); }} className={`min-h-10 rounded-lg px-3 text-sm font-medium ${filter === k ? "bg-primary-50 text-primary" : "text-ink-2 hover:bg-surface-2"}`}>{label}{n !== undefined && <span className="tabular ml-1.5 text-xs text-ink-3">{formatNumber(n)}</span>}</button>)}
        </div>
      </div>
      {loading && !data && <Skeleton className="h-48" />}
      {data && (
        <Card>
          <ul aria-label="Contas" className="divide-y divide-line">
          {data.users.map((u) => (
            <li key={u.id} className="flex flex-wrap items-center justify-between gap-x-6 gap-y-3 px-5 py-3">
              <div className="min-w-0">
                <p className="flex flex-wrap items-center gap-2"><span className={`break-all font-medium ${u.disabled ? "text-ink-3" : ""}`}>{name(u)}</span>
                  <span className={`${badge} ${u.role === "admin" ? "bg-primary-50 text-primary" : "bg-surface-2 text-ink-2"}`}>{u.role === "admin" ? "Administrador" : "Usuário"}</span>
                  {u.disabled && <span className={`${badge} bg-bad-bg text-bad`}>Desativada</span>}
                  {u.confirmed === false && <span className={`${badge} bg-warn-bg text-warn`}>E-mail não confirmado</span>}
                </p>
                <p className="mt-1 text-xs text-ink-3">Criado em {formatDateTime(u.createdAt)}{data.manage && ` · ${u.lastSignInAt ? `Último acesso em ${formatDateTime(u.lastSignInAt)}` : "Nunca entrou"}`}{u.playerName && ` · Jogador: ${u.playerName}`}</p>
              </div>
              <div className="flex w-full flex-wrap items-center gap-2 *:flex-1 sm:w-auto sm:*:flex-none">
                <Button variant="secondary" onClick={() => void setRole(u)}>{u.role === "admin" ? "Remover admin" : "Tornar admin"}</Button>
                {data.manage && (<>
                  <Button variant="secondary" onClick={() => setTask({ kind: "password", id: u.id, email: u.email })}>Trocar senha</Button>
                  <Button variant="secondary" className={u.disabled ? "" : "text-bad!"} onClick={() => void setDisabled(u)}>{u.disabled ? "Reativar" : "Desativar"}</Button>
                </>)}
              </div>
            </li>
          ))}
          </ul>
          {!data.users.length && <p className="p-6 text-center text-ink-3">{search || filter !== "todas" ? "Nenhuma conta com esse filtro." : "Nenhum usuário."}</p>}
        </Card>
      )}
      {data && last > 1 && (
        <nav aria-label="Páginas" className="mt-4 flex items-center justify-center gap-3 text-sm text-ink-2">
          <Button variant="secondary" disabled={page <= 1} onClick={() => setPage(page - 1)}>Anterior</Button>
          <span className="tabular">Página {page} de {last}</span>
          <Button variant="secondary" disabled={page >= last} onClick={() => setPage(page + 1)}>Próxima</Button>
        </nav>
      )}
      <p className="mt-4 max-w-2xl text-sm text-ink-3">{data?.manage
        ? "Desativar impede a entrada sem apagar nada. Toda ação daqui fica registrada na auditoria, sem as senhas. A sua conta não aparece nesta lista nem para os outros administradores."
        : "Toda conta nova nasce como usuário comum; a promoção a administrador é feita aqui e fica registrada na auditoria. O último administrador não pode ser removido."}</p>
      {task && <AccountDialog task={task} onDone={reload} onClose={() => setTask(null)} />}
    </>
  );
}
