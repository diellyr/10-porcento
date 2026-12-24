import { NextResponse } from "next/server";
import { z } from "zod";
import { handle } from "@/server/http-api";
import { observabilitySummary } from "@/server/observability";

const DAYS = { "24h": 1, "7d": 7, "30d": 30, "90d": 90 } as const;
const Query = z.object({
  periodo: z.enum(["24h", "7d", "30d", "90d"]).default("7d"),
  fuso: z.string().max(60).regex(/^[\w+\-/]+$/).catch("America/Sao_Paulo"),
});

/** Resumo de acessos do site. Só as contas autorizadas no banco recebem dados; para as outras, 404. */
export async function GET(req: Request) {
  return handle(req, { rate: { bucket: "observabilidade", limit: 60 } }, async () => {
    const { periodo, fuso } = Query.parse(Object.fromEntries(new URL(req.url).searchParams));
    const to = new Date(), from = new Date(to.getTime() - DAYS[periodo] * 86_400_000);
    const res = NextResponse.json(await observabilitySummary({ from, to, tz: fuso }));
    res.headers.set("Cache-Control", "no-store");
    return res;
  });
}
