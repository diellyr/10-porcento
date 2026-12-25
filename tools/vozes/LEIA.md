# Vozes dos personagens

**Estado (2026-12-25): piloto pronto, aguardando a escolha do dono do projeto.** Nada disso está no jogo ainda: ele continua com a
voz do navegador. Só depois da escolha as 524 falas fixas são gravadas em `public/audio/vozes/` (o jogo já sabe tocá-las, e a boca
segue o volume do arquivo).

As vozes são inventadas a partir da descrição de cada personagem (`src/game/content/characters.ts`). **Nenhuma imita uma pessoa real, e
não se deve usar gravação de gente de verdade como referência.** Os arquivos precisam ser gravados antes: a política de segurança do
site não permite rodar o modelo de voz no navegador.

## As três opções do piloto

Oito falas de quatro personagens (`falas_piloto.py`), sempre com a mesma voz de referência (`refs/`).

| | A: Qwen3-TTS 1.7B | B: Chatterbox pt-BR | C: VoxCPM2 |
|---|---|---|---|
| Licença | Apache 2.0 | MIT | Apache 2.0 |
| Palavras certas | 8 de 8 | 8 de 8 | 8 de 8 |
| Sotaque do Brasil | 7 de 8 | 8 de 8 | 8 de 8 |
| Gravações aproveitadas | 11 de 25 | 11 de 14 | 10 de 11 |
| Fidelidade à referência (0 a 1) | 0,92 | 0,95 | 0,94 |
| Variação do tom (semitons, 5% a 95%) | 12,6 | 12,5 | 15,3 |
| Som gerado | 24 kHz | 24 kHz | 48 kHz |
| Tempo por fala (4 núcleos, sem placa de vídeo) | 20 a 28 s | cerca de 27 s | cerca de 60 s |

As medidas são automáticas e não dizem se a voz é agradável; isso é decidido ouvindo. A fidelidade usa o reconhecedor de voz do próprio
Chatterbox, o que pode favorecer a opção B.

O que se aprendeu:

- **A** escorrega para o sotaque de Portugal nas vozes masculinas; pedir "português do Brasil" na instrução não resolve.
- **B** às vezes não para no fim da frase e grava ruído. As palavras saem certas: `fim.py` mostra onde termina a última e o resto é
  cortado. Toda gravação leva uma marca d'água inaudível (PerTh) que identifica voz artificial.
- **C** só é estável no modo de continuação (referência e o texto dela), que é o de `gravar.py`. Com instrução de emoção entre parênteses,
  a voz muda de uma gravação para outra e "Secretaria" vira "secretária".

## Como repetir

Modelos e ambientes ficam fora do repositório, na pasta indicada por `VOZ_DIR` (cerca de 18 GB). Use um modelo por vez: três
carregados ao mesmo tempo estouraram 15 GB de memória.

| Pasta em `$VOZ_DIR` | Origem no Hugging Face | Uso |
|---|---|---|
| `modelos/Qwen3-TTS-12Hz-1.7B-VoiceDesign` | `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign` | desenhar timbres |
| `modelos/Qwen3-TTS-12Hz-1.7B-Base` | `Qwen/Qwen3-TTS-12Hz-1.7B-Base` | opção A |
| `modelos/chatter-ptbr` | `ResembleAI/Chatterbox-Multilingual-pt-br`, mais `ve.safetensors`, `conds.pt`, `Cangjie5_TC.json` e `grapheme_mtl_merged_expanded_v1.json` de `ResembleAI/chatterbox` | opção B e sotaque das referências |
| `modelos/voxcpm2` | `openbmb/VoxCPM2` | opção C |
| `modelos/whisper` | `mobiuslabsgmbh/faster-whisper-large-v3-turbo` | transcrição |
| `modelos/sotaque` | `lgris/portuguese-accent-classifier` | sotaque (Brasil ou Portugal) |

Ambientes Python em `$VOZ_DIR/amb/`: `qwen` (`qwen-tts` 0.1.1), `chatter` (`chatterbox-tts` 0.1.7), `vox` (`voxcpm` 2.0.3) e `ouvir`
(`faster-whisper` 1.2.1, `transformers`, `praat-parselmouth`, `librosa`, `jiwer`). O `preparar.py` pede `ffmpeg` e `numpy`.

```bash
export VOZ_DIR=~/voz HF_HUB_OFFLINE=1
$VOZ_DIR/amb/qwen/bin/python -I desenhar.py 4 3 cornelio                       # 1. timbre a partir da descrição (elenco.py)
$VOZ_DIR/amb/chatter/bin/python -I abrasileirar.py 4 cornelio:cornelio-0:50    # 2. o mesmo timbre com sotaque do Brasil → refs/
$VOZ_DIR/amb/vox/bin/python -I gravar.py C 4 guardiao-corte.g1:20              # 3. grava a fala (A, B ou C)
$VOZ_DIR/amb/ouvir/bin/python -I conferir.py $VOZ_DIR/piloto/C-*.wav           # 4. palavras, sotaque, tom, ritmo e pausas
$VOZ_DIR/amb/chatter/bin/python -I igual.py s.json refs/guardiao.wav=$VOZ_DIR/piloto/C-guardiao-corte.g1-20.wav   # 5. é a mesma voz?
python3 -I preparar.py entrada.wav saida.mp3                                   # 6. apara, iguala o volume (-17 LUFS) e gera o MP3
```

Uma gravação serve quando as palavras estão certas, o sotaque passa de 0,9, a fidelidade passa de 0,88 e o tom fica perto do da referência.

## O que falta depois da escolha

1. Desenhar as outras 26 vozes e conferir uma a uma.
2. Escrever o texto falado das 52 falas com "(a)", sem marcar o gênero de quem joga, e a leitura de siglas (UBS, CIR, OS, PIB).
3. Gravar, conferir e refazer o que não passar; gerar os MP3 e o `manifest.json`.
4. Testar no jogo publicado, no computador e no celular.
