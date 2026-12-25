#!/bin/bash
cd /opt/lavoro/obj/meta
g(){ f=$(basename "$1"); [ -s "$f" ] || (curl -sS -f -L --retry 4 -m 300 -o "$f.part" "https://huggingface.co/datasets/allenai/objaverse/resolve/main/$1" && mv "$f.part" "$f") || echo "NO $f"; }
export -f g; xargs -P 8 -I{} bash -c 'g {}' < /opt/lavoro/obj/elenco.txt; echo fatto
