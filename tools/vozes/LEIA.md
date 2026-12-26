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
| `chiado.py` | segunda opinião do sotaque: mede no som o "tchi" e o "dji" do Brasil |
| `leva.sh` | roda os quatro, com quatro núcleos e até 12 GB de memória |
| `andamento.py` | barra de progresso da leva |
| `publicar.py`, `preparar.py` | escolhe a melhor gravação, corta, iguala o volume (-17 LUFS) e gera o MP3 mono de 64 kbps |
| `ouvir.py` | transcrição e fonemas, para testar a grafia de uma palavra |

## Como ficou (527 falas da versão 0.15.0, 55 da 0.16.0, 8 da 0.17.0 e 24 da 0.18.0)

| | |
|---|---|
| Falas no jogo | 614, de 30 personagens: 79 minutos, 38 MB; em média 7,7 s e 61 KB por fala |
| Gravações feitas para chegar nelas | 985 (582 na primeira rodada, 257 refeitas, 23 para as 8 falas da posse e da festa da fase 1 e 123 para as 47 das fases 2 a 7, que entram no jogo aos poucos) |
| Palavras (as 527 primeiras) | 444 transcritas iguais à legenda; em 72 a diferença é só de acento ou a legenda explica o som tão bem quanto; 11 aceitas lendo o que foi transcrito (trocas de som quase igual, como “reuniu os” por “reuni os”) |
| Começo e fim | reouvidos no arquivo final das 582, sem palavra comida; as da posse e da festa, transcritas já misturadas com a música |
| Sotaque | aprovadas pelo classificador ou pelo chiado do “ti/di”; 5 ficaram sem prova, porque a frase não tem “ti/di” (`n3-guardiao-rateio.r0`, `n4-bento-metas.i1`, `n6-ramiro-orcamento.r1`, `n7-augusto-despedida.i0`, `fim.legado`) |
| Semelhança com o timbre do personagem | mediana 0,93; a menor, 0,83 |
| Volume | entre -19,3 e -17,4 LUFS, pico até -0,6 dBFS |

**Fala de vídeo tem hora para acabar.** `textos.mts` calcula quanto tempo cada uma tem até a próxima (`cabe`), e `publicar.py` faz caber: apara as pontas, encurta as pausas para
0,22 s e, só se ainda faltar, apressa a fala em até 15%, sem mudar o tom. E a gravação que já está no jogo não sai por décimos de nota: a boca do vídeo foi filmada com ela.

Nenhuma medida diz se a voz soa **natural**: isso só o ouvido decide. As aceitas à mão (essas 11 e as 5 sem prova de sotaque) ficam em `<pasta>/aceitas.json`.

O encerramento de cada fase já teve o nome e os números da partida dentro da frase. Frase que muda não tem gravação, e o fim das fases tocava a voz do navegador.
Por isso as frases de `src/game/content/encerramento.ts` são fixas e os números aparecem em etiquetas no balão. Um teste percorre os encerramentos das sete fases e cobra a gravação de cada fala.

## O que se aprendeu

- O Chatterbox às vezes não para no fim da frase e grava ruído. As palavras saem certas: o corte é feito depois da última. O programa original
  se perde quando a posição no texto dá um salto; `lote.py` corrige isso.
- **O programa original encerra 0,2 s depois do último sinal do texto e corta a última sílaba das vozes lentas** (25 das 527). `lote.py` espera 0,44 s (`CAUDA`), e
  `publicar.py` recusa a gravação que acaba com o som ainda alto ("fim cortado").
- **O relógio da transcrição erra a primeira palavra quando há uma pausa depois dela** ("Documento.", "Presidente."), e o corte a comia. `conferir.py` agora ouve em separado o
  som que vier antes do corte.
- Siglas precisam de grafia própria: "u bê ésse", "ó ésse", "cê ene pê jota", "três dê". "Cir", "Pib" e "Upa" são lidas como palavras.
- O pacote original grava uma fala por vez, a cerca de 27 s cada. Em lote e com números de 16 bits (`bfloat16`), a mesma máquina leva cerca de um quarto disso, e
  a diferença no som é inaudível (0,01 em média no espectro).
- Sem `torch.no_grad()` e sem devolver a memória ao sistema, o gravador passava de 8 GB e era encerrado. O gerador de ondas também cresce: acima de
  3 GB ele recomeça sozinho de onde parou. Outro programa pesado ao mesmo tempo deixa a gravação até dez vezes mais lenta.
- **O classificador de sotaque erra com voz grave.** Ele reprovou 72 das 527 primeiras gravações. O som diz outra coisa: em 46 delas o "ti" e o "di" saem
  "tchi" e "dji", como no Brasil. Vozes reais confirmam a medida: 65 a 170 ms de chiado em 14 pessoas do Brasil, 0 a 10 ms numa voz de Portugal.
- **A transcrição também erra**, sobretudo em nomes ("Iara", "Osvaldo") e palavras curtas. Por isso `conferir.py` pergunta ao mesmo modelo se a legenda também serve para o que
  se ouve (`duvida`). Perto de zero, a fala está certa; abaixo de -2,5, grava-se outra vez.

## Ambiente

Modelos e ambientes ficam fora do repositório, na pasta indicada por `VOZ_DIR`.

| Pasta em `$VOZ_DIR` | Origem no Hugging Face | Uso |
|---|---|---|
| `modelos/chatter-ptbr` | `ResembleAI/Chatterbox-Multilingual-pt-br`, mais `ve.safetensors`, `conds.pt`, `Cangjie5_TC.json` e `grapheme_mtl_merged_expanded_v1.json` de `ResembleAI/chatterbox` | gravar |
| `modelos/Qwen3-TTS-12Hz-1.7B-VoiceDesign` | `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign` (Apache 2.0) | criar timbres |
| `modelos/whisper` | `mobiuslabsgmbh/faster-whisper-large-v3-turbo` | transcrição |
| `modelos/sotaque` | `lgris/portuguese-accent-classifier` | sotaque (Brasil ou Portugal) |
| `modelos/fonemas` | `facebook/wav2vec2-lv-60-espeak-cv-ft` | onde está cada som (`chiado.py`, `ouvir.py`) |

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
