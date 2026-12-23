# Vita a Palagianello (prototipo)

Gioco 3D nel browser, per telefono e PC, sulla mappa reale di Palagianello.

`npm install && npm run build` crea `dist/vita-a-palagianello.html`: si apre con un doppio clic.

Comandi PC: WASD o frecce, Maiusc corre, Spazio salta (in auto: freno a mano), J o clic pugno, F sali o ruba l'auto, E azione, trascina il mouse per ruotare la visuale.

Su telefono: leva a sinistra (tutta spinta = corsa), trascina lo schermo per la visuale, pulsanti a destra.

Mappa: © OpenStreetMap contributors (ODbL). Per aggiornarla: `python3 mappa.py estratto.osm`.

## Modalità
- **Ospite:** sei Nico, esplori e provi tutte le attività. Non salva nulla.
- **Storia:** scegli nome e felpa (personaggio provvisorio). Missioni, soldi, auto; si salva a Masseria Sacramento e in automatico.

## Stato
- Fase 1 (menu, modalità, salvataggio locale, auto riutilizzabili): fatta.
- Account online (Supabase o simile): **non attivo**. `src/salvataggio.js` è l'unico punto da sostituire.
- Da fare: editor del personaggio, Nico guida e capitoli, Chiedi a Nico, modelli GLB degli abitanti e dei luoghi.
- Da confermare: posizioni delle attività, permessi per nomi e personaggi.
