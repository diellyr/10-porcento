-- Brasil Fiscal :: 0013 — observabilidade do site (skill "observabilidade"): eventos anônimos + resumo pronto para o painel
--
-- • Coleta sem cookies, sem IP e sem dados pessoais. O visitante só INSERE, e só nas colunas permitidas.
-- • Leitura só para as contas autorizadas uma a uma (`private.acessos.observabilidade`), decidida aqui no banco: ser administrador
--   ou superadmin não basta. O site lê com a sessão da própria pessoa, sem chave de servidor. Se a conta usa verificação em duas
--   etapas, a sessão precisa tê-la feito.
-- • Dois tetos protegem o banco (plano gratuito: 500 MB) de laços acidentais e de abuso.
-- Não apaga nenhum dado e pode ser executada de novo sem efeito colateral. Depende da 0012.

/* ───────── quem pode ler ───────── */
create or replace function private.tem_observabilidade()
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (
    select 1 from private.acessos a join auth.users u on u.id = a.user_id
    where a.user_id = (select auth.uid()) and a.observabilidade and (u.banned_until is null or u.banned_until <= now())
  )
$$;

-- Verdadeiro para quem não cadastrou o segundo fator ou já o confirmou nesta sessão (AAL2).
create or replace function private.segundo_fator_em_dia()
returns boolean language sql stable security definer set search_path = '' as $$
  select coalesce((select auth.jwt()) ->> 'aal', 'aal1') = 'aal2'
      or not exists (select 1 from auth.mfa_factors f where f.user_id = (select auth.uid()) and f.status = 'verified')
$$;

create or replace function private.pode_ver_observabilidade()
returns boolean language sql stable security definer set search_path = '' as $$
  select private.tem_observabilidade() and private.segundo_fator_em_dia()
$$;

-- Para a tela: 'sim', 'mfa' (falta confirmar o segundo fator) ou 'nao'.
create or replace function public.observabilidade_acesso()
returns text language sql stable security invoker set search_path = '' as $$
  select case when not private.tem_observabilidade() then 'nao' when private.segundo_fator_em_dia() then 'sim' else 'mfa' end
$$;

revoke all on function private.tem_observabilidade(), private.segundo_fator_em_dia(), private.pode_ver_observabilidade() from public, anon;
grant execute on function private.tem_observabilidade(), private.segundo_fator_em_dia(), private.pode_ver_observabilidade() to authenticated;
grant usage on schema private to authenticated;   -- o esquema não é publicado pela API; a tabela de permissões continua sem acesso
revoke all on function public.observabilidade_acesso() from public, anon;
grant execute on function public.observabilidade_acesso() to authenticated;

-- Concessão só por SQL, conta a conta. A resposta lista todas as contas que têm o acesso.
-- select private.definir_observabilidade('email-da-conta');          -- concede
-- select private.definir_observabilidade('email-da-conta', false);   -- retira
drop function if exists private.definir_observabilidade(text);        -- a da prévia, que passava o acesso de uma conta para outra
create or replace function private.definir_observabilidade(p_email text, p_conceder boolean default true)
returns text language plpgsql security definer set search_path = '' as $$
declare v_id uuid;
begin
  select u.id into v_id from auth.users u where lower(u.email) = lower(btrim(p_email)) order by u.created_at limit 1;
  if v_id is null then
    raise exception 'A conta % não existe. Crie-a primeiro em Authentication → Users e execute de novo.', p_email;
  end if;
  insert into private.acessos (user_id, observabilidade) values (v_id, p_conceder)
    on conflict (user_id) do update set observabilidade = excluded.observabilidade, atualizado_em = now();
  return coalesce((select 'veem a observabilidade: ' || string_agg(u.email, ', ' order by lower(u.email))
                   from private.acessos a join auth.users u on u.id = a.user_id where a.observabilidade), 'nenhuma conta vê a observabilidade');
end $$;
revoke all on function private.definir_observabilidade(text, boolean) from public, anon, authenticated, service_role;

