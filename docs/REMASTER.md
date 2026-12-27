# MEUS 10% — Remasterização 3D

Documento vivo da remasterização. Cada fase registra o que mudou, os assets produzidos e como foi testado.

## Fase 1 — Auditoria (2026-11-21)

### Motor gráfico e arquitetura
- **Web**: Next.js 16 (App Router) + React 19 + TypeScript, publicado na Cloudflare (OpenNext). Supabase para login e saves na nuvem (opcional; o jogo funciona como convidado com save local).
- **3D**: three.js r186 (`src/game/ui/three/`); salas e elenco modelados no Blender (`tools/blender/`), abertos por um decodificador próprio (`meshopt.ts`):
  - `World3D.tsx` + `world.ts` — mundo em corte (casa de bonecas): mapa geral e salas de cada nível; câmera orbital, toque/mouse/teclado; pós-processamento (brilho, profundidade de campo, correção de cor) nas qualidades Alta/Média.
  - `salas3d.ts` + `salas.json` — desenha as salas: um material por sala, luz calculada no Blender e guardada no arquivo, sombras do elenco ao vivo.
  - `elenco3d.ts` + `figurantes.ts` — quem está em cada sala, com a animação de cada um.
  - `FaceScene.tsx` — busto do personagem nas conversas (piscar, boca falando, emoção).
  - `PenScene.tsx` — a mão com a caneta que assina as decisões.
  - `realismo.ts` — luz do ambiente (HDRI) e o tampo da mesa da caneta.
- **2D equivalente** (`GameScene.tsx`, `ui/art/`): as mesmas salas e os mesmos personagens em fotos com camadas recortadas, para aparelhos sem WebGL ou com 3D desligado.
- **Motor de regras puro** (`src/game/engine/`): `apply(estado, id, ação)` é a única porta de mudança de estado; o servidor reexecuta o histórico. **A cena nunca calcula dinheiro: só lê o estado.**

### Inventário de mecânicas (como estão implementadas)
| Mecânica | Onde | Estado |
|---|---|---|
| Níveis da carreira (1 UPA → 7 Presidência/Imperador) | `content/levels.ts`, `content/niveis/*`, `engine/rules.ts` (`promote`, `replay`) | completo; por padrão toda fase terminada abre a seguinte; em Configurações dá para exigir boa administração (mérito ou "pelas conexões") |
| Poder | `engine/scoring.ts` `powerScore` (pesos 30/20/15/15/10/5/5) | completo |
| Índice de Trambicagem | `scoring.ts` `trambicagem` = Σ desviado ÷ Σ base, teto 10% | completo; aparece no HUD e no final |
| Patrimônio (fictício) | `state.personal` (`patrimonio`, `desviado`, `evidencias`) | completo; separado do caixa público |
| Guardião do Cofre | personagem `guardiao` (Tesouraria e Cofre) | completo |
| Conquistas | `content/concepts.ts` `ACHIEVEMENTS`, `state.achievements` | completo |
| Finais | `engine/endings.ts` (reconhecimento, gestão insuficiente, responsabilização, presidência, imperador) | completo |
| Eventos / casos | casos por nível, pendências e consequências (`pending`, `consequences`) | completo |
| Integração Brasil Fiscal | cenário com dados oficiais/estimativas (`content/scenario.ts`, rótulos de fonte) | completo |
| Rankings | só a preferência no perfil ("ainda não disponível") | **não existe** — não será inventado aqui |
| Loja / inventário / upgrades | — | **não existe** — fora de escopo |

### Estado dos gráficos (antes da remasterização)
- Pontos fortes: direção R2 já aplicada (personagens de corpo inteiro, HDRI, piso PBR, luz de fim de tarde); salas legíveis; boa cobertura de qualidade (Alta/Média/Baixa/2D).
- Pontos fracos: objetos ainda são caixas arredondadas geradas em código; falta "peso" visual para dinheiro, poder e patrimônio; pouca recompensa visual nas decisões e na promoção; cenários de níveis altos usam o mesmo gerador genérico; sem assets autorais modelados.

## Pipeline Blender (Fase 2)
- **Blender MCP não está conectado nesta sessão** (nenhuma ferramenta de Blender disponível). Usamos o **Blender 5.3 oficial como módulo Python** (`bpy`), que executa as mesmas operações do Blender (modelagem, modificadores, materiais Principled, keyframes, exportador glTF, render Cycles) sem janela.
- Fontes versionadas em `tools/blender/` (um script por asset + `comum.py`), saída em `public/jogo/3d/blender/*.glb`, prévias renderizadas no Cycles para conferência.
  ```
  python -m venv .venv-blender && .venv-blender/bin/pip install bpy==5.3.0
  .venv-blender/bin/python tools/blender/construir.py            # todos
  .venv-blender/bin/python tools/blender/construir.py cofre      # um asset
  ```
- Bonecos de 2ª geração (precisam também de `scipy` e `pillow`; a base humana de terceiros é baixada e conferida por SHA-256, fora do Git):
  ```
  .venv-blender/bin/python tools/blender/baixar_base.py
  .venv-blender/bin/python tools/blender/bonecos.py gestor --saida <pasta>       # gestor, celia ou guardiao
  .venv-blender/bin/python tools/blender/renderizar.py <arquivo.glb> <pasta> <prefixo> tres rosto3 --amostras 28 --res 620x860
  ```
- No jogo: `src/game/ui/three/blender.ts` carrega cada GLB uma vez, clona por uso e dá um mixer de animação a cada clone. Assets do Blender só entram nas qualidades Alta e Média; Baixa e 2D ficam como estão.
- Salas (`tools/blender/salas/`; precisa também de `scipy`, `pillow` e `xatlas`). As fichas `n1.py` a `n7.py` descrevem as salas de cada nível e `n0.py`, o lado de fora; `kit.py`, `pecas.py`,
  `plantas.py` e `artes.py` são os móveis, objetos, plantas e cartazes; `malha.py` monta as malhas; `assar.py` calcula a luz no Cycles; `gravar.mjs` escreve o GLB:
  ```
  python -I tools/blender/salas/texturas.py <downloads> public/jogo/3d/salas        # folhas de textura comuns a todas
  python -I tools/blender/salas/baixar_modelos.py <pasta> nome…                     # objetos avulsos CC0
  .venv-blender/bin/python tools/blender/salas/modelos.py <pasta> <saída>           # simplifica e passa a cor para os vértices
  python -I tools/blender/salas/vistas.py <panoramas>                               # paisagem das janelas
  export MEUS10_MODELOS=<saída> MEUS10_SAIDA=<trabalho> PW_CHROMIUM_PATH=<chromium>
  .venv-blender/bin/python tools/blender/salas/fazer.py recepcao                    # a sala pronta, em 3 a 5 minutos (com --previa, só a imagem de conferência)
  ```
