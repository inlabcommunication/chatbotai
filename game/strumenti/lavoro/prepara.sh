#!/bin/bash
# Prepara una copia nuova del progetto: bash strumenti/lavoro/prepara.sh [zip con le foto dell'utente]
# Installa le librerie, il Python per i dati del paese (/tmp/gta/ov/bin/python), apre i dati della carta e mette le foto in foto_utente/ (fuori da git).
set -e; [ -n "$1" ] && ZIP=$(realpath "$1"); cd "$(dirname "$0")/../.."; mkdir -p /tmp/gta
[ -d node_modules ] || npm ci --no-audit --no-fund
[ -x /tmp/gta/ov/bin/python ] || { python3 -m venv /tmp/gta/ov; /tmp/gta/ov/bin/pip -q install numpy scipy shapely pillow mapbox_earcut; }
[ -d strumenti/mondo/dati/mondo ] || { mkdir -p strumenti/mondo/dati; tar -xJf strumenti/mondo/dati.tar.xz -C strumenti/mondo/dati; }
if [ -n "$ZIP" ]; then T=$(mktemp -d); unzip -q -o "$ZIP" -d "$T"; C=$(find "$T" -name punti_foto.csv | head -1); [ -n "$C" ] || { echo "nello zip manca punti_foto.csv"; exit 1; }; mkdir -p foto_utente; cp -r "$(dirname "$C")"/. foto_utente/; rm -rf "$T"; fi
echo "foto: $(ls foto_utente 2>/dev/null | grep -cE '^[A-Z]_[0-9]{3}_') (devono essere 104)"; node strumenti/prove/schede.mjs tutte | tail -1; echo "pronto"
