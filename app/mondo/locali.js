// I locali dei clienti, ognuno sul muro vero del suo civico. casa/muro = numeri della casa nella carta regionale; l,h = foro della vetrina nel muro (metri); x = metri dal bordo sinistro del muro, guardando dalla strada, al centro della vetrina (se manca: a meta' muro).
// Per spostare un locale basta cambiare casa e muro (si trovano con strumenti/chiedi.mjs). I modelli delle facciate stanno in risorse/luoghi/<nome>.json.
export const LOCALI = {
  mixo: { nome: 'Mixò Lounge Bar', insegna: 'MIXÒ', sotto: 'Lounge Bar', via: 'Via Roma 5', titolare: 'Antonio Bazzano', tipo: 'bar', casa: 927, muro: 1, x: 3.43, l: 4.6, h: 2.8 },
  mixo2: { nome: 'Mixò Lounge Bar', insegna: 'MIXÒ', sotto: 'Lounge Bar', via: 'Via Roma 5', titolare: 'Antonio Bazzano', tipo: 'bar', parte: 'mixo', casa: 924, muro: 0, x: 2, l: 1.86, h: 2.8 } /* seconda meta' della stessa facciata: solo da vedere, si entra da mixo */,
  capone: { nome: 'VisionOttica Capone', insegna: 'VISIONOTTICA CAPONE', via: 'Corso della Repubblica 4', titolare: 'Mariangela', tipo: 'ottica', casa: 433, muro: 2, x: 2.9, l: 2.16, h: 3.5 },
  arteoro: { nome: 'Arte Oro', insegna: 'ARTE ORO', sotto: 'Laboratorio orafo', via: 'Corso della Repubblica 46', titolare: 'Stefano', tipo: 'gioielleria', casa: 881, muro: 3, x: 4.6, l: 1.62, h: 3.15 },
  sublime: { nome: 'Sublime Tentazione', insegna: 'SUBLIME TENTAZIONE', via: 'Corso Antonio Gramsci 29', titolare: 'Angelo', tipo: 'dolci', casa: 990, muro: 2, l: 6, h: 3.1 },
  diram: { nome: 'DIRAM Ricambi', insegna: 'DIRAM', sotto: 'Ricambi auto e moto', via: 'Piazza Regina del Santo Rosario 10', titolare: 'Gianmarco', tipo: 'ricambi', casa: 1881, muro: 3, l: 5.5, h: 3 },
  paresteta: { nome: 'Paresteta', insegna: 'PARESTETA', sotto: 'Prodotti per capelli ed estetica', via: 'Via Giacomo Matteotti 91', titolare: '', tipo: 'bellezza', casa: 1837, muro: 5, l: 6, h: 2.85 }
};
const perCasa = new Map(Object.entries(LOCALI).map(([n, L]) => [L.casa, { n, ...L }]));
/** il locale che sta nella casa u, se c'e' */
export const localeDi = u => perCasa.get(u.id);
/** dalla parete w (con gb/ga quote a terra) al punto dove si monta la facciata: L.x o centro del muro, a terra, +z verso la strada */
export function montaggio(n, w, T) { const L = LOCALI[n], c = L.x ?? w.L / 2, x = w.x + w.dx * c, z = w.z + w.dz * c, r = Math.atan2(w.nx, w.nz), y = T.suolo(x + w.nx * .3, z + w.nz * .3); return { id: n, ...L, x, z, y, r, davanti: { x: x + w.nx * 1.6, z: z + w.nz * 1.6 }, W: (a, b) => [x + Math.cos(r) * a + Math.sin(r) * b, z - Math.sin(r) * a + Math.cos(r) * b] }; }
