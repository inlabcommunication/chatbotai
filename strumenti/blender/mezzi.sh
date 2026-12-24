#!/bin/bash
# mezzi.sh nome... : costruisce e impacca nel gioco (3 per volta)
cd "$(dirname "$0")/../.."; O=/opt/lavoro/mezzi/out; mkdir -p $O risorse/auto
uno(){ strumenti/blender.sh strumenti/blender/mezzi_fai.py $1 $2 2>&1 | grep -E "FATTO|Error|error|line [0-9]|^nota" | cut -c1-900; node strumenti/impacca.mjs $2/$1.glb risorse/auto/$1.json --tex 1024 --q ${Q:-80} --meta $2/$1.json; }
export -f uno; printf '%s\n' "$@" | xargs -P3 -I{} bash -c "uno {} $O"
# schede di tutti i mezzi in un solo file (le legge app/attori/auto.js)
python3 -I - <<'P'
import json,glob,os
print('schede',len(I:={os.path.basename(f)[:-5]:json.load(open(f))['meta'] for f in sorted(glob.glob('risorse/auto/*.json')) if not f.endswith('indice.json')}))
open('risorse/auto/indice.json','w').write(json.dumps(I,ensure_ascii=False,separators=(',',':')))
P
