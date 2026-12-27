# Filmes do jogo

Cada fase começa com uma posse (**posse-N**, 10,3 s) e termina com uma festa (**festa-N**, 15,75 s). Na fase 7, a posse-7 é o
lançamento da candidatura: a posse de verdade é a vitória. Roteiro das sete: `docs/ROTEIRO_POSSE_E_FESTA.md`. A última fase termina com um vídeo próprio: **vitoria** (final `presidencia`: apuração na TV, festa na praça e posse no palácio; 28,6 s) ou
**prisao** (final `imperador`: a Polícia Federal chega ao palácio, interrompe a coroação e leva quem estava no trono; 27 s). Quem toma posse, dança, vence ou
é preso é o avatar que a pessoa escolheu, por isso há um arquivo por avatar.

A imagem é feita aqui, com o elenco e as salas do próprio jogo (`tools/blender`), e não tem som nem texto. O resto entra no navegador, em
`src/game/ui/Filme.tsx`, no tempo de `src/game/content/filmes.ts` e `filmes-fases.ts`: narração (as gravações `filme-*` de `tools/vozes`), trilha, legendas e
os letreiros com o nome e os números da partida. Tudo é ficção: nenhum personagem, voz ou cenário imita gente ou lugar de verdade.

## Refazer

```bash
export MEUS10_FILMES=~/filmes BASE_HUMANA=~/base            # pasta de trabalho; base dos personagens (tools/blender)
python tools/filmes/atores.py av1 claudio pedro …           # 1. personagem com esqueleto e rosto
python tools/filmes/cenarios.py praca palacio …             # 2. cenários e objetos (fase 1: cenarios_fases.py posse1 festa1 objetos_fases;
                                                            #    fases 2 a 7: cenarios_fases2.py posse2 festa2 … objetos_cargos)
python tools/filmes/filmar.py v2 --avatar av1 --previa      # 3. rascunho rápido de um plano (--so 7.5,9 para instantes soltos)
python tools/filmes/filmar.py v2 --avatar av1               # 4. quadros finais: 1280×720, 24 por segundo; retoma de onde parou
python tools/filmes/montar.py                               # 5. vídeos, cartazes, trilha e src/game/content/filmes.json
npx vitest run tests/unit/encerramento.test.ts              # 6. tempos, letreiros e lista de arquivos
```

O Python é o do Blender (`bpy` 5.3), com `numpy`, `scipy` e `Pillow`. Os planos `v1 v3 v5 v6` e `p1 p3 p5 p7` valem para todos os
avatares; `v2 v4 v7` e `p2 p4 p6` são filmados uma vez para cada um. Sem placa de vídeo, com 4 núcleos, um quadro sai a cada 2,2 s:
cerca de 50 minutos para o primeiro avatar dos dois filmes e 20 para cada um dos outros.

Quando a câmera é igual para todos (`fixa=True` no plano), do segundo avatar em diante só se filma o retângulo onde a pessoa aparece, que é
colado sobre o quadro do primeiro com a borda esfumada. As medidas ficam em `caixas.json`, na pasta de quadros do primeiro. `--inteiro` desliga.

Confira os planos com o personagem **mais alto (`av5`) e com o coque mais alto (`av2`)** antes de filmar todos: foi assim que apareceram a mão e a cabeça
cortadas pela borda. No aceno final (`v7`), a câmera para mais longe só com os dois mais altos.

Ao montar um cenário, a linha `texto cortado: …` avisa que uma placa, faixa ou carimbo tem letra fora da borda: diminua a letra da arte antes de filmar.

`montar.py --filme … --avatar … --saida <outra pasta>` faz um ensaio sem mexer na lista do jogo. `montar.py --lista` só refaz a lista.

Grave as falas **antes** de marcar o tempo dos planos: a voz de verdade demora mais do que a leitura em silêncio, e uma fala não pode começar com a outra
no ar (o teste do passo 6 confere). Na festa, por exemplo, a música ganhou dois tempos antes do flagrante para a fala do bolo caber (`ANTES`).

Deixe as gravações em `public/audio/vozes` até filmar o **último** avatar. Quem fala perto da pessoa que joga é filmado de novo com cada avatar e, sem a gravação,
sai de boca parada: aconteceu com a Joana em três dos seis. Hoje a filmagem para e diz qual fala falta; para uma prévia sem voz, `SEM_VOZ=1`.

Mudou o tempo de uma fala ou de um letreiro? Só `filmes.ts` ou `filmes-fases.ts`, e refaça a trilha (`trilha.py`), que abaixa a música durante as falas. Mudou o
tempo de um plano ou a boca de alguém? `planos.py`, e filme de novo os planos afetados.

## Programas

