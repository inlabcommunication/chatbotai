// Vita quotidiana: bisogni, abilità, relazioni, attività, economia, calendario.

// Attività ripetibili: si sbloccano finendo il capitolo "dopo" (0 = primo capitolo).
export const LIBERE = {
  mixo: { dopo: 0, nome: 'Prepara caffè e cocktail', colpi: 1, abilita: 'cocktail' },
  diram: { dopo: 2, nome: 'Riconosci i ricambi', colpi: 2, abilita: 'meccanica' },
  arteoro: { dopo: 4, nome: 'Crea un gioiello', colpi: 3, abilita: 'carisma' },
  ottica: { dopo: 5, nome: 'Monta gli occhiali', colpi: 2, abilita: 'carisma' },
  sublime: { dopo: 6, nome: 'Prepara un dolce', colpi: 3, abilita: 'cucina' },
  padel: { dopo: 7, nome: 'Partita a padel', colpi: 4, abilita: 'padel' },
  inlab: { dopo: 8, nome: 'Campagna pubblicitaria', colpi: 3, abilita: 'fotografia' },
  sacramento: { dopo: 0, nome: 'Cucina con Enrico', colpi: 3, abilita: 'cucina' },
};

export const ABILITA = { guida: 'Guida', cucina: 'Cucina', fotografia: 'Fotografia', cocktail: 'Cocktail', meccanica: 'Meccanica', padel: 'Padel', carisma: 'Carisma', forma: 'Forma fisica' };
export const BISOGNI = { energia: 'Energia', fame: 'Fame', igiene: 'Igiene', divertimento: 'Divertimento', socialita: 'Socialità', salute: 'Salute' };
// Punti persi per ogni minuto vero di gioco: lenti, per non dare fastidio
const CALO = { fame: 2.5, igiene: 1.5, divertimento: 2, socialita: 1.5 };

export const livello = (stato, a) => Math.min(10, Math.floor(Math.sqrt((stato.xp?.[a] || 0) / 4)));
export function esercita(stato, a, punti = 4) {
  const prima = livello(stato, a);
  stato.xp[a] = (stato.xp[a] || 0) + punti;
  return livello(stato, a) > prima ? ` ${ABILITA[a]} sale al livello ${livello(stato, a)}!` : '';
}
export const cambia = (stato, bisogno, quanto) => { stato[bisogno] = Math.max(0, Math.min(100, (stato[bisogno] ?? 80) + quanto)); };
export function scorre(stato, dt) {
  for (const [k, v] of Object.entries(CALO)) cambia(stato, k, (-v * dt) / 60);
  cambia(stato, 'salute', ((stato.fame > 15 && stato.igiene > 15 ? 1 : -1.5) * dt) / 60);
  stato.ora += dt; // un secondo vero = un minuto di gioco
  if (stato.ora >= 1440) { stato.ora -= 1440; stato.giorno++; }
}

export const nuovaVita = () => ({ fame: 80, igiene: 90, divertimento: 70, socialita: 60, salute: 100, ora: 540, giorno: 0,
  xp: {}, record: {}, relazioni: {}, album: [], raccolti: [], messaggi: [], acquisti: [], carburante: 100, danni: 0 });

// Eventi di fantasia: non sono il calendario vero del paese
export const GIORNI = ['Lunedì', 'Martedì', 'Mercoledì', 'Giovedì', 'Venerdì', 'Sabato', 'Domenica'];
export const EVENTI = [
  { nome: 'Mercatino', dove: 'santuario' }, { nome: 'Torneo di biliardo al Mixò', dove: 'mixo' }, { nome: 'Torneo di padel', dove: 'padel' },
  { nome: 'Serata quiz', dove: 'mixo' }, { nome: 'DJ set', dove: 'mixo' }, { nome: 'Festa in piazza', dove: 'santuario' }, { nome: 'Pranzo e barbecue alla Masseria', dove: 'sacramento' },
];

export const AUTO_IN_VENDITA = [
  { nome: 'Utilitaria usata', prezzo: 60, tinta: 0x9aa3ab }, { nome: 'Berlina rossa', prezzo: 150, tinta: 0xb02a2a }, { nome: 'Sportiva gialla', prezzo: 300, tinta: 0xf4c414 },
];

// Abitanti con nome (di fantasia): tornano sempre uguali
export const ABITANTI = ['Rosa', 'Michele', 'Lucia', 'Franco', 'Anna', 'Vito', 'Carmela', 'Peppino', 'Teresa', 'Mimmo', 'Nunzia', 'Sergio'];

// Risposte di "Chiedi a Nico": predefinite, cambiano con i progressi
export function domande(s, capitolo, tappa, ospite) {
  const libere = Object.entries(LIBERE).filter(([, a]) => ospite || s.missione > a.dopo).map(([, a]) => a.nome);
  return [
    ['Qual è il mio prossimo obiettivo?', ospite ? 'Sei in visita: gira dove vuoi.' : capitolo ? `Capitolo «${capitolo.titolo}»: ${tappa.testo}. È il punto rosa sulla mappa.` : 'Hai finito la storia. Lavora, gioca e goditi il paese.'],
    ['Come posso guadagnare soldi?', ospite ? 'Da ospite non girano soldi: prova pure i minigiochi.' : 'Missioni, minigiochi, consegne (app Lavori), foto nuove e oggetti nascosti.'],
    ['Dove posso salvare?', ospite ? 'Gli ospiti non salvano. Crea il tuo personaggio dal menu.' : 'A Masseria Sacramento: entra in casa e dormi. Salvo anche in automatico dopo i momenti importanti.'],
    ['Dove posso mangiare?', 'A casa, al Mixò o da Sublime Tentazione.'],
    ['Come compro una macchina?', 'Apri l’app Garage. Quella che compri ti aspetta alla Masseria.'],
    ['Quali attività posso visitare?', libere.length ? libere.join(', ') + '.' : 'Ancora nessuna: finisci il primo capitolo.'],
    ['Come funzionano i minigiochi?', 'Tocca «Ferma» quando il segno è nel verde. Più sei bravo, più il verde si allarga. Fuori missione punti 1 € e ne vinci di più salendo di livello.'],
    ['Come cambio abbigliamento?', 'A casa apri il guardaroba. Da ospite resto io.'],
    ['Dove trovo le persone?', 'Antonio al Mixò, Mariangela da VisionOttica, Stefano ad Arte Oro, Gianmarco alla DIRAM, Enrico alla Masseria.'],
  ];
}
