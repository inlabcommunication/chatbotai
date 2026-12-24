# Copioni e appunti delle officine 3D

Copie dei piccoli copioni di lavoro usati per fare i modelli. Nei percorsi, `/home/user/chatbotai/game` e' la cartella del gioco, `/opt/lavoro` l'officina (non salvata), `/tmp/gta` una cartella di appoggio.

# luoghi
Fatti: masseria chiesa_madre castello padel viadotto locomotiva comune stazione chiesa_rosario (risorse/luoghi).
Rilancio: python strumenti/blender/luoghi_trame.py ; /opt/lavoro/luoghi/fai.sh <nomi> ; python3 minimi.py ; foto.sh luogo nodo ora nome da a fov ; foglio.py

Piazza De Gasperi (rifatta dalle foto vere): chiesa_madre (= San Pietro), porta_orologio, castello (con muraglia, rampa, terrapieno).
Rilancio: ov/bin/python strumenti/blender/luoghi_trame_piazza.py (DOPO luoghi_trame.py, che altrimenti riscrive scritta_chiesa_madre) ; fai.sh chiesa_madre porta_orologio ; QU=54 fai.sh castello ; node strumenti/indice-luoghi.mjs
Prove: scratchpad/off/piazza/giro.mjs (foto libere nel gioco), cammina.mjs (gradini e urti lungo passaggio, scalinata, rampa). Terreno sotto i modelli letto da scratchpad/paese/pianta.json: se cambia, rilanciare.

