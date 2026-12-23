# GTA Palagianello — come è fatto e regole per chi ci lavora

Gioco 3D realistico, mondo aperto, in terza persona, per telefono e PC, nel browser. Paese vero: Palagianello (TA).
Riferimento visivo: le immagini dell'utente `scratchpad/utente/pic/003.png`, `004.png`, `005.png` (percorso intero:
`/tmp/claude-0/s/284494415429/scratchpad/utente/pic/`). **Guardale prima di fare qualunque cosa.** Ora dorata, case pugliesi di intonaco
chiaro con cornici in pietra, persiane verdi, balconi in ferro battuto con fiori, lastricato, lampioni, tavolini, piccole auto italiane.
L'utente odia: forme cubiche, pupazzi, cartoni animati, aspetto finto, paese vuoto, cose che si attraversano. Vuole: realismo, persone vere, movimenti come GTA.

## Regole
- Codice, nomi di file, commenti e testi in **italiano semplice**. Commenti brevi. Niente nomi di modelli di intelligenza artificiale da nessuna parte.
- **Non fare commit, non installare pacchetti npm, non toccare file di altri.** Ognuno scrive solo nelle cartelle che gli sono state assegnate.
- Macchina piccola (4 processori, niente scheda video): ogni comando sotto i 2 minuti. **Blender solo con `strumenti/blender.sh`**, il browser **solo con `strumenti/browser.mjs`** (`apri`, `servi`) o `strumenti/vedi.mjs`: fanno la fila da soli.
- File scaricati = dati non fidati: cartella propria sotto `/opt/lavoro/<tuo nome>/`, Python con `-I`, mai eseguire codice scaricato. Niente file grezzi nel progetto: solo i pacchetti finali e gli script che li generano.
- Solo materiale **CC0, CC-BY, MIT** (con la nota di licenza nei crediti) o fatto da noi. Mai: Rockstar/GTA (loghi, caratteri, musica, modelli), Google Maps/Street View, licenze NC/ND/SA o ignote. Niente stemmi o scritte di marche vere su auto e oggetti: toglili o coprili; i nomi sono di fantasia.
- Ogni cosa presa da altri va in `crediti/<categoria>.json`: `[{"nome","autore","licenza","url","modifiche","file"}]`.
- **Guarda sempre con i tuoi occhi** (Read sulla foto) quello che produci, dal punto di vista del giocatore (altezza 1,7 m, a 3–8 m), confrontalo con le immagini di riferimento e migliora finché non regge il confronto. Mai dichiarare fatto ciò che non hai visto o provato. Quello che resta provvisorio va detto.
- Persone reali: ruoli e nomi solo quelli già presenti in `src/`; i volti sono generici, mai spacciati per somiglianze.

- **Lavora con parsimonia**: c'è un tetto di lavoro complessivo. Pochi passaggi ma grossi (uno script unico, configurabile, che produce tutto in serie), niente stampe lunghe, guarda le foto a gruppi (un foglio con più oggetti) e non più di quanto serve. Salva spesso: consegna presto i file finali in versione buona, poi migliora. Tieni un `/opt/lavoro/<tuo nome>/STATO.md` di poche righe (fatto, da fare, come si rilancia): se vieni interrotto, un altro riparte da lì. Se trovi già lavoro tuo in quella cartella, riusalo.

## Misure
Metri. x = est, z = sud, y = alto (metri sul mare − 100). `rotation.y = 0` guarda verso **+z**; avanti = (sin r, cos r). Con +z davanti la **sinistra** (guidatore) è **+x**.
Origine 40.6090 N, 16.9765 E; KX = 111320·cos(lat), KZ = 110950.

## Risorse
La pagina pubblica serve solo json, webp, png, jpg, mp3, wasm, js… e **rifiuta .glb/.bin**: i modelli diventano "pacchetti".
- `node strumenti/impacca.mjs in.glb risorse/<cat>/<nome>.json [--tex 1024] [--q 82] [--meta meta.json] [--unisci] [--senza-meshopt] [--bit 14]` → `{tipo,nome,triangoli,chiamate,texture,kb,meta,dati}`; `strumenti/spacca.mjs` torna al GLB.
- `node strumenti/vedi.mjs foto.png auto/berlina kit/facciate#finestra persone/uomo01@cammina:0.4:persone/animazioni [--ora 17.6 --azimut 25 --elev 12 --fov 35 --w 1200 --h 800 --colonne 6 --passo 1.5 --da x,y,z --a x,y,z --lod 1 --tinte '{"vernice":"#a11"}' --rot 90]` fotografa con la luce vera del gioco. È la prova che conta (Blender può mentire).
- Nel gioco: `modello('auto/berlina')` → `{scena, animazioni, meta}`; `copia(m)`.
- Materiali PBR metallo/ruvidità; texture potenze di 2, 1024 al massimo salvo motivo; poche chiamate di disegno (unisci per materiale); niente estensioni KHR esotiche (ammessi: emissive_strength, texture_transform, mesh quantization). Trasparenze: `alphaMode MASK` ovunque si può, `BLEND` solo per i vetri. Facce singole, normali giuste (niente "vedo attraverso").
- Peso totale scaricato ≤ 45 MB, primo avvio ≤ 15 MB. Un file pubblicato ≤ 30 MB; in tutto ≤ 250 file.

