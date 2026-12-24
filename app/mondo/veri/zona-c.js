// Zona C: Piazza Vittorio Emanuele, piazza della locomotiva, Via Roma. Vedi indice.js e PROGETTO.md
export default {
  nuove: {
    // casa 442 della carta = terrazza bassa; il palazzo e la casetta dietro sono questi due corpi
    9200: { p: [[-233.2, -236.7], [-232.2, -229], [-231.8, -225.4], [-224.05, -226.48], [-225.66, -237.8]], k: [1, 1, 2, 3, 0], y: 32, pt: 6.1, pi: 5, piani: 2, par: .5 },
    9201: { p: [[-228.7, -222.5], [-223.2, -220.8], [-218.76, -221.2], [-219.26, -226.74], [-224.05, -226.54], [-231.8, -225.4], [-232, -224.6]], k: [0, 0, 3, 3, 0, 0, 0], y: 31.6, pt: 4.2, par: .3 },
  },
  case: {
    442: { piani: 1, pt: .9, par: 0 },
    9200: { piani: 2, pt: 6.1, pi: 5, par: .5 },
    433: { piani: 2, pt: 5.7, pi: 5, par: .5 },
    432: { piani: 2, pt: 5.4, pi: 4.8, par: .8 },
    438: { piani: 2, pt: 4.6, pi: 3.6, par: .8 },
    909: { piani: 2, pt: 5, pi: 3.6, par: .9 }, 886: { piani: 2, pt: 5, pi: 3.6, par: .9 }, 922: { piani: 2, pt: 4.4, pi: 3.8, par: .6 },
    927: { piani: 5, pt: 4.4, pi: 3.1, par: .6 }, 924: { piani: 5, pt: 4.4, pi: 3.1, par: .6 },
    // foto 1 e 4 della piazza: palazzina chiara ottocentesca, poi quella grigia col balconcino sull'arco
    943: { piani: 2, pt: 5, pi: 4.6, par: .7, muro: 'intonaco', tinta: '#f5f1e6', sporco: .28, cornici: '#e4d8bf', marca: '#e9dfca', cornicione: 2, zoccolo: { h: .8, tinta: '#d8cfbc' }, persiana: '#6e5a44', porta: '#5b4632' }, 951: { piani: 2, pt: 5, pi: 4.6, par: .7, muro: 'intonaco', tinta: '#f5f1e6', sporco: .28, cornici: '#e4d8bf', marca: '#e9dfca', cornicione: 2, zoccolo: { h: .8, tinta: '#d8cfbc' }, persiana: '#6e5a44', porta: '#5b4632' },
    921: { piani: 2, pt: 5, pi: 4.4, par: .5, muro: 'intonaco', tinta: '#dedad0', sporco: .5, cornici: '#c9c3b5', marca: '#cfc9bb', cornicione: 2, zoccolo: { h: .9, tinta: '#b5b0a5' }, persiana: '#5a5046', porta: '#4c3b2c' }, 910: { piani: 2, pt: 5, pi: 4.4, par: .5, muro: 'intonaco', tinta: '#dedad0', sporco: .5, cornici: '#c9c3b5', marca: '#cfc9bb', cornicione: 2, zoccolo: { h: .9, tinta: '#b5b0a5' }, persiana: '#5a5046', porta: '#4c3b2c' },
    // il palazzo ocra dietro la vecchia stazione
    1400: { piani: 3, pt: 4.2, pi: 3.2, par: .6, muro: 'intonaco', tinta: '#e8bd7c', sporco: .2, cornici: '#f3e2c2', marca: '#f0dcb8', cornicione: .35, zoccolo: { h: .9, tinta: '#cdb38c' }, persiana: '#7b4a2c', ringhiera: '#4a3a2e', soletta: '#e9d9bb' }, 1401: { piani: 3, pt: 4.2, pi: 3.2, par: .6, muro: 'intonaco', tinta: '#e8bd7c', sporco: .2, cornici: '#f3e2c2', marca: '#f0dcb8', cornicione: .35, zoccolo: { h: .9, tinta: '#cdb38c' }, persiana: '#7b4a2c', ringhiera: '#4a3a2e', soletta: '#e9d9bb' }, 1403: { piani: 3, pt: 4.2, pi: 3.2, par: .6, muro: 'intonaco', tinta: '#e8bd7c', sporco: .2, cornici: '#f3e2c2', marca: '#f0dcb8', cornicione: .35, zoccolo: { h: .9, tinta: '#cdb38c' }, persiana: '#7b4a2c', ringhiera: '#4a3a2e', soletta: '#e9d9bb' },
    1418: { piani: 2, pt: 4.6, pi: 4, par: .6, muro: 'intonaco', tinta: '#e6b089', sporco: .2, cornici: '#f4e6d2', marca: '#f0dcc6', persiana: '#6d4630', soletta: '#eadccb' }, 1409: { piani: 2, pt: 4.6, pi: 4, par: .6, muro: 'intonaco', tinta: '#e6b089', sporco: .2, cornici: '#f4e6d2', marca: '#f0dcc6', persiana: '#6d4630', soletta: '#eadccb' },
    1423: { piani: 2, pt: 4.4, pi: 3.6, par: .6 }, 1420: { piani: 2, pt: 4.4, pi: 3.6, par: .6 }, 1428: { piani: 2, pt: 4.4, pi: 3.6, par: .6 },
    // il palazzo verde a sei piani che si vede da tutta la piazza
    2129: { piani: 6, pt: 3.8, pi: 3.1, par: 1, muro: 'intonaco', tinta: '#d3d3a0', sporco: .15, cornici: 0, marca: '#eef0dc', cornicione: .35, soletta: '#f2f1e8', ringhiera: '#e8e8de', tapp: '#efeee4', persiana: '#8a7a55' }, 2130: { piani: 6, pt: 3.8, pi: 3.1, par: 1, muro: 'intonaco', tinta: '#d3d3a0', sporco: .15, cornici: 0, marca: '#eef0dc', cornicione: .35, soletta: '#f2f1e8', ringhiera: '#e8e8de', tapp: '#efeee4', persiana: '#8a7a55' },
    // il palazzo rosa a fasce bordo' dall'altra parte del parco
    1438: { piani: 4, muro: 'intonaco', tinta: '#f0b7ae', sporco: .15, cornici: 0, marca: '#a14d50', cornicione: [1, '#a14d50'], zoccolo: { h: 1, tinta: '#b9807c' }, soletta: '#a14d50', tapp: '#efe6dc' }, 1439: { piani: 4, muro: 'intonaco', tinta: '#f0b7ae', sporco: .15, cornici: 0, marca: '#a14d50', cornicione: [1, '#a14d50'], zoccolo: { h: 1, tinta: '#b9807c' }, soletta: '#a14d50', tapp: '#efe6dc' }, 1440: { piani: 4, muro: 'intonaco', tinta: '#f0b7ae', sporco: .15, cornici: 0, marca: '#a14d50', cornicione: [1, '#a14d50'], zoccolo: { h: 1, tinta: '#b9807c' }, soletta: '#a14d50', tapp: '#efe6dc' }, 1441: { piani: 4, muro: 'intonaco', tinta: '#f0b7ae', sporco: .15, cornici: 0, marca: '#a14d50', cornicione: [1, '#a14d50'], zoccolo: { h: 1, tinta: '#b9807c' }, soletta: '#a14d50', tapp: '#efe6dc' }, 1442: { piani: 4, muro: 'intonaco', tinta: '#f0b7ae', sporco: .15, cornici: 0, marca: '#a14d50', cornicione: [1, '#a14d50'], zoccolo: { h: 1, tinta: '#b9807c' }, soletta: '#a14d50', tapp: '#efe6dc' },
  },
  // --- la piazza della locomotiva e il parco, dalle foto dell'utente: da nord a sud passeggio chiaro, gradino, cubetti grigi, cordolo chiaro, pista ocra, prato col vialetto a curve
  suoli: [
    { tipo: 'lastre', tinta: '#efebe2', su: ['piazza'], p: [[-207, -234], [-28, -234], [-28, -204], [-207, -204]] },
    { tipo: 'cubetti', tinta: '#dcdbd8', su: ['piazza'], p: [[-203, -218.6], [-28, -222], [-28, -210.4], [-203, -207]] },
    { tipo: 'masselli', tinta: '#f2c684', su: ['vialetto'], p: [[-206, -208], [78, -213], [78, -206], [-206, -200.8]] },
    { base: 'prato', tipo: 'prato', p: [[-207, -202.2], [-161, -202.6], [-161, -186.2], [-207, -181]] },
    { base: 'vialetto', tipo: 'masselli', tinta: '#cdbfae', p: [[-206, -190.2], [-196, -189.3], [-184, -188.4], [-172, -188.2], [-160.6, -189.4], [-160.6, -186.6], [-172, -185.8], [-184, -186], [-196, -186.9], [-206, -187.8]] },
    { tipo: 'masselli', tinta: '#cdbfae', su: ['vialetto'], p: [[-161, -200.6], [78, -205.8], [78, -170], [-161, -170]] },
  ],
  // via le cose messe in automatico: pini in fila, muretti, lampioni antichi, panchine di legno
  via: {
    alberi: [[[-207, -233], [-26, -233], [-26, -176], [-207, -176]]],
    oggetti: [[[-207, -233], [-26, -233], [-26, -176], [-207, -176]]],
    muri: [[[-212, -207], [78, -212], [78, -184], [-60, -182.5], [-212, -181.5]]],
  },
  oggetti: [
    // lampioni bianchi curvi: due file sul passeggio, una nel parco
    ['fila', 'lampione_curvo', -198, -207.9, -32, -211.2, 9, 0], ['fila', 'lampione_curvo', -188, -219.6, -128, -220.8, 4, 180], ['fila', 'lampione_curvo', -88, -221.6, -34, -222.6, 3, 180],
    ['fila', 'lampione_curvo', -170, -184.6, -50, -186, 6, 0],
    // panche bianche di pietra lungo il gradino e fra i lampioni
    ['fila', 'panca_pietra_lunga', -193, -219.2, -133, -220.4, 7, 180], ['fila', 'panca_pietra_lunga', -84, -221.4, -36, -222.4, 5, 180], ['fila', 'panchina_pietra', -187.6, -208.2, -42.4, -211, 8, 0],
    ['cestino', -178, -219, 0], ['cestino', -143, -219.8, 0], ['cestino', -80, -221, 0], ['cestino', -40, -221.8, 0],
    ['fontanella', -118, -214.6, 0], ['bacheca', -168, -229.2, 180], ['edicola', -140, -226, 180], ['altalena', -106, -190.5, 0], ['scivolo', -100, -193, 90],
  ],
  alberi: [
    // alberelli tondi: lungo la strada, e in fila fra la pista e il prato
    ['fila', 'palla', -196, -226, -136, -227, 7, 1], ['fila', 'palla', -84, -227.6, -34, -228.2, 6, 1],
    ['fila', 'arancio', -170, -200.6, -44, -203, 17, 1.05], ['fila', 'palla', -156, -196.6, -52, -199, 9, .8],
    // i pini grandi dietro la locomotiva, il cedro e le palme
    ['pino_domestico', -178, -180.4, 1.05], ['pino_domestico', -168.5, -181.2, 1.15], ['pino_domestico', -158, -180.2, 1], ['pino_aleppo', -150, -181.6, 1.1], ['palma', -186.5, -181.4, .8], ['conifera', -74, -181, 1.25], ['pino_domestico', -118, -181, .9], ['palma', -96, -183, .7],
    ['palma', -129.5, -219.4, .85], ['palma', -93.5, -220.6, .9], ['palma', -90.5, -224.6, .8],
  ]
};
