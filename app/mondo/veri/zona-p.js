// Zona P: Pala Padel (foto dell'utente). I campi sono il modello 'padel'; qui il contorno: ghiaia chiara con tavolini rossi e bianchi, vasi di fiori lungo il prato, pini tutt'intorno. Vedi indice.js e PROGETTO.md
export default {
  case: {},
  suoli: [
    { tipo: 'ghiaia', tinta: '#f3ede2', base: 'cemento', p: [[155.6, -531], [171.6, -529.5], [169.4, -494.6], [153, -495.6]] },
    { tipo: 'ghiaia', tinta: '#f3ede2', base: 'cemento', p: [[114.6, -498.4], [153, -495.8], [153, -493.4], [114.6, -495.8]] }
  ],
  recinti: [],
  oggetti: [
    ['fila', 'fioriera', 156.6, -527, 154.6, -500, 6, 90],
    ['tavolino_bar', 162, -523], ['sedia_bianca', 162, -524, 180], ['sedia_bianca', 162, -522, 0], ['sedia_bianca', 161, -523, 90],
    ['tavolino_bar', 163, -515], ['sedia_bianca', 163, -516, 180], ['sedia_bianca', 163, -514, 0], ['sedia_bianca', 164, -515, 270],
    ['tavolino_bar', 161.5, -507], ['sedia_bianca', 161.5, -508, 180], ['sedia_bianca', 161.5, -506, 0],
    ['ombrellone', 162.6, -523.9], ['ombrellone', 163.7, -515.8], ['cestino', 158.6, -498.6, 0]
  ],
  alberi: [
    ['fila', 'pino_aleppo', 119, -536.5, 168, -533.6, 7, 1], ['fila', 'pino_aleppo', 176, -529, 173.5, -497, 5, .9], ['pino_domestico', 92, -531, .8], ['pino_aleppo', 101, -530, .9]
  ],
  via: { oggetti: [], alberi: [[[88, -540], [180, -540], [180, -489], [112, -489], [112, -500], [88, -500]]], muri: [] }
};
