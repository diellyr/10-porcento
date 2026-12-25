# Vozes dos personagens

As 30 vozes e todas as falas do jogo estão gravadas em `public/audio/vozes/`, com a lista em `src/game/audio/vozes.json` (0.15.0). O dono
do projeto escolheu o **Chatterbox pt-BR** (licença MIT) entre três opções de um piloto.

As vozes são inventadas a partir da descrição de cada personagem (`elenco.py`). **Nenhuma imita uma pessoa real, e não se deve usar
gravação de gente de verdade como referência.** Cada arquivo leva a marca d'água inaudível do Chatterbox (PerTh), que o identifica como
voz artificial. O modelo não roda no navegador (a política de segurança do site não permite), por isso as falas são gravadas antes.

## Mudei uma legenda. E agora?

A gravação antiga deixa de tocar (o jogo usa a voz do navegador nessa fala) e `tests/unit/vozes.test.ts` diz qual fala refazer:

```bash
export VOZ_DIR=~/voz
npx tsx tools/vozes/textos.mts $VOZ_DIR/falas.json             # 1. texto que a voz lê em cada fala
python3 tools/vozes/publicar.py $VOZ_DIR/jogo $VOZ_DIR/falas.json --ver   # 2. lista o que falta em $VOZ_DIR/jogo/refazer.json
tools/vozes/leva.sh $VOZ_DIR/jogo $VOZ_DIR/jogo/refazer.json   # 3. grava, gera a onda e confere (repita 2 e 3 até não faltar nada)
python3 tools/vozes/publicar.py $VOZ_DIR/jogo $VOZ_DIR/falas.json         # 4. corta, iguala o volume e põe no jogo
npx vitest run tests/unit/vozes.test.ts                        # 5. toda fala tem a gravação da legenda atual
```

O passo 2 compara a legenda atual com a que foi gravada. Sem a pasta `$VOZ_DIR/jogo` original, comece com uma vazia: o passo 2 lista as
falas sem gravação nessa pasta, e basta deixar em `refazer.json` as que o teste apontou. As outras gravações do jogo não são tocadas.

## Personagem novo

1. Em `elenco.py`, escreva uma frase de referência calma e a descrição da voz em inglês (idade, tom, jeito). Fala agitada sai aguda demais.
2. `desenhar.py 4 3 fulano` cria três timbres; `tom.py` mostra o tom de cada um.
3. Grave a frase de referência com cada timbre (`"ref"` nas tomadas de `gravar.py`): é isso que dá o sotaque do Brasil.
4. Escolha pelo sotaque, pelo tom e pela distância das outras vozes (`igual.py`: até 0,84 entre personagens diferentes) e salve em `refs/`.

## Programas

| Arquivo | Para quê |
|---|---|
| `elenco.py`, `refs/` | descrição, frase e gravação de referência de cada personagem |
| `desenhar.py`, `tom.py`, `igual.py` | criar timbres; medir o tom; comparar duas vozes |
| `textos.mts` | falas do jogo com o texto que a voz lê: números por extenso, siglas soletradas |
| `lote.py`, `chatter_br.py` | o Chatterbox gravando várias falas ao mesmo tempo no processador |
| `gravar.py` → `ondas.py` → `conferir.py` | escolhe os sons; gera a onda; confere palavras, sotaque, timbre, tom, ritmo e pausas |
| `leva.sh` | roda os três, com quatro núcleos e cerca de 10 GB de memória |
| `publicar.py`, `preparar.py` | escolhe a melhor gravação, corta, iguala o volume (-17 LUFS) e gera o MP3 mono de 64 kbps |
| `ouvir.py` | transcrição e fonemas, para testar a grafia de uma palavra |

NUMEROS

## O que se aprendeu

- O Chatterbox às vezes não para no fim da frase e grava ruído. As palavras saem certas: o corte é feito depois da última. O programa original
  se perde quando a posição no texto dá um salto; `lote.py` corrige isso.
- Siglas precisam de grafia própria: "u bê ésse", "ó ésse", "cê ene pê jota", "três dê". "Cir", "Pib" e "Upa" são lidas como palavras.
- O pacote original grava uma fala por vez, a cerca de 27 s cada. Em lote e com números de 16 bits (`bfloat16`), a mesma máquina leva cerca de um quarto disso, e
  a diferença no som é inaudível (0,01 em média no espectro).
- Sem `torch.no_grad()` e sem devolver a memória ao sistema, o gravador passava de 8 GB e era encerrado.

## Ambiente

Modelos e ambientes ficam fora do repositório, na pasta indicada por `VOZ_DIR`.

| Pasta em `$VOZ_DIR` | Origem no Hugging Face | Uso |
|---|---|---|
| `modelos/chatter-ptbr` | `ResembleAI/Chatterbox-Multilingual-pt-br`, mais `ve.safetensors`, `conds.pt`, `Cangjie5_TC.json` e `grapheme_mtl_merged_expanded_v1.json` de `ResembleAI/chatterbox` | gravar |
| `modelos/Qwen3-TTS-12Hz-1.7B-VoiceDesign` | `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign` (Apache 2.0) | criar timbres |
| `modelos/whisper` | `mobiuslabsgmbh/faster-whisper-large-v3-turbo` | transcrição |
| `modelos/sotaque` | `lgris/portuguese-accent-classifier` | sotaque (Brasil ou Portugal) |
| `modelos/fonemas` | `facebook/wav2vec2-lv-60-espeak-cv-ft` | fonemas (só `ouvir.py`) |

Ambientes Python em `$VOZ_DIR/amb/`: `chatter` (`chatterbox-tts` 0.1.7), `qwen` (`qwen-tts` 0.1.1) e `ouvir` (`faster-whisper` 1.2.1, `transformers`,
`praat-parselmouth`, `librosa`, `jiwer`). O `publicar.py` pede `ffmpeg`, `numpy` e `soundfile`.

## O piloto

Oito falas de quatro personagens em três opções. O dono ouviu e escolheu a B. Os programas estão no commit `cc340ca`.

| | A: Qwen3-TTS 1.7B | **B: Chatterbox pt-BR** | C: VoxCPM2 |
|---|---|---|---|
| Licença | Apache 2.0 | MIT | Apache 2.0 |
| Sotaque do Brasil | 7 de 8 | 8 de 8 | 8 de 8 |
| Gravações aproveitadas | 11 de 25 | 11 de 14 | 10 de 11 |
| Fidelidade à referência (0 a 1) | 0,92 | 0,95 | 0,94 |
