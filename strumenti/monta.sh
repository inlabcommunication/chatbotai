#!/bin/bash
# Monta il filmato girato da strumenti/filmato.mjs: bash strumenti/monta.sh cartella uscita.mp4 musica.mp3 inizio_musica scena scena …
# Tagli netti fra le scene, musica nostra, dissolvenza alla fine.
set -e; D=$1; OUT=$2; MUS=$3; DA=$4; shift 4; L=$D/elenco.txt; : > $L; N=0
for s in "$@"; do for f in $D/${s}_????.jpg; do echo "file '$f'" >> $L; echo "duration 0.0333333" >> $L; N=$((N+1)); done; done
S=$(echo "scale=3; $N/30" | bc); F=$(echo "$S-1.2" | bc)
ffmpeg -y -loglevel error -f concat -safe 0 -i $L -stream_loop -1 -ss $DA -i "$MUS" -vf "fps=30,format=yuv420p,fade=t=in:d=0.5,fade=t=out:st=$F:d=1.2" -af "afade=t=in:d=0.4,afade=t=out:st=$F:d=1.2,volume=0.9" -t $S -c:v libx264 -preset slow -crf ${CRF:-21} -profile:v high -movflags +faststart -c:a aac -b:a 160k "$OUT"
echo "$OUT $N fotogrammi, $S s, $(du -k "$OUT" | cut -f1) KB"
