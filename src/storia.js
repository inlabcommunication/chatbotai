// La storia: 10 capitoli. Ogni capitolo è una lista di tappe.
// dove = luogo · chiamata = telefonata di Nico all'inizio · chi/righe = dialogo quando premi AZIONE
// segui = Nico cammina davanti a te · passaggio = ti ci porta lui · colpi = minigioco · tempo = secondi
export const CAPITOLI = [
  { titolo: 'Una nuova vita', premio: 10, tappe: [
    { dove: 'mixo', testo: 'Segui Nico da Antonio', segui: true,
      strada: ['Qui puoi fermarti a mangiare, prendere un caffè o passare un po’ di tempo con gli amici.',
        'In paese ci sono tante attività. Alcune potrebbero offrirti un lavoro, altre sono perfette per divertirti.',
        'Una volta che avrai conosciuto i proprietari, potrai tornare quando vorrai.'] },
    { dove: 'mixo', testo: 'Fatti spiegare il lavoro da Antonio', colpi: 1,
      righe: [['Nico', 'Eccoci arrivati! Antonio è un mio amico. Vediamo se ha qualcosa da farti fare.'],
        ['Antonio', 'Ciao Nico! Abbiamo una nuova recluta? Bene, un paio di mani in più fanno sempre comodo. Vieni, ti faccio vedere: ferma il segno quando è nel verde.']],
      dopo: [['Nico', 'Grande! Hai appena guadagnato i tuoi primi soldi a Palagianello. Niente male come inizio!'],
        ['Nico', 'Però immagino che avrai bisogno anche di un posto dove dormire, no? Ti porto alla Masseria Sacramento, da Enrico. Andiamo!']] },
    { dove: 'sacramento', testo: 'Vai alla Masseria con Nico', passaggio: true,
      righe: [['Nico', 'Enrico! Ti ho portato un nuovo ospite. È appena arrivato in paese e sta cercando di costruirsi una nuova vita.'],
        ['Chef Enrico', 'Benvenuto alla Masseria Sacramento! Qui puoi stare tranquillo. C’è la tua stanza, e il parcheggio dove lasciare i tuoi veicoli.'],
        ['Chef Enrico', 'Torna ogni tanto: potrai salvare i progressi, riposarti e prepararti per una nuova giornata. Premi AZIONE per entrare in casa.'],
        ['Nico', 'Adesso hai un posto dove stare, qualche soldo in tasca e conosci già qualcuno. Ti lascio il mio numero: aprimi dal telefono quando vuoi. Ci vediamo in giro!']] }] },
  { titolo: 'Una giornata movimentata', premio: 25,
    chiamata: ['Buongiorno! Dormito bene? Oggi devo passare da alcune attività per fare dei contenuti. Ti va di accompagnarmi? Magari trovi un’altra occasione di lavoro.'],
    tappe: [
      { dove: 'ottica', testo: 'Raggiungi Nico da VisionOttica', righe: [['Nico', 'Lei è Mariangela. Le curo le foto delle nuove montature.'], ['Mariangela', 'Piacere! Se ti serve un paio di occhiali, sai dove trovarmi.']] },
      { dove: 'arteoro', testo: 'Passa da Stefano, ad Arte Oro', righe: [['Stefano', 'Nico mi ha parlato di te. Qui ogni pezzo si fa con pazienza.']] },
      { dove: 'comune', testo: 'Consegna le foto in Comune', tempo: 180, dice: 'Consegnate in tempo. Nico ti gira la tua parte.' }] },
  { titolo: 'La prima automobile', premio: 30,
    chiamata: ['Girare a piedi è scomodo, eh? Ti lascio la mia vecchia auto blu. Ha qualche problemino: passiamo da DIRAM, conosco le persone giuste.'],
    tappe: [
      { dove: 'diram', testo: 'Porta l’auto da Gianmarco (DIRAM)', righe: [['Gianmarco', 'Vediamo... qui servono dei ricambi. Aiutami a riconoscere quelli giusti.']], colpi: 3, abilita: 'meccanica',
        dopo: [['Gianmarco', 'Perfetto, l’auto è come nuova. Passa quando vuoi per danni e ricambi.']] }] },
  { titolo: 'Nuove conoscenze', premio: 25,
    chiamata: ['Stasera si va al Mixò. Niente lavoro: vieni a conoscere un po’ di gente!'],
    tappe: [
      { dove: 'mixo', testo: 'Serata al Mixò', colpi: 2, abilita: 'cocktail',
        righe: [['Antonio', 'Stasera mi serve una mano al bancone. Prepara due cocktail.']],
        dopo: [['Nico', 'C’è una persona che vorrebbe conoscerti.']], scelta: 'conoscenza' }] },
  { titolo: 'Un regalo speciale', premio: 30,
    chiamata: ['Tra poco è il compleanno di chi hai conosciuto... Vuoi fare bella figura? Ti porto da Stefano.'],
    tappe: [
      { dove: 'arteoro', testo: 'Scegli un regalo da Stefano', righe: [['Stefano', 'Puoi comprare un pezzo pronto, oppure lo facciamo insieme.']], scelta: 'regalo' },
      { dove: 'mixo', testo: 'Consegna il regalo al Mixò', dice: 'Che bel pensiero! Vi scambiate un sorriso che dice tutto.' }] },
  { titolo: 'Una giornata di sole', premio: 30,
    chiamata: ['Domenica tutti fuori, e c’è un sole che spacca. Ti servono degli occhiali: passa da VisionOttica.'],
    tappe: [{ dove: 'ottica', testo: 'Scegli gli occhiali da Mariangela', colpi: 2, righe: [['Mariangela', 'Prima li montiamo insieme, poi li provi.']], dopo: [['Mariangela', 'Ti stanno benissimo. Li trovi già addosso!']], regalaOcchiali: true }] },
  { titolo: 'Un compleanno da organizzare', premio: 35,
    chiamata: ['Enrico compie gli anni! Serve una torta: vai da Sublime Tentazione.'],
    tappe: [
      { dove: 'sublime', testo: 'Prepara la torta', colpi: 3, abilita: 'cucina', righe: [['Pasticceria', 'La torta la facciamo insieme. Attento alle dosi!']] },
      { dove: 'sacramento', testo: 'Porta la torta alla Masseria', tempo: 300, dice: 'Sorpresa riuscita! Enrico è senza parole.' }] },
  { titolo: 'La sfida sportiva', premio: 40,
    chiamata: ['Ti sfido al Pala Padel. Non fare brutta figura!'],
    tappe: [{ dove: 'padel', testo: 'Gioca contro Nico al Pala Padel', colpi: 5, abilita: 'padel', righe: [['Nico', 'Cinque scambi buoni di fila e vinci tu.']], dopo: [['Nico', 'Va bene, va bene... hai vinto. Rivincita quando vuoi.']] }] },
  { titolo: 'Lavorare con Nico', premio: 60,
    chiamata: ['Ormai conosci tutti. Ti va di lavorare con me in InLab Communication? Passa in ufficio.'],
    tappe: [
      { dove: 'inlab', testo: 'Passa in InLab Communication', righe: [['Nico', 'Primo incarico: tre foto. Il Mixò, il castello e la locomotiva. Usa la Fotocamera del telefono.']] },
      { dove: 'mixo', testo: 'Fotografa il Mixò', foto: true },
      { dove: 'castello', testo: 'Fotografa il castello', foto: true },
      { dove: 'locomotiva', testo: 'Fotografa la locomotiva', foto: true },
      { dove: 'inlab', testo: 'Consegna le foto in InLab', righe: [['Nico', 'Ottimo lavoro. Il cliente sarà contento, e anche il portafoglio.']] }] },
  { titolo: 'La grande festa', premio: 100,
    chiamata: ['È il giorno della grande festa. Ci sono tutti: ti aspetto in piazza!'],
    tappe: [
      { dove: 'santuario', testo: 'Aiuta a preparare la festa', colpi: 3, righe: [['Nico', 'Luci, palco e musica. Diamoci da fare!']] },
      { dove: 'sacramento', testo: 'Brinda a Sacramento', righe: [['Chef Enrico', 'Brindiamo! Ormai sei uno di noi.'], ['Nico', 'La storia finisce qui, la tua vita a Palagianello no. Lavora, gioca, gira: il paese è tuo.']] }] },
];
