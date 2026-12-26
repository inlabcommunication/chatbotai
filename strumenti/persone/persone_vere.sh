#!/bin/bash
# Persone vere (vedi persone_vere.json): scarica dalla raccolta quello che serve, converte, impacca e butta le trame grandi. strumenti/persone/persone_vere.sh nome...
cd "$(dirname "$0")/../.." || exit 1; export ROCKETBOX=${ROCKETBOX:-/home/user/microsoft/microsoft-rocketbox/Assets/Avatars} L=/opt/lavoro/persone/lav; mkdir -p $L
una() { n=$1; m=$(python3 -c "import json,sys;print(json.load(open('strumenti/persone/persone_vere.json'))['persone'][sys.argv[1]]['modello'])" $n); R=$(dirname "$(dirname "$ROCKETBOX")"); D=
  while read -r f; do D=$R/$(dirname "$(dirname "$f")"); mkdir -p "$R/$(dirname "$f")"; [ -s "$R/$f" ] || { git -C "$R" show "HEAD:$f" > "$R/$f.tmp$$" && mv "$R/$f.tmp$$" "$R/$f"; }; done < <(git -C "$R" ls-tree -r HEAD --name-only Assets/Avatars | grep "/$m/" | grep -E "Export/${m}_facial.fbx|Textures/.*_(color|normal|specular)(_a)?.tga")
  strumenti/blender.sh strumenti/blender/persone_vere.py $n > $L/$n.log 2>&1 && grep -q FATTO $L/$n.log || { echo "$n FALLITO"; tail -5 $L/$n.log; return; }
  node strumenti/persone/persona_finale.mjs $n 2>&1 | tail -1; [ -z "$TIENI" ] && rm -f "$D"/Textures/*.tga; }
export -f una; printf '%s\n' "$@" | xargs -P ${INSIEME:-3} -I{} bash -c 'una {}'
