# MEUS 10% — assets, vozes e integrações pendentes

Este arquivo separa **o que está concluído**, **o que está preparado** e **o que é provisório/pendente**. Nada abaixo deve ser apresentado como acabamento final.

## Rostos e personagens 3D
| Item | Estado | O que falta |
|---|---|---|
| Personagens 3D (48: 30 com fala, o Gestor, 6 avatares e 11 figurantes) | **Concluído na 0.12.0**, com roupas, cabelos e retratos de 27 deles refeitos na 0.14.0 — esculpidos no Blender sobre malha humana CC0, com esqueleto, expressões, roupas, cabelo e gestos próprios. Origem e licença: `tools/blender/base/LICENCA.md`; ressalvas: `docs/REMASTER.md`. | Sincronia labial por fonema: hoje a boca acompanha o volume da voz. |
| Braço, mão e caneta 3D | **Concluído na 0.12.0** — mão modelada e com esqueleto (uma por avatar), caneta-tinteiro, mesa, papel e carimbo; quatro gestos. | — |
| Retratos 2D | **Concluído na 0.12.0** — 317 imagens geradas do modelo 3D de cada personagem; o desenho SVG antigo fica de reserva se a imagem não carregar. | — |
| Cenários 2D | **Concluído na 0.14.0** — as 36 salas e a vista aérea de cada nível em fotos das próprias salas 3D, com cada personagem e cada estado (fila, falta de remédio, obra, luxo…) numa camada recortada. | — |

## Voz e áudio
| Item | Estado | O que falta |
|---|---|---|
| Voz natural (pt-BR) | **Concluído na 0.15.0** — 30 vozes próprias e todas as falas gravadas (Chatterbox pt-BR, licença MIT), em `public/audio/vozes/`. São vozes criadas por computador; nenhuma imita uma pessoa real. Se uma gravação não carregar, o jogo usa a voz do navegador e avisa na conversa. Processo e medidas: `tools/vozes/LEIA.md`. | Vozes de atores profissionais (opcional). |
| Perfis de voz | Direção de atuação em `src/game/content/characters.ts`; descrição usada para criar cada timbre em `tools/vozes/elenco.py`. | — |
| Normalização de fala | Concluído (`src/game/audio/speech.ts`, testado): valores em R$, percentuais, horas, siglas. | Revisão com locutor. |
| Efeitos e trilha | Concluído, **sintetizados** em tempo real (nenhum arquivo de terceiros). | Trilha composta e mixada por profissional (opcional). |

## Vídeos
| Item | Estado | O que falta |
|---|---|---|
| Encerramento da última fase: vitória e prisão | **Concluído na 0.16.0** — dois filmes de 28 e 27 segundos, com um arquivo por avatar, feitos com o elenco e as salas do jogo. Narração com as vozes dos personagens; música e efeitos originais, com instrumentos FluidR3 GM (Frank Wen, licença MIT). Processo e regras: `tools/filmes/LEIA.md`. | — |
| Posse no começo e festa no fim de cada fase | **Fases 1 a 4 concluídas** (0.17.0 e 0.18.0) — dois vídeos por fase, de 10 e 16 segundos, com um arquivo por avatar e o mesmo processo. Roteiro das sete fases: `docs/ROTEIRO_POSSE_E_FESTA.md`. | Fases 5 a 7. |

## IA
- Resposta do Guardião redigida por IA (`/api/game/guardiao`): **preparada**, requer `ANTHROPIC_API_KEY`. Sem chave, usa respostas escritas. A IA **nunca** altera pontos, saldos, teto, histórico, promoção ou final: a rubrica é calculada pelo motor.

## Dados
- Cenário referenciado em município real: **concluído e testado com fixtures sintéticas**; com Supabase real e fontes reais, depende da validação já descrita em `DATA_SOURCES.md` (parsers do Siconfi/Portal da Transparência). O total de saúde do município é **dado oficial** de referência, **nunca** o orçamento de uma UPA.
- Orçamento da UPA: sempre **estimativa didática** (6% do gasto municipal de saúde, faixa R$ 8–60 mi; padrão fictício R$ 24 mi).

## Escopo da campanha
- Concluído: carreira completa (sete cargos, 48 casos, da UPA à Presidência), quiz, dossiê/confronto, negociação com o Guardião, decisões com confirmação, desvio fictício até 10% por evento, restituição, consequências posteriores, eleição simulada, Caderno, relatório, card de resultado, perfil, salvamento local e na conta, vitrine do patrimônio, a coroação do final "Imperador", os vídeos da vitória e da prisão no fim da carreira e a posse e a festa das fases 1 a 4.
- **Não implementado**: mapa do Brasil jogável, garagem/imóveis, avatar evolutivo, foto/caricatura do jogador, rankings e desafios entre amigos, vídeos no começo e no fim das fases 5 a 7, monetização.

## Salas 3D
- **Concluído na 0.14.0:** 36 salas em corte (sete níveis), corredor, jardim e rua, todas modeladas no Blender no padrão aprovado da Recepção, com luz calculada. Paredes que baixam ao girar, fila, estoque, equipe,
  obra, luxo e abandono visíveis, painel de espera ao vivo, elenco animado com sombra, câmera de conversa e clima. O acabamento é o mesmo nas qualidades Alta, Média e Baixa; mudam a resolução, o relevo das texturas, os efeitos de câmera, as sombras das pessoas e o número de triângulos (na Baixa e ao longe, um terço a menos nas salas e metade nas pessoas).
- **Pendente:** medir quadros por segundo em celular e notebook reais.
- **Arquivos de terceiros:** origem e licença de cada textura, objeto, paisagem, fonte e ícone em `tools/blender/base/LICENCA.md`. Fora das salas, `public/jogo/3d/` ainda tem `venice_sunset_1k.hdr` (Poly Haven, CC0; luz do
  ambiente), `hardwood2_*.jpg` (exemplos do three.js, MIT; tampo da mesa da caneta) e `GlamVelvetSofa.glb` (© 2021 Wayfair LLC, **CC BY 4.0**, com crédito na página inicial; só na página de estudo `/estudo-visual`).