/* ───────── eventos ───────── */
create table if not exists public.analytics_events (
  id           bigint generated always as identity primary key,
  created_at   timestamptz not null default now(),
  event        text not null check (event in ('pageview','section','click','form_submit','lang','theme','tab','leave','ping','etapa')),
  visitor_id   text not null check (char_length(visitor_id) between 8 and 64),
  session_id   text not null check (char_length(session_id) between 8 and 64),
  path         text check (char_length(path) <= 300),
  referrer     text check (char_length(referrer) <= 200),
  utm_source   text check (char_length(utm_source) <= 80),
  lang         text check (char_length(lang) <= 10),
  browser_lang text check (char_length(browser_lang) <= 20),
  theme        text check (theme in ('dark','light')),
  device       text check (device in ('desktop','mobile','tablet')),
  browser      text check (char_length(browser) <= 30),
  os           text check (char_length(os) <= 30),
  screen_w     int  check (screen_w between 0 and 10000),
  tz           text check (char_length(tz) <= 60),
  target       text check (char_length(target) <= 60),
  value        int  check (value between 0 and 86400000)
);
create index if not exists analytics_events_created_idx on public.analytics_events (created_at desc);
create index if not exists analytics_events_session_idx on public.analytics_events (session_id, created_at);
create index if not exists analytics_events_visitor_idx on public.analytics_events (visitor_id, created_at);
alter table public.analytics_events enable row level security;

-- O visitante não escolhe `id` nem `created_at` (não há como "voltar no tempo") e não lê nada de volta.
revoke all on public.analytics_events from anon, authenticated;
grant insert (event, visitor_id, session_id, path, referrer, utm_source, lang, browser_lang, theme, device, browser, os, screen_w, tz, target, value)
  on public.analytics_events to anon;
grant select on public.analytics_events to authenticated;   -- as linhas passam pela política abaixo
do $$
begin
  if not exists (select 1 from pg_policies where schemaname = 'public' and tablename = 'analytics_events' and policyname = 'analytics_visitante_registra') then
    create policy analytics_visitante_registra on public.analytics_events for insert to anon
      with check (char_length(visitor_id) >= 8 and char_length(session_id) >= 8);
  end if;
  drop policy if exists analytics_uma_conta_le on public.analytics_events;   -- nome da prévia
  if not exists (select 1 from pg_policies where schemaname = 'public' and tablename = 'analytics_events' and policyname = 'analytics_autorizadas_leem') then
    create policy analytics_autorizadas_leem on public.analytics_events for select to authenticated using ((select private.pode_ver_observabilidade()));
  end if;
end $$;

/* ───────── tetos: o excedente é descartado em silêncio ───────── */
create or replace function private.analytics_teto()
returns bigint language sql immutable set search_path = '' as $$ select 500000::bigint $$;   -- ~200 MB com os índices

create or replace function private.analytics_limitar()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if (select c.reltuples from pg_catalog.pg_class c where c.oid = 'public.analytics_events'::regclass) >= private.analytics_teto() then return null; end if;
  if (select count(*) from public.analytics_events e where e.session_id = new.session_id and e.created_at > now() - interval '1 minute') >= 60 then return null; end if;
  if (select count(*) from public.analytics_events e where e.created_at > now() - interval '1 minute') >= 900 then return null; end if;
  return new;
end $$;
revoke all on function private.analytics_limitar(), private.analytics_teto() from public, anon;
grant execute on function private.analytics_teto() to authenticated;
create or replace trigger analytics_events_limite before insert on public.analytics_events
  for each row execute function private.analytics_limitar();

/* ───────── indicadores de um período (security invoker: a RLS vale) ───────── */
-- `click` em 'cta…' = chamada principal do site; `form_submit` = conversão (aqui, partida começada).
create or replace function private.analytics_kpis(p_from timestamptz, p_to timestamptz)
returns jsonb language sql stable security invoker set search_path = '' as $$
  with ev as (
    select event, visitor_id, session_id, target, value from public.analytics_events where created_at >= p_from and created_at < p_to and event <> 'ping'
  ), s as (
    select session_id, min(visitor_id) visitor_id,
      count(*) filter (where event = 'pageview') pvs,
      count(*) filter (where event = 'section') secs,
      count(*) filter (where event in ('click','form_submit','tab','lang','theme','etapa')) inter,
      max(value) filter (where event = 'leave') dur,
      bool_or(event = 'form_submit') conv
    from ev group by session_id
  )
  select jsonb_build_object(
    'pageviews', (select count(*) from ev where event = 'pageview'),
    'visitors', (select count(distinct visitor_id) from s),
    'sessions', (select count(*) from s),
    'avg_duration_s', (select round(avg(dur) / 1000.0) from s where dur is not null),
    'bounce_rate', (select round(100.0 * count(*) filter (where pvs <= 1 and secs <= 1 and inter = 0) / nullif(count(*), 0), 1) from s),
    'cta_clicks', (select count(*) from ev where event = 'click' and target like 'cta%'),
    'form_submits', (select count(*) from ev where event = 'form_submit'),
    'conversion', (select round(100.0 * count(*) filter (where conv) / nullif(count(*), 0), 1) from s),
    'new_visitors', (select count(*) from (select distinct visitor_id from s) v
                     where not exists (select 1 from public.analytics_events e where e.visitor_id = v.visitor_id and e.created_at < p_from))
  )
