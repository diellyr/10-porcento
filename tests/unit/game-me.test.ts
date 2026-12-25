import { beforeEach, describe, expect, it, vi } from "vitest";

const conta = vi.hoisted(() => ({ usuario: null as { id: string; email: string } | null, acesso: vi.fn(), perfil: vi.fn() }));
vi.mock("@/server/game/session", () => ({ playerOrNull: async () => conta.usuario, supabaseConfigured: () => true }));
vi.mock("@/server/game/service", () => ({ gameRepo: () => ({ getProfile: conta.perfil }) }));
vi.mock("@/server/game/integrations", () => ({ ttsConfigured: async () => false }));
vi.mock("@/server/observability", () => ({ observabilityAccess: conta.acesso }));
import { GET } from "@/app/api/game/me/route";

const eu = async () => { const r = await GET(new Request("http://localhost/api/game/me")); expect(r.headers.get("cache-control")).toBe("no-store"); return r.json(); };

describe("conta informada ao jogo: atalho da observabilidade", () => {
  beforeEach(() => { conta.usuario = { id: "u1", email: "conta@x.test" }; conta.acesso.mockReset(); conta.perfil.mockReset().mockResolvedValue({ display_name: "Marina", avatar: "av2" }); });

  it.each([["sim", true], ["mfa", true], ["nao", false], ["sem-sessao", false]])("acesso %s → atalho %s", async (acesso, esperado) => {
    conta.acesso.mockResolvedValue(acesso);
    expect(await eu()).toMatchObject({ logado: true, nome: "Marina", avatar: "av2", observabilidade: esperado });
  });

  it("sem sessão não mostra o atalho nem consulta o banco", async () => {
    conta.usuario = null;
    expect(await eu()).toMatchObject({ logado: false, nome: null, observabilidade: false });
    expect(conta.acesso).not.toHaveBeenCalled(); expect(conta.perfil).not.toHaveBeenCalled();
  });

  it("perfil indisponível não derruba a resposta nem tira o atalho", async () => {
    conta.acesso.mockResolvedValue("sim"); conta.perfil.mockRejectedValue(new Error("tabela ausente"));
    expect(await eu()).toMatchObject({ logado: true, nome: null, avatar: null, observabilidade: true });
  });
});
