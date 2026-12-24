import { beforeAll, describe, expect, it } from "vitest";
import type { PGlite } from "@electric-sql/pglite";
import { createDb, migrate } from "./harness";

let db: PGlite;
const q = async <T = any>(sql: string, params: any[] = []) => (await db.query<T>(sql, params)).rows;
/** Executa como um papel do Supabase, com a sessão (e o nível de verificação) de uma pessoa. */
async function como<T>(role: string, uid: string | null, fn: () => Promise<T>, aal = "aal1") {
  await db.exec(`set role ${role}; select set_config('request.jwt.claim.sub', '${uid ?? ""}', false), set_config('request.jwt.claims', '${uid ? JSON.stringify({ sub: uid, aal }) : ""}', false);`);
  try { return await fn(); } finally { await db.exec(`reset role; select set_config('request.jwt.claim.sub', '', false), set_config('request.jwt.claims', '', false);`); }
}
const ID = (n: number) => `00000000-0000-4000-8000-00000000000${n}`;
const TI = ID(1), DONO = ID(2), CHEFE = ID(3), CHEFE2 = ID(4), JOAO = ID(5);
const banir = (id: string, sim: boolean) => q(`update auth.users set banned_until = ${sim ? "now() + interval '100 years'" : "null"} where id = $1`, [id]);

beforeAll(async () => {
  db = await createDb(); await migrate(db);
  await db.exec(`insert into auth.users (id, email) values ('${TI}','Suporte@local'),('${DONO}','dono@x.test'),('${CHEFE}','chefe@x.test'),('${CHEFE2}','chefe2@x.test'),('${JOAO}','joao@x.test');
    update profiles set created_at = '2026-01-01'::timestamptz + right(id::text, 1)::int * interval '1 day';
    update profiles set role = 'admin' where id in ('${CHEFE}','${CHEFE2}');
    insert into game_profiles (user_id, display_name) values ('${JOAO}', 'João Jogador');
    insert into admin_audit_log (actor_id, actor_email, action, target_type, target_id) values
      ('${TI}','suporte@local','por-ti','user','${JOAO}'), ('${CHEFE}','chefe@x.test','sobre-ti','user','${TI}'), ('${CHEFE}','chefe@x.test','comum','user','${JOAO}'), (null,null,'automatica','cache',null);`);
  await q(`select private.definir_superadmin(' suporte@LOCAL ')`); // aceita maiúsculas e espaços
  await q(`select private.definir_observabilidade('dono@x.test')`); await q(`select private.definir_observabilidade(' suporte@LOCAL ')`);
});

