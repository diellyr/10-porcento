-- Brasil Fiscal :: 0012 — conta técnica (superadmin) e contas desativadas
--
-- • Superadmin: administra as contas (criar, trocar senha, desativar) e NÃO aparece para mais ninguém, nem para outros
--   administradores: some das listas, da auditoria e das importações. Nenhuma tela concede esse acesso; só SQL
--   (`private.definir_superadmin`).
-- • Conta desativada é a conta banida no Supabase Auth (`auth.users.banned_until`): fonte única, sem cópia do estado.
-- Só acrescenta: não apaga nada e pode ser executada de novo sem efeito colateral.

create schema if not exists private;   -- fora da API: o PostgREST publica apenas `public`

/* ───────── permissões individuais (além do papel user/admin) ───────── */
create table if not exists private.acessos (
  user_id         uuid primary key references auth.users(id) on delete cascade,
  superadmin      boolean not null default false,
  observabilidade boolean not null default false,        -- lê o painel de acessos ao site (0013)
  atualizado_em   timestamptz not null default now()
);
alter table private.acessos enable row level security;    -- sem políticas: só as funções abaixo leem
revoke all on private.acessos from public, anon, authenticated;
create unique index if not exists acessos_observabilidade_unica on private.acessos (observabilidade) where observabilidade; -- no máximo UMA conta

/* ───────── quem é administrador: conta desativada deixa de ser, na hora ───────── */
create or replace function public.is_admin()
returns boolean language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.profiles p join auth.users u on u.id = p.id
    where p.id = auth.uid() and p.role = 'admin' and (u.banned_until is null or u.banned_until <= now())
  )
$$;

/* ───────── invisibilidade ───────── */
create or replace function private.contas_ocultas()
returns uuid[] language sql stable security definer set search_path = '' as $$
  select coalesce(array_agg(a.user_id), '{}'::uuid[]) from private.acessos a where a.superadmin
$$;
revoke all on function private.contas_ocultas() from public, anon;
grant execute on function private.contas_ocultas() to authenticated, service_role;   -- usada dentro das políticas

-- Políticas RESTRITIVAS: valem por cima de qualquer outra política de leitura que exista hoje ou venha a existir.
do $$
begin
  if not exists (select 1 from pg_policies where schemaname = 'public' and tablename = 'profiles' and policyname = 'profiles_conta_oculta') then
    create policy profiles_conta_oculta on public.profiles as restrictive for select to authenticated
      using (id = (select auth.uid()) or id <> all ((select private.contas_ocultas())::uuid[]));
  end if;
  if not exists (select 1 from pg_policies where schemaname = 'public' and tablename = 'admin_audit_log' and policyname = 'audit_conta_oculta') then
    create policy audit_conta_oculta on public.admin_audit_log as restrictive for select to authenticated
      using ((actor_id is null or actor_id <> all ((select private.contas_ocultas())::uuid[]))
         and (target_id is null or target_id <> all ((select private.contas_ocultas())::text[])));
  end if;
  if not exists (select 1 from pg_policies where schemaname = 'public' and tablename = 'data_imports' and policyname = 'imports_conta_oculta') then
    create policy imports_conta_oculta on public.data_imports as restrictive for select to authenticated
      using (created_by is null or created_by <> all ((select private.contas_ocultas())::uuid[]));
  end if;
end $$;

/* ───────── funções do servidor (só service_role) ───────── */

-- Situação de uma conta, consultada a cada requisição administrativa.
create or replace function public.admin_conta(p_user uuid)
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object(
    'id', p.id, 'email', coalesce(u.email, p.email), 'role', p.role,
    'superadmin', coalesce(a.superadmin, false),
    'desativada', coalesce(u.banned_until > now(), false))
  from public.profiles p
  join auth.users u on u.id = p.id
  left join private.acessos a on a.user_id = p.id
  where p.id = p_user
$$;

create or replace function public.admin_contas_ocultas()
returns uuid[] language sql stable security definer set search_path = '' as $$ select private.contas_ocultas() $$;

-- Todas as contas do sistema, com busca, filtro e paginação. O superadmin nunca está aqui, nem quando é ele quem consulta.
create or replace function public.admin_listar_contas(p_busca text default null, p_situacao text default 'todas', p_limite int default 50, p_inicio int default 0)
returns jsonb language sql stable security definer set search_path = '' as $$
  with base as (
    select p.id, coalesce(u.email, p.email)::text as email, p.role::text as role, p.created_at,
           u.last_sign_in_at, u.email_confirmed_at is not null as confirmada,
           coalesce(u.banned_until > now(), false) as desativada,
           g.display_name as jogador
    from public.profiles p
    join auth.users u on u.id = p.id
    left join public.game_profiles g on g.user_id = p.id
    where p.id <> all ((select private.contas_ocultas())::uuid[])
  ), filtro as (
    select * from base b
    where (coalesce(btrim(p_busca), '') = '' or position(lower(btrim(p_busca)) in lower(coalesce(b.email, '') || ' ' || coalesce(b.jogador, ''))) > 0)
      and case p_situacao when 'ativas' then not b.desativada when 'desativadas' then b.desativada when 'administradores' then b.role = 'admin' else true end
  )
  select jsonb_build_object(
    'total', (select count(*) from filtro),
    'resumo', (select jsonb_build_object('todas', count(*), 'administradores', count(*) filter (where b.role = 'admin'),
                                         'administradores_ativos', count(*) filter (where b.role = 'admin' and not b.desativada),
                                         'desativadas', count(*) filter (where b.desativada)) from base b),
    'contas', coalesce((
      select jsonb_agg(to_jsonb(x) order by x.created_at desc, x.id)
      from (select * from filtro f order by f.created_at desc, f.id limit least(greatest(p_limite, 1), 200) offset greatest(p_inicio, 0)) x), '[]'::jsonb))
$$;

revoke all on function public.admin_conta(uuid), public.admin_contas_ocultas(), public.admin_listar_contas(text, text, int, int) from public, anon, authenticated;
grant execute on function public.admin_conta(uuid), public.admin_contas_ocultas(), public.admin_listar_contas(text, text, int, int) to service_role;

/* ───────── concessão: só por SQL (SQL Editor do Supabase) ───────── */
-- select private.definir_superadmin('email-da-conta');          -- concede
-- select private.definir_superadmin('email-da-conta', false);   -- retira (a conta volta a ser um administrador comum, visível)
create or replace function private.definir_superadmin(p_email text, p_conceder boolean default true)
returns text language plpgsql security definer set search_path = '' as $$
declare v_id uuid;
begin
  select u.id into v_id from auth.users u where lower(u.email) = lower(btrim(p_email)) order by u.created_at limit 1;
  if v_id is null then
    raise exception 'A conta % não existe. Crie-a primeiro em Authentication → Users e execute de novo.', p_email;
  end if;
  insert into private.acessos (user_id, superadmin) values (v_id, p_conceder)
    on conflict (user_id) do update set superadmin = excluded.superadmin, atualizado_em = now();
  insert into public.profiles (id, email, role) values (v_id, btrim(p_email), 'admin')
    on conflict (id) do update set role = 'admin';
  -- O histórico de importações mostra o e-mail de quem importou; o vínculo com a conta (`created_by`) fica guardado.
  update public.data_imports set created_by_email = case when p_conceder then null else btrim(p_email) end where created_by = v_id;
  return case when p_conceder then 'superadmin (não aparece para as outras contas)' else 'administrador comum (volta a aparecer nas listas)' end;
end $$;
revoke all on function private.definir_superadmin(text, boolean) from public, anon, authenticated, service_role;
