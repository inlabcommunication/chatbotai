#!/bin/bash
# vedi.sh uscita.jpg uid...  : scarica (se serve) e rende i modelli in griglia, stampando misure/nodi
o=$1; shift; cd /opt/lavoro/obj; python3 -I scarica.py "$@"; f=(); for u in "$@"; do [ -s glb/$u.glb ] && f+=(/opt/lavoro/obj/glb/$u.glb); done
timeout 170 /opt/lavoro/blender/blender -b -P provini.py -- "$o" "${f[@]}" 2>&1 | grep -E "^MODELLO|^ERR" | cut -c1-420
