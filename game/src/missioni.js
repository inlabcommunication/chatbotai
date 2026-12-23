// Ogni missione è una lista di tappe. tempo = secondi a disposizione; colpi = mini-gioco a tempo ripetuto.
// Le posizioni di ArteOro e Vision Ottica sono provvisorie (da confermare).
export const MISSIONI = [
  { nome: 'Il caffè', premio: 5, tappe: [{ dove: 'mixo', testo: 'Prendi un caffè al Mixò', colpi: 1 }] },
  { nome: 'Gli occhiali', premio: 30, tappe: [
    { dove: 'ottica', testo: 'Vai da Vision Ottica Capone', dice: 'Giovanni: ecco il pacco, portalo al Mixò entro 2 minuti!' },
    { dove: 'mixo', testo: 'Consegna il pacco al Mixò', tempo: 120, dice: 'Consegnato in tempo!' }] },
  { nome: 'Il gioiello', premio: 40, tappe: [{ dove: 'arteoro', testo: 'Crea un gioiello da ArteOro con Stefano', colpi: 3 }] },
  { nome: 'La locomotiva', premio: 10, tappe: [{ dove: 'locomotiva', testo: 'Vai a vedere la locomotiva', dice: 'La FS 851.113, un pezzo di storia del paese.' }] },
  { nome: 'Fino al castello', premio: 15, tappe: [{ dove: 'castello', testo: 'Raggiungi il Castello Caracciolo', dice: 'Sei arrivato al castello.' }] },
  { nome: 'Il santuario', premio: 15, tappe: [{ dove: 'santuario', testo: 'Sali al santuario della Madonna delle Grazie', dice: 'Una preghiera porta fortuna.' }] },
  { nome: 'Carte in Comune', premio: 25, tappe: [
    { dove: 'comune', testo: 'Ritira i documenti in Comune', dice: 'Ora portali a Stefano, di corsa.' },
    { dove: 'arteoro', testo: 'Porta i documenti ad ArteOro', tempo: 90, dice: 'Grazie, appena in tempo!' }] },
  { nome: 'La partita di padel', premio: 35, tappe: [{ dove: 'sacramento', testo: 'Gioca a padel a Sacramento', colpi: 5 }] },
  { nome: 'Il giro del paese', premio: 50, tappe: [
    { dove: 'castello', testo: 'Parti dal castello' },
    { dove: 'locomotiva', testo: 'Alla locomotiva', tempo: 60 },
    { dove: 'comune', testo: 'Al Comune', tempo: 45 },
    { dove: 'mixo', testo: 'Arrivo al Mixò', tempo: 45, dice: 'Che corsa!' }] },
  { nome: 'La cena', premio: 60, tappe: [{ dove: 'sacramento', testo: 'Cena e riposo a Sacramento', dice: 'Hai finito tutte le missioni. Salva la partita!' }] },
];