Scalinata, stadio, stazione_fs, tensostruttura, viadotto rifatto (dalle foto dell'utente): trame `PY strumenti/blender/luoghi_trame_fuori.py`; `QU=56 /opt/lavoro/luoghi/fai_fuori.sh scalinata stadio stazione_fs tensostruttura viadotto`; `node strumenti/indice-luoghi.mjs`; prova dei passi e foto: `node /opt/lavoro/luoghi/cammina.mjs`. Le quote vere stanno in terra.json.
Edifici pubblici (comune stazione poste materna) rifatti dalle foto vere: trame con ov/bin/python strumenti/blender/luoghi_trame_pubblici.py ; fai.sh comune stazione poste materna ; node strumenti/indice-luoghi.mjs ; controlli in pubblici/: viste.mjs (foto da altezza uomo nel gioco), porte.py (si arriva alle porte?), muri.py (muretti della carta dentro le impronte).
Chiese moderne (rosario, madonna_grazie, evangelica) rifatte dalle foto: $PY strumenti/blender/luoghi_chiese_trame.py ; /opt/lavoro/luoghi/fai.sh <nome> ; node strumenti/indice-luoghi.mjs. Misure dalle foto: /opt/lavoro/luoghi/chiese/f_*.py (solutore tara3d.py)

# verde
# verde: FATTO (materiali e alberi, piu' le 12 specie viste nelle foto del paese)
- PY=/tmp/gta/ov/bin/python
- grezzi mat/ (strumenti/blender/verde_scarica.py)
- materiali: $PY -I strumenti/blender/verde_materiali.py ; prova: node strumenti/blender/verde_prova_mat.mjs cartella
- alberi: $PY -I strumenti/blender/verde_foglie.py ; $PY -I strumenti/blender/verde_foglie2.py ; node strumenti/blender/verde_alberi.mjs
- prova: node strumenti/blender/verde_prova_alberi.mjs cartella via alte giardino muretto arancio_vicino misto (anche con _lod1 e _lontano)
- tutto insieme: ATLANTE=1 /opt/lavoro/verde/giro.sh via alte giardino muretto  (foglio in scratchpad/off/verde/_foglio.jpg)
- alberi_prima.json e verde_alberi_prima.mjs: copie di prima delle specie nuove
- da fare se avanza: ulivo_antico con tronco piu' chiaro, estremita' tonde per la siepe fiorita, oleandro e agrume vecchi meno a palla

# facciate
Facciate: script in game/strumenti/blender/facciate_{quadri,tinte,moduli}.py. Rilancio: quadri (blender, 2 per volta: 170 s al massimo) -> tinte (python con scipy) -> /opt/lavoro/facciate/fai.sh (modelli + pacco kit/facciate.json + viste lontane, 60 s).
77 moduli: i 43 di prima intatti + 34 del paese vero (elenco in facciate_moduli.py dopo "paese vero"). vetro_c e' 1024x2048 (nuovi quadri: moda, moderna, atrio, bar) quindi --tex 2048 e ALTO=2048 nelle uv.
Prova: node strumenti/blender/facciate_muro.mjs foto.jpg [--medio] [--ora 14.5] modulo:#tinta:sx,sy ... / seconda fila (muro col foro vero, ringhiere ripetute per vedere i giunti).
FATTO tutto; facoltativo: altri quadri di negozi, versioni medie piu' ricche.

# mezzi
Mezzi: script in game/strumenti/blender/mezzi_*.{py,sh,mjs,js}. Tabella: mezzi_tabella.py. Rilancio: mezzi.sh nome...; foto: node mezzi_foto.mjs.
Prima volta: python mezzi_scritte.py /opt/lavoro/mezzi/tex (targa, faro, livrea). Grezzi in /opt/lavoro/obj/glb.
16 mezzi consegnati, crediti e indice scritti. Rifare: strumenti/blender/mezzi.sh nome... Foto: mezzi_foto.mjs

# persone
Persone: elenco in game/strumenti/blender/persone_elenco.py; una o piu: game/strumenti/persone/persona_tutto.sh nome... (INSIEME=3)
Foto: node strumenti/persone/persone_foto.mjs foto.png nome[@clip:t:persone/animazioni] --vista figura,viso,dietro
lav/ = grezzi e registri. Tinte: strumenti/persone/tinte.js

# locali
Fatto: 8 pacchi. capone, arteoro, mixo + mixo2 (seconda meta' della facciata, casa accanto) rifatti dalle foto vere: disegno in strumenti/blender/locali_veri.mjs; sublime, paresteta, diram (giallo/nero, ingranaggio), benzina in locali_fai.mjs. Rilancio: node strumenti/blender/locali_fai.mjs [nome]; node strumenti/indice-luoghi.mjs; foto: node strumenti/blender/locali_foto.mjs uscita '[["mixo",0,5,18]]'. Da fare: marchi ufficiali; indirizzo e facciata veri di diram, sublime, paresteta.

# arredo
FATTO: risorse/arredo/citta.json e mano.json completi, crediti/arredo.json.
Rilancio: cd game && node strumenti/blender/arredo_genera.mjs [citta|mano]  (sorgenti arredo_*.mjs; texture in /opt/lavoro/arredo/tex e leaf)
AGGIUNTI (dalle foto del paese) 30 oggetti in fondo a "citta": sezione "dalle foto del paese". Tessere nuove con dopo:true (in coda, i vecchi oggetti restano identici: node /opt/lavoro/arredo/pari.mjs citta_prima.json <nuovo>).
Fogli di prova: /opt/lavoro/arredo/v.sh uscita.png "opzioni" nomi... ; foglio.py unisce foto e ritagli.

# animazioni
Fatto: 92 clip in risorse/persone/animazioni.json, crediti/animazioni.json.
Rilancio (da game/): `python3 -I strumenti/blender/animazioni_scarica.py [100style-glb]` (grezzi), `node strumenti/blender/animazioni_fai.mjs` (tutto + controllo numerico), `node strumenti/blender/animazioni_foto.mjs foglio.jpg --corpo persone/nico clip...` (foto), `animazioni_stecchi.mjs` (figure veloci).
Letture gia convertite in letti/ (cancellare se si cambia leggi() nella lib).
Da migliorare se serve: spinge, padel_dritto/smash (piedi scivolano un po'), auto_* provate senza auto vera.

# materiali2
Fatto: 7 materiali (fai.py), strisce, shader sporco in materiale.js. Rilancio: $PY -I fai.py [nomi]; node strumenti/mondo/strisce.mjs; prova: node prova.mjs 512|1024 0|1 uscita terra,muri,sporco,bagnato,vicino,lastre

