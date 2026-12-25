# MEUS 10% — conectar ao Supabase (quando for a hora)

O jogo funciona **sem** Supabase (convidado: salva no aparelho). Para perfis, salvamento na conta e validação no servidor:

1. **Projeto Supabase** com as variáveis já usadas pelo Brasil Fiscal: `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY` (esta última só no servidor).
2. **Aplicar as migrations** em ordem (a nova é `supabase/migrations/20261008000011_game_meus10.sql`; ela depende das anteriores: usa `public.set_updated_at()` e `auth.users`). Com a CLI: `supabase link` + `supabase db push`. **Não altere o banco sem migration.**
3. Em **Authentication → Providers → Email**: habilite e-mail/senha. Se a confirmação de e-mail estiver ligada (padrão), o jogador confirma pelo link; em **URL Configuration** inclua `https://SEU-DOMINIO/entrar` em *Redirect URLs* (usado em confirmação e recuperação de senha).
4. Criou o perfil de jogador? Ele ganha `profiles.role = 'user'` (sem acesso ao `/admin`). Administradores continuam sendo promovidos por `scripts/grant-admin.mjs`.
5. (Opcional) **Storage**: a migration cria o bucket privado `game-audio` (cache da voz neural) quando o Storage existe.
6. (Opcional) voz neural e IA: `ELEVENLABS_API_KEY`, `TTS_VOICE_<PERSONAGEM>`, `ANTHROPIC_API_KEY` (ver `docs/ASSETS_PENDENTES.md`).
7. Rode `npm test` (inclui `tests/db/game.test.ts`, que aplica todas as migrations em um Postgres de teste).

Tabelas: `game_profiles`, `game_scenarios`, `game_saves`, `game_events`, `game_notebook_entries`, `game_achievements`, `game_reports`, `game_usage`. RLS ativo: o jogador **só lê o que é seu**; toda escrita passa pelo servidor com `service_role` (funções `game_create_save`, `game_commit_action`, `game_usage_take`).

## Estado da aplicação no projeto `ypqjrsgagicxmtlmxcll` (2026-12-25)

- As migrations 0001–0011 foram aplicadas no banco (nomes `bf_00NN_*` e `game_meus10_0011`); 19 tabelas em `public`, todas com RLS.
- Diferenças em relação aos arquivos: `purge_old_logs` (contém DELETE) **não** foi criada — a poda é feita pelo app; a 0011 ganhou dois índices de FK (`game_ach_save_idx`, `game_reports_user_idx`), e a policy de `data_imports` usa `(select is_admin())`.
- A remoção da policy redundante `profiles_select_admin` foi recusada na aprovação. Ela é inofensiva (a `profiles_select_own` já cobre admin); só gera o aviso "multiple permissive policies". Para limpar: `drop policy profiles_select_admin on public.profiles;`.
- Avisos restantes dos advisors: `rls_auto_enable()` (função do próprio Supabase, não criada por este projeto) e índices "não usados" (banco ainda vazio).
- **0012 (contas do TI) e 0013 (observabilidade) aplicadas em 2026-12-25** (nomes `bf_0012_contas_superadmin` e `bf_0013_observabilidade`), com o texto exato dos arquivos. A conta técnica e as contas que veem a observabilidade foram definidas por SQL (`docs/GUIA_IMPLANTACAO.md`, 9.3 e 9.4). Conferido no site publicado: a visita é gravada, quem tem acesso vê o botão e abre o painel, quem não tem não vê nada.
- Falta configurar no ambiente do app (Cloudflare, guia 5.3): `SUPABASE_SERVICE_ROLE_KEY` (só servidor), `CREDENTIALS_ENCRYPTION_KEY`, `CRON_SECRET` e `NEXT_PUBLIC_SITE_URL`. Sem elas a partida fica salva só no aparelho e a administração (inclusive a tela de usuários do TI) não abre; o login, o jogo e a observabilidade funcionam. Em Auth: conferir a Redirect URL `<site>/entrar`.
