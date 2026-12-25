#!/bin/bash
# fai.sh nome [tex]: costruisce, impacca
cd "$(dirname "$(realpath "$0")")/../.."; for n in "$@"; do strumenti/blender.sh strumenti/blender/luoghi_$n.py | grep -v "^$" | grep -vE "INFO|quit" | tail -8; python3 /opt/lavoro/luoghi/soglia.py /opt/lavoro/luoghi/glb/$n.glb; node strumenti/impacca.mjs /opt/lavoro/luoghi/glb/$n.glb risorse/luoghi/$n.json --tex 1024 --q ${QU:-74} --meta /opt/lavoro/luoghi/glb/$n.meta.json 2>&1 | grep "triangoli" | cut -c1-400; done