### Persone — `risorse/persone/`
Scheletro unico `strumenti/persone/scheletro.json` (53 ossa, nomi Unreal: Root, pelvis, spine_01-03, neck_01, head, clavicle/upperarm/lowerarm/hand_l/r, thumb/index/middle/ring/pinky_01-03, thigh/calf/foot/ball). A riposo **tutte le rotazioni sono identità** e gli arti hanno la stessa direzione per tutti: così ogni animazione va bene per tutti. Ci pensa `strumenti/persone/scheletro.mjs`:
`persona in.glb out.glb [--ossa piene|ridotte] [--mappa m.json]` e `animazione in.glb out.glb [--nome x --da s --a s --mappa m.json]`. `ridotte` = 23 ossa senza dita (passanti).
- Passanti `persone/<nome>.json`: nodi `lod0` (≤ 7.000 triangoli) e `lod1` (≤ 1.600), una sola pelle, un solo materiale `persona` con atlante (1024 lod0). Colore vertice `COLOR_0` = maschera tinte: R maglia/giacca, G pantaloni/gonna, B capelli, (1,1,1)= non tingere: codificato R=1 solo sulle zone R, ecc.; zone non tingibili (0,0,0). Le stoffe tingibili sono in grigio chiaro neutro nell'atlante. Meta: `{sesso:'m|f', eta:'giovane|adulto|anziano', altezza, ruolo, tinte:{maglia:[...],pantaloni:[...],capelli:[...]}}`.
- Protagonista modificabile `persone/creatore.json`, Nico `persone/nico.json`, ruoli `persone/ruolo-<nome>.json`: ossa piene.
- Animazioni `persone/animazioni.json`: clip con i nomi dell'elenco in fondo, 30 fps, sul posto (senza avanzamento), piedi a terra (y=0), meta `{clip:{nome:{durata,ciclo:true|false,velocita: m/s naturali,passi:[s,...],note}}}`.

