import { adminHandle, intParam } from "@/server/http-api";
import { container } from "@/server/container";

export async function GET(req: Request) {
  return adminHandle(req, async (actor) => {
    const { registry, accounts } = container();
    const limit = Math.min(intParam(new URL(req.url).searchParams, "limit") ?? 100, 200);
    return { entries: await registry.listAudit(limit, { hidden: await accounts.hiddenIds(), reveal: !!actor.superadmin }) };
  });
}
