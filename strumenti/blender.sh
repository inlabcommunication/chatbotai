#!/bin/bash
# Blender in fila: al massimo 3 insieme, 2 processori ciascuno, 170 secondi. Uso: strumenti/blender.sh script.py [argomenti]
# Dentro lo script gli argomenti stanno in sys.argv dopo "--". Serve Blender 4.5 in $BLENDER (o /opt/lavoro/blender/blender).
B=${BLENDER:-/opt/lavoro/blender/blender}; mkdir -p /tmp/posti-blender
while :; do for i in 1 2 3; do exec 9>/tmp/posti-blender/$i; if flock -n 9; then S=$1; shift; nice -n 10 timeout ${TEMPO:-170} "$B" -b -t 2 --python-exit-code 3 -P "$S" -- "$@" 2>&1 | grep -vE "^(Fra:|Read |Saved:|Blender 4|\[INFO|INFO:|WARN|\[WARN|$)|Draco|numpy" ; exit ${PIPESTATUS[0]}; fi; exec 9>&-; done; sleep 0.7; done
