#!/bin/bash
# Grava uma leva inteira: escolhe os sons, gera as ondas e confere. O que já existe na pasta não é refeito.
# uso: VOZ_DIR=~/voz tools/vozes/leva.sh <pasta> <tomadas.json>      (4 núcleos, até 12 GB de memória)
AQUI=$(cd "$(dirname "$0")" && pwd); P=$(realpath -m "$1"); T=$(realpath "$2"); L=$P/log; export HF_HUB_OFFLINE=1; mkdir -p "$P/sons" "$P/ondas" "$L"
rm -f "$P/sons/FIM" "$P"/ondas/*.trava "$P"/ondas/*.tmp.wav; C="$VOZ_DIR/amb/chatter/bin/python -I"; O="$VOZ_DIR/amb/ouvir/bin/python -I"
for i in 1 2; do $C "$AQUI/ondas.py" 1 "$P" > "$L/ondas$i.log" 2>&1 & done
$C "$AQUI/gravar.py" 2 "$P" "$T" > "$L/gravar.log" 2>&1 || { echo "gravar.py parou:"; tail -3 "$L/gravar.log"; touch "$P/sons/FIM"; }
for i in 3 4; do $C "$AQUI/ondas.py" 1 "$P" > "$L/ondas$i.log" 2>&1 & done; wait
echo "ondas: $(ls "$P"/ondas/*.wav | wc -l) de $(ls "$P"/sons/*.json | wc -l)"
PARTE=0/2 $O "$AQUI/conferir.py" 2 "$P" > "$L/conferir0.log" 2>&1 & PARTE=1/2 $O "$AQUI/conferir.py" 2 "$P" > "$L/conferir1.log" 2>&1 & wait
$O "$AQUI/chiado.py" 4 "$P" > "$L/chiado.log" 2>&1
grep -hE "^FIM|Error" "$L"/*.log; echo "conferidas: $(wc -l < "$P/conferencia.jsonl")"