- Versão leve de salas e personagens (`leve.mjs`): uma segunda lista de triângulos sobre os mesmos vértices, para a qualidade Baixa, para o que está longe e para as sombras. `gravar.mjs` e
  `versoes.mjs` já a gravam; para refazer a de arquivos prontos (a versão em cache é trocada junto): `node tools/blender/leve.mjs public/jogo/3d/salas/*.glbz public/jogo/3d/elenco/*-sala.glb`.
- Cenários do modo 2D, com o servidor de desenvolvimento ligado: `node tools/cenas2d/fotografar.mjs http://localhost:3120 <fotos>` e `python -I tools/cenas2d/recortar.py <fotos>`.
- Capturas de QA: `node tools/capturas/capturar.mjs <pasta> <porta> <prefixo> [vistas]` (Chromium sem GPU).

## Direção de arte (Fase 3)
**"Sátira de gabinete"**: o mundo da gestão pública é crível e quente (madeira, luz de fim de tarde, gente comum); o dinheiro desviado é **exagerado, dourado e teatral** — sempre acompanhado de consequência visível (vermelho, evidência, responsabilização). O luxo é piada, não prêmio: títulos de riqueza ilícita não dão bônus (regra do jogo).

- **Paleta** (adaptada à identidade existente — azul institucional, laranja do 10%):
  - Ouro `#e8b84a` → riqueza, ostentação (só no que é patrimônio pessoal/desvio).
  - Grafite `#2c2f36` / `#1a1c21` → poder, cofres, gabinetes altos.
  - Verde `#3f8f5a` → dinheiro (notas) e patrimônio.
  - Vermelho `#c8323c` → risco, evidência, consequência.
  - Roxo `#6a4fa8` → progressão e momentos especiais (promoção, Imperador).
  - Azul `#2a5be0` e laranja `#e2701c` continuam como cores da interface e do 10%.
- **Materiais**: metal com verniz (aço grafite), ouro metálico polido, veludo vinho, papel-moeda fosco; tudo PBR para reagir ao HDRI.
- **Luz**: luz-chave quente de fim de tarde; o dinheiro tem "brilho próprio" (emissivo + bloom) — o tesouro literalmente chama atenção.
- **Escala do poder**: cada nível acrescenta ostentação ao ambiente (cofre → maletas → carros → palácio → trono), nunca escondendo os indicadores públicos que pioram.

## Plano de execução
| Fase | Entrega | Status |
|---|---|---|
| 1 Auditoria | este documento | ✅ |
| 2 Pipeline Blender + 1º asset | Cofre do Guardião (porta e volante animados), integrado na sala do Cofre | ✅ |
| 3 Identidade visual | paleta e materiais padrão no pipeline (ouro, grafite, veludo, papel-moeda, gemas) | ✅ |
| 4 Objetos | maleta, maço (instancing), moeda, troféu, coroa e trono | ✅ |
| 5 Cenários e progressão | gabinete do jogador em todos os níveis ganha ostentação pelas faixas de patrimônio | ✅ |
| 6 Animações | chuva de moedas, pulsos de Poder/Patrimônio/Trambicagem, transição de nível, coroação do Imperador | ✅ |
| 7 Interface | medidor de Trambicagem, pulsos no painel, transição de nível, vitrine 3D do patrimônio | ✅ |
| 8 Otimização | medição por quadro, sombras e LOD de cabeças, assets 34% menores | ✅ |
| 9 Testes | typecheck, 369 unitários, 38 e2e, build Cloudflare, capturas | ✅ |

## Registro por fase

### Fases 1 e 2 (0.8.0)
- **Arquivos**: `tools/blender/{comum,cofre,construir}.py`, `public/jogo/3d/blender/cofre.glb`, `src/game/ui/three/blender.ts`, `src/game/ui/three/world.ts` (sala do Cofre + `setSala`/`tick`), `src/game/ui/three/World3D.tsx`, `tools/capturas/capturar.mjs`.
- **Asset**: `cofre.glb` — ~15 mil triângulos, 8 materiais PBR, animação de abertura (volante gira 2 voltas, porta abre 110° com rebote, 3 s). Luz dourada interna acende conforme a porta abre.
- **Comportamento**: ao entrar na sala Tesouraria e Cofre, o cofre se abre; ao sair, fecha. Com "reduzir movimento", salta direto para o estado final.
- **Testes**: prévias Cycles (fechado/aberto), capturas reais do jogo (Alta e Média), typecheck, testes unitários e e2e.

### Fases 3 a 5 (0.9.0)
- **Arquivos**: `tools/blender/tesouros.py` (6 assets), `tools/blender/{comum,construir}.py`, `src/game/ui/three/blender.ts` (`assetEstatico`, `pilhaDeDinheiro` com `InstancedMesh`), `src/game/ui/three/world.ts` (`gabineteDoNivel`, ostentação por faixa), galeria `/mundo3d?patrimonio=` (só desenvolvimento).
- **Assets**: maleta.glb 140 KB (animação da tampa), maco.glb 6 KB, moeda.glb 28 KB, trofeu.glb 178 KB, coroa.glb 132 KB, trono.glb 144 KB.
- **Regra preservada**: a cena só lê `luxoNivel` (calculado pelo motor a partir do patrimônio); nada de bônus por riqueza ilícita.
- **Testes**: prévias Cycles de cada objeto (corrigidos a maleta maciça e a taça do troféu), capturas reais nos níveis 1 e 4 com patrimônio simulado, unitários e e2e do jogo.

### Fase 6 (0.10.0)
- **Arquivos**: `src/game/ui/three/ChuvaDeMoedas.tsx` (instancing + física simples), `src/game/ui/three/Coroacao.tsx` (avatar sentado + trono + coroa + sirene), `src/game/ui/TransicaoNivel.tsx`, `src/game/ui/Decision.tsx` (gatilho da chuva no `ConsequenceModal` quando o patrimônio sobe), `src/game/ui/Hud.tsx` (pulsos e medidor de Trambicagem), `src/game/ui/Play.tsx` (transição ao mudar `nivel`), `src/game/ui/Ending.tsx` (coroação no final Imperador), `src/game/game.css`; galerias `/cena3d/{moedas,coroacao,transicao}` (só desenvolvimento).
- **Regra preservada**: os efeitos só leem o estado (variação de patrimônio, `trambicagem`, `powerScore`, `nivel`, final do motor).
- **Testes**: e2e da promoção agora confere a transição; campanha com desvio passa pela chuva; capturas reais da chuva, da coroação e da transição (celular e computador).

### Fases 7 a 9 (0.11.0)
- **Arquivos**: `src/game/ui/three/VitrinePatrimonio.tsx` + `panels.tsx` (painel de contas); `World3D.tsx` (sombras ajustadas e contador por quadro `data-calls`/`data-tris`); `estudo/personagem.ts` (`medio`) e `realismo.ts`; `blender.ts` (`posicoesDaPilha`, maleta aberta); `tools/capturas/medir.mjs`; `tools/blender/{comum,cofre}.py` (export sem UV, cofre mais leve).

