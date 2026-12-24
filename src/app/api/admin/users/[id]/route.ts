import { z } from "zod";
import { container } from "@/server/container";
import { assertSameOrigin, superadminHandle } from "@/server/http-api";

const Body = z.union([z.object({ disabled: z.boolean() }).strict(), z.object({ password: z.string().max(200) }).strict()]);

/** Desativar/reativar a conta ou trocar a senha dela (só o superadmin; para os demais, este endereço não existe). */
export async function PATCH(req: Request, ctx: { params: Promise<{ id: string }> }) {
  return superadminHandle(req, async (actor) => {
    assertSameOrigin(req);
    const id = z.string().uuid().parse((await ctx.params).id);
    const body = Body.parse(await req.json());
    const { accountAdmin } = container();
    if ("disabled" in body) await accountAdmin.setDisabled(actor, id, body.disabled);
    else await accountAdmin.setPassword(actor, id, body.password);
    return { ok: true };
  }, 20);
}
