// Zona I: vedi indice.js e PROGETTO.md
export default {
  case: {
    // caserma dei Carabinieri, Via Tateo 12: posto dalle coordinate del titolare; facciata inventata finche' non c'e' una foto. Due corpi della carta, un palazzo solo
    1415: { piani: 2, pt: 3.7, pi: 3.2, par: 1, muro: 'intonaco', tinta: '#f4ecd8', sporco: .12, cornici: '#e2d6bd', marca: '#e6dac2', cornicione: .35, zoccolo: { h: .95, tinta: '#cfc4ad' }, infissi: '#f2f2ee', tapp: '#e9e6dc', porta: '#23406e', ringhiera: '#3a3f46', auto: false, tettoCose: 0, muri: { 2: { // x da sinistra: 0 = sud… misure dalla strada
      fori: [['portone_ferro', 4.2, 0, { l: 1.9, h: 2.7, tinta: '#23406e' }], ['finestra_inferriata', [1.6, 6.8], 0], ['finestra_tapparella', [1.6, 4.2, 6.8], 1]],
      pezzi: [['insegna_piatta', 4.2, 2.86, { l: 4.6, h: .62, z: .08, testo: 'CARABINIERI', f: '#14284f', k: '#ffffff', c: 'dritto' }], ['numero_civico', 5.6, 1.9, { n: 12 }], ['lampione_muro', [2.9, 5.95], 2.5]] } } },
    1406: { piani: 2, pt: 3.26, pi: 3.2, par: 1, muro: 'intonaco', tinta: '#f4ecd8', sporco: .12, cornici: '#e2d6bd', marca: '#e6dac2', cornicione: .35, zoccolo: { h: .95, tinta: '#cfc4ad' }, infissi: '#f2f2ee', tapp: '#e9e6dc', porta: '#23406e', ringhiera: '#3a3f46', auto: false, tettoCose: 0, muri: { 3: { fori: [['finestra_inferriata', [1.6, 4.6], 0], ['finestra_tapparella', [1.6, 4.6], 1]] } } },
  },
  oggetti: [['segnale_divieto_sosta', -90.6, -252.5, 270]],
};