**Medição por quadro** (`node tools/capturas/medir.mjs`, mediana de 10 amostras, 1280×720). Chamadas de desenho e triângulos independem do aparelho; **quadros por segundo não foram medidos**: neste ambiente só há renderização por software (0–3 qps em qualquer versão), o que não representa celular nem computador real.

| Vista | Chamadas antes → depois | Triângulos antes → depois |
|---|---|---|
| Mapa, Alta | 4.729 → 2.403 | 6,46 mi → 3,11 mi |
| Cofre, Alta | 3.542 → 1.216 | 4,81 mi → 1,54 mi |
| Gabinete sem luxo, Alta | 3.300 → 1.490 | 4,16 mi → 1,57 mi |
| Gabinete luxo 3, Alta | 3.412 → 1.546 | 4,24 mi → 1,61 mi |
| Gabinete luxo 3, Média | 1.396 → 618 | 2,15 mi → 0,81 mi |
| Gabinete luxo 3, Baixa | 65 | 25 mil |

Custo dos objetos do Blender no gabinete (faixa 3 contra sem luxo): +56 chamadas, +40 mil triângulos.

**Tamanho dos modelos** (GLB, carregados sob demanda): cofre 358 KB, troféu 138 KB, trono 108 KB, maleta 106 KB, coroa 96 KB, moeda 21 KB, maço 5 KB — total 0,83 MB (antes 1,26 MB).

### Pendências
- Medir quadros por segundo em aparelhos reais (celular intermediário e notebook) e ajustar a qualidade automática se necessário.
- Compressão Draco/meshopt: o `bpy` do PyPI vem sem Draco; dá para fazer com `gltf-transform` quando a ferramenta for liberada no ambiente.
- Rankings e loja/inventário não existem no jogo; não foram criados.
- Blender MCP: quando estiver conectado, os scripts de `tools/blender/` rodam igual dentro do Blender com janela.

---

## Padrão profissional — Etapas A a C (personagem piloto) · 2026-11-23

