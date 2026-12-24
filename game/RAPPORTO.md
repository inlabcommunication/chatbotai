# GTA Palagianello — resoconto dell'aggiornamento

## 1. Che cosa c'è
**Il paese vero.** Palagianello in scala 1:1 dalla carta della Regione Puglia: 3.322 case, 109 vie coi loro nomi, oltre 20 km di strade, 2.186 alberi più gli uliveti, gravina, viadotto, ferrovia, campagna fino alla Masseria Sacramento. Giorno e notte, lampioni, finestre accese, pioggia ogni tanto, il treno regionale che passa sul viadotto.

**Muoversi come in GTA.** Camminare, correre, scattare, saltare, scavalcare i muretti; pugni, calci, parate, K.O. e arresto al rallentatore; salire, guidare, **rubare** qualunque mezzo; traffico, passanti che reagiscono; Carabinieri con stelle, inseguimenti, posti di blocco, arresto. Tastiera e mouse, dita sul telefono, controller.

**Mezzi (16).** Maggiolina rossa senza tetto davanti al Mixò, Milwaukee Custom (la moto) lì vicino, Stoccarda Turbo e Toro Furioso **rare** (una alla volta, dopo 6–20 minuti, poi ogni 15–25), cinquecento, utilitarie, berlina, suv, furgone, Ape, Vespa, bicicletta, gazzella dei Carabinieri. Benzina, danni, officina, colori, acquisto, garage.

**Attività dei clienti (15 giochi).** Mixò (caffè, barman), VisionOttica Capone (occhiali), Arte Oro (cesello), DIRAM (ricambi), **Sublime Tentazione (torte e pasticcini)**, **Paresteta (l'ordine del salone, con cambio del colore dei capelli)**, Masseria Sacramento (cucina, cena), Pala Padel, consegne, gara, foto, oggetti smarriti, rigori. Ogni locale ha la sua facciata al civico giusto e l'interno in cui si entra.

**Storia.** 10 capitoli con Nico come guida; apertura dall'alto sul paese; creazione del personaggio; ospite; bisogni, abilità, amicizie; telefono con le app; mappa col percorso; radio; si salva dormendo alla Masseria.

## 2. Difetti corretti
**Quelli segnalati da te**
- Auto che attraversavano alberi e muri: ora tutto è solido (case, alberi, pali, panchine, auto, persone). Provato a 80–120 km/h contro ogni tipo di ostacolo.
- Paese che sembrava vuoto e luoghi che non combaciavano: rifatto sulla carta vera, coi locali al loro civico.
- Non si risaliva sull'auto dopo averla lasciata: ora si sale sempre, dal lato libero.

**Trovati nella revisione**
- Persone: camminavano sollevate da terra di 8–28 cm; sui telefoni si muovevano a scatti; comparivano davanti agli occhi; petto sbagliato su tre uomini; Nico di profilo sembrava avere una gran pancia (era la felpa).
- Mezzi e persone sembravano un poco sollevati: l'ombra delle auto era bucata e mancava lo scuro sotto le ruote. Ora ogni mezzo e ogni persona ha la sua ombra di contatto, anche di notte e in qualità bassa.
- Le auto tranquille fumavano a ogni partenza: ora il fumo si vede solo in derapata, col freno a mano o coi motori potenti.
- Moto: chi guidava stava piegato sul manubrio. Ora sulla Vespa si sta dritti, sulla Milwaukee Custom con braccia tese e piedi avanti; il cavalletto si alza quando si parte.
- Telefono: i vigneti verso la Masseria caricavano fino a 24.000 piante. Ora si disegnano a pezzi di filare: circa cinque volte meno lavoro, stesso aspetto. Meno memoria occupata dalle immagini.
- Botte: K.O. senza colpo, pugni che non arrivavano, telecamera dentro i muri.
- Carabinieri: gazzelle incastrate o che non arrivavano.
- Storia: sette punti in cui ci si bloccava (consegna al Comune, gara, arrivo alla Masseria, padel, tasto per salire sull'auto giusta, ripresa dopo una sconfitta, auto della missione ammucchiate).
- Navigatore: finiva 240 metri prima della Masseria. Ora conosce la strada bianca vera e arriva al parcheggio.
- Locali: la prima entrata a Sublime è passata da 17,6 a 3,9 secondi sul computer di prova (sul telefono non è misurata); puntata restituita se si annulla; colore dei capelli che non si vedeva su Nico.
- Campagna dall'alto: era una macchia sfocata, ora ha campi, filari e strade.

## 3. File principali
`app/` (tutto il gioco nuovo), `risorse/` (modelli, suoni, mappa), `strumenti/` (generazione e prove), `crediti/`, `README.md`, `PROGETTO.md`. Il vecchio prototipo resta in `src/`, non toccato.

## 4. Provvisorio
- Insegne, interni, prodotti e frasi dei negozi: inventati nello stile, senza loghi ufficiali. Serve il via libera di ogni cliente.
- Volti generici, anche Nico. Castello, chiese, Comune, stazione: pianta vera, altezze e facciate ricostruite.
- Locomotiva: modello simile, non quello esatto. Bicicletta: non pedala. Uniformi generiche.
- Eventi del paese e prezzi: di fantasia.
- I personaggi non muovono la bocca quando parlano; correndo, i piedi scivolano un poco.
- Treno, tromba e pioggia: suoni costruiti al computer. Passanti e auto non reagiscono alla pioggia.
- Paresteta e Sublime Tentazione: facciata, interno e gioco sono inventati, il nome e l'indirizzo sono veri.
- InLab non è sulla mappa: manca l'indirizzo.

## 5. Modelli 3D che mancano
Volti somiglianti di Nico e dei titolari (con liberatoria), loghi e insegne ufficiali, Comune e castello fatti da fotografie, locomotiva esatta.

## 6. Cose esterne usate
Three.js, Rapier (fisica), N8AO (ombre), meshoptimizer: codice libero, già dentro il gioco. A gioco acceso non si collega a niente. Dati e modelli presi da altri: elenco completo in "Crediti" e in `crediti/`.

## 7. Prove fatte
@@PROVE@@

Non provato: telefoni veri, schede grafiche vere, persone vere ai comandi. Le prove girano su un computer senza scheda video.

## 8. Problemi aperti
@@APERTI@@

## 9. Che cosa serve per andare avanti
- **Nome:** "GTA" è un marchio di Take-Two/Rockstar. Va cambiato prima di pubblicare o fare pubblicità (si cambia in un file solo).
- **Account online, classifiche, statistiche:** non esistono e il gioco non finge di averli. Servono server, dominio, informativa privacy.
