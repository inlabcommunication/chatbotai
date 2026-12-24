#!/bin/bash
# giro completo: atlante 2, alberi, prova dei gruppi dati
cd /home/user/chatbotai/game; O=/tmp/gta/off/verde; PY=/tmp/gta/ov/bin/python
[ -n "$ATLANTE" ] && $PY -I strumenti/blender/verde_foglie2.py
node strumenti/blender/verde_alberi.mjs 2>/tmp/err.txt | tr '|' '\n' | grep -aE 'arancio|palla|aleppo|conif|bassa|banano|salice|antico|ramp|fiorita|yucca|alto_|MB' || head -30 /tmp/err.txt
node strumenti/blender/verde_prova_alberi.mjs $O "$@" && $PY -I /opt/lavoro/verde/unisci.py $O "$@"
