// L'elenco dei giochi all'aperto per il registro delle attivita'. Le regole stanno nei file accanto (fuori-*.js).
import { padel } from './fuori-padel.js'; import { consegne, gara } from './fuori-strada.js'; import { foto, oggetti, rigori } from './fuori-paese.js';
/** libero = si gioca nel mondo vero, senza la carta del registro: i soldi li da' il gioco stesso. Chi smette prima della fine esce come "annullato" */
const libero = L => L.map(g => ({ libero: true, ...g, async gioca(G, ctx = {}) { const r = await g.gioca(G, ctx); if (r.chiuso && !r.riuscita) throw Object.assign(new Error('annullata'), { annullato: true, esito: r }); if (r.premio > 0 && !G.stato.ospite) G.paga(r.premio, g.titolo); return r; } }));
export default libero([
  { id: 'padel', titolo: 'Partita di padel', luogo: 'Pala Padel', x: 117.5, z: -505, orario: [8, 23], premio: 15, abilita: 'padel', icona: 'padel', testo: 'Uno contro uno, vince chi arriva prima a due giochi.', gioca: padel },
  { id: 'consegne', titolo: 'Consegne a domicilio', luogo: 'Sublime Tentazione', x: null, z: null, locale: 'sublime', orario: [8, 22], premio: 20, abilita: 'guida', icona: 'scooter', testo: 'In Ape o in vespa: cinque pacchi da portare prima che scada il tempo.', gioca: consegne },
  { id: 'gara', titolo: 'Gara in campagna', luogo: 'Strada di campagna', x: 701, z: 660, orario: [0, 24], premio: 40, abilita: 'guida', icona: 'bandiera', testo: 'Più di un chilometro fra ulivi e muretti contro tre rivali.', gioca: gara },
  { id: 'foto', titolo: 'Album del paese', luogo: 'Piazza della locomotiva', x: -190, z: -214, orario: [6, 21], premio: 5, abilita: 'fotografia', icona: 'foto', testo: 'Sette luoghi veri da fotografare. Cinque euro per ogni foto nuova.', gioca: foto },
  { id: 'oggetti', titolo: 'Oggetti smarriti', luogo: 'Comune', x: null, z: null, posto: 'comune', orario: [0, 24], premio: 10, abilita: null, icona: 'diamante', testo: 'Quindici oggetti persi in giro per il paese: segui gli indizi e trovane tre.', gioca: oggetti },
  { id: 'rigori', titolo: 'Calci di rigore', luogo: 'Campo sportivo', x: 377, z: 46, orario: [7, 23], premio: 10, abilita: 'forma', icona: 'campo', testo: 'Cinque tiri dal dischetto: per vincere servono tre gol.', gioca: rigori },
]);