> **Histórico.** O piloto das rodadas 1 a 4 (`gestor.py`, `rosto.py`, `piloto_gestor.py`, `gestor.glb`, galeria `/cena3d/gestor`) foi superado pela 2ª geração e
> saiu do repositório na 0.12.0; continua recuperável no Git (`git show 68a1b80:tools/blender/gestor.py`). O estado atual está em
> [Elenco novo em todo o jogo](#elenco-novo-em-todo-o-jogo-0120).

### Etapa A — diagnóstico
- **Engine**: three.js r186 no navegador (Next.js 16). Sem motor de física: **não há movimentação livre nem colisões** — o jogador navega por salas e pontos clicáveis, com câmera orbital. Animação: `AnimationMixer` (agora com esqueleto e morph targets).
- **Personagem principal**: o jogador é o gestor, mas hoje **não tem corpo no mundo** (escolhe um avatar com aparência própria; aparece no retrato 2D, na mão da caneta e na coroação). Os personagens 3D atuais (Cornélio, Toninho etc.) são procedurais (`estudo/personagem.ts`), sem esqueleto.
- **Origem/licença dos modelos atuais**: todos gerados em código (licença do projeto), exceto o sofá GlamVelvetSofa (Wayfair, CC BY 4.0) e texturas/HDRI Poly Haven (CC0).
- **Ferramentas testadas**: Blender MCP **não conectado**; nenhum computador do usuário ligado à sessão. Blender 5.3 (`bpy`) funciona aqui, sem Draco/meshopt. Sketchfab e Mixamo exigem login (sem conta). Quaternius: download gratuito funciona (UAL, CC0); "Universal Base Characters" é pago (US$ 19,99).
- **Backup**: tag local `backup-pre-piloto-2026-11-23` (o envio de tags é bloqueado); ponto de restauração no GitHub: `main` em `fe58576`.
- **Baseline de desempenho** (gabinete, Alta, 1280×720, Chromium headless com SwiftShader — sem GPU): 1.490 chamadas, 1,57 mi triângulos por quadro; **FPS não representativo** (1 qps em renderização por software).

### Etapa B — personagem piloto "O Gestor"
- **Técnica**: manequim CC0 profissional como base (topologia e pesos), reesculpido para caricatura e refeito por *voxel remesh* (silhueta contínua de terno); pesos transferidos do manequim (*Data Transfer*); pernas afastadas durante o remesh para não fundirem; cabeça caricata modelada no Blender com 8 shape keys (piscar, sorriso, boca aberta/triste, sobrancelhas de raiva/surpresa/medo, íris dilatada); camisa, gravata, lapelas, faixa verde-amarela, botões, colarinho, medalha 10% e anel como peças sobre o terno.
- **Animações na engine**: Parado, Falando, Comemorar, Derrota, Andar, Coletar, Sentado, Susto, Interagir (transição suave entre elas).
- **Arquivos**: `tools/blender/gestor.py`, `tools/blender/piloto_gestor.py`, `tools/blender/base/` (UAL + licença), `public/jogo/3d/blender/gestor.glb`, `src/game/ui/three/blender.ts` (`personagemPiloto`), `world.ts`/`World3D.tsx` (opção `piloto`), galerias `/cena3d/gestor` e `/mundo3d?piloto=1` (só desenvolvimento; **não aparece na partida**).
- **Custo medido**: +60 chamadas e +185 mil triângulos por quadro no gabinete; GLB 3,35 MB (92 mil triângulos, 65 ossos, 9 animações).

### Etapa C — avaliação do piloto (evidências: renders Cycles e capturas no three.js)
| Item | Resultado | Evidência / motivo |
|---|---|---|
| Rigging e animação na engine | **Aprovado** | 9 animações tocando no three.js com transição; expressões por morph funcionando |
| Deformações | **Parcialmente aprovado** | pesos profissionais, pernas separadas; aba do paletó é rígida (presa à pelve) e pode atravessar as coxas em passos largos; recorte do pescoço serrilhado no close |
| Proporções | **Parcialmente aprovado** | cabeça grande e barriga caricatas coerentes; braços ainda "musculosos" do manequim; mãos sempre em punho |
| Silhueta | **Parcialmente aprovado** | reconhecível (barriga, faixa, topete), mas o terno não tem ombros estruturados nem caimento |
| Materiais | **Parcialmente aprovado** | pele, tecido, couro, ouro e cabelo distintos; terno liso, sem trama, costuras nem dobras |
| Expressividade | **Parcialmente aprovado** | 7 expressões + piscar; boca e sobrancelhas simples, sem rugas de expressão |
| Consistência com os conceitos enviados | **Reprovado** | os conceitos têm acabamento de longa-metragem (rosto esculpido, roupas com dobras, mãos expressivas); o piloto é bem mais simples |
| Desempenho | **Parcialmente aprovado** | carga extra moderada por quadro; arquivo de 3,35 MB precisa ser reduzido (morphs da cabeça inteira, animações) |

**Conclusão honesta**: o piloto é funcional e integrado, mas **não atinge o padrão dos conceitos**. Modelagem por script tem teto visível no rosto e no tecido. Etapas D–H paradas até a decisão.

### Rodada 2 do piloto — rosto (opção 1, foco no rosto) · 2026-11-23 · aprovada
- **Técnica nova** (`tools/blender/rosto.py`): a pele é uma superfície única — crânio, mandíbula, papada, bochechas, queixo, arco das sobrancelhas, nariz caído, lábios, orelhas de abano e pescoço fundidos por *voxel remesh* —, com órbitas e sorriso escavados por *boolean* e malha refeita e suavizada. Cores por vértice: bochechas e nariz rosados, lábios, olheiras. Pálpebra superior pesada (ar de "esperto"), pálpebra inferior, dentes de cima à mostra, língua e boca escura ao fundo. Sobrancelhas em feixes; cabelo esculpido com topete e mechas, recorte limpo da linha do cabelo e têmporas grisalhas.
- **Expressões** (9 morph targets): piscar, olhos_abertos, sorriso (levanta bochechas), boca_aberta (mandíbula), boca_triste, sobrancelha_raiva/surpresa/medo, iris_grande. No jogo, combinadas em Satisfação, Ganância, Alegria, Raiva, Surpresa, Medo e Piscar — conferidas no three.js.
- **Defeitos encontrados e corrigidos nesta rodada**: material vazio criado pelo boolean (pele saía branca); dentes à frente dos lábios; pálpebras apagadas por comparar coordenadas locais com globais (olhar arregalado); piscar abria em vez de fechar; arco da sobrancelha furando a silhueta; linha do cabelo serrilhada.

| Item do rosto | Antes (rodada 1) | Agora |
|---|---|---|
| Forma e caricatura | Reprovado (primitivas coladas) | **Parcialmente aprovado**: superfície contínua, papada, queixo e nariz caricatos; faltam vincos (bigode chinês, covinha do queixo) |
| Olhos | Parcialmente | **Aprovado**: pálpebras pesadas dão personalidade; piscar e arregalar funcionam |
| Boca | Parcialmente | **Parcialmente aprovado**: sorriso com dentes convence; dentes sem divisão, "tristeza" limitada porque a boca base é um sorriso |
| Pele e cor | Parcialmente | **Aprovado**: tons de bochecha, nariz, lábios e olheira |
| Cabelo | Parcialmente | **Parcialmente aprovado**: topete com volume e linha limpa; mechas pouco definidas, brilho plástico no navegador |
| Expressividade no motor | Parcialmente | **Aprovado**: 7 emoções distintas no three.js |
| Pendências fora do rosto | — | recorte serrilhado do terno no pescoço (aparece no close); arquivo cresceu para 5,7 MB (malha do rosto 2,9 MB) — otimização na etapa F |

### Rodada 3 do piloto — terno · 2026-11-23 · aprovada
- **Feito** (`tools/blender/gestor.py`): mangas e calças com seção de tecido (somem bíceps e panturrilha do manequim; calça cai reta com vinco na frente); ombreiras (ombro quadrado); dobras no cotovelo, na dobra do braço e na barra da calça; borda do pescoço arredondada e gola do paletó; lapelas largas com espessura; camisa em V contínuo; nó de gravata; abas dos bolsos; bolso do peito com lenço e a **caneta de ouro** do jogo; punhos brancos; barra do paletó com abertura curva na frente, rente ao corpo.
- **Problema encontrado e resolvido**: com voxel de 9 mm o remesh perdia pernas e tronco (testado isolando cada mudança); voltou a 12 mm, com menos simplificação para caberem as dobras.

| Item do terno | Rodada 1 | Agora |
|---|---|---|
| Silhueta | Parcialmente (macacão) | **Aprovado**: lê como terno de político (ombros, mangas e calças retas) |
| Lapelas, camisa, gravata, bolsos | Parcialmente | **Aprovado**: peças com volume; lenço e caneta de ouro reforçam a sátira |
| Dobras e costuras | Reprovado | **Parcialmente aprovado**: dobras discretas (cotovelo, barra) — pouco visíveis à distância do jogo; sem costuras |
| Barra do paletó | Parcialmente | **Parcialmente aprovado**: rígida (presa à pelve); atrás marca a cintura como um cinto largo |
| Acabamento do pescoço | Reprovado | **Parcialmente aprovado**: frente resolvida; na nuca ainda há recorte |
| Barriga caricata | Parcialmente | **Parcialmente aprovado**: menos marcada que na rodada 1 |
| Arquivo | 3,35 MB | 6,0 MB (corpo mais denso para as dobras) — otimização na etapa F |

### Rodada 4 do piloto — mãos · 2026-11-23 · aprovada
- **Causa do "punho sempre fechado"**: as animações da biblioteca (UAL) mantêm os dedos em punho. Não era o modelo.
- **Feito** (`tools/blender/gestor.py`, `maos_relaxadas`): em cada animação os dedos recebem uma pose entre a mão reta da pose de base e o punho original — relaxada em Parado/Sentado/Andar, aberta em Falando/Derrota/Susto, punho mantido em Comemorar/Coletar/Interagir. Mãos um pouco mais cheias e com pontas dos dedos rosadas (cor por vértice, igual ao rosto). Conferido no Blender e no three.js.

| Item das mãos | Antes | Agora |
|---|---|---|
| Pose por situação | Reprovado (sempre punho) | **Aprovado**: relaxada, gesticulando ao falar, aberta no susto |
| Forma | Parcialmente (mão de manequim) | **Parcialmente aprovado**: proporção boa, mas sem unhas nem rugas dos nós |
| Cor | Parcialmente | **Aprovado**: tom e rosado das pontas combinam com o rosto |

### Etapa F (parcial) — otimização do personagem · 2026-11-24
- **`tools/blender/otimizar_glb.py`** (sem ferramentas externas; só formatos nativos do three.js): pesos de esqueleto e cores em 8 bits, normais em 8 bits (`KHR_mesh_quantization`), índices em 16 bits; preserva os morph targets esparsos. Aplicado automaticamente a todos os GLB do pipeline.
- **`tools/blender/teste-glb.mjs`**: carrega cada GLB com o `GLTFLoader` do three.js no Node (pegou um erro real: a primeira versão do otimizador quebrava os morph targets esparsos e o personagem sumia no navegador).
- Geometria reduzida onde não aparece (esferas dos olhos, dentes, cabelo, pele do rosto, corpo e mãos) e todas as peças sem expressão unidas numa malha (chamadas por material, não por peça).

| Medida | Antes | Depois |
|---|---|---|
| gestor.glb | 6.071 KB | 3.348 KB (−45%) · gzip 1,5 MB |
| Demais GLB do Blender | 942 KB | 630 KB (−33%) |
| Custo no gabinete (Alta) | +74 chamadas, +188 mil triângulos | +36 chamadas, +188 mil triângulos |

Qualidade conferida depois da redução: renders do rosto e do corpo e capturas no three.js (expressões, animações, mãos).

### Etapa D — cenário piloto: Recepção e Triagem (nível 1) · 2026-11-24 · **aprovada em 2026-12-24**

> **Histórico.** Aprovado o padrão ("Agora renderize as demais salas e tudo o que falta"), a Recepção foi refeita junto com as outras 35 salas, e o arquivo do piloto saiu do repositório.
> O estado atual está em [Salas novas em todo o jogo](#salas-novas-em-todo-o-jogo-0140).

- **`tools/blender/upa_recepcao.py`** → `upa_recepcao.glb` (841 KB): balcão em L (tampo, frisos, "RECEPÇÃO" e cruz da UPA, acrílico com fresta, monitor aceso no ponto "computador", teclado, campainha, fichas, carimbo, caneca e a plaquinha "ATENDIMENTO (SE DER TEMPO)"); longarinas com viga e pés nas posições exatas dos pacientes sentados; totem "RETIRE SUA SENHA"; pedestais com fita vermelha e "FILA ÚNICA"; bebedouro com "EM MANUTENÇÃO"; ventilador de parede; letreiro "UPA 24h"; mural de cortiça; barra de azulejos com rejunte; rachaduras; placa de bronze "INAUGURADA EM 2016 · 2018 · 2022 (E SEGUE EM OBRAS)".
- **Preservado**: posições dos pontos de jogo (Célia, computador do balcão, painel de espera, portas), painel dinâmico "ESPERA MÉDIA", pacientes e degradação. Só nas qualidades Alta/Média; Baixa e 2D como antes.

| Item | Resultado |
|---|---|
| Arquitetura e composição | **Parcialmente aprovado**: azulejos, rachaduras e balcão dão leitura de UPA; piso e paredes superiores ainda são os procedurais |
| Objetos detalhados e sátira legível | **Aprovado**: fila, senha, bebedouro, placa das inaugurações e "se der tempo" |
| Legibilidade e jogabilidade | **Aprovado**: pontos clicáveis e circulação livres; pacientes alinhados às longarinas |
| Textos pequenos | **Parcialmente aprovado**: "RECEPÇÃO", "FILA ÚNICA" e a placa ficam pequenos na câmera do jogo |
| Consistência com o protagonista | **Parcialmente aprovado**: figurantes e Célia ainda são os modelos procedurais da direção R2, não o padrão do piloto |

### Bonecos refeitos — 2ª geração · 2026-12-24 · **aprovada em 2026-12-24**
Três personagens refeitos do zero em arquivos novos: `gestor-v2.glb`, `celia-v2.glb` e `guardiao-v2.glb`. **Nada foi substituído nesta etapa.** Na partida normal o protagonista do Blender ainda não aparece (nem o antigo nem o novo); os testes "dentro do gabinete" usam o cenário e o motor reais do jogo, pela página de desenvolvimento `/mundo3d` com `piloto=gestor-v2`. Os três também estão na galeria `/cena3d/gestor?m=gestor-v2,celia-v2,guardiao-v2`.

- **O que mudou na técnica**: em vez de primitivas fundidas, o corpo parte de uma malha humana CC0 com topologia de personagem, esculpida em caricatura (`humano.py`). Roupas, cabelo, dentes e óculos são ajustados a ela; as expressões combinam unidades faciais (as mesmas chaves que o jogo já usava); pele, olhos, tecido e fios são texturas (`pintura.py`). Animações da mesma biblioteca UAL, com contato do pé no chão e abertura de mão por situação.
- **Feito por nós**: escultura, barba do Guardião (`barba.py`), cachos, faixa, medalha, armadura, capa, colar, crachá e cifrões (`adornos.py`). Origem e licença de cada base: `tools/blender/base/LICENCA.md`.
- **Reprodução conferida**: a partir de uma base limpa, os três arquivos saem idênticos, byte a byte, aos do jogo.

| Medida | Gestor atual | Gestor novo | Célia nova | Guardião novo |
|---|---|---|---|---|
| Arquivo | 3.348 KB | 2.609 KB | 2.392 KB | 3.344 KB |
| Triângulos | 93.879 | 49.438 | 62.980 | 78.682 |
| Malhas | 18 | 12 | 14 | 17 |
| Animações | 9 | 9 | 8 (sem "Derrota") | 9 |

Gabinete em qualidade Alta (640×480, mesmo enquadramento): quadro comum 1.380 → 1.369 chamadas e 1.559.444 → 1.439.392 triângulos; quadro que atualiza a sombra 2.113 → 2.096 e 2.437.720 → 2.273.227. **FPS não medido**: o ambiente não tem placa de vídeo.

| Item (Gestor, testado no navegador) | Resultado |
|---|---|
| Caricatura e silhueta | **Aprovado**: papada, nariz de batata, sorriso debochado e barriga lidos à distância do jogo |
| Rosto e 7 expressões | **Aprovado**: Satisfação, Ganância (cifrões), Alegria, Raiva, Surpresa, Medo e Piscar distintas |
| Pele, cabelo e olhos | **Aprovado**: fios e corado visíveis; mesma leitura no Blender e no navegador |
| Terno, faixa e medalha | **Parcialmente aprovado**: calça ondula um pouco nos joelhos; a faixa fica ligeiramente afastada das costas no perfil |
| 9 animações | **Aprovado**: sem peça atravessando nos quadros conferidos |
| Dentro do gabinete | **Aprovado** no visual; **parcialmente aprovado** no conjunto: os figurantes ainda são do padrão antigo |
| Desempenho em aparelho real | **Não avaliado** |

Célia (8 animações) e Guardião (9) passaram pela mesma conferência na galeria, mas **ainda não foram postos nas salas**. Ressalvas: cachos da Célia um pouco "de corda", linha da meia visível no tornozelo de perto e a barra da saia forma uma ponta atrás em "Coletar"; com os óculos escuros, a emoção do Guardião depende da boca e das sobrancelhas.

- **Defeitos encontrados e corrigidos nesta etapa**: galeria crescia sem parar em telas de densidade 2×; lateral do cabelo marrom só no navegador; dentes de baixo na frente do lábio ou ligados aos de cima; sobrancelha solta da pele; boca aberta lida como língua para fora; barba atravessada pela couraça em "Surpresa"; Célia sentada de joelhos abertos (agora joelhos juntos e mãos no colo) e saia furando a blusa nessa pose; barba de terceiros com licença contraditória (trocada por uma nossa).
- **Testes**: `tsc` sem erros; 369 testes unitários; 38 testes de ponta a ponta; `teste-glb.mjs` nos 12 modelos; nenhuma falha de página na galeria e na sala.

### Elenco novo em todo o jogo (0.12.0)
Autorizado em 2026-12-24 ("Aprovado, pode colocar no jogo e refazer os outros personagens"). **48 personagens** refeitos no mesmo padrão: 30 com fala, o Gestor,
6 avatares do jogador e 11 figurantes. Motor, regras, banco, RLS e APIs não mudaram: as cenas só leem o estado da partida.

**O que mudou no jogo**
- **Salas (36, nos sete níveis)**: elenco novo com a animação de cada um (parado, falando, sentado, andando, deitado); o **Gestor** aparece no gabinete do cargo atual.
- **Conversas**: o personagem entra em close por cima da cena, do quadril para cima, com 8 emoções, piscadas, olhar e boca que acompanha o volume da voz.
- **Cartões, elenco e modo 2D**: 317 retratos gerados do próprio modelo (`tools/blender/retratos.mjs`), com fundo transparente.
- **Caneta**: seis mãos novas (uma por avatar, `mao.py`), mesa, papel, carimbo e café; os quatro gestos (assinar, recusar, pedir esclarecimentos, dar parecer).
- **Coroação**: sala do trono nova (`sala_trono.py`), avatar de corpo inteiro sentado, coroa presa à cabeça de cada um, moedas, e a auditoria no fim.
- **Página inicial**: imagens refeitas com capturas do jogo (`tools/capturas/promo.mjs`) e textos corrigidos — diziam que só a campanha da UPA existia.
- **Qualidade Baixa** (o jogo a escolhe sozinho em aparelhos com pouca memória ou dois núcleos): as salas ainda usavam bonecos de blocos e o Gestor nem aparecia;
  agora usam o mesmo elenco, sobre os móveis simples dessa qualidade. A conversa mostra o retrato do personagem, sem animação.
- **Botões da cena** (`placas.ts`): nomes curtos nas portas; nenhum botão fica fora da tela, sobre outro, sobre um rosto ou sob os controles.

**Duas versões por personagem** (`tools/blender/versoes.mjs`, a partir do modelo completo): `-sala` (uma malha, um material, dedos fundidos) e `-busto` (todas as expressões).
O jogo baixa primeiro quem está na sala vista, quatro arquivos por vez, e depois o resto do nível; os avatares usam na coroação uma versão de corpo inteiro com mais detalhe.

| Arquivos | Quantos | Tamanho médio (mín.–máx.) | Triângulos em média (máx.) |
|---|---|---|---|
| Sala | 42 | 158 KB (76–310) | 9.707 (26.381, Guardião) |
| Conversa | 37 | 685 KB (544–926) | 30.751 (49.284) |
| Avatar na coroação | 6 | 627 KB (558–803) | 34.912 (48.399) |
| Mãos da caneta | 6 | 285 KB (235–404) | 13.002 (13.426) |
| Sala do trono | 1 | 1.937 KB | 128.347 |

A primeira geração saiu do repositório (−12 MB) depois de conferidas as substitutas; está no histórico do Git.

**Custo por quadro, antes (0.11.0) → depois (0.12.0)** — as duas versões rodando lado a lado, mesma câmera, 1280×720, média de 12 quadros contada no WebGL
(`tools/capturas/medir.mjs`), Chromium sem placa de vídeo. Quadros por segundo **não** foram medidos em aparelho real.

| Vista | Chamadas de desenho | Triângulos |
|---|---|---|
| Mapa da UPA, Alta | 2.694 → 947 (−65%) | 3,50 mi → 0,82 mi (−77%) |
| Cofre, Alta | 1.312 → 709 (−46%) | 1,69 mi → 0,66 mi (−61%) |
| Gabinete, Alta | 1.669 → 782 (−53%) | 1,77 mi → 0,55 mi (−69%) |
| Gabinete com luxo 3, Alta | 1.731 → 845 (−51%) | 1,82 mi → 0,60 mi (−67%) |
| Mapa da UPA, Média (padrão no celular) | 1.224 → 540 (−56%) | 1,94 mi → 0,45 mi (−77%) |
| Gabinete com luxo 3, Média | 783 → 482 (−38%) | 1,01 mi → 0,33 mi (−67%) |
| Mapa da UPA, Baixa | 106 → 109 | 40 mil → 166 mil |
| Gabinete com luxo 3, Baixa | 65 → 71 | 25 mil → 95 mil |

Na Baixa o custo **subiu**, porque antes eram blocos; continua cerca de um terço da Média. Os números não batem com os da tabela da fase 9 porque aquela lia um quadro
sem o refazer das sombras; aqui entra a média dos quadros. Download do elenco na primeira visita à UPA: 1,3 MB (15 personagens); cada conversa nova, cerca de 0,7 MB.

Imagens de antes e depois, na mesma câmera: `docs/capturas/0.12.0-salas.webp`, `0.12.0-conversas.webp`, `0.12.0-qualidade-baixa.webp`; caneta dentro de uma partida: `0.12.0-caneta.webp`.

**Defeitos encontrados e corrigidos**
- 25 casos de gente dentro de móveis, no lugar de outra pessoa ou com o rosto tapado: posições novas por sala e teste permanente (`tests/unit/salas.test.ts`), que falha se alguém voltar a um lugar ruim.
- Placas das portas com nome longo cobrindo personagens, cortadas pela borda ou sob os controles: medido no navegador nas 37 combinações de sala e caso, em 1280×720 e 390×844 — **74 de 74 sem problema**.
- Os quatro primeiros downloads passavam na frente de quem está na sala vista: a fila agora espera todos os pedidos antes de escolher.
- Bandeira verde e amarela que era um retângulo solto; quadro da UBS na frente dos pacientes; cone de obra sem forma.
- **A 0.12.0 foi publicada com o elenco ausente (corrigido na 0.12.1).** Os 92 modelos comprimidos eram abertos com WebAssembly, que a política de segurança do site publicado bloqueia
  (`script-src` sem `unsafe-eval`); o servidor de desenvolvimento é mais permissivo, e todos os testes tinham rodado nele. As salas ficavam só com um boneco antigo, a conversa com o retrato parado
  e a caneta na versão 2D. O jogo passou a abrir os modelos com um decodificador próprio em JavaScript (`meshopt.ts`, 2 a 5 ms por personagem), sem mudar a política. O teste
  `tests/unit/meshopt.test.ts` compara todos os modelos com o decodificador oficial e impede a volta do WebAssembly. Conferido na compilação de produção (`next build` + `next start`).
- Coroa fora da cabeça em cinco avatares; parede da sala do trono terminando dentro do quadro.

| Item | Resultado | Evidência |
|---|---|---|
| Gestor, Célia e Guardião no jogo | **Aprovado** | salas, conversa de abertura, cofre e gabinetes capturados |
| Demais personagens com fala (28) | **Aprovado** no conjunto; ressalvas abaixo | galeria do elenco, salas dos sete níveis |
| Figurantes (11) | **Aprovado** para a distância das salas | capturas das salas; não têm versão de conversa |
| Qualidade Baixa | **Aprovado** | as 36 salas capturadas; mobília simples, sem sombras |
| Avatares, mãos e coroação | **Aprovado** | seis avatares em close, instantes da cena em computador e celular |
| Cenário das salas | **Parcialmente aprovado** | só Recepção, gabinete, cofre e sala do trono estão no nível novo; as outras têm móveis simples |
| Desempenho em aparelho real | **Não avaliado** | sem placa de vídeo neste ambiente |

**Ressalvas conhecidas na 0.12.0** (corrigidas na 0.14.0, menos as dos óculos e dos bigodes): calça do Gestor ondula nos joelhos e a faixa fica um pouco solta nas costas; cachos da Célia "de corda" e linha da meia no tornozelo; com
óculos escuros, a emoção do Guardião depende da boca e das sobrancelhas (é também o modelo mais pesado); pequenas folgas no canto do bigode de Leandro, Edu e Cornélio;
um triângulo claro na axila do avatar 4; uma fresta sob a lapela do Teodoro.

**Testes** (2026-12-24, versão 0.12.0, Chromium sem placa de vídeo): `tsc` sem erros; **387 testes de unidade** (42 arquivos); **38 testes de ponta a ponta** (campanhas completas
pela interface, conta, acessibilidade, painel administrativo); 100 arquivos `.glb` abertos e conferidos (`tools/blender/teste-glb.mjs`), sem erro; 37 combinações de sala e caso
abertas na Baixa (as 36 salas) e 34 na Alta, sem erro no console; partida real no computador até a primeira decisão (caneta e consequências) e, no tamanho de celular (390×844), até a conversa de abertura. Na primeira rodada após a troca de versão, 19 testes
de ponta a ponta falharam porque o servidor de desenvolvimento recompilava tudo e recarregava as páginas; repetidos com ele pronto, passaram todos.
Compilação de produção (`npm run build`, OpenNext) concluída sem erro; pacote do servidor com 3,77 MB comprimidos (3,63 MB na 0.11.0) e as mesmas dependências. A compilação de
prévia que a Cloudflare faz desta branch falha desde antes desta etapa, inclusive em versões que publicaram bem na `main`; o motivo só aparece no painel dela.

**Pendente na 0.12.0**: quadros por segundo em celular e notebook reais; móveis das outras 32 salas no nível da Recepção (feitos na 0.14.0); vozes gravadas (feitas na 0.15.0).

### Salas novas em todo o jogo (0.14.0)
Autorizado em 2026-12-24 ("Agora renderize as demais salas e tudo o que falta"), com a Recepção da UPA como padrão. **36 salas**, a do pátio também com a obra entregue, mais corredor,
fachada, jardim, árvores e rua. Banco, RLS e APIs não mudaram. A única regra alterada foi pedida à parte: má administração não impede mais de passar de fase, a menos que a opção
"Exigir boa administração para passar de fase" esteja ligada em Configurações → Regras do jogo.

**O que mudou no jogo**
- **Salas**: arquitetura, móveis, objetos, cartazes, telas e documentos próprios de cada uma, todos em português. A luz é calculada no Cycles (sol, céu e luz rebatida) e gravada nos vértices;
  as sombras das pessoas e das portas são ao vivo.
- **A sala acompanha a partida**: fila, falta de remédio, tamanho da equipe, obra parada ou entregue, luxo do Gestor (até o carro na vaga da ambulância quebrada), lixo e rachaduras do abandono,
  painel de espera com o número do momento.
- **Mapa**: todas as salas do nível cabem na tela, no computador e no celular, e as placas desviam dos botões.
- **Modo 2D**: as mesmas salas e personagens, em fotos com camadas recortadas (`tools/cenas2d`). Cada estado da partida é uma camada, e no mapa cada sala é um botão no seu contorno. Os desenhos SVG
  antigos dos cenários saíram.
- **Elenco**: 27 personagens com roupas, cabelos e retratos refeitos (lapelas, coletes, barras de paletó, cachos, meias, calça e faixa do Gestor).
- **Página inicial**: seis imagens refeitas com as salas e o elenco novos (`tools/capturas/promo.mjs`, que agora espera todas chegarem).

**Tamanho dos arquivos e primeira visita**

| | 0.13.0 | 0.14.0 |
|---|---|---|
| Sala (média de 37 arquivos) | desenhada por código | 443 KB (278 a 675); 40 mil triângulos (24 a 51 mil), 27 mil na versão leve |
| Corredor, jardim e rua (2 arquivos) | desenhados por código | 1,2 e 1,3 MB; 104 e 118 mil triângulos, 71 e 80 mil na versão leve |
| O que a cena 3D baixa na primeira visita à UPA, Alta | 7,73 MB | 8,80 MB |
| idem, Média (padrão no celular) | 7,73 MB | 8,00 MB |
| idem, Baixa | 1,66 MB | **6,24 MB** |

A hospedagem não comprime modelo 3D ao enviar; as salas passaram a ser guardadas com gzip (`.glbz`, aberto por `src/game/ui/three/glbz.ts`), o que tirou 32% do que se baixa delas. Depois da
primeira visita, o navegador guarda modelos, retratos e cenários por um dia sem perguntar se mudaram (`public/_headers`); o endereço de cada um leva a versão do arquivo.

**Custo por quadro, antes (0.13.0) → depois (0.14.0)** — as duas versões rodando lado a lado, mesma câmera, 1280×720, média de 12 quadros contada no WebGL (`tools/capturas/medir.mjs`), Chromium
sem placa de vídeo. "Pico" é o quadro que também refaz as sombras. Quadros por segundo **não** foram medidos em aparelho real.

| Vista | Chamadas de desenho | Triângulos | Triângulos no pico |
|---|---|---|---|
| Mapa da UPA, Alta | 947 → 138 (−85%) | 816 → 552 mil (−32%) | 1.088 → 743 mil (−32%) |
| Cofre, Alta | 707 → 110 (−84%) | 678 → 501 mil (−26%) | 840 → 648 mil (−23%) |
| Gabinete, Alta | 778 → 88 (−89%) | 533 → 378 mil (−29%) | 717 → 515 mil (−28%) |
| Gabinete com luxo 3, Alta | 841 → 122 (−85%) | 578 → 403 mil (−30%) | 778 → 557 mil (−28%) |
| Recepção, Alta | 243 → 79 (−67%) | 468 → 327 mil (−30%) | 624 → 454 mil (−27%) |
| Assembleia, Alta | 199 → 75 (−62%) | 480 → 406 mil (−15%) | 632 → 533 mil (−16%) |
| Mapa da UPA, Média | 540 → 138 (−74%) | 454 → 395 mil (−13%) | 726 → 586 mil (−19%) |
| Mapa do Estado, Média | 154 → 94 (−39%) | 293 → 349 mil (+19%) | 469 → 507 mil (+8%) |
| Gabinete com luxo 3, Média | 480 → 122 (−75%) | 322 → 366 mil (+14%) | 522 → 520 mil (0%) |
| Recepção, Média | 146 → 79 (−46%) | 260 → 296 mil (+14%) | 416 → 423 mil (+2%) |
| Mapa da UPA, Baixa | 109 → 104 (−5%) | 166 → **331 mil** (2 vezes) | igual: não há sombra ao vivo |
| Gabinete com luxo 3, Baixa | 69 → 88 (+28%) | 86 → **249 mil** (2,9 vezes) | igual |

As chamadas de desenho caíram porque cada sala tem um material só e poucas malhas. Na Média o quadro mais pesado ficou parecido com o de antes, com bem menos chamadas. **Na Baixa o custo subiu**, como já tinha
subido na 0.12.0: agora ela mostra as mesmas salas, com menos resolução, sem relevo e sem sombra das pessoas. Para aparelho que não dá conta, há o modo 2D.

**Ajuste automático na Média** (menos de 24 quadros por segundo em três medidas seguidas): saem primeiro os efeitos de câmera; se não bastar, entram a versão leve em tudo e a resolução simples. Quem
escolhe a Alta nunca perde nada sozinho.

Imagens em `docs/capturas/`: `0.14.0-antes-depois-1.webp` e `-2.webp` (mesma câmera), `0.14.0-salas.webp` (as 36), `0.14.0-gestao.webp` (a mesma sala com boa e má administração) e `0.14.0-celular.webp`.

**Defeitos encontrados e corrigidos nesta etapa**
- *Cantos, prateleiras e cadeiras pretos*: o ponto onde a luz de cada vértice é medida caía dentro da própria peça. Ele agora desliza só ao longo da face.
- *Bandeirinhas e cartazes pretos ou piscando*: frente e verso no mesmo plano; as faces ficaram separadas por pelo menos 1 mm.
- *Bordas serrilhadas e linhas pontilhadas nas quinas*: a suavização de bordas (MSAA) não chegava à imagem em que a cena é desenhada quando há efeitos de câmera; e o brilho das quinas finas
  cintilava de longe. A suavização passou para a imagem certa, e o brilho fica mais fosco onde a superfície vira rápido.
- *Pontos inválidos nos feixes de sol*: raiz de número negativo na borda do feixe.
- *Lado de fora pesado demais*: de 243 mil para 104 a 118 mil triângulos, trocando folhas modeladas por cachos recortados.
- *Qualidade Baixa pesada demais*: com as salas novas, ela tinha 3 a 4 vezes mais triângulos que na 0.13.0. Daí a versão leve (`tools/blender/leve.mjs`). As primeiras tentativas estragavam o que se
  via: pilhas de papel pretas, o para-brisa da ambulância atravessado pela lataria, pontos escuros na pipoca, três tapetes persas sem desenho. Duas causas: a biblioteca mede luz e desenho em relação
  ao tamanho da peça (nas pequenas quase não contavam) e pela média em volta do ponto (uma face estreita colada a uma grande ficava errada sem acusar). A ferramenta agora corrige a escala e
  **confere cada peça depois de simplificar**: área, luz e desenho de cada lado. Se algo mudou, tenta com menos erro; se ainda assim muda, a peça fica como era. Nas 33.936 peças das salas e do lado de
  fora, nenhuma passa do limite (12% da área, 4% da luz, 15% do desenho).
- *Sombra em raios no tapete redondo da UBS e na mesa da Controladoria*: a luz de um disco grande estava só no centro e na borda. Esses dois passaram a usar mapa de luz.
- *Espera das salas*: faixa preta ao lado do pátio enquanto ele não chegava, e uma sala que travasse no download impedia as seguintes de chegar. Agora a fila segue depois de 15 segundos.
- *Mapa do modo 2D*: a área de cada sala cobria o mapa inteiro, e o centro do botão caía em outra sala (leitor de tela e controle por voz clicavam no lugar errado). O botão agora tem o tamanho da sala.
- *Placas do mapa no celular*: os avisos "Você está aqui" e "Caso" empurravam a placa da sala atual, que saía da imagem ou cobria as vizinhas (191 casos em 7 larguras, com o jogador em cada uma das 36 salas; agora nenhum).
- *Placas com letra cortada* (corrigido na 0.18.1): em 15 salas, alguma palavra era maior que a placa e perdia um pedaço na borda. A ferramenta que desenha as artes agora mede cada texto e avisa
  (`texto cortado: …`); depois do conserto, nenhum aviso em nenhuma das 15.
  No mapa estreito, a sala atual tem placa azul e o caso leva 📍 na placa; os avisos por extenso ficam no mapa largo.
- *Imagens da página inicial*: duas tinham saído antes de o pátio e o cofre terminarem de carregar. A de compartilhamento (`og.jpg`) ainda tinha a Célia e o Gestor antigos.

**Avaliação** (minha; a direção de arte aprovada pelo dono é a da Recepção, e as demais salas aguardam a conferência dele)

| Item | Resultado | Evidência |
|---|---|---|
| 36 salas e o pátio com a obra entregue | **Aprovado** | todas fotografadas na Alta e na Baixa, de longe e de perto; planta de cada uma conferida por teste (ninguém dentro de móvel, pontos clicáveis dentro da sala) |
| Corredor, fachada, jardim, árvores e rua | **Aprovado** | vistas do mapa e das salas de borda, nas três qualidades |
| Sala acompanhando a partida | **Aprovado** | fila, falta, equipe, obra, luxo, carro e abandono fotografados; os limites são testados e iguais nos modos 3D e 2D |
| Mapa no computador e no celular | **Aprovado** | 1280×720 e 390×844, nos dois formatos de nível (5 e 6 salas) |
| Modo 2D | **Aprovado** | 36 salas e 7 mapas; camadas empilhadas comparadas com a foto da sala cheia |
| Elenco | **Aprovado**, com ressalvas | bigodes de Leandro, Edu e Cornélio ainda têm uma folga pequena no canto; de óculos escuros, a emoção do Guardião depende da boca e das sobrancelhas |
| Qualidade Baixa | **Parcialmente aprovado** | as 36 salas ficam boas de ver, mas custam de 2 a 2,9 vezes os triângulos da 0.13.0, e a primeira visita baixa quase 4 vezes mais |
| Desempenho em aparelho real | **Não avaliado** | sem placa de vídeo neste ambiente |

**Testes** (2026-12-25, versão 0.14.0, Chromium sem placa de vídeo): `tsc` sem erros; **469 testes de unidade** (48 arquivos); **45 testes de ponta a ponta** (campanhas completas pela
interface no modo 2D, conta, acessibilidade, painel administrativo). As 36 salas abertas na Alta e na Baixa, sem erro no console. Compilação de produção rodando no motor da Cloudflare (`workerd`) com a
política de segurança do site, também sem erro: os sete níveis na Média, as 43 telas do modo 2D com todas as imagens, e partida nova até a conversa de abertura e a volta à sala, na Alta (1280×720), na
Média, na Baixa e no 2D (390×844). Com duas salas travadas de propósito no download, as outras chegaram. O ajuste automático cedeu em dois passos na Média e não mexeu na Alta.

**Pendente**: quadros por segundo em celular e notebook reais; vozes gravadas (feitas na 0.15.0); sincronia labial por fonema (hoje a boca acompanha o volume da voz).
