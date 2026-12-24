import { z } from "zod";
import { container } from "@/server/container";
import { adminHandle, assertSameOrigin, superadminHandle } from "@/server/http-api";

const PAGE_SIZE = 50;
const Query = z.object({
  busca: z.string().max(100).optional(),
  situacao: z.enum(["todas", "ativas", "desativadas", "administradores"]).default("todas"),
  pagina: z.coerce.number().int().min(1).max(100_000).default(1),
});
const role = z.enum(["user", "admin"]);

/** Contas do site. O superadmin (que nunca está na lista) recebe também a situação completa e `manage`, que libera as ações de baixo. */
export async function GET(req: Request) {
  return adminHandle(req, async (actor) => {
    const q = Query.parse(Object.fromEntries(new URL(req.url).searchParams));
    const { accounts, total, summary } = await container().accountAdmin.list({ search: q.busca, filter: q.situacao, limit: PAGE_SIZE, offset: (q.pagina - 1) * PAGE_SIZE });
    const page = { total, summary, page: q.pagina, pageSize: PAGE_SIZE };
    if (actor.superadmin) return { ...page, users: accounts, manage: true };
    return { ...page, users: accounts.map(({ id, email, role, createdAt, disabled }) => ({ id, email, role, createdAt, disabled })) };
  });
}

export async function PATCH(req: Request) {
  return adminHandle(req, async (actor) => {
    assertSameOrigin(req);
    const p = z.object({ id: z.string().uuid(), role }).parse(await req.json());
    await container().accountAdmin.setRole(actor, p.id, p.role);
    return { ok: true };
  }, 20);
}

export async function POST(req: Request) {
  return superadminHandle(req, async (actor) => {
    assertSameOrigin(req);
    return container().accountAdmin.create(actor, z.object({ email: z.string().max(254), password: z.string().max(200), role: role.default("user") }).parse(await req.json()));
  }, 20);
}