describe("superadmin invisível (migration 0012)", () => {
  it("vira administrador e só ele mesmo lê o próprio perfil", async () => {
    expect((await q(`select role from profiles where id = $1`, [TI]))[0].role).toBe("admin");
    const ids = async (u: string) => (await como("authenticated", u, () => q<{ id: string }>(`select id from profiles`))).map((r) => r.id).sort();
    expect(await ids(CHEFE)).toEqual([DONO, CHEFE, CHEFE2, JOAO]);
    expect(await ids(TI)).toEqual([TI, DONO, CHEFE, CHEFE2, JOAO]);
    expect(await ids(JOAO)).toEqual([JOAO]);
  });
  it("some da auditoria e das importações lidas por outros administradores", async () => {
    const acoes = (await como("authenticated", CHEFE, () => q(`select action from admin_audit_log order by id`))).map((r) => r.action);
    expect(acoes).toEqual(["comum", "automatica"]);
  });
  it("não está na listagem do servidor, nem na busca por ele, e não conta nos totais", async () => {
    const lista = async (...a: unknown[]) => (await como("service_role", null, () => q(`select admin_listar_contas($1,$2,$3,$4) r`, [a[0] ?? null, a[1] ?? "todas", a[2] ?? 50, a[3] ?? 0])))[0].r;
    const r = await lista();
    expect(r).toMatchObject({ total: 4, resumo: { todas: 4, administradores: 2, administradores_ativos: 2, desativadas: 0 } });
    expect(r.contas.map((c: any) => c.id)).toEqual([JOAO, CHEFE2, CHEFE, DONO]); // mais novas primeiro
    expect(r.contas[0]).toMatchObject({ email: "joao@x.test", jogador: "João Jogador", desativada: false, confirmada: false });
    expect((await lista("suporte")).total).toBe(0);
    expect((await lista("JOÃO JOG")).total).toBe(1);
    expect((await lista("100%")).total).toBe(0);          // % não é curinga
    expect((await lista(null, "administradores")).total).toBe(2);
    expect((await lista(null, "todas", 1, 1)).contas.map((c: any) => c.id)).toEqual([CHEFE2]);
  });
  it("ninguém chama as funções do servidor nem concede o acesso pela API; a tabela de permissões não é legível", async () => {
    for (const papel of [["anon", null], ["authenticated", CHEFE], ["authenticated", TI]] as const) {
      for (const sql of [`select admin_conta('${TI}')`, `select admin_contas_ocultas()`, `select admin_listar_contas()`, `select * from private.acessos`,
        `select private.definir_superadmin('joao@x.test')`, `select private.definir_observabilidade('joao@x.test')`]) {
        await expect(como(papel[0], papel[1], () => q(sql)), `${papel[0]}: ${sql}`).rejects.toThrow(/permission denied/);
      }
    }
    await expect(como("service_role", null, () => q(`select private.definir_superadmin('joao@x.test')`))).rejects.toThrow(/permission denied/); // nem o site consegue
  });
  it("conceder a quem não existe explica o que fazer; retirar o acesso devolve a conta às listas", async () => {
    await expect(q(`select private.definir_superadmin('ninguem@local')`)).rejects.toThrow(/não existe/);
    await q(`insert into data_sources (name, slug, provider, category, source_type, base_url, adapter_key) values ('F','f-contas','P','fiscal','REST_API','https://example.test','x')`);
    await db.exec("begin");
    await q(`select private.definir_superadmin('suporte@local', false)`);
    expect((await q(`select admin_listar_contas() r`))[0].r.total).toBe(5);
    await db.exec("rollback");
  });
});

describe("conta desativada (migration 0012)", () => {
  it("administrador desativado perde o acesso na hora, mesmo com a sessão aberta", async () => {
    const fontes = () => como("authenticated", CHEFE2, () => q(`select id from profiles`));
    expect((await fontes()).length).toBeGreaterThan(1);
    await banir(CHEFE2, true);
    expect(await fontes()).toHaveLength(1); // só o próprio
    expect((await q(`select admin_conta($1) r`, [CHEFE2]))[0].r).toMatchObject({ desativada: true, role: "admin", superadmin: false });
    expect((await q(`select admin_listar_contas(null,'desativadas') r`))[0].r).toMatchObject({ total: 1, resumo: { administradores: 2, administradores_ativos: 1, desativadas: 1 } });
    await banir(CHEFE2, false);
    expect((await fontes()).length).toBeGreaterThan(1);
  });
  it("prazo de desativação já vencido não conta como desativada; conta inexistente é nula", async () => {
    await q(`update auth.users set banned_until = now() - interval '1 day' where id = $1`, [CHEFE2]);
    expect((await q(`select admin_conta($1) r`, [CHEFE2]))[0].r.desativada).toBe(false);
    await banir(CHEFE2, false);
    expect((await q(`select admin_conta($1) r`, [ID(9)]))[0].r).toBeNull();
  });
});

