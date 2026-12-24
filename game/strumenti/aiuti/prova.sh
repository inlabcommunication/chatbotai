#!/bin/bash
# prova.sh nome comando... : lancia una prova lunga e scrive in /tmp/gta/nome.txt (ultima riga "== fine nome uscita N in S s"). Da mandare in sottofondo: (TEMPO=300 setsid strumenti/aiuti/prova.sh nome comando... >/dev/null 2>&1 &)
n=$1; shift; cd "$(dirname "$0")/../.."; mkdir -p /tmp/gta; s=$(date +%s); timeout ${TEMPO:-900} "$@" > /tmp/gta/$n.txt 2>&1; c=$?; echo "== fine $n uscita $c in $(( $(date +%s) - s )) s" >> /tmp/gta/$n.txt
