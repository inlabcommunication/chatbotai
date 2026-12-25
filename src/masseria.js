// Masseria Sacramento, modellata a mano: facciata a nord (-z), viale bianco che arriva dal paese.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

const CX = 630, FRONTE = 2254;
export const sgombra = (e) => !e.p.some(([x, z]) => x > 605 && x < 675 && z > 2235 && z < 2280);

export function masseria({ scena, trama, grana, istanze, sullAsfalto, caso }) {
  const collisioni = [];
  const solido = (x0, x1, z0, z1) => collisioni.push({ p: [[x0, z0], [x1, z0], [x1, z1], [x0, z1]], box: [x0, x1, z0, z1] });

  // Pietra a conci: un riquadro di trama vale 4 metri
  const conci = trama(512, 512, (k) => {
    k.fillStyle = '#8f8674'; k.fillRect(0, 0, 512, 512);
    for (let r = 0; r < 16; r++) for (let c = -1; c < 9; c++) {
      const n = r * 17 + c, t = 188 + caso(n) * 32;
      k.fillStyle = `rgb(${t + 8},${t - 2},${t - 24})`;
      k.fillRect(c * 64 + (r % 2) * 32 + 1.5, r * 32 + 1.5, 61, 29);
    }
    for (let i = 0; i < 5000; i++) { k.fillStyle = caso(i) > 0.5 ? '#fff1' : '#0001'; k.fillRect(caso(i + 0.2) * 512, caso(i + 0.6) * 512, 3, 3); }
  });
  conci.repeat.set(0.25, 0.25);
  const pietra = new THREE.MeshStandardMaterial({ map: conci, roughness: 0.9 });
  const m = (color, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.85, ...extra });
  const chiaro = m(0xd9cfb8), terrazzo = m(0xe6dcc4), vetro = m(0x1b2a35, { roughness: 0.1, metalness: 0.8 });
  const legno = m(0x4a3220), ferro = m(0x1d1f21, { metalness: 0.6 });
  const tegole = trama(256, 256, (k) => {
    grana(k, 256, 256, '#9a5f45', 2000, 0.1);
    for (let y = 0; y < 256; y += 16) { k.fillStyle = '#0004'; k.fillRect(0, y, 256, 3); }
    for (let x = 0; x < 256; x += 12) { k.fillStyle = '#0002'; k.fillRect(x, 0, 2, 256); }
  });
  const coppi = m(0xffffff, { map: tegole, side: THREE.DoubleSide });

  function metti(g, materiale, x = 0, y = 0, z = 0) {
    const o = new THREE.Mesh(g, materiale); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; scena.add(o); return o;
  }
  // Scatola data dai suoi estremi, con trama in scala reale
  function blocco(x0, x1, y0, y1, z0, z1, materiale = pietra) {
    const w = x1 - x0, h = y1 - y0, d = z1 - z0, g = new THREE.BoxGeometry(w, h, d), uv = g.attributes.uv;
    const lati = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];
    for (let i = 0; i < uv.count; i++) { const [a, b] = lati[Math.floor(i / 4)]; uv.setXY(i, uv.getX(i) * a, uv.getY(i) * b); }
    return metti(g, materiale, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
  }
  // Parete frontale con archi veri, cornice in rilievo e vetrata arretrata
  function portico(x0, x1, archi) {
    const s = new THREE.Shape(); s.moveTo(x0, 0);
    for (const [cx, r] of archi) { s.lineTo(cx - r, 0); s.lineTo(cx - r, 1.9); s.absarc(cx, 1.9, r, Math.PI, 0, true); s.lineTo(cx + r, 0); }
    s.lineTo(x1, 0); s.lineTo(x1, 4.2); s.lineTo(x0, 4.2);
    metti(new THREE.ExtrudeGeometry(s, { depth: 0.6, bevelEnabled: false, curveSegments: 24 }), pietra, 0, 0, FRONTE);
    for (const [cx, r] of archi) {
      metti(new THREE.TorusGeometry(r + 0.14, 0.15, 8, 32, Math.PI), chiaro, cx, 1.9, FRONTE);
      blocco(cx - r, cx + r, 0, 1.9 + r, FRONTE + 2.3, FRONTE + 2.4, vetro);
      for (const dx of [-r / 2, 0, r / 2]) blocco(cx + dx - 0.04, cx + dx + 0.04, 0, 1.9 + r, FRONTE + 2.25, FRONTE + 2.3, ferro);
    }
  }
  function ringhiera(x0, x1, z, y) {
    blocco(x0, x1, y + 1, y + 1.07, z - 0.03, z + 0.03, ferro);
    for (let x = x0; x <= x1; x += 0.3) blocco(x - 0.015, x + 0.015, y, y + 1, z - 0.015, z + 0.015, ferro);
  }
  function finestra(x, y, z, w = 1, h = 1.5) {
    blocco(x - w / 2 - 0.15, x + w / 2 + 0.15, y - 0.15, y + h + 0.15, z - 0.08, z, chiaro);
    blocco(x - w / 2, x + w / 2, y, y + h, z - 0.11, z - 0.08, vetro);
    blocco(x - 0.04, x + 0.04, y, y + h, z - 0.13, z - 0.11, legno);
  }

  // Ali basse con terrazzo (a ovest tre archi, a est uno)
  const ovest = CX - 18, est = CX + 14;
  portico(ovest, CX - 6, [[CX - 15.6, 1.6], [CX - 12, 1.6], [CX - 8.4, 1.6]]);
  portico(CX + 6, est, [[CX + 8.3, 1.6]]);
  finestra(CX + 12, 1.2, FRONTE, 1.3, 1.2);
  for (const [a, b] of [[ovest, CX - 6], [CX + 6, est]]) {
    blocco(a, b, 0, 4.2, FRONTE + 2.5, FRONTE + 13);
    blocco(a, a + 0.5, 0, 4.2, FRONTE + 0.6, FRONTE + 2.5); blocco(b - 0.5, b, 0, 4.2, FRONTE + 0.6, FRONTE + 2.5);
    blocco(a, b, 4.2, 4.45, FRONTE, FRONTE + 13, terrazzo);
    blocco(a - 0.1, b + 0.1, 4.0, 4.25, FRONTE - 0.15, FRONTE, chiaro);
  }
  blocco(ovest, CX - 6, 4.45, 5.0, FRONTE, FRONTE + 0.3); // parapetto in pietra
  ringhiera(CX + 6, est, FRONTE + 0.15, 4.45);
  for (const x of [CX - 14, CX - 10]) blocco(x, x + 1.2, 4.45, 4.9, FRONTE + 5, FRONTE + 6, chiaro);

  // Corpo centrale a tre piani con frontone
  const Z = FRONTE + 1.8, H = 9;
  blocco(CX - 6, CX + 6, 0, H, Z, FRONTE + 13);
  const timpano = new THREE.Shape([new THREE.Vector2(CX - 6, H), new THREE.Vector2(CX + 6, H), new THREE.Vector2(CX, H + 2.8)]);
  metti(new THREE.ExtrudeGeometry(timpano, { depth: FRONTE + 13 - Z, bevelEnabled: false }), pietra, 0, 0, Z);
  const falda = Math.hypot(6.4, 3);
  for (const lato of [-1, 1]) {
    const g = new THREE.BoxGeometry(falda, 0.18, FRONTE + 13 - Z + 0.2);
    metti(g, coppi, CX + lato * 3.15, H + 1.5, (Z + FRONTE + 13) / 2 + 0.15).rotation.z = -lato * Math.atan2(3, 6.4);
  }
  blocco(CX - 6.1, CX + 6.1, 4.45, 4.65, Z - 0.12, Z, chiaro);
  blocco(CX - 6.1, CX + 6.1, H - 0.1, H + 0.08, Z - 0.12, Z, chiaro);
  metti(new THREE.CircleGeometry(0.6, 28).rotateY(Math.PI), vetro, CX, H + 0.7, Z - 0.03);
  metti(new THREE.TorusGeometry(0.68, 0.13, 8, 32), chiaro, CX, H + 0.7, Z - 0.04);
  for (const x of [-3.6, 0, 3.6]) finestra(CX + x, 5.6, Z);
  for (const x of [-1.8, 1.8]) {
    blocco(CX + x - 0.75, CX + x + 0.75, 0, 2.75, Z - 0.08, Z, chiaro);
    blocco(CX + x - 0.55, CX + x + 0.55, 0, 2.55, Z - 0.11, Z - 0.08, legno);
  }
  for (const x of [-5.2, -1.8, 1.8, 5.2]) blocco(CX + x - 0.12, CX + x + 0.12, 7, 7.45, Z - 0.25, Z, ferro);
  // Comignoli
  for (const [x, z] of [[-4.6, 1.2], [-4.6, 4]]) {
    blocco(CX + x - 0.45, CX + x + 0.45, 9.2, 11.4, Z + z, Z + z + 0.9);
    blocco(CX + x - 0.6, CX + x + 0.6, 11.4, 11.6, Z + z - 0.15, Z + z + 1.05, chiaro);
    metti(new THREE.ConeGeometry(0.6, 0.5, 4).rotateY(Math.PI / 4), chiaro, CX + x, 11.85, Z + z + 0.45);
  }
  solido(ovest, est, FRONTE, FRONTE + 13);

  // Cortile, gradoni d'ingresso e vialetto
  blocco(CX - 19, CX + 15, 0, 0.14, FRONTE - 3, FRONTE + 1.8, chiaro);
  for (let i = 0; i < 6; i++) blocco(CX - 4, CX + 4, 0, 0.16 - i * 0.012, FRONTE - 4.6 - i * 1.5, FRONTE - 3.2 - i * 1.5, terrazzo);
  for (const x of [-4.6, 4.6]) { blocco(CX + x - 0.3, CX + x + 0.3, 0, 0.7, FRONTE - 1, FRONTE - 0.4, m(0x9a3b2a)); metti(new THREE.IcosahedronGeometry(0.5, 1), m(0xb3202a, { flatShading: true }), CX + x, 1, FRONTE - 0.7); }

  // Piscina a est con bordo, lettini e ombrelloni
  blocco(CX + 16, CX + 36, 0, 0.12, FRONTE, FRONTE + 17, terrazzo);
  blocco(CX + 19, CX + 33, 0.12, 0.15, FRONTE + 4, FRONTE + 12, m(0x2fb6b0, { roughness: 0.08, metalness: 0.35 }));
  for (let i = 0; i < 6; i++) {
    blocco(CX + 20 + i * 2.2, CX + 20.8 + i * 2.2, 0.3, 0.45, FRONTE + 13.5, FRONTE + 15.4, m(0xf4f1ea));
    if (i % 2 === 0) { blocco(CX + 21.4 + i * 2.2, CX + 21.5 + i * 2.2, 0, 2.4, FRONTE + 15, FRONTE + 15.1, legno); metti(new THREE.ConeGeometry(1.3, 0.5, 10), m(0xece5d4), CX + 21.45 + i * 2.2, 2.6, FRONTE + 15.05); }
  }
  solido(CX + 19, CX + 33, FRONTE + 4, FRONTE + 12);

  // Siepi ai lati dei gradoni
  const cespugli = [];
  for (let x = -18; x <= 14; x += 1.1) if (Math.abs(x) > 5.5) for (const z of [-5, -8.5]) cespugli.push([CX + x, FRONTE + z]);
  istanze(new THREE.IcosahedronGeometry(0.75, 1).scale(1, 0.8, 1).translate(0, 0.45, 0), m(0x46602c, { flatShading: true }), cespugli, (i) => 0.8 + caso(i) * 0.4);

  // Viale: staccionata in legno a ovest e pilastro in pietra a est
  const viale = [[619, 2130], [624, 2176], [630, 2214], [630, FRONTE - 12]];
  const staccionata = [];
  for (let i = 1; i < viale.length; i++) {
    const [ax, az] = viale[i - 1], [bx, bz] = viale[i], l = Math.hypot(bx - ax, bz - az), r = -Math.atan2(bz - az, bx - ax);
    for (let d = 0; d < l; d += 3) {
      const x = ax + (bx - ax) * d / l - 4.6, z = az + (bz - az) * d / l;
      if (sullAsfalto(x, z)) continue;
      staccionata.push(new THREE.CylinderGeometry(0.08, 0.1, 1.3, 7).translate(x, 0.65, z));
      for (const y of [0.65, 1.1]) staccionata.push(new THREE.BoxGeometry(Math.min(3, l - d), 0.09, 0.07).rotateY(r).translate(x + (bx - ax) / l * 1.5, y, z + (bz - az) / l * 1.5));
    }
  }
  metti(mergeGeometries(staccionata), legno);
  blocco(CX + 5.4, CX + 6.6, 0, 3, 2214, 2215.2); blocco(CX + 5.2, CX + 6.8, 3, 3.25, 2213.8, 2215.4, chiaro);

  // Tratto di viale fino ai gradini e insegna sul pilastro
  blocco(CX - 3, CX + 3, 0, 0.085, FRONTE - 26, FRONTE - 12, m(0xd6c29c));
  const insegna = trama(512, 256, (k) => {
    k.fillStyle = '#f7f3e8'; k.fillRect(0, 0, 512, 256); k.fillStyle = '#5c6b45'; k.textAlign = 'center';
    k.font = 'bold 62px Georgia, serif'; k.fillText('MASSERIA', 256, 110); k.fillText('SACRAMENTO', 256, 185);
  });
  metti(new THREE.PlaneGeometry(2.6, 1.3).rotateY(Math.PI), new THREE.MeshStandardMaterial({ map: insegna }), CX + 6, 2.1, 2213.95);

  // Uliveti a filari
  const ulivi = [];
  for (let x = CX - 70; x <= CX + 70; x += 7) for (let z = 2140; z <= 2390; z += 6) {
    if (z > 2225 && z < 2285 && x > CX - 26 && x < CX + 42) continue;
    if (x > CX - 14 && x < CX + 9 && z <= 2250) continue;
    const xx = x + caso(x * z) - 0.5, zz = z + caso(x + z) - 0.5;
    if (!sullAsfalto(xx, zz) && !sullAsfalto(xx + 3, zz) && !sullAsfalto(xx - 3, zz)) ulivi.push([xx, zz]);
  }
  const tronco = mergeGeometries([new THREE.CylinderGeometry(0.16, 0.3, 1.5, 7).translate(0, 0.75, 0), new THREE.CylinderGeometry(0.08, 0.13, 1, 6).rotateZ(0.6).translate(-0.3, 1.7, 0), new THREE.CylinderGeometry(0.08, 0.13, 1, 6).rotateZ(-0.6).translate(0.3, 1.7, 0)]);
  istanze(tronco, m(0x564a3a), ulivi);
  const foglie = [];
  for (let i = 0; i < 260; i++) {
    const a = caso(i) * 6.28, b = Math.acos(2 * caso(i + 0.5) - 1), r = 0.5 + 0.5 * Math.cbrt(caso(i + 0.9));
    foglie.push(new THREE.TetrahedronGeometry(0.28).rotateX(a * 3).rotateY(b * 5).translate(Math.sin(b) * Math.cos(a) * r * 1.7, 2.5 + Math.cos(b) * r * 1.1, Math.sin(b) * Math.sin(a) * r * 1.7));
  }
  istanze(mergeGeometries(foglie), m(0x6d7c58, { side: THREE.DoubleSide, flatShading: true }), ulivi, (i) => 0.8 + caso(i + 3) * 0.45);
  return collisioni;
}
