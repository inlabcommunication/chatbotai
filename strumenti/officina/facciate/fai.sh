#!/bin/bash
# modelli + pacco. Uso: fai.sh [nomi]
cd /home/user/chatbotai/game; strumenti/blender.sh strumenti/blender/facciate_moduli.py "$@" > /opt/lavoro/facciate/uscita.txt 2>&1 || { tail -5 /opt/lavoro/facciate/uscita.txt; exit 1; }
node strumenti/impacca.mjs /opt/lavoro/facciate/facciate.glb risorse/kit/facciate.json --tex 2048 --q 84 --meta /opt/lavoro/facciate/meta.json 2>&1 | grep -v "quantize:\|prune:"
node strumenti/blender/facciate_lontano.mjs
