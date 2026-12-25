# Dados oficiais e vozes — como alimentar o jogo

> **Jeito mais fácil: painel Admin → "Jogo · MEUS 10%"** (`/admin/jogo`). Lá você vê o estado do banco, testa as APIs, cadastra as chaves,
> escolhe as vozes, pré-carrega as 27 capitais e gera as falas — tudo pelo navegador, sem rodar comando. As seções abaixo (scripts) são a alternativa local.

**Já vem pré-configurado:** SICONFI e IBGE (sem chave), endereços, limites, cache e, desde a 0.15.0, **todas as falas gravadas** (sem chave e sem custo).
**Pendente com você (não há como automatizar):** chave do Portal da Transparência, token do dados.gov.br e, se quiser, chave da Anthropic (respostas do Guardião) e do ElevenLabs (trocar as vozes).
Cada uma é colada em *Configurar* da fonte; fica cifrada e nunca é exibida de novo. Variáveis de ambiente continuam valendo como alternativa.

Os passos abaixo rodam **no seu computador** (precisam de internet aberta e, no caso do ElevenLabs, de uma chave).
Nenhuma chave vai para o repositório.

## 1. Dados oficiais (Siconfi/Tesouro) das 27 capitais

O site já consulta a fonte sob demanda: cada município escolhido em "Nova partida" faz `/api/game/scenario` buscar a despesa de saúde (DCA Anexo I-E),
salvar os fatos com a origem e congelar o cenário. Para **pré-carregar** as capitais de uma vez:

```bash
npm run game:preload -- https://10-porcento.diellyr.workers.dev          # as 27 capitais
npm run game:preload -- https://10-porcento.diellyr.workers.dev SP,RJ    # só algumas UFs
```

- Espera 6 s entre capitais (limite de 12 consultas/min por IP) e repete se receber 429.
- Imprime, por capital, se veio dado oficial (valor e ano) ou "sem dado" — ausência de dado nunca vira zero.
- Pré-requisito: `SUPABASE_SERVICE_ROLE_KEY` já configurada na Cloudflare (sem ela o site não grava no banco).

## 2. Vozes dos personagens

As 30 vozes e as falas já vêm gravadas no projeto: `public/audio/vozes/<conversa>.<fala>.mp3`, com a lista em
`src/game/audio/vozes.json`. Foram feitas com o Chatterbox pt-BR (licença MIT), em português do Brasil. São vozes criadas por
computador, nenhuma imita uma pessoa real, e cada arquivo leva uma marca d'água inaudível que o identifica como voz artificial.

- **Ordem de uso no jogo:** gravação → voz neural do servidor (só com conta e chave do ElevenLabs) → voz do navegador → só legenda.
- **Mudou uma legenda?** A gravação antiga deixa de tocar, para a voz não dizer uma coisa e a tela outra, e o teste
  `tests/unit/vozes.test.ts` acusa a fala. Grave de novo com `tools/vozes/` (passo a passo em [`tools/vozes/LEIA.md`](../tools/vozes/LEIA.md)).

### Trocar por vozes do ElevenLabs (opcional)

```bash
npm run game:voices -- --dry --force                                                  # lista o que seria gerado, sem chave
ELEVENLABS_API_KEY=... TTS_VOICE_CELIA=... npm run game:voices -- --who celia --force  # só as falas da Dona Célia
```

- Sem `--force`, gera apenas falas sem gravação ou com a legenda alterada. `--only guardiao-corte,abertura` limita a conversas.
- Faça commit de `public/audio/vozes/` e de `src/game/audio/vozes.json` e publique.
- Escolha as vozes seguindo a "direção de voz" de cada personagem (página `/elenco`); o ID entra na variável `TTS_VOICE_<PERSONAGEM>`.
- As vozes escolhidas em *Admin → Jogo* só são usadas em falas sem gravação.
