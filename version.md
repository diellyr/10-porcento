# Versão do Brasil Fiscal e do MEUS 10%

**Versão atual: 0.19.0**

A versão segue [SemVer](https://semver.org/lang/pt-BR/) (`MAIOR.MENOR.CORREÇÃO`) e aparece ao lado do nome da ferramenta
(cabeçalho do site, painel admin, tela de login e, no jogo, ao lado do título MEUS 10% no menu e na página inicial). A fonte única do número é o campo `version` do `package.json`; este
arquivo guarda o histórico, e um teste (`tests/unit/version.test.ts`) falha se os dois divergirem.

## Aviso de atualização para quem usa o site

Toda vez que uma versão nova entra no ar, quem estiver com o site (ou o aplicativo instalado) aberto vê o aviso **“Nova versão
disponível — Atualizar agora / Depois”**. O navegador compara a versão embutida no código que ele carregou com a que o servidor
informa em `/api/version`, ao abrir, ao voltar para a aba e a cada 10 minutos. **Por isso, toda publicação precisa subir o
número da versão** (passo 1 abaixo): sem mudar o número, ninguém é avisado.

## Como lançar uma nova versão
1. `npm version <patch|minor|major> --no-git-tag-version` (atualiza `package.json` e `package-lock.json`).
2. Em `version.md`, troque o número em **Versão atual** e adicione a entrada nova no topo do histórico, com a data.
3. Commit e merge na `main`: a Cloudflare publica automaticamente.

- **CORREÇÃO** (0.2.1): conserto sem mudar o que o usuário vê.
- **MENOR** (0.3.0): funcionalidade nova compatível.
- **MAIOR** (1.0.0): mudança incompatível ou marco de produção.

## Histórico

### 0.19.0 — 2026-12-27

- **Agora as sete fases têm um vídeo no começo e outro no fim.**
  - Fase 5, Agência Federal: posse na diretoria, em três vias e dois carimbos, e festa no almoxarifado nacional.
  - Fase 6, Ministério da Saúde: posse no gabinete do ministério e festa na casa do governo.
  - Fase 7, Presidência: lançamento da candidatura no comitê e festa na praça. A posse de verdade continua sendo o vídeo da vitória.
- Na última fase, a festa passa para quem não termina no vídeo da vitória nem no da prisão, e a última fala muda se a pessoa ganhou a eleição.
- São 23 falas novas, gravadas com as vozes dos personagens.
- Os 96 vídeos do jogo foram medidos para proteger quem é sensível a luz piscando: nenhum pisca mais de 3 vezes por segundo na tela inteira, que é o limite usado na TV. O medidor ficou no projeto (`tools/filmes/pisca.py`).
- Funciona como nas outras fases: aparece o personagem que a pessoa escolheu, com o nome na tela, e dá para pausar, pular, tirar o som e rever a festa na tela de resultado.

### 0.18.1 — 2026-12-26

- **Placas e cartazes das salas sem letra cortada.** Algumas palavras saíam sem um pedaço, porque a letra era maior que a placa:
  - nas fachadas da agência federal e do ministério, o capacho “ENTRADA”;
  - no comitê, no estúdio e na praça, os cartazes de campanha e as sacolas “BARÃO” e “GRÁTIS”;
  - na controladoria, o cartaz “O SUMIÇO DA NOTA”; na comissão, o painel de fotos e as placas dos microfones;
  - na UPA, na UBS, no planejamento, na secretaria e no hospital regional, cartazes, quadros, monitores, a vaga da ambulância e o livro do cofre.
- As imagens do modo 2D e as vistas aéreas foram refeitas com as placas certas. Nada mais mudou nas salas.

### 0.18.0 — 2026-12-26

- **As fases 2, 3 e 4 também começam com uma posse e terminam com uma festa.**
  - Fase 2, Secretaria Municipal: posse na prefeitura e festa no quintal da UBS.
  - Fase 3, Consórcio Regional: posse em volta da mesa redonda e festa na garagem das ambulâncias.
  - Fase 4, Secretaria Estadual: posse no gabinete e festa no canteiro de obras.
- A caneta da posse cresce a cada cargo, e o bolo continua chegando sem uma fatia: a desculpa do Toninho é que muda.
- São 24 falas novas, gravadas com as vozes dos personagens. A última fala de cada festa muda com o resultado da fase.
- Funciona como na fase 1: aparece o personagem que a pessoa escolheu, com o nome na tela, e dá para pausar, pular, tirar o som e rever a festa na tela de resultado.
- A posse nova baixa enquanto a pessoa lê o resultado da fase anterior. Cada vídeo tem cerca de 2 MB.
- As falas ficaram mais fáceis de entender: a música abre espaço enquanto alguém fala, também na posse e na festa da fase 1.
- Se a internet ou o aparelho atrasar a voz, o último quadro do vídeo espera a fala acabar.
- As fases 5, 6 e 7 ganham posse e festa na próxima versão.

### 0.17.0 — 2026-12-26

- **A fase 1 começa com uma posse e termina com uma festa.** No começo, a equipe da UPA aplaude enquanto você assina o termo e ergue o documento. No fim, tem bolo (já sem uma fatia), dança e foto com todo mundo.
  Quem aparece é o personagem que a pessoa escolheu, com o nome na tela, vozes gravadas, música e legenda. Dá para pausar, pular, tirar o som e rever a festa na tela de resultado.
- A última fala da festa muda com o resultado: fase bem terminada, com dinheiro desviado ou abaixo do mínimo.
- A posse só passa quando a fase começa: quem reabre uma partida salva volta direto para onde parou.
- Cada vídeo tem cerca de 2 MB e baixa enquanto a pessoa responde às perguntas do começo ou lê as consequências. Com "reduzir movimento" ou economia de dados, só baixa se ela pedir.
- As outras seis fases ganham posse e festa nas próximas versões.

### 0.16.0 — 2026-12-26

- **Vídeo no fim da carreira.** Quem termina a última fase sem nenhum desvio e vence a eleição vê a apuração na TV, a festa na praça e a posse no palácio. Quem chega ao trono com desvios vê a Polícia Federal interromper a coroação.
  Quem aparece é o personagem que a pessoa escolheu, com o nome e os números da partida na tela, narração, música e legenda. Dá para pausar, pular, tirar o som e rever na tela de resultado.
- Com "reduzir movimento" ou economia de dados ligada, o vídeo só baixa se a pessoa pedir, e dá para ler o que é dito. Quem termina sem desvio, mas abaixo do mínimo ou perdendo a eleição, continua com o encerramento em conversa.
- **O fim de todas as fases agora tem voz gravada.** As falas levavam o nome e os números da partida e, por isso, caíam na voz do navegador. Viraram 46 frases fixas gravadas, e os números aparecem em etiquetas no balão.
- A conversa final só começa a falar depois que as últimas consequências são fechadas; antes, a primeira fala tocava por trás da janela.
- **Páginas de dados corrigidas**, conferidas com respostas oficiais do Tesouro: a dívida e o gasto por tipo não apareciam ou vinham errados; a receita passa a descontar as deduções e deixa de somar o mesmo valor em dois níveis; população por habitante; dívida da União;
  aviso quando o resultado positivo vem de empréstimos; e o exemplo de Praia Grande apontava para outra cidade.
- Cada visita às páginas de dados faz menos consultas ao site do Tesouro, para caber no limite do plano gratuito da Cloudflare.
- Valores em trilhões aparecem como "tri", e partes menores que 0,1% como "<0,1%".
- Guia de implantação com o nome certo do projeto na Cloudflare e um atalho para quem só precisa cadastrar as variáveis que faltam.

### 0.15.5 — 2026-12-26

- Nada muda para quem usa o site ou joga. O site foi montado com a ferramenta antiga e com a nova, e o resultado é o mesmo: a única diferença é o número da versão dela, que vai junto na lista de pacotes do projeto.
- Ferramenta de desenvolvimento, que não vai para o site: o TypeScript, que confere o código antes de cada publicação, foi da versão 5.9 para a 7. Na montagem, essa conferência caiu de 9 para 1,4 segundo.
- Conferido com 1.551 erros colocados de propósito em cópias do código: as duas versões reprovaram exatamente os mesmos arquivos.
- Para quem edita o código: os avisos extras do Next dentro do editor (o complemento `next` do `tsconfig.json`) ainda dependem do TypeScript antigo e param de aparecer com o 7. A montagem e os testes não usam esse complemento.

### 0.15.4 — 2026-12-26

- **Em aparelho lento com internet lenta, a sala em que você está continua na frente**: se a página ficava alguns segundos travada montando a cena, o jogo achava que o download tinha parado e começava a baixar as outras salas junto.
  Medido nas máquinas de teste do GitHub, com 1 Mbit/s: onde isso acontecia, a Recepção levava de 31 a 36 segundos para aparecer; agora leva de 23 a 29.
- Foi o que fez falhar um dos testes de tela na publicação da 0.15.3: dependia da máquina sorteada. Um teste novo repete a situação sem depender da velocidade da máquina.
- Ferramentas de desenvolvimento, que não vão para o site: o `vitest`, que roda os testes automáticos, foi da versão 3 para a 5 (com o `vite` 8), e os tipos do Node 22 foram atualizados.
- Conserto: com o `wrangler` novo, os pedidos automáticos do robô do GitHub falhavam em todos os testes antes de começar, porque a lista de instalação que ele grava era recusada. Com o `vitest` 5, ela é aceita.
- Alertas de segurança nas ferramentas de desenvolvimento: de 8 para 4, nenhum grave. Os que sobram dependem dos autores do OpenNext. No que vai para o site, o verificador não aponta nenhum.
- Sem mudança no banco: nenhuma migration nova.

### 0.15.3 — 2026-12-26

- **Componentes do site atualizados**: Next 16.5.3 (traz as correções de segurança de 15/12/2026), React 19.3.1, acesso ao Supabase, OpenNext e Wrangler (Cloudflare), Tailwind e fontes.
  Só entraram versões lançadas há mais de 7 dias.
- **Servidor 35% menor** (de 4,3 MB para 2,8 MB compactados): o Next novo deixou de repetir o mesmo pedaço de código sete vezes. As telas são as mesmas, comparadas uma a uma no computador e no celular.
- **Gráficos**: Recharts 3.11 no lugar do 2, que os autores deixaram de manter. O desenho e os números são os mesmos, com duas melhoras: dá para percorrer os anos com as setas do teclado, com a dica lida em
  voz alta por leitores de tela, e, quando só há um ano, as barras ficam juntas em cima dele.
- **Acessibilidade**: quem comanda por voz ou usa leitor de tela encontra pelo texto que está na tela a marca do site, o botão de compartilhar, a ajuda “O que é isso?”, os estados do mapa, as portas e as salas
  do jogo. Em tela de celular, as tabelas largas podem ser roladas pelo teclado.
- **Ficou como estava, de propósito**: `three` 0.186 (a versão nova muda o brilho dos metais dos personagens), `pglite` 0.3 (é o PostgreSQL 17, igual ao banco do site) e `@types/node` 22 (os testes rodam no Node 22).
  O robô do GitHub deixou de sugerir os dois últimos e passou a esperar 7 dias por versões recém-lançadas.
- Testes no GitHub: ferramentas na versão 7, que roda no Node 24.
- Sem mudança no banco: nenhuma migration nova.

### 0.15.2 — 2026-12-25

- **Alerta de segurança resolvido**: `zod` (confere o que chega ao servidor) foi da 3.25 para a 4.6, e `semver` (usada pela ferramenta de imagens) para a 7.8.6. A falha do `zod` alcançava o site: um pedido de
  2 MB com uma lista gigante, vindo de uma conta de jogador, ocupava 263 MB no servidor. Agora é recusado na hora, sem gastar memória, e um teste confere isso.
- **Mesmo comportamento**: 390 pedidos às rotas e duas campanhas gravadas no servidor (1.161 ações, uma delas com as sete fases) deram a mesma resposta nas duas versões, fora o que está abaixo.
- Importação de CSV: o motivo de cada linha recusada aparece em português, e a tela não baixa mais o `zod` (54 KB antes de compactar).
- Ano ou página com número absurdo é recusado com aviso; antes, virava uma consulta sem resultado. Nome de jogador passa a contar emoji como um caractere, como o banco já fazia.
- Sem mudança no banco: nenhuma migration nova.

### 0.15.1 — 2026-12-25

- **Em internet lenta, a sala em que você está chega primeiro**: enquanto ela baixa, o resto do prédio e quem está nas outras salas esperam a vez. Medido num celular simulado com 1 Mbit/s: a Recepção aparece
  em 15 segundos; antes levava 26. Se o download travar por 8 segundos, o jogo segue com as outras salas, como já fazia.
- Entrar numa sala que ainda não chegou faz o download dela começar na hora, sem esperar o da anterior.
- Testes: o do mapa 3D não depende mais da velocidade da máquina, e um novo confere a ordem dos downloads com a internet limitada.
- Sem mudança no banco: nenhuma migration nova.

### 0.15.0 — 2026-12-25

- **MEUS 10%, vozes gravadas**: os 30 personagens têm voz própria, com sotaque do Brasil, e todas as 527 falas das conversas estão gravadas. Antes o jogo usava a voz do navegador.
  Foram feitas por computador (Chatterbox pt-BR, licença MIT), nenhuma imita uma pessoa real, e a tela de configurações diz isso.
- **A boca acompanha a voz de verdade**, em qualquer volume, e a próxima fala já vem baixada para a conversa não ter pausas. Cada fala pesa cerca de 61 KB e só baixa quando a conversa chega perto dela.
- **A voz sempre diz o que está escrito**: se uma legenda mudar, a gravação antiga deixa de tocar, e um teste avisa qual fala refazer (`tools/vozes/LEIA.md`).
- Se uma gravação não carregar, o jogo usa a voz do navegador e avisa. Com o áudio desligado, nada é baixado.
- **Barra de progresso ao carregar a sala 3D**: enquanto a sala ou o mapa chega, o jogo mostra quanto já baixou, no computador e no celular, em vez de só o texto “carregando a sala…”.
- No celular pequeno, o cartão da missão não passa mais da margem da tela.
- O aviso do primeiro episódio dizia que a carreira completa ainda não estava disponível; as sete fases já existem, e o texto foi corrigido.
- **Legendas sem “(a)”**: 70 falas que diziam “Secretário(a)” ou “Ministro(a)” agora tratam quem joga sem marcar gênero.
- Sem mudança no banco: nenhuma migration nova.

### 0.14.1 — 2026-12-25

- **Observabilidade na tela inicial do jogo**: botão no menu, abaixo de *Configurações*, só para as contas autorizadas. As outras contas e quem não entrou não recebem o botão, e a página continua
  conferindo a permissão no banco. O painel ganhou o atalho **Abrir o jogo** para voltar.
- Sem mudança no banco: nenhuma migration nova. O botão usa a permissão criada na 0.13.0 (migrations 0012 e 0013).

### 0.14.0 — 2026-12-25

- **MEUS 10%, salas novas em todo o jogo**: as 36 salas dos sete níveis, o corredor, a fachada, o jardim e a rua no padrão aprovado na Recepção da UPA, com móveis, cartazes, telas e
  documentos próprios em português e luz de sol calculada para cada uma.
- **O cenário acompanha a partida**: fila, falta de remédio, tamanho da equipe, obra parada ou entregue, luxo do Gestor, sujeira e rachaduras do abandono, painel de espera com o número do momento.
- **Mapa**: todas as salas do nível cabem na tela, também no celular, e as placas não ficam mais atrás dos botões nem umas sobre as outras.
- **Modo 2D novo**: as mesmas salas e personagens em imagens, para aparelhos sem 3D. No mapa, cada sala é um botão.
- **Passar de fase**: má administração não impede mais. Quem quiser a regra antiga liga **Exigir boa administração para passar de fase** em *Configurações → Regras do jogo*.
- **Elenco**: roupas, cabelos e retratos de 27 personagens corrigidos.
- **Página inicial** com imagens das salas novas.
- **Desempenho**: na qualidade Alta, 62% a 89% menos chamadas de desenho e 15% a 32% menos triângulos que na 0.13.0. A Média agora reduz também a resolução e o detalhe quando o aparelho não acompanha;
  a Alta nunca reduz nada sozinha. A Baixa mostra as mesmas salas e por isso ficou mais pesada: no celular muito antigo, prefira o modo 2D.
- **Download**: a primeira visita à cena 3D baixa 8,0 MB na Média (eram 7,7) e 6,2 MB na Baixa (eram 1,7). Depois disso o navegador guarda os arquivos.
- Sem mudança no banco: nenhuma migration nova.

### 0.13.0 — 2026-12-24

- **Contas administradas pelo TI** (*Admin → Usuários*): uma conta técnica vê todos os usuários, com busca e filtros, cria contas, troca senhas e desativa ou reativa. Ela não aparece para
  as outras contas, nem para outros administradores.
- **Conta desativada** sai de todos os aparelhos e não entra mais, e a tela de login explica o motivo. Nada é apagado.
- **Observabilidade** (`/observabilidade`): quantas pessoas visitam o site, de onde vêm, em que aparelhos e horários, e até onde chegam no jogo. Só as contas autorizadas uma a uma no banco têm
  acesso; para as outras, inclusive administradores, a página não existe. A contagem é anônima, sem cookies nem endereço IP, e respeita o “Não rastrear”.
- Correção: consultar a lista de usuários gastava o limite por minuto das alterações.
- Correção: no site publicado, erros previstos (como “já existe uma conta com este e-mail”) apareciam como “Algo deu errado”.
- **Precisa das migrations 0012 e 0013** no Supabase (guia de implantação, 9.3 e 9.4). Sem elas o site funciona como antes, sem esses recursos.

### 0.12.2 — 2026-12-24

- **Botão “Compartilhar com amigos” na página inicial**, antes do login: no celular abre o compartilhamento do aparelho (WhatsApp e outros) com um convite e o link do jogo; no
  computador copia o link. No alto da página em telas largas; no menu, em celulares.

### 0.12.1 — 2026-12-24

- **Correção: o elenco novo não aparecia no site publicado.** Os modelos são comprimidos e o leitor deles usava WebAssembly, que a política de segurança do site não permite; no
  ambiente de desenvolvimento essa regra é mais frouxa, e por isso o defeito passou nos testes da 0.12.0. O jogo agora abre os modelos só com JavaScript, sem mudar a segurança do site.
- Teste novo abre todos os modelos do jogo desse jeito e compara com o leitor oficial (`tests/unit/meshopt.test.ts`).

### 0.12.0 — 2026-12-24
- **MEUS 10%, elenco novo em todo o jogo**:
  - **48 personagens refeitos** no Blender — os 30 com fala, o Gestor, os seis avatares e 11 figurantes —, com corpo, rosto, roupa, cabelo e gestos próprios;
  - **salas dos sete níveis** com gente andando, sentada, esperando e trabalhando; o Gestor aparece no gabinete do cargo atual;
  - **conversas** com o personagem em close: oito expressões, piscadas, olhar e boca que acompanha a voz;
  - **retratos** dos cartões, da agenda, do elenco e do modo 2D gerados dos próprios personagens;
  - **caneta**: mão nova para cada avatar, com assinatura, recusa, pedido de esclarecimentos e parecer; **coroação** com sala do trono nova;
  - **recepção da UPA** com cenário novo (piloto dos próximos cenários);
  - **qualidade Baixa** (celulares simples) também com o elenco novo;
  - **página inicial** com imagens atuais do jogo.
- **Mais leve** nas qualidades Alta e Média: **−38% a −65% de chamadas de desenho** e **−61% a −77% de triângulos** por quadro.
- Correções: pessoas dentro de móveis ou tapando o rosto de quem fala; placas das portas sobre personagens ou fora da tela; vitrine e chuva de moedas em aparelhos sem WebGL 2.

### 0.11.0 — 2026-11-21
- **MEUS 10%, remasterização 3D — fases 7 a 9**:
  - **Vitrine do patrimônio** em “Contas: pessoal × pública”: pedestal giratório com a pilha de dinheiro que cresce com o patrimônio fictício e os objetos de cada faixa de ostentação (Modesta, Confortável, Exagerada, Imperial); evidências registradas acendem uma sirene vermelha.
  - **Desempenho do mundo 3D** (medido por quadro): cerca de **−55% a −66% de chamadas de desenho** e **−52% a −68% de triângulos** nas salas, com câmera de sombra ajustada à sala, mapa de sombras recalculado a cada 4 quadros e cabeças com resolução média no mundo (o busto da conversa continua detalhado).
  - Modelos do Blender **34% menores** (1,26 MB → 0,83 MB, sem UV inútil e com menos faces no cofre); carregam só quando aparecem.
  - Correção: pilha de dinheiro com mais de 21 maços travava a página (laço sem fim); maletas “abertas” apareciam fechadas.

### 0.10.0 — 2026-11-21
- **MEUS 10%, remasterização 3D — fase 6 (animações e recompensas visuais)**:
  - **chuva de moedas “10%”** (modelo do Blender, com instancing) quando uma decisão aumenta o patrimônio fictício; mais moedas para valores maiores;
  - **painel**: patrimônio e Poder pulsam em dourado quando sobem; o Índice de Trambicagem virou um **medidor** de 0 a 10% (o teto) que pulsa em vermelho quando cresce;
  - **transição de nível**: ao ser promovido (por mérito ou pelas conexões), uma passagem com o número do nível e o novo cargo;
  - **final Imperador**: cinemática da **coroação aparente** — seu avatar no trono recebe a coroa, até a sirene da auditoria interromper a cerimônia.
  - Tudo respeita “reduzir movimento” e a qualidade 3D (com 3D desligado, só os efeitos de interface).

### 0.9.0 — 2026-11-21
- **MEUS 10%, remasterização 3D — fases 3 a 5**:
  - novos objetos modelados no Blender: **maleta** (abre, cheia de maços), **maço de dinheiro** (para pilhas com instancing), **moeda 10%**, **troféu "Gestor do Ano"**, **coroa** com rubis e ametistas e **trono** de veludo com medalhão "10%";
  - o gabinete do jogador, **em todos os níveis**, acumula ostentação conforme o patrimônio fictício: troféu e maleta (faixa 1), pilhas de dinheiro e mais maletas (faixa 2), trono dourado e mais dinheiro (faixa 3) — as mesmas faixas que o motor já calculava. Qualidades Alta e Média; Baixa e 2D seguem como estavam.

### 0.8.0 — 2026-11-21
- **MEUS 10%, remasterização 3D — fases 1 e 2** (detalhes em `docs/REMASTER.md`):
  - auditoria do motor gráfico, das mecânicas e do estado visual; direção de arte "sátira de gabinete" e plano por fases;
  - pipeline Blender (Blender 5.3 como módulo Python): scripts versionados em `tools/blender/`, exportação GLB e prévias renderizadas;
  - primeiro asset: **Cofre do Guardião** — aço grafite com frisos dourados, volante e porta animados, interior com maços de dinheiro, barras de ouro, moedas e sacos; na sala Tesouraria e Cofre ele se abre quando você entra e acende um brilho dourado (qualidades Alta e Média).
- Segurança: Next.js 16.4.6 (corrige 7 alertas moderados do 16.4.3, entre eles exposição de cookie HttpOnly em rotas Edge).

### 0.7.4 — 2026-11-09
- **MEUS 10%**: o menu inicial do jogo (`/jogo`, tela de “Nova partida”) também ganha o botão **Compartilhar link** no canto superior direito, no estilo de vidro do menu.

### 0.7.3 — 2026-11-09
- Telas de login (jogo em `/entrar` e área administrativa em `/login`) ganham, no topo, o botão **Compartilhar link**: abre o compartilhamento do celular ou copia o link (“Link copiado!”). O link vai sem tokens de login ou de recuperação de senha; só o destino (`next`) é mantido.

### 0.7.2 — 2026-11-01
- **Infraestrutura**: atualização do Next.js 15.5 → **16.4** e do adaptador OpenNext para Cloudflare. O build da Cloudflare passou a recusar o Next.js 15 por estar fora do período de suporte (2 anos) e a publicação da 0.7.1 falhou por isso; com o 16 o build volta a passar, sem desligar a verificação de versão.
- O `middleware` continua no formato atual (o Next 16 sugere renomear para `proxy`, o que fica para depois de confirmar o suporte no OpenNext).

### 0.7.1 — 2026-11-01
- **MEUS 10%**: os efeitos de luz do visual realista (feixes de sol com poeira, brilho, correção de cor e vinheta) passam a valer também na qualidade **Média**, que é a escolhida automaticamente em celulares e tablets. A Alta continua com oclusão ambiente e profundidade de campo a mais.
- Se o aparelho não aguentar (menos de 24 quadros por segundo por 3 segundos seguidos, depois da carga), os efeitos de pós-processamento se desligam sozinhos e o jogo segue com o visual realista sem eles.

### 0.7.0 — 2026-11-01
- **MEUS 10%, visual 3D realista (direção R2) em todo o jogo**, nas qualidades Alta e Média (a Baixa e o modo 2D ficam como estavam):
  - personagens nomeados de corpo inteiro com rosto esculpido, olhos, cabelo e roupas com tecido (terno, blazer, jaleco), com pose própria;
  - figurantes no mesmo estilo, inclusive sentados (recepção, mesas, plenário), em versão leve e reaproveitada;
  - pisos de madeira com textura PBR em gabinetes, secretaria, prefeitura, câmara e plenários; móveis com cantos arredondados e sombreamento suave;
  - luz de fim de tarde com HDRI, feixes de sol e poeira pela janela (Alta) e pós-processamento: oclusão ambiente, bloom, profundidade de campo nas conversas, correção de cor e antisserrilhado (Alta);
  - conversas com busto realista que pisca, mexe a boca ao falar e muda as sobrancelhas conforme a emoção.
- Correção: peças de personagens e móveis podiam sumir ao juntar malhas com atributos diferentes; avisos de material e de carregador HDR removidos.
- Regras, progressão, indicadores e integrações sem alteração.

### 0.6.2 — 2026-10-20
- **MEUS 10%**: fase 5 ganha folga de caixa inicial (17% do orçamento) e passa a ter teste que exige caixa positivo e sustentabilidade ≥ 55 ao fim de cada fase na trajetória íntegra.

### 0.6.1 — 2026-10-19
- **MEUS 10%**: botão **"Jogar esta fase de novo"** na tela final de qualquer fase — recomeça a fase do início (as anteriores ficam) para tentar outro caminho, com bons ou maus resultados. Funciona também em partidas com conta (o servidor reproduz o mesmo recomeço).
- Nova identidade visual do menu e da página inicial.

### 0.6.0 — 2026-10-19
- **MEUS 10%**: carreira completa em 7 níveis (48 casos): Administrador de UPA → Secretário Municipal → Articulador Regional → Secretário Estadual → Diretor de Órgão Federal → Ministro → Presidência (eleição simulada), com finais "Presidente" e "Imperador Supremo".
- Botão **"Ir para a próxima fase"** em destaque no topo da tela final; lista o que falta quando a promoção não é liberada. Subida pelas conexões na trajetória de desvio.
- Mapas 2D e salas 3D low-poly para todos os níveis; 15 personagens novos; relatório com plano de melhoria por nível.
- Correção: partidas salvas antes dos níveis (sem o campo de nível) agora são migradas ao carregar — o botão da próxima fase aparece e a tela final mostra o nível certo.
- Login: "Entrar com outra conta" (admin e jogo); tela de erro própria do jogo.
- A versão passa a aparecer ao lado do nome **MEUS 10%**.

### 0.5.0 — 2026-10-09
- **MEUS 10%**: novo jogo (aventura investigativa satírica de gestão pública) sobre a base do Brasil Fiscal. Página inicial `/` agora é a do jogo; o Brasil Fiscal passa a ficar em `/brasil-fiscal` (todas as páginas de dados seguem iguais).
- Campanha da UPA (10 casos), motor de regras testado, cenários 2D, busto 3D e cena 3D de braço/mão/caneta (provisórios), Caderno de Gestão, relatório, perfis (`/entrar`, `/perfil`), API `/api/game/*` e migration `0011` (estrutura do jogo no Supabase). Detalhes em `docs/DECISOES_JOGO.md`, `docs/ASSETS_PENDENTES.md` e `docs/SUPABASE_JOGO.md`.

### 0.4.8 — 2026-10-08
- Página inicial: cada card do “Brasil em números” é clicável e leva ao menu correto — Arrecadação → De onde vem, Despesas → Para onde vai, Resultado → Explorar dados, Dívida → Dívida. (Nas páginas de estado e município os cards continuam sem link, porque esses menus ainda abrem no Brasil.)

### 0.4.7 — 2026-10-08
- Porcentagem em todos os gráficos: “De cada R$ 100” (parte do total em %), evolução por ano (variação % em relação ao ano anterior, no gráfico e abaixo dele), principais fornecedores/órgãos em Contratos (% do total, com barra) e Rankings (% da lista). O detalhamento por área já mostrava %.

### 0.4.6 — 2026-10-08
- “Para onde vai / De onde vem” no celular: nome, valor e “R$ por 100” não se sobrepõem mais (o nome ocupa a linha de cima; valores e o botão “O que é isso?” ficam abaixo).

### 0.4.5 — 2026-10-08
- “De cada R$ 100”: cada item ganhou o botão amarelo **“O que é isso?”**, que abre uma janela com explicação curta em linguagem simples (áreas de governo, tipos de gasto, origens de receita e tributos).
- Receita “2.9 Outras receitas de capital” agora aparece com nome em vez do código.

### 0.4.4 — 2026-10-08
- Tesouro Nacional: `category_type` do dataset `tesouro.divida_publica` corrigido para `DEBT_FEDERAL` (a importação era rejeitada com “categoria DEBT fora do dataset”).
- Ao salvar a configuração de uma fonte de arquivo, `metric`/`category_type`/dataset/colunas/escala são validados contra o catálogo, com mensagem indicando o campo e os valores permitidos; os modelos do painel agora vêm do catálogo.
- Logs da fonte: importação rejeitada após download HTTP 200 aparece como `import … (rejeitada)` preservando o status HTTP real.

### 0.4.3 — 2026-10-08
- **Aviso de atualização**: quando há versão nova, o site e o aplicativo instalado mostram “Nova versão disponível” com os botões “Atualizar agora” e “Depois”. Novo endpoint `GET /api/version`.

### 0.4.2 — 2026-10-08
- **Corrigido** o parser da despesa por função do SICONFI (DCA Anexo I-E): a API devolve `cod_conta = "TotalDespesas"` e a função/subfunção no campo `conta` (`"01 - Legislativa"`, `"01.031 - Ação Legislativa"`); antes todas as linhas eram descartadas (“nenhuma reconhecida pelo parser”).
- Empenhado, liquidado e pago preservados; totalizadores, cabeçalhos de bloco, “Demais Subfunções” e o bloco intraorçamentário ficam de fora para não haver dupla contagem; chaves de registro únicas por função/subfunção.

### 0.4.1 — 2026-10-08
- **Corrigido** `transparencia.despesas_orgao` (Portal da Transparência): a chamada enviava só `ano` e `pagina` e recebia HTTP 400. Agora lista os órgãos em `/orgaos-siafi` (paginado, sem repetição) e consulta cada um com `orgao=<SIAFI>`, preservando a paginação das despesas e sem duplicar registros.
- Quando a fonte não entrega todos os órgãos de uma vez (limite de requisições), o resultado é **parcial**: o que veio é salvo, a unidade não é marcada como coberta e a resposta avisa; as chamadas seguintes continuam de onde pararam. Nunca é apresentado como total nacional.
- Seleção opcional de órgãos (`config.despesasOrgaos`) e filtro configurável (`orgao` / `orgaoSuperior`).

### 0.4.0 — 2026-10-08
- **Importar CSV por fonte** (painel admin → Fontes de Dados → Importar CSV): modelo de CSV por conjunto de dados, mapeamento de colunas, codificação/separador/decimal, conferência por linha, progresso e histórico com **Desfazer**.
- **CSV primeiro, API depois**: a cobertura das unidades importadas passa a valer por 10 anos, então o Query Router serve o CSV e só chama a API para o que o arquivo não cobre. A importação substitui os dados da mesma unidade (sem dupla contagem) e a origem aparece como “(CSV)”.
- Banco: migration 0010 (`data_imports`, `data_coverage.import_id`, função `import_fiscal_facts`), já aplicada.

### 0.3.3 — 2026-10-08
- **Novo logotipo**: símbolo em verde, amarelo e azul-marinho (cabeçalho, login, painel admin, favicon e ícones do aplicativo instalável).
- Cabeçalho: o menu completo aparece a partir de telas largas (1280 px); abaixo disso usa o botão de menu, e o nome “Brasil Fiscal” não quebra mais em duas linhas.

### 0.3.2 — 2026-10-08
- Painel admin → Configurações: **Configurações pendentes** agora lista as **fontes de dados** sem chave de API (Portal da Transparência, dados.gov.br) ou sem endereço dos arquivos CSV (Receita Federal, Tesouro Nacional), com o botão do site onde a chave é criada e o atalho para cadastrá-la em Fontes de Dados.
- As variáveis do ambiente (Cloudflare) passam para uma seção recolhida, que só abre sozinha se faltar alguma obrigatória.

### 0.3.1 — 2026-10-08
- Painel admin → Configurações: seção **Configurações pendentes** no topo, com “Como obter” e botão para o site onde cada chave é criada (Supabase, Portal da Transparência, dados.gov.br, Upstash) e onde salvar na Cloudflare; as já definidas ficam em **Configuradas**.
- A validação do `CREDENTIALS_ENCRYPTION_KEY` e do `CRON_SECRET` passa a seguir as regras reais do app, e o painel avisa quando o MFA está desativado.

### 0.3.0 — 2026-10-07
- **PWA**: o Brasil Fiscal pode ser instalado na tela inicial (Android, iPhone/iPad e computador), com manifesto, ícones (incluindo ícone adaptável) e atalhos (Para onde vai, Municípios, Rankings).
- Service worker seguro: dados fiscais, APIs e áreas de login/admin nunca vêm de cache; só arquivos estáticos com hash e ícones são guardados. Sem rede, aparece uma página offline explicando o motivo e um aviso “Sem conexão”.
- Botão “Instalar aplicativo” no rodapé (e instrução para iPhone). CSP com `worker-src` e `manifest-src` restritos à própria origem.

### 0.2.7 — 2026-10-07
- Menu **Admin** no cabeçalho do site (desktop e celular), levando ao painel `/admin`.
- Conta administradora provisória criada no banco; guia explica como entrar sem MFA com `ADMIN_REQUIRE_MFA=0` e como trocar a senha.

### 0.2.6 — 2026-10-07
- Diagnóstico do SICONFI: quando a resposta chega mas nenhuma linha é reconhecida (despesa por função, natureza ou dívida), o erro passa a incluir um resumo das colunas e rótulos recebidos (sem valores), visível em `/admin/logs` e `/admin/saude`. A dívida (RGF) deixa de ser salva como “sem dados” nesse caso.

### 0.2.5 — 2026-10-07
- `npm run cf:release` compila o site se ainda não houver build, então não falha quando colocado no campo errado da Cloudflare.
- Guia: nomes dos menus em português (Configurações, Compilação, Variáveis e segredos de compilação), aviso para não confundir
  os campos de compilação e implantação e a seção de variáveis de execução.

### 0.2.4 — 2026-10-07
- Os segredos passam a ser cadastrados em um único lugar (variáveis de build da Cloudflare) e o deploy os envia ao Worker (`npm run cf:release` → `scripts/sync-secrets.mjs`), eliminando a dependência da tela de variáveis de execução.
- Guia (passos 5.2, 5.3 e 6) atualizado.

### 0.2.3 — 2026-10-07
- `/api/health` passa a mostrar a versão em execução e uma lista `invalid` com variáveis definidas em formato errado (ex.: o comando `openssl` colado como valor).
- `CREDENTIALS_ENCRYPTION_KEY` agora aceita também um texto aleatório de 32+ caracteres (além de 32 bytes em base64), facilitando gerar pelo gerenciador de senhas; chaves no formato antigo continuam válidas.
- Guia: esclarece que o valor é o texto gerado (não o comando) e que salvar a variável exige uma implantação.

### 0.2.2 — 2026-10-07
- As chaves públicas do Supabase passam a vir do `wrangler.jsonc`, reduzindo as variáveis a cadastrar manualmente no Worker para 4 (3 secretas + `NEXT_PUBLIC_SITE_URL`).
- A verificação diária deixa de depender de `NEXT_PUBLIC_SITE_URL` (a chamada é em processo).
- Guia: explica a diferença entre variáveis de *build* e de *execução* e como interpretar o `/api/health`.

### 0.2.1 — 2026-10-07
- Novo diagnóstico público `GET /api/health`: mostra quais variáveis estão definidas (nunca os valores) e se o banco responde.
- Corrigido o aviso “Configuração necessária”, que aparecia para qualquer erro cuja mensagem citasse “supabase”; agora só aparece quando as variáveis do servidor realmente faltam, e os demais erros vão para os logs.

### 0.2.0 — 2026-10-07
- Publicação na Cloudflare Workers (OpenNext) com verificação diária por Cron Trigger; GitHub como origem do deploy.
- Guia de implantação passo a passo (GitHub + Cloudflare + Supabase) e modelo de variáveis.
- Número da versão exibido ao lado do nome da ferramenta; `version.md` criado.
- Removido o empacotamento Docker/Caddy e a configuração de Vercel.

### 0.1.0 — 2026-10-07
- Primeira versão completa: consulta sob demanda com cache e persistência progressiva, Source Registry, painel admin
  (ativar/desativar fontes, testar, credenciais cifradas, logs, saúde, cache, auditoria), Query Router com fallback.
- Adaptadores SICONFI, Portal da Transparência, IBGE, dados.gov.br e CSV genérico.
- Telas públicas: Home, R$ 100, Estados, Municípios, Receitas, Despesas, Dívida, Benefícios, Contratos, Rankings,
  Explorador, Glossário e pergunta em linguagem natural.
- Segurança: RLS, CSP/HSTS, MFA, anti-SSRF, rate limit, LGPD (só CNPJ). Acessibilidade WCAG AA verificada com axe.
