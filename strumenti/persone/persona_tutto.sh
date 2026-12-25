#!/bin/bash
# Fa una o piu persone dall'inizio alla fine: strumenti/persone/persona_tutto.sh nico uomo01 ...   (2 alla volta)
cd "$(dirname "$0")/../.." || exit 1; L=/opt/lavoro/persone/lav
mkdir -p "$L"
una() { n=$1; strumenti/blender.sh strumenti/blender/persone_blender.py $n > $L/$n.log 2>&1 || { echo "$n FALLITO"; grep -v '^$' $L/$n.log | tail -8; return; }; node strumenti/persone/persona_finale.mjs $n; }
export -f una; export L; printf '%s\n' "$@" | xargs -P ${INSIEME:-2} -I{} bash -c 'una {}'
