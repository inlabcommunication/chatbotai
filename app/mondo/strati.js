// Materiali di terra, muri e tetti messi in pila in una sola texture a strati: un disegno solo per ogni pezzo di paese.
// L'ordine qui deve essere lo stesso di strumenti/mondo/strisce.mjs. [nome, metri per ripetizione]
export const STRATI = [['asfalto', 4], ['asfalto_rattoppato', 4], ['basole', 2.4], ['cordolo', 2], ['marciapiede', 1.8], ['cemento', 2], ['terra', 2], ['terra_rossa', 1.5], ['erba', 2], ['erba_secca', 2], ['ghiaia', 2], ['campo_arato', 4],
  ['roccia', 2.5], ['intonaco', 2], ['intonaco_scrostato', 2], ['tufo', 2], ['pietra_secco', 2], ['pietra_liscia', 2], ['coppi', 2.5], ['guaina', 3], ['cotto', 2.15], ['lamiera', 1.12], ['cementine', .8], ['padel_blu', 1],
  ['lastre', 3.2], ['masselli', 2], ['mattoncini', 2], ['cubetti', 1.7], ['conci', 2.2], ['mattoni', 1.8], ['piastre', 2.6]]; // aggiunti dalle foto vere: i primi quattro sono terra, conci mattoni piastre sono muri. Non ne entrano altri: 31 da 512 e' il massimo di una striscia WebP
export const S = Object.fromEntries(STRATI.map(([n], i) => [n, i]));
/** condizioni per lo shader: v = nome della variabile dello strato */
const tra = (v, a, b) => `abs(${v}-${((a + b) / 2).toFixed(1)})<${((b - a) / 2 + .5).toFixed(1)}`;
export const eMuro = v => `(${tra(v, S.intonaco, S.pietra_liscia)}||${tra(v, S.conci, S.piastre)})`, eTerra = v => `(${tra(v, 0, S.roccia)}||${tra(v, S.lastre, S.cubetti)})`;
export const LONTANO = STRATI.length; // strato in piu: i pezzi di facciata visti da lontano
