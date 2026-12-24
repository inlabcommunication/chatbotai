// Il personaggio del giocatore: costruito a pezzi (modello provvisorio) e l'editor per comporlo.
import * as THREE from 'three';

export const SCELTE = {
  sesso: ['Personaggio', [['u', 'Uomo'], ['d', 'Donna']]],
  corpo: ['Corporatura', [[0.9, 'Snella'], [1, 'Media'], [1.14, 'Robusta']]],
  volto: ['Volto', [['ovale', 'Ovale'], ['tondo', 'Tondo'], ['lungo', 'Allungato']]],
  pelle: ['Pelle', [['#f1c9a5', 'Chiara'], ['#d9a47c', 'Media'], ['#b0764f', 'Ambrata'], ['#7a4b30', 'Scura']]],
  taglio: ['Capelli', [['corti', 'Corti'], ['ciuffo', 'Ciuffo'], ['lunghi', 'Lunghi'], ['ricci', 'Ricci'], ['rasati', 'Rasati']]],
  tinta: ['Colore capelli', [['#241a14', 'Neri'], ['#4a2d18', 'Castani'], ['#b98a3e', 'Biondi'], ['#8a3b1c', 'Rossi'], ['#b9b9b9', 'Grigi']]],
  barba: ['Barba', [['no', 'No'], ['corta', 'Corta'], ['lunga', 'Lunga']]],
  occhiali: ['Occhiali', [['no', 'No'], ['vista', 'Da vista'], ['sole', 'Da sole']]],
  sopra: ['Sopra', [['felpa', 'Felpa'], ['maglietta', 'Maglietta'], ['giacca', 'Giacca']]],
  felpa: ['Colore sopra', [['#2e6b8f', 'Blu'], ['#b02a2a', 'Rosso'], ['#3d7a44', 'Verde'], ['#d59a1c', 'Giallo'], ['#6a4a8c', 'Viola'], ['#1b1b1f', 'Nero'], ['#e8e8e8', 'Bianco']]],
  sotto: ['Pantaloni', [['#333a4a', 'Jeans'], ['#17171a', 'Neri'], ['#8a7a5c', 'Beige'], ['#3a4a2e', 'Militari']]],
  scarpe: ['Scarpe', [['#f4f4f4', 'Bianche'], ['#1a1a1a', 'Nere'], ['#a0282d', 'Rosse']]],
  extra: ['Accessorio', [['no', 'Nessuno'], ['cappello', 'Cappellino'], ['zaino', 'Zaino'], ['orologio', 'Orologio']]],
};
export const BASE = Object.fromEntries(Object.entries(SCELTE).map(([k, [, v]]) => [k, v[0][0]]));

