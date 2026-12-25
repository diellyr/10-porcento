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
| Voz natural (pt-BR) | **Pendente**. O jogo tenta, nesta ordem: arquivo gravado (`public/audio/vozes/<conversa>.<nó>.mp3` listado em `manifest.json`) → voz neural sob demanda (`/api/game/tts`, ElevenLabs, com cache em Storage e limite diário) → voz do navegador (**provisória**, sinalizada na interface) → apenas legenda. | Definir o fornecedor/gravar: `ELEVENLABS_API_KEY` e um ID de voz por personagem em `TTS_VOICE_JOANA`, `TTS_VOICE_CELIA`, `TTS_VOICE_GUARDIAO`, `TTS_VOICE_TONINHO`, `TTS_VOICE_JUNINHO`, `TTS_VOICE_ROBERTO`, `TTS_VOICE_ANA`, `TTS_VOICE_BENTO`, `TTS_VOICE_CORNELIO`. **Nenhum ID de voz foi inventado.** |
| Perfis de voz | Definidos como direção de atuação em `src/game/content/characters.ts`. | Teste de audição e ajuste com a voz final. |
| Normalização de fala | Concluído (`src/game/audio/speech.ts`, testado): valores em R$, percentuais, horas, siglas. | Revisão com locutor. |
| Efeitos e trilha | Concluído, **sintetizados** em tempo real (nenhum arquivo de terceiros). | Trilha composta e mixada por profissional (opcional). |

## IA
- Resposta do Guardião redigida por IA (`/api/game/guardiao`): **preparada**, requer `ANTHROPIC_API_KEY`. Sem chave, usa respostas escritas. A IA **nunca** altera pontos, saldos, teto, histórico, promoção ou final: a rubrica é calculada pelo motor.

## Dados
- Cenário referenciado em município real: **concluído e testado com fixtures sintéticas**; com Supabase real e fontes reais, depende da validação já descrita em `DATA_SOURCES.md` (parsers do Siconfi/Portal da Transparência). O total de saúde do município é **dado oficial** de referência, **nunca** o orçamento de uma UPA.
- Orçamento da UPA: sempre **estimativa didática** (6% do gasto municipal de saúde, faixa R$ 8–60 mi; padrão fictício R$ 24 mi).

## Escopo da campanha
- Concluído: carreira completa (sete cargos, 48 casos, da UPA à Presidência), quiz, dossiê/confronto, negociação com o Guardião, decisões com confirmação, desvio fictício até 10% por evento, restituição, consequências posteriores, eleição simulada, Caderno, relatório, card de resultado, perfil, salvamento local e na conta, vitrine do patrimônio e a coroação do final "Imperador".
- **Não implementado**: mapa do Brasil jogável, garagem/imóveis, avatar evolutivo, foto/caricatura do jogador, rankings e desafios entre amigos, vídeos, monetização.

## Salas 3D
- **Concluído na 0.14.0:** 36 salas em corte (sete níveis), corredor, jardim e rua, todas modeladas no Blender no padrão aprovado da Recepção, com luz calculada. Paredes que baixam ao girar, fila, estoque, equipe,
  obra, luxo e abandono visíveis, painel de espera ao vivo, elenco animado com sombra, câmera de conversa e clima. O acabamento é o mesmo nas qualidades Alta, Média e Baixa; mudam a resolução, o relevo das texturas, os efeitos de câmera, as sombras das pessoas e o número de triângulos (na Baixa e ao longe, um terço a menos nas salas e metade nas pessoas).
- **Pendente:** medir quadros por segundo em celular e notebook reais.
- **Arquivos de terceiros:** origem e licença de cada textura, objeto, paisagem, fonte e ícone em `tools/blender/base/LICENCA.md`. Fora das salas, `public/jogo/3d/` ainda tem `venice_sunset_1k.hdr` (Poly Haven, CC0; luz do
  ambiente), `hardwood2_*.jpg` (exemplos do three.js, MIT; tampo da mesa da caneta) e `GlamVelvetSofa.glb` (© 2021 Wayfair LLC, **CC BY 4.0**, com crédito na página inicial; só na página de estudo `/estudo-visual`).
