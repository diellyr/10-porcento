import { NextResponse } from "next/server";
import { handle } from "@/server/http-api";
import { gameRepo } from "@/server/game/service";
import { ttsConfigured } from "@/server/game/integrations";
import { playerOrNull, supabaseConfigured } from "@/server/game/session";
import { DEV_FIXTURES_ENABLED } from "@/server/dev/fixtures";
import { observabilityAccess } from "@/server/observability";

export async function GET(req: Request) {
  return handle(req, { rate: { bucket: "game-me", limit: 120 } }, async () => {
    const u = await playerOrNull();
    const supabase = supabaseConfigured() || DEV_FIXTURES_ENABLED();
    const perfil = async () => { try { return u && supabase ? await gameRepo().getProfile(u.id) : null; } catch { return null; /* perfil ainda não criado ou tabela ausente */ } };
    const [p, tts, acesso] = await Promise.all([perfil(), ttsConfigured(), u ? observabilityAccess() : "sem-sessao"]);
    // Só decide se o atalho aparece; a página /observabilidade confere de novo (com `mfa`, ela pede o segundo fator).
    const observabilidade = acesso === "sim" || acesso === "mfa";
    const res = NextResponse.json({ logado: !!u, email: u?.email ?? null, nome: p?.display_name ?? null, avatar: p?.avatar ?? null, supabase, tts, observabilidade });
    res.headers.set("Cache-Control", "no-store");
    return res;
  });
}
