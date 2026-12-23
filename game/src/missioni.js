// Ogni missione è una lista di tappe. tempo = secondi a disposizione; colpi = mini-gioco a tempo ripetuto.
export const MISSIONI = [
  { nome: 'Il caffè', premio: 5, tappe: [{ dove: 'mixo', testo: 'Prendi un caffè al Mixò', colpi: 1, dice: 'Antonio: ora sì che sei sveglio! Passa da Mariangela.' }] },
  { nome: 'Gli occhiali', premio: 30, tappe: [
    { dove: 'ottica', testo: 'Passa da Vision Ottica Capone', dice: 'Mariangela: gli occhiali di Antonio sono pronti. Portaglieli entro 2 minuti!' },
    { dove: 'mixo', testo: 'Porta gli occhiali ad Antonio', tempo: 120, dice: 'Antonio: finalmente ci vedo! Grazie.' }] },
  { nome: 'Il gioiello', premio: 40, tappe: [{ dove: 'arteoro', testo: 'Crea un gioiello con Stefano', colpi: 3, dice: 'Stefano: che mano! Questo va in vetrina.' }] },
  { nome: 'La consegna DIRAM', premio: 35, tappe: [
    { dove: 'diram', testo: 'Vai da Gianmarco alla DIRAM', dice: 'Gianmarco: il furgone è fermo, porta tu il pacco in Comune!' },
    { dove: 'comune', testo: 'Consegna il pacco in Comune', tempo: 90, dice: 'Consegnato. Gianmarco ti deve un favore.' }] },
  { nome: 'La partita', premio: 35, tappe: [{ dove: 'padel', testo: 'Gioca al Pala Padel', colpi: 5, dice: 'Partita vinta!' }] },
  { nome: 'La cucina di Enrico', premio: 30, tappe: [{ dove: 'sacramento', testo: 'Aiuta lo chef Enrico in cucina', colpi: 3, dice: 'Chef Enrico: perfetto, sei assunto!' }] },
  { nome: 'L’anello dello chef', premio: 45, tappe: [
    { dove: 'arteoro', testo: 'Ritira l’anello da Stefano', dice: 'Stefano: è per una sorpresa a Sacramento. Non farlo aspettare.' },
    { dove: 'sacramento', testo: 'Porta l’anello allo chef Enrico', tempo: 240, dice: 'Chef Enrico: stupendo, grazie!' }] },
  { nome: 'Occhiali da campo', premio: 40, tappe: [
    { dove: 'ottica', testo: 'Ritira gli occhiali sportivi da Mariangela', dice: 'Mariangela: servono al Pala Padel, subito!' },
    { dove: 'padel', testo: 'Portali al Pala Padel', tempo: 150, dice: 'Arrivati appena prima della partita.' }] },
  { nome: 'Il giro del paese', premio: 60, tappe: [
    { dove: 'diram', testo: 'Parti dalla DIRAM', dice: 'Gianmarco: pronti... via!' },
    { dove: 'castello', testo: 'Al castello', tempo: 75 },
    { dove: 'locomotiva', testo: 'Alla locomotiva', tempo: 60 },
    { dove: 'mixo', testo: 'Traguardo al Mixò', tempo: 45, dice: 'Antonio: che corsa!' }] },
  { nome: 'La festa', premio: 100, tappe: [{ dove: 'sacramento', testo: 'Festa di tutti a Sacramento', dice: 'Chef Enrico: brindiamo! Hai finito tutte le missioni.' }] },
];