export function costruisci(look, gruppo = new THREE.Group()) {
  const a = { ...BASE, ...look };
  for (const o of [...gruppo.children]) gruppo.remove(o);
  const mat = new Map();
  const m = (c, ruvido = 0.8) => {
    if (!mat.has(c)) { const t = new THREE.MeshStandardMaterial({ color: c, roughness: ruvido }); t.userData.outlineParameters = { visible: false }; mat.set(c, t); }
    return mat.get(c);
  };
  const pezzo = (geo, materiale, x, y, z, padre) => {
    const o = new THREE.Mesh(geo, materiale); o.position.set(x, y, z); o.castShadow = true; o.userData.originale = true; padre.add(o); return o;
  };
  const sfera = (r, mt, x, y, z, padre, sx = 1, sy = 1, sz = 1) => { const o = pezzo(new THREE.SphereGeometry(r, 20, 14), mt, x, y, z, padre); o.scale.set(sx, sy, sz); return o; };
  const capsula = (r, l, mt, x, y, z, padre) => pezzo(new THREE.CapsuleGeometry(r, l, 6, 14), mt, x, y, z, padre);
  const corpo = new THREE.Group(); gruppo.add(corpo);
  const donna = a.sesso === 'd', largo = Number(a.corpo), pelle = m(a.pelle, 0.65), su = m(a.felpa), giu = m(a.sotto), pelo = m(a.tinta, 0.9);
  const arto = (x, y) => { const g = new THREE.Group(); g.position.set(x, y, 0); corpo.add(g); return g; };
  gruppo.gambe = [-1, 1].map((s) => {
    const g = arto(s * 0.11 * largo, 0.92);
    capsula(0.088 * largo, 0.3, giu, 0, -0.21, 0, g); capsula(0.07 * largo, 0.32, giu, 0, -0.62, 0, g);
    sfera(0.085, m(a.scarpe, 0.5), 0, -0.855, 0.04, g, 0.95, 0.7, 1.6);
    return g;
  });
  const spalle = (donna ? 0.215 : 0.255) * largo, corte = a.sopra === 'maglietta';
  gruppo.braccia = [-1, 1].map((s) => {
    const g = arto(s * (spalle + 0.045), 1.46);
    capsula(0.062 * largo, 0.2, su, s * 0.012, -0.14, 0, g); capsula(0.048, 0.22, corte ? pelle : su, s * 0.02, -0.42, 0, g);
    sfera(0.05, pelle, s * 0.022, -0.62, 0, g, 0.8, 1.15, 1);
    if (a.extra === 'orologio' && s < 0) pezzo(new THREE.CylinderGeometry(0.054, 0.054, 0.035, 14), m('#111111', 0.3), s * 0.022, -0.55, 0, g);
    return g;
  });
  // busto sagomato: vita, torace e spalle
  const profilo = [[0.001, 0.9], [donna ? 0.19 : 0.175, 0.92], [donna ? 0.145 : 0.175, 1.12], [donna ? 0.2 : 0.215, 1.3], [spalle * 0.95, 1.43], [0.09, 1.54], [0.001, 1.55]];
  const busto = pezzo(new THREE.LatheGeometry(profilo.map(([x, y]) => new THREE.Vector2(x, y)), 24), su, 0, 0, 0, corpo);
  busto.scale.set(largo, 1, 0.66 * largo);
  pezzo(new THREE.CylinderGeometry(0.173 * largo, 0.168 * largo, 0.1, 20), giu, 0, 0.93, 0, corpo).scale.z = 0.7;
  if (a.sopra === 'felpa') { sfera(0.13, su, 0, 1.5, -0.1, corpo, 1.1, 0.8, 0.7); pezzo(new THREE.BoxGeometry(0.22, 0.1, 0.03), su, 0, 1.08, 0.125 * largo, corpo); }
  if (a.sopra === 'giacca') pezzo(new THREE.BoxGeometry(0.07, 0.48, 0.02), m('#f4f4f4'), 0, 1.24, 0.14 * largo, corpo);
  if (a.extra === 'zaino') capsula(0.13, 0.2, m('#4a3b2a'), 0, 1.24, -0.22 * largo, corpo).scale.z = 0.6;
  pezzo(new THREE.CylinderGeometry(0.055, 0.065, 0.1, 14), pelle, 0, 1.57, 0, corpo);
  const forma = { ovale: [1, 1.14, 1], tondo: [1.1, 1.05, 1.03], lungo: [0.93, 1.27, 0.97] }[a.volto];
  const testa = new THREE.Group(); testa.position.y = 1.72; corpo.add(testa);
  sfera(0.125, pelle, 0, 0, 0, testa, ...forma);
  for (const s of [-1, 1]) {
    sfera(0.02, m('#ffffff', 0.3), s * 0.045, 0.015, 0.11, testa, 1.2, 0.8, 0.5);
    sfera(0.01, m('#2a1c12', 0.2), s * 0.045, 0.015, 0.121, testa);
    pezzo(new THREE.BoxGeometry(0.05, 0.011, 0.012), pelo, s * 0.046, 0.05, 0.116, testa).rotation.z = -s * 0.08;
    sfera(0.028, pelle, s * 0.126 * forma[0], 0, 0, testa, 0.5, 1.1, 0.8);
  }
  sfera(0.022, pelle, 0, -0.022, 0.124, testa, 0.8, 1.2, 1);
  pezzo(new THREE.TorusGeometry(0.028, 0.006, 8, 14, Math.PI), m(donna ? '#b4434d' : '#8a4a3c'), 0, -0.055, 0.112, testa).rotation.z = Math.PI;
  const calotta = (r, apertura, y = 0.015) => { const o = pezzo(new THREE.SphereGeometry(r, 24, 14, 0, 6.29, 0, apertura), pelo, 0, y, -0.008, testa); o.rotation.x = -0.45; o.scale.set(forma[0], forma[1], forma[2]); return o; };
  if (a.taglio === 'rasati') calotta(0.129, 1.25);
  else {
    calotta(0.137, 1.4);
    if (a.taglio === 'ciuffo') sfera(0.06, pelo, 0.01, 0.135, 0.065, testa, 1.5, 0.65, 1);
    if (a.taglio === 'lunghi') { capsula(0.11, 0.2, pelo, 0, -0.08, -0.065, testa).scale.set(1.15, 1, 0.65); for (const s of [-1, 1]) capsula(0.03, 0.2, pelo, s * 0.12, -0.06, 0, testa); }
    if (a.taglio === 'ricci') for (let i = 0; i < 26; i++) { const u = i * 2.4, v = 0.15 + (i / 26) * 0.95; sfera(0.042, pelo, Math.sin(v) * Math.cos(u) * 0.135, Math.cos(v) * 0.155 + 0.01, Math.sin(v) * Math.sin(u) * 0.13 - 0.025, testa); }
  }
  if (a.barba !== 'no') {
    const b = pezzo(new THREE.SphereGeometry(0.128, 24, 12, Math.PI * 0.05, Math.PI * 0.9, Math.PI * 0.66, Math.PI * 0.3), pelo, 0, 0, 0.004, testa);
    b.scale.set(forma[0], forma[1], forma[2]);
    if (a.barba === 'lunga') sfera(0.07, pelo, 0, -0.14, 0.06, testa, 1.1, 1.2, 0.7);
    pezzo(new THREE.BoxGeometry(0.055, 0.012, 0.012), pelo, 0, -0.043, 0.122, testa);
  }
  if (a.occhiali !== 'no') {
    const nero = m('#111111', 0.25);
    for (const s of [-1, 1]) {
      pezzo(new THREE.TorusGeometry(0.033, 0.006, 8, 20), nero, s * 0.047, 0.015, 0.13, testa);
      if (a.occhiali === 'sole') pezzo(new THREE.CircleGeometry(0.032, 20), nero, s * 0.047, 0.015, 0.13, testa);
      pezzo(new THREE.BoxGeometry(0.008, 0.008, 0.13), nero, s * 0.1, 0.022, 0.068, testa).rotation.y = s * 0.28;
    }
    pezzo(new THREE.BoxGeometry(0.028, 0.007, 0.007), nero, 0, 0.025, 0.132, testa);
  }
  if (a.extra === 'cappello') { const c = m('#1d4e9e'); pezzo(new THREE.SphereGeometry(0.142, 20, 10, 0, 6.29, 0, 1.25), c, 0, 0.055, -0.01, testa); pezzo(new THREE.BoxGeometry(0.15, 0.012, 0.1), c, 0, 0.11, 0.16, testa); }
  gruppo.corpo = corpo;
  return gruppo;
}