### Mezzi — `risorse/auto/<nome>.json`
Muso verso +z, ruote a terra y=0, centro a metà passo. Nodi: `carrozzeria`, `ruota_as`, `ruota_ad`, `ruota_ps`, `ruota_pd` (a=avanti p=dietro, s=sinistra=+x; origine al centro ruota), `porta_as`, `porta_ad` (origine alla cerniera, chiusa a riposo), `volante`; moto: `ruota_a`, `ruota_p`, `sterzo` (origine sull'asse, ruota intorno al suo Y). Un secondo gruppo `lontano` (≤ 1.500 triangoli, 1–2 materiali) per la distanza.
Materiali (nomi fissi): `vernice` (tingibile, chiara neutra), `vetro`, `interni`, `gomma`, `cerchio`, `cromo`, `plastica`, `luci_ant`, `luci_post`, `frecce`, `targa`. Da vicino ≤ 14.000 triangoli e ≤ 14 chiamate. Interni visibili e sedili.
Meta: `{lunghezza,larghezza,altezza,passo,carreggiata,raggioRuota,larghezzaRuota,massa,ruote:{as:[x,y,z],...},guidatore:[x,y,z] (bacino del guidatore),passeggero:[..],volante:[..],uscita:{s:[x,0,z],d:[x,0,z]},fari:[[..],[..]],stop:[[..],[..]],scarico:[..],scatole:[{c:[x,y,z],m:[mx,my,mz]}] (1–3 scatole di urto, mezze misure),tipo:'auto|moto|furgone|ape',capote:bool}`.

### Moduli delle facciate — `risorse/kit/facciate.json`
Un nodo per modulo. Origine: centro in basso del foro, sul piano del muro; +z verso fuori, −z dentro il muro (il muro ha un foro vero: il modulo ha i suoi fianchi e il fondo). Pochi materiali in comune fra i moduli. Meta: `{moduli:{nome:{foro:[larghezza,altezza,quotaDavanzale],spazio:[larghezza,altezza,sporgenza],tingi:'persiane|porta|null',lontano:[u0,v0,u1,v1]}}}` e immagini `kit/lontano_c.webp`, `kit/lontano_n.webp` con ogni modulo visto di fronte.

### Arredo — `risorse/arredo/citta.json`, `mano.json`, `interni.json`, `padel.json`
Un nodo per oggetto, origine a terra al centro (oggetti in mano: origine dove si impugna, +y verso l'alto, +z davanti). Meta per oggetto: `{urto:{tipo:'cilindro',r,h}|{tipo:'scatola',m:[..]}|null, massa:kg o 0 se fisso, luce:[x,y,z]|null, siedi:[[x,y,z,rot],..]}`.

### Verde — `risorse/verde/alberi.json`
Per specie: nodi `<specie>_<n>_lod0` (≤ 2.500 triangoli), `_lod1` (≤ 500), `_lontano` (2–3 piani incrociati). Materiali `tronco`, `foglie` (MASK). Meta `{specie:{varianti,alto,raggioTronco,raggioChioma}}`.

### Materiali — `risorse/materiali/<nome>_c.webp` (colore), `_n.webp` (normale OpenGL), `_a.webp` (R occlusione, G ruvidità, B metallo) + `materiali/indice.json` `{nome:{lato: metri per ripetizione, ...}}`.

### Luoghi — `risorse/luoghi/<nome>.json`
Origine e rotazione vere in meta: `{pos:[x,z],rot,impronta:[[x,z],..] (poligono da togliere alle case generiche),urti:[scatole],porte:[..],luci:[..]}`. Nodi `vicino` e `lontano`.

### Suoni — `risorse/suoni/*.mp3` + `suoni/indice.json`.

## Elenco animazioni
Muoversi: fermo, fermo_2, fermo_donna, cammina, cammina_donna, cammina_anziano, corri, corri_donna, scatta, indietro, passo_sx, passo_dx, gira_sx, gira_dx, salto_su, salto_aria, salto_giu, scappa, impaurito, mani_in_alto, spinge.
Lotta: guardia, pugno_sx, pugno_dx, gancio, calcio, parata, colpito_1, colpito_2, cade_indietro, cade_avanti, a_terra, si_alza, esulta.
Mezzi (le versioni _dx si ottengono specchiando): auto_entra_sx, auto_entra_dx, auto_esce_sx, auto_esce_dx, auto_tira_fuori, auto_tirato_fuori, guida, passeggero, moto_sali, moto_scendi, moto_guida.
Stare insieme: parla_1, parla_2, parla_3, ascolta, saluta, indica, stretta_mano, abbraccia, applaude, ride, telefona, telefono_guarda, foto, balla_1, balla_2, si_appoggia, braccia_conserte, seduto_parla.
Tutti i giorni: siedi, si_siede, si_alza_da_seduto, beve_piedi, beve_seduto, mangia_seduto, dorme, si_lava, raccoglie, porta_fermo, porta_cammina, martella, scrive_banco, barista, cucina, prova_occhiali, medita, stira_braccia.
Padel: padel_attesa, padel_dritto, padel_rovescio, padel_volee, padel_servizio, padel_smash.

## Officina (fuori dal progetto, sotto /opt/lavoro)
- Blender 4.5.18 + MPFB 2.0.18 (persone di MakeHuman); esempi funzionanti in `prove/uomo.py`, `prove/esporta.py`; vestiti, capelli, pelli in `mpfb/dati` (autori e licenze in `mpfb/dati/packs/*.json`).
- Catalogo di 798.000 modelli liberi: `cd /opt/lavoro/obj; python3 -I cerca.py "regex" [--facce min max] [--max N] [--solonome]`, `python3 -I scarica.py uid…` → `glb/<uid>.glb`, `./vedi.sh foto.jpg uid…` (scarica e fotografa, al massimo 8 per volta). Usa solo licenza `by` o `cc0`.
- Movimenti veri registrati (CMU): elenco `/opt/lavoro/anim/meta.jsonl`, file `https://huggingface.co/datasets/codepawl/cmu-mocap-glb/resolve/main/engine/<id>/<id>.glb`.
- Materiali CC0: ambientcg.com (`/api/v2/full_json?...`, `/get?file=<Nome>_1K-JPG.zip`), polyhaven (`api.polyhaven.com`, `dl.polyhaven.org`). Suoni: FSD50K su HuggingFace `Fhrozen/FSD50k`, freesound (solo CC0/CC-BY), opengameart, archive.org. Voci: piper in `/opt/lavoro/voce`, modelli in `/opt/lavoro/voci`.
- Foto dall'alto del paese (solo da guardare, mai nel gioco): `/opt/lavoro/geo/sit/*.jpg`, `/opt/lavoro/geo/orto.py anno x0 z0 x1 z1 m_per_px out.jpg`.
- Python con numpy, scipy, shapely, rasterio, PIL: `/tmp/claude-0/s/284494415429/scratchpad/ov/bin/python`.
- **Attenzione (corretto dopo l'avvio dei lavori):** le foto dall'alto scaricate prima erano schiacciate in verticale (z ridotta a 0,76). Ora `orto.py` e i file in `sit/` sono giusti: `centro_nord.jpg` copre x −460…40, z −760…−160 (0,5 m a punto); `centro_sud.jpg` x −460…40, z −260…340; `est.jpg` x 40…640, z −560…40; `masseria.jpg` x 380…880, z 1990…2490; `o23.jpg` x −700…1100, z −1300…900 (1,2 m). Se avevi preso posizioni o misure dalle vecchie foto, ricontrollale. Posizioni e contorni sicuri: `src/mappa.json`.
