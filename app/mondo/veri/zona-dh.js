// Zona DH, i tavolini all'aperto e le verande dalle foto dell'utente: piazza all'inizio di Corso Repubblica, pedana davanti al Mixo', Fashion Cafe', Bar Nami'. I pezzi stanno in strumenti/blender/arredo_terrazza.mjs; vedi indice.js e PROGETTO.md
const tavolo = (x, z, t, s) => [[t, x, z, 0], [s, x - .74, z, 90], [s, x + .74, z, 270]];
const lungo = (x, z, t, s) => [[t, x, z, 0], [s, x, z - .74, 0], [s, x, z + .74, 180]];
export default {
  suoli: [
    // il gradino chiaro su cui poggia la veranda del Fashion Cafe'
    { base: 'marciapiede', tipo: 'lastre', tinta: '#e9dcc6', p: [[-91.8, -240.4], [-89.4, -240.4], [-89.4, -234.7], [-85, -234.4], [-85, -233], [-91.8, -233.3]] },
  ],
  via: { oggetti: [[[-227.4, -263], [-214.6, -263], [-214.6, -243.4], [-227.4, -243.4]], [[-105, -246], [-98.5, -246], [-98.5, -239.5], [-105, -239.5]], [[-193, -227], [-174, -227], [-174, -221], [-193, -221]]] },
  oggetti: [
    // inizio di Corso Repubblica: due pergole bianche contro le case, tavoli neri e sedie ocra verso il corso, vasi coi banani, barili; in mezzo si passa
    ['pergola_bianca', -224, -250.6, 94], ['pergola_bianca', -223.7, -254.8, 94],
    ...[-249.5, -251.8, -254, -256.2].flatMap((z, i) => lungo(-224 + i * .1, z, 'tavolo_nero', i % 2 ? 'sedia_ocra' : 'sedia_bianca')),
    ...[-246.2, -250, -252.6, -255.2, -257.8].flatMap(z => lungo(-221.1, z, 'tavolo_nero', 'sedia_ocra')),
    ['tavolo_alto_nero', -221.2, -243.9, 0], ['sgabello_nero', -221.2, -243.3, 0], ['sgabello_nero', -221.2, -244.5, 0],
    ['vaso_bianco_grande', -221, -248.7, 0], ['vaso_bianco_grande', -221, -259.6, 0], ['vaso_nero_alto', -221, -251.3, 0], ['vaso_nero_alto', -221, -256.5, 0], ['barile_nero', -221, -253.9, 0],
    ['lampione_tre_lanterne', -221.5, -247.6, 0], ['lampione_tre_lanterne', -221.5, -261.6, 0],
    // davanti al Mixo': pedana col telaio bruno, lampione a tre lanterne; all'angolo le palline e la macchinina a gettoni
    ['gazebo_bruno', -181, -223.9, 0], ['vaso_nero_alto', -185.3, -224.8, 0], ['vaso_nero_alto', -176.7, -224.8, 0], ['lampione_tre_lanterne', -190.6, -225.4, 0],
    ['distributore_palline', -190.9, -236.9, 180], ['distributore_palline', -190.3, -236.9, 180], ['macchinina_gettoni', -188.2, -236.6, 95],
    // Fashion Cafe': la veranda sull'angolo (origine nello spigolo della casa); di la' da Via Tateo il prato finto coi tavoli bianchi
    ['veranda_fashion', -89.74, -234.55, 182.6], ['tappeto_verde', -101.6, -241.4, 0], ['ombrellone_grande', -101.6, -241.4, 0], ...lungo(-102.9, -241.4, 'tavolo_tondo', 'sedia_bianca'), ...lungo(-100.3, -241.4, 'tavolo_tondo', 'sedia_bianca'),
    ['veranda_nami', 20, -232.02, 183.3],
  ],
  alberi: [['banano', -221, -248.7, .62], ['banano', -221, -259.6, .55]],
};
