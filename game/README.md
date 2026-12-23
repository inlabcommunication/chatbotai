# Vita a Palagianello (prototipo)

Gioco 3D nel browser, per telefono e PC, sulla mappa reale di Palagianello.

`npm install && npm run build` crea `dist/vita-a-palagianello.html`: si apre con un doppio clic.

Comandi PC: WASD o frecce, Maiusc corre, Spazio salta (in auto: freno a mano), J o clic pugno, F sali o ruba l'auto, E azione, trascina il mouse per ruotare la visuale.

Su telefono: leva a sinistra (tutta spinta = corsa), trascina lo schermo per la visuale, pulsanti a destra.

Mappa: © OpenStreetMap contributors (ODbL). Per aggiornarla: `python3 mappa.py estratto.osm`.

## Modalità
- **Ospite:** sei Nico, esplori e provi le attività. Non salva nulla.
- **Storia:** crei il tuo personaggio e giochi 10 capitoli; poi la vita continua libera. Si salva su questo dispositivo.

## Dove sono le cose (`src/`)
`storia.js` capitoli e dialoghi · `vita.js` bisogni, abilità, attività, eventi, prezzi · `avatar.js` personaggio ed editor ·
`telefono.js` app · `salvataggio.js` salvataggi (unico punto da sostituire per l'account online) · `gioco.js` il resto.
Modello di Nico: `modelli/nico.glb`.

## Provvisorio o mancante
- Personaggio del giocatore e abitanti: pupazzi, in attesa di modelli GLB nello stile di Nico.
- Account online e pannello statistiche: non realizzati (servono database, sito e privacy).
- Posizioni delle attività (in particolare Sublime Tentazione e InLab): inventate, da correggere.
- Nessuna prova su telefoni veri.
