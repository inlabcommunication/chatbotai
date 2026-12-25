// Via Fratelli Bandiera: La Strega col fronte arretrato e la terrazza (dalle foto dell'utente): vedi indice.js e PROGETTO.md
// Misure della terrazza: u = metri lungo la vetrata partendo da sinistra (sud), v = metri dalla parete di fondo verso la strada
const P = (u, v) => [+(-31.8 - .228 * u + .974 * v).toFixed(2), +(136.2 - .974 * u - .228 * v).toFixed(2)], pol = (a, b, c, d) => [P(a, c), P(b, c), P(b, d), P(a, d)];
const F = 77, D = 257; // gradi: verso la strada, verso la vetrata
const LEGNO = '#8a6a52', PIETRA = '#a3a8ad', BIANCO = '#f1f0ec', posto = (u, v, m = 'tavolo_tovaglia', q = .66) => [[m, ...P(u, v), F], ['sedia_intreccio', ...P(u, v - q), F], ['sedia_intreccio', ...P(u, v + q), D]];
export default {
  nuove: { 9405: { p: [P(0, .02), P(12.7, .02), P(12.7, 1), P(0, 1)], k: [1, 1, 3, 1], y: 15.4 } },
  case: { 9405: { piani: 1, pt: 3.95, par: .04, muro: 'intonaco', tinta: '#2b2d30', sporco: .06, cornicione: 0, zoccolo: 0, marca: 0, cornici: 0, tettoCose: 0, muri: { 2: {} } } },
  suoli: [ // pietra grigia davanti alla porta, legno scuro sotto i tavoli
    { base: 'piazza', tipo: 'lastre', tinta: PIETRA, p: pol(2.9, 5.6, 0, 6.1) }, { base: 'piazza', tipo: 'doghe', tinta: LEGNO, p: pol(-.05, 2.9, 0, 6.1) }, { base: 'piazza', tipo: 'doghe', tinta: LEGNO, p: pol(5.6, 12.65, 0, 6.1) }, { base: 'marciapiede', p: pol(-.05, 12.65, 6.1, 6.9) },
  ],
  recinti: [
    { tipo: 'intonaco', h: 1, p: [P(.15, 5.75), P(2.9, 5.75)], tinta: BIANCO, cappello: 'pietra' }, { tipo: 'intonaco', h: 1, p: [P(5.6, 5.75), P(12.5, 5.75)], tinta: BIANCO, cappello: 'pietra' }, { tipo: 'intonaco', h: 1.15, p: [P(11.4, 1.15), P(11.4, 5.6)], tinta: BIANCO, cappello: 'pietra' },
  ],
  alberi: [['oleandro', ...P(12, 1.8), .75], ['cespuglio', ...P(12, 2.8), .9], ['oleandro', ...P(12, 3.8), .7], ['cespuglio', ...P(12, 4.9), .9]],
  oggetti: [...posto(1.45, 2.7, 'tavolo_tondo', .82), ['sedia_intreccio', ...P(.63, 2.7), 347], ['sedia_intreccio', ...P(2.27, 2.7), 167], ...posto(1.45, 4.7), ...[6.6, 8.5, 10.4].flatMap(u => [...posto(u, 2.3), ...posto(u, 4.55)]),
    ['lampada_terra', ...P(.45, 1.5), 0], ['lampada_terra', ...P(10.95, 1.4), 0], ['lampada_terra', ...P(7.55, 5.3), 0], ['fioriera', ...P(2.95, 1.45), F]],
  via: { oggetti: [pol(-.3, 12.9, -.3, 6.2)], alberi: [pol(-.3, 12.9, -.3, 6.2)], muri: [pol(-.3, 12.9, -.3, 6.2)] },
};