describe("observabilidade para as contas autorizadas (migration 0013)", () => {
  const colunas = "event, visitor_id, session_id, path, device, browser, tz, screen_w, target, value, referrer";
  const gravar = (event: string, o: { v?: string; s?: string; path?: string; target?: string; value?: number; ref?: string } = {}) =>
    q(`insert into analytics_events (${colunas}) values ($1,$2,$3,$4,'mobile','Chrome','America/Sao_Paulo',390,$5,$6,$7)`, [event, o.v ?? "visitante-1", o.s ?? "sessao-0001", o.path ?? "/", o.target ?? null, o.value ?? null, o.ref ?? null]);
  const resumo = (uid: string | null, aal = "aal1", papel = "authenticated", tz = "America/Sao_Paulo") =>
    como(papel, uid, async () => (await q(`select analytics_summary(now() - interval '7 days', now() + interval '1 minute', $1) r`, [tz]))[0].r, aal);

  it("o visitante grava, mas não escolhe data nem código e não lê, altera ou apaga nada", async () => {
    await como("anon", null, async () => {
      await gravar("pageview", { ref: "instagram.com" });
      await gravar("section", { target: "topo" }); await gravar("section", { target: "topo" });
      await gravar("click", { target: "cta" }); await gravar("etapa", { target: "jogo", path: "/jogo" }); await gravar("form_submit", { target: "partida", path: "/jogo" });
      await gravar("leave", { value: 90_000 }); await gravar("ping");
      await gravar("pageview", { v: "visitante-2", s: "sessao-0002" }); // só abriu e saiu: rejeição
      await expect(q(`insert into analytics_events (event, visitor_id, session_id, created_at) values ('pageview','visitante-1','sessao-0001','2020-01-01')`)).rejects.toThrow(/permission denied/);
      await expect(gravar("qualquer")).rejects.toThrow(/check constraint/);
      await expect(gravar("pageview", { v: "x" })).rejects.toThrow();
      for (const sql of ["select * from analytics_events", "update analytics_events set path = '/x'", "delete from analytics_events", "select analytics_summary(now(), now())", "select observabilidade_acesso()"])
        await expect(q(sql), sql).rejects.toThrow(/permission denied/);
    });
  });
  it("só as contas autorizadas leem, e nenhuma grava; ser administrador não basta", async () => {
    for (const u of [CHEFE, JOAO]) {
      expect(await como("authenticated", u, () => q(`select id from analytics_events`)), u).toEqual([]);
      await expect(resumo(u), u).rejects.toThrow(/not allowed/);
      expect((await como("authenticated", u, () => q(`select observabilidade_acesso() r`)))[0].r).toBe("nao");
    }
    for (const u of [DONO, TI]) {
      expect((await como("authenticated", u, () => q(`select observabilidade_acesso() r`)))[0].r, u).toBe("sim");
      expect((await como("authenticated", u, () => q(`select id from analytics_events`))).length, u).toBe(9);
      expect((await resumo(u)).kpis.pageviews, u).toBe(2);
      await expect(como("authenticated", u, () => gravar("pageview")), u).rejects.toThrow(/permission denied/);
    }
  });
  it("o resumo conta visitantes, sessões, tempo, rejeição, conversão e etapas", async () => {
    const r = await resumo(DONO);
    expect(r.kpis).toMatchObject({ pageviews: 2, visitors: 2, sessions: 2, new_visitors: 2, cta_clicks: 1, form_submits: 1 });
    expect(Number(r.kpis.bounce_rate)).toBe(50); expect(Number(r.kpis.conversion)).toBe(50);
    expect(r.prev).toMatchObject({ pageviews: 0, visitors: 0, sessions: 0 });
    expect(r).toMatchObject({ bucket: "day", tz: "America/Sao_Paulo", live: 2, sections: [{ k: "topo", n: 1 }], clicks: [{ k: "cta", n: 1 }], devices: [{ k: "mobile", n: 2 }], pages: [{ k: "/", n: 2 }] });
    expect(r.steps).toEqual(expect.arrayContaining([{ k: "jogo", n: 1 }, { k: "partida", n: 1 }]));
    expect(r.referrers).toEqual(expect.arrayContaining([{ k: "Direto", n: 1 }, { k: "instagram.com", n: 1 }]));
    expect(r.timeline.at(-1)).toMatchObject({ pageviews: 2, visitors: 2 });
    expect(r.recent).toHaveLength(8); // o "estou aqui" (ping) não aparece
    expect((await resumo(DONO, "aal1", "authenticated", "Lugar/Nenhum")).tz).toBe("UTC");
    await expect(como("authenticated", DONO, () => q(`select analytics_summary(now(), now() - interval '1 day')`))).rejects.toThrow(/invalid period/);
  });
  it("com o segundo fator cadastrado, a sessão só com a senha não lê nada", async () => {
    await q(`insert into auth.mfa_factors (user_id, status) values ($1, 'unverified')`, [DONO]);
    expect((await resumo(DONO)).kpis.pageviews).toBe(2); // cadastro não concluído não tranca a pessoa para fora
    await q(`update auth.mfa_factors set status = 'verified'`);
    expect((await como("authenticated", DONO, () => q(`select observabilidade_acesso() r`)))[0].r).toBe("mfa");
    await expect(resumo(DONO)).rejects.toThrow(/not allowed/);
    expect(await como("authenticated", DONO, () => q(`select id from analytics_events`))).toEqual([]);
    expect((await resumo(DONO, "aal2")).kpis.pageviews).toBe(2);
    await q(`delete from auth.mfa_factors`);
  });
  it("conta desativada perde a leitura; a permissão é dada e retirada conta a conta, sem mexer nas outras", async () => {
    await banir(DONO, true); await expect(resumo(DONO)).rejects.toThrow(/not allowed/); await banir(DONO, false);
    const definir = async (email: string, conceder = true) => (await q(`select private.definir_observabilidade($1, $2) r`, [email, conceder]))[0].r;
    expect(await definir("joao@x.test")).toBe("veem a observabilidade: dono@x.test, joao@x.test, Suporte@local");
    for (const u of [DONO, TI, JOAO]) expect((await resumo(u)).kpis.pageviews, u).toBe(2);
    expect(await definir("joao@x.test", false)).toBe("veem a observabilidade: dono@x.test, Suporte@local");
    await expect(resumo(JOAO)).rejects.toThrow(/not allowed/);
    await q(`select private.definir_superadmin('suporte@local', false)`); // as duas permissões são independentes
    expect((await resumo(TI)).kpis.pageviews).toBe(2);
    await definir("suporte@local", false); await q(`select private.definir_superadmin('suporte@local')`);
    await expect(resumo(TI)).rejects.toThrow(/not allowed/);
    await definir("dono@x.test", false); expect(await definir("joao@x.test", false)).toBe("nenhuma conta vê a observabilidade");
    await definir("dono@x.test"); await definir("suporte@local");
    await expect(definir("ninguem@x.test")).rejects.toThrow(/não existe/);
  });
  it("o excedente de uma sessão em laço é descartado sem erro", async () => {
    await como("anon", null, async () => { for (let i = 0; i < 70; i++) await gravar("ping", { s: "sessao-laco" }); });
    expect((await q(`select count(*)::int n from analytics_events where session_id = 'sessao-laco'`))[0].n).toBe(60);
  });
  it("aplicar as duas migrations de novo não muda nada", async () => {
    const { readFileSync, readdirSync } = await import("node:fs");
    const antes = await q(`select (select count(*)::int from analytics_events) e, (select count(*)::int from private.acessos where observabilidade or superadmin) a, (select count(*)::int from pg_policies) p`);
    const novas = readdirSync("supabase/migrations").filter((f) => /_(contas_superadmin|observabilidade)\.sql$/.test(f)).sort();
    expect(novas).toHaveLength(2);
    for (const f of novas) await db.exec(readFileSync(`supabase/migrations/${f}`, "utf8"));
    expect(await q(`select (select count(*)::int from analytics_events) e, (select count(*)::int from private.acessos where observabilidade or superadmin) a, (select count(*)::int from pg_policies) p`)).toEqual(antes);
  });
});
