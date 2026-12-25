// Zona T, Via Tateo: caserma dei Carabinieri, lato di fronte, incrocio con Via D'Azeglio (foto 83, 84, 85). Vedi indice.js e PROGETTO.md
import { palazzo, bal, pf, fascia, T, NERO } from './mani.js';
const PIETRA = '#cdb48a', ROSA = '#e9b89f';
const rosa = (muri, m) => palazzo(muri, { piani: 2, pt: 5.3, pi: 3.9, par: .7, tinta: ROSA, sporco: .4, marca: PIETRA, cornicione: 1, zoccolo: T(1, PIETRA, { mat: 'conci' }), persiana: '#5a4032', ringhiera: NERO, soletta: PIETRA, ...m });
const PORTA = '#4a2f26', MENS = { d: .95, ring: 'dritta', mensole: true };
export default {
  case: {
    // la caserma: portone ad arco di pietra, insegna bianca, balconi con le mensole
    1410: rosa({ 3: { fori: [['portone_arco', 1.55, 0, { l: 1.7, h: 3.1, tinta: PORTA }], ['finestra_inferriata', 6.1, 0, { l: 1.2, h: 2.4, dy: .5 }], pf([1.7, 6.1], 1)], balconi: [bal(.1, 3.9, 1, MENS), bal(5.1, 7.1, 1, MENS)], fasce: [fascia(.45, .7, 0, 3.2, PIETRA, .07), fascia(2.4, 2.65, 0, 3.2, PIETRA, .07)], pezzi: [['insegna', 4.15, 3.2, { l: 1.25, h: .6, testo: 'CARABINIERI', f: '#f2f3f4', k: '#1d3f86' }], ['condizionatore', 7.3, 3.6, {}]] } }),
    // a sinistra il basso con la terrazza sopra
    1412: rosa({ 3: { fori: [['fin_arco', 4.75, 0, { l: 1.6, h: .8, dy: 1.75 }]], fasce: [fascia(0, 7.7, 4.85, 5.2, PIETRA, .16)], pluviali: [5.85] } }, { piani: 1, pt: 5.2, par: 1, tetto: 'piano' }),
    1417: rosa({ 3: { fori: [['fin_vetro', 7.65, 0, { l: 1.2, h: 3.3, dy: 1, tinta: '#b9c6cc' }], ['fin_vetro', 7.65, 1, { l: 1.2, h: 1.5 }], pf(3, [1])], balconi: [bal(1.7, 4.3, 1, { d: 1.1 })], pluviali: [[6.1, '#7a4a40']] } }, { marca: 0, zoccolo: T(.7, '#b9a58c') }),
    // di fronte: casa chiara con lo zoccolo di conci, poi la gialla
    1402: palazzo({ 2: { fori: [['portone_legno', 1.55, 0, { l: 1.5, h: 2.85, tinta: '#4b332a' }], ['fin_persiane', 4.2, 0, { l: .8, h: 1.2, dy: 1.5, tinta: '#8a4f35' }], ['porta_pannelli', 5.75, 0, { l: .95, h: 2.6, tinta: '#b9ab97' }], ['porta_arco_vetri', 7.75, 0, { l: .95, h: 2.9, tinta: '#e9e6e0' }], pf([2.2, 6.4], 1)], balconi: [bal(1, 3.4, 1, MENS), bal(5.4, 7.6, 1, MENS)], fasce: [fascia(0, 8.41, 4.9, 5.1, '#c9c2bd', .06)], pezzi: [['insegna', 1.45, 3.45, { l: 1.4, h: .5, testo: 'C.I.S.L.', f: '#2c4f9a', k: '#ffffff' }], ['condizionatore', [3.3, 4.25], 3, {}]] } }, { piani: 2, pt: 5.2, pi: 3.8, par: .7, tinta: '#e6dfdf', sporco: .45, zoccolo: T(1.9, '#d8bd8c', { mat: 'conci' }), persiana: '#5e3b33', ringhiera: NERO, soletta: '#cfc5b6' }),
    1405: palazzo({ 5: { fori: [['finestrino', [2.8, 5], 0, { l: .55, h: .7, dy: 1.3 }], ['fin_persiane', 6.2, 0, { l: .9, h: 1.7, dy: 1, tinta: '#5a4a44' }], pf([1.7, 5.4], 1)], balconi: [bal(.2, 3.4, 1, MENS), bal(4.3, 6.5, 1, MENS)], pluviali: [[2.1, '#d8bb6e']] } }, { piani: 2, pt: 5.1, pi: 3.9, par: .7, tinta: '#efd08a', sporco: .45, cornici: '#d9b56c', cornicione: 1, zoccolo: T(1, '#d8bd8c', { mat: 'conci' }), persiana: '#5e3b33', ringhiera: NERO, soletta: '#cfb98c' }),
    // incrocio con Via D'Azeglio: la casa bassa e lunga, e il palazzo rosa nuovo
    1369: palazzo({ 2: { fori: [['finestrino', 1.5, 0, { l: .8, h: .6, dy: 1.9 }], ['portoncino_verde', 2.75, 0, { l: .8, h: 2.1, tinta: '#8d8f90' }]], pluviali: [[5.1, '#f1efea']] }, 3: { fori: [['porta_pannelli', 4.2, 0, { l: .9, h: 2.2, tinta: '#e9e7e1' }], ['finestrino', [1.9, 6.2], 0, { l: .55, h: .6, dy: 1.7 }]] } }, { piani: 1, pt: 4.4, par: .5, tinta: '#efede8', sporco: .7, cornicione: 1, marca: '#d9c9a0', zoccolo: T(.8, '#b7a88f') }),
    1413: palazzo({ 2: { fori: [['fin_nastro', 2, 0, { l: 1.9, h: .45, dy: 2.2 }], ['pf_vetro', [1.65, 3.2], 1, { l: .85, h: 2 }], ['fin_vetro', [4.75, 6.6], 1, { l: .9, h: 1.7, dy: .5 }]], balconi: [bal(1, 2.75, 1, { d: 1, ring: 'dritta' })] }, 1: { fori: [['fin_vetro', 1.2, 1, { l: .7, h: 1.6 }]] } }, { piani: 2, pt: 4.2, pi: 3.1, par: .4, tinta: '#ccaea2', sporco: .15, tetto: 'coppi', cornicione: .8, zoccolo: T(.3, '#a99a90'), infissi: '#3f3a3a', ringhiera: '#3a3f42', soletta: '#d9cfc8' }),
  },
  // aranci e masselli davanti alla casa bianca di Via Roma 12
  suoli: [{ base: 'marciapiede', tipo: 'masselli', tinta: '#e6d9c4', p: [[-135.6, -243], [-124.9, -243.4], [-124.4, -238.7], [-135.4, -238.9]] }],
  alberi: [['arancio', -129.4, -240.5, 1.05], ['arancio', -125.6, -240.5, 1.05]],
};