| Arquivo | Para quê |
|---|---|
| `atores.py` | personagem do jogo com esqueleto, mãos e as formas de rosto da fala; `--palmas <ator>…` só acerta a cor da palma em atores já montados |
| `cenarios.py` | estúdio, praça, palácio por dentro e por fora, sala do trono, objetos |
| `palco.py` | luz, câmera, movimento, boca no ritmo da gravação, multidão, confete |
| `planos.py` | os 14 planos: quem aparece, o que faz e para onde a câmera olha |
| `filmar.py` | grava os quadros de um plano |
| `trilha.py` | música (escrita nota a nota aqui) e efeitos de som |
| `montar.py` | junta os quadros, comprime e atualiza a lista do jogo |
| `pisca.py` | mede se um vídeo pisca rápido demais (limite da TV: 3 vezes por segundo) |
| `cenarios_fases.py` `planos_fases.py` | a posse e a festa da fase 1, e o que as outras reaproveitam: plateia, assinatura, chapéu, foto |
| `cenarios_fases2.py` `planos_fases2.py` | a posse e a festa das fases 2 a 7: 12 cenários, 103 objetos e 36 cenas |
| `fios.py` | o que balança: corrente, corda, fila de senhas, bandeira |
| `trilha_fases.py` | música e efeitos da posse e da festa; o tema muda de roupa a cada fase. Durante cada fala, a música abaixa o que for preciso para a voz ficar 8,5 dB acima dela e 13 dB acima dos efeitos, e perde mais 7 dB só na faixa das consoantes (1,2 a 5 kHz): sem isso, “Tribunal de Contas” era entendido como “Tribunal de Compras” |

## Regras que os filmes seguem

- **Nada pisca rápido.** Giroflex a 0,95 ciclo por segundo, em transição suave; menos de 3 flashes de imprensa por segundo; letreiro acende uma vez só.
  Meça todo vídeo pronto com `python tools/filmes/pisca.py <vídeos>`: ele termina com erro se passar do limite da TV. Não é só lâmpada que conta: na festa 7, a
  câmera subia depressa pelo bolo de sete andares, e as faixas claras e escuras davam 4,5 piscadas por segundo. Subir devagar e de longe resolveu (0,5).
- **O vídeo é baixado inteiro antes de começar.** Os arquivos estáticos da Cloudflare não respondem a pedidos parciais, que o Safari exige.
- **MP4 (H.264, `crf` 28) para todos; WebM (VP9, `crf` 41) só com o avatar 1**, reserva para navegador sem H.264. São cerca de 4 MB por filme;
  com `crf` 24 seriam 6 MB, sem diferença que se veja. Os vídeos das fases usam 30 e 44: cerca de 1,9 MB cada um, 24% menos, com a mesma cara até
  no rosto ampliado duas vezes (fidelidade SSIM de 0,95 a 0,96, contra 0,96 a 0,97).
- **Papel picado não cobre rosto em imagem parada.** A foto da festa e o cartaz de espera ficam segundos na tela: `rostos_livres` tira da chuva o papel
  que passaria na frente de alguém naquele instante, igual para os seis avatares.
- **Numa cerimônia, quem fala continua sorrindo**, e pele muito clara sob luz branca pede `maquiar` (compare com o retrato do jogo).
- Ninguém entra na tela pela metade: se só o braço de um figurante aparece na borda, tire a pessoa daquele plano.
- **Quem assina fica a 12 cm ou mais da borda da mesa.** Com a câmera no alto, mais perto do que isso as pernas parecem enfiadas no tampo.
- **Luz que atrapalha só uma pessoa ou um objeto não precisa sair da cena.** `sem_luz` tira a pessoa daquela luz (cabelo liso com luz
  forte por trás fica cinza dos lados: aconteceu com o Toninho e com dois personagens de quem joga; olhe as cabeças ampliadas de todos), e `luz_colada` dá ao objeto cópias que andam com ele (o cartaz que voa até a câmera estourava de branco e apagava no último quadro).
- **Objeto feito só para o filme precisa dos mesmos dados dos móveis do jogo** (mapa `uv` e os atributos `cor`, `asp`, `met` e `bri`). Sem eles, sai preto.
- Quem anda, dança ou carrega algo é conferido nos quadros parados **e** em sequência: braço atravessado no corpo quase nunca aparece em um quadro só.
- Com movimento reduzido ou economia de dados, nada começa sozinho: dá para assistir, ler o que é dito ou continuar.

## Licenças

Elenco, salas e móveis: os do jogo (`docs/ASSETS_PENDENTES.md`). Instrumentos da música: FluidR3 GM, de Frank Wen (licença MIT), tocados pelo
FluidSynth. A música e os efeitos são originais.