$$;
revoke all on function private.analytics_kpis(timestamptz, timestamptz) from public, anon;
grant execute on function private.analytics_kpis(timestamptz, timestamptz) to authenticated;

/* ───────── tudo o que o painel desenha, numa chamada ───────── */
-- Período anterior de mesmo tamanho para as comparações; por hora (até 2 dias) ou por dia, no fuso de quem está olhando.
create or replace function public.analytics_summary(p_from timestamptz, p_to timestamptz, p_tz text default 'UTC')
returns jsonb language plpgsql stable security invoker set search_path = '' as $$
declare
  v_len interval := p_to - p_from;
  v_bucket text := case when p_to - p_from <= interval '2 days' then 'hour' else 'day' end;
  v_out jsonb;
begin
  if not (select private.pode_ver_observabilidade()) then
    raise exception 'not allowed' using errcode = '42501';
  end if;
  if p_from is null or p_to is null or p_to <= p_from or v_len > interval '400 days' then
    raise exception 'invalid period' using errcode = '22023';
  end if;
  begin
    perform now() at time zone coalesce(p_tz, '?');
  exception when invalid_parameter_value then p_tz := 'UTC';   -- fuso desconhecido
  end;

  with ev as materialized (
    select created_at, event, visitor_id, session_id, path, target from public.analytics_events
    where created_at >= p_from and created_at < p_to and event <> 'ping'
  ),
  -- uma linha por sessão: aparelho, navegador, tela e origem não mudam dentro dela
  s as materialized (
    select session_id, min(visitor_id) visitor_id, min(device) device, min(browser) browser, min(os) os, min(browser_lang) browser_lang, min(tz) tz, max(screen_w) screen_w,
           bool_or(event = 'pageview') com_pagina, min(nullif(utm_source, '')) utm, min(nullif(referrer, '')) origem
    from public.analytics_events where created_at >= p_from and created_at < p_to and event <> 'ping' group by session_id
  )
  select jsonb_build_object(
    'bucket', v_bucket,
    'tz', p_tz,
    'events', (select greatest(c.reltuples, 0)::bigint from pg_catalog.pg_class c where c.oid = 'public.analytics_events'::regclass),
    'events_max', private.analytics_teto(),
    'kpis', private.analytics_kpis(p_from, p_to),
    'prev', private.analytics_kpis(p_from - v_len, p_from),
    'timeline', (
      select coalesce(jsonb_agg(jsonb_build_object(
        't', to_char(g.b, 'YYYY-MM-DD"T"HH24:MI'), 'pageviews', coalesce(x.pv, 0), 'visitors', coalesce(x.vis, 0)) order by g.b), '[]'::jsonb)
      from generate_series(date_trunc(v_bucket, p_from at time zone p_tz),
                           date_trunc(v_bucket, (p_to - interval '1 second') at time zone p_tz),
                           ('1 ' || v_bucket)::interval) g(b)
      left join (
        select bb, sum(pv) pv, count(*) vis from (
          select date_trunc(v_bucket, created_at at time zone p_tz) bb, visitor_id, count(*) filter (where event = 'pageview') pv from ev group by 1, 2) y
        group by bb
      ) x on x.bb = g.b
    ),
    'heatmap', (
      select coalesce(jsonb_agg(jsonb_build_object('d', d, 'h', h, 'n', n)), '[]'::jsonb) from (
        select extract(isodow from created_at at time zone p_tz)::int d, extract(hour from created_at at time zone p_tz)::int h, count(*) n
        from ev where event = 'pageview' group by 1, 2) t
    ),
    'pages', (select coalesce(jsonb_agg(jsonb_build_object('k', k, 'n', n) order by n desc, k), '[]'::jsonb) from (
        select coalesce(path, '/') k, count(*) n from ev where event = 'pageview' group by 1 order by 2 desc, 1 limit 12) t),
    -- por visitante: uma campanha costuma levar várias sessões
    'steps', (select coalesce(jsonb_agg(jsonb_build_object('k', k, 'n', n)), '[]'::jsonb) from (
        select k, count(*) n from (select distinct target k, visitor_id from ev where event in ('etapa','form_submit') and target is not null) y group by 1) t),
    'devices', (select coalesce(jsonb_agg(jsonb_build_object('k', k, 'n', n) order by n desc), '[]'::jsonb) from (
        select coalesce(device, '?') k, count(*) n from s group by 1) t),
    'browsers', (select coalesce(jsonb_agg(jsonb_build_object('k', k, 'n', n) order by n desc), '[]'::jsonb) from (
        select coalesce(browser, 'Outro') k, count(*) n from s group by 1 order by 2 desc limit 8) t),
    'os', (select coalesce(jsonb_agg(jsonb_build_object('k', k, 'n', n) order by n desc), '[]'::jsonb) from (
        select coalesce(os, 'Outro') k, count(*) n from s group by 1 order by 2 desc limit 8) t),
    'browser_lang', (select coalesce(jsonb_agg(jsonb_build_object('k', k, 'n', n) order by n desc), '[]'::jsonb) from (
        select coalesce(nullif(browser_lang, ''), '?') k, count(*) n from s group by 1 order by 2 desc limit 8) t),
    'referrers', (select coalesce(jsonb_agg(jsonb_build_object('k', k, 'n', n) order by n desc), '[]'::jsonb) from (
        select coalesce(utm, origem, 'Direto') k, count(*) n from s where com_pagina group by 1 order by 2 desc limit 10) t),
    'regions', (select coalesce(jsonb_agg(jsonb_build_object('k', k, 'n', n) order by n desc), '[]'::jsonb) from (
        select coalesce(nullif(tz, ''), '?') k, count(distinct visitor_id) n from s group by 1 order by 2 desc limit 10) t),
    'screens', (select coalesce(jsonb_agg(jsonb_build_object('k', k, 'n', n) order by o), '[]'::jsonb) from (
        select case when screen_w < 480 then '< 480 px' when screen_w < 768 then '480–767 px' when screen_w < 1024 then '768–1023 px'
                    when screen_w < 1440 then '1024–1439 px' else '≥ 1440 px' end k, min(screen_w) o, count(*) n
        from s where screen_w > 0 group by 1) t),
    'sections', (select coalesce(jsonb_agg(jsonb_build_object('k', k, 'n', n)), '[]'::jsonb) from (
        select k, count(*) n from (select distinct target k, session_id from ev where event = 'section' and target is not null) y group by 1) t),
    'clicks', (select coalesce(jsonb_agg(jsonb_build_object('k', k, 'n', n) order by n desc), '[]'::jsonb) from (
        select target k, count(*) n from ev where event = 'click' and target is not null group by 1 order by 2 desc limit 12) t),
    'live', (select count(distinct session_id) from public.analytics_events where created_at > now() - interval '5 minutes'),
    'live_devices', (select coalesce(jsonb_agg(jsonb_build_object('k', k, 'n', n) order by n desc), '[]'::jsonb) from (
        select coalesce(device, '?') k, count(distinct session_id) n from public.analytics_events
        where created_at > now() - interval '5 minutes' group by 1) t),
    'recent', (select coalesce(jsonb_agg(jsonb_build_object('at', created_at, 'event', event, 'target', target, 'path', path, 'device', device,
                                                          'browser', browser, 'tz', tz) order by created_at desc, id desc), '[]'::jsonb)
               from (select * from public.analytics_events where event <> 'ping' order by created_at desc, id desc limit 25) t)
  ) into v_out;
  return v_out;
end $$;
revoke all on function public.analytics_summary(timestamptz, timestamptz, text) from public, anon;
grant execute on function public.analytics_summary(timestamptz, timestamptz, text) to authenticated;

-- Retenção (13 meses): feita pelo site, na rotina diária que já poda os logs (`purgeOld`).
