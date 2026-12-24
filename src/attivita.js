// Attività dei clienti: insegne sulle facciate e titolari davanti al negozio (non si possono colpire).
import * as THREE from 'three';

export const ATTIVITA = [
  { id: 'mixo', nome: 'MIXÒ', sotto: 'lounge bar', chi: 'Antonio', fondo: '#111111', testo: '#ffffff', x: true, maglia: 0x222222 },
  { id: 'ottica', nome: 'VISION OTTICA', sotto: 'Capone', chi: 'Mariangela', fondo: '#6d1a2c', testo: '#ffffff', maglia: 0x6d1a2c },
  { id: 'arteoro', nome: 'ARTE ORO', sotto: 'gioielleria', chi: 'Stefano', fondo: '#0c0c0c', testo: '#d9ac45', maglia: 0x141414 },
  { id: 'diram', nome: 'DIRAM', sotto: '', chi: 'Gianmarco', fondo: '#f4c414', testo: '#111111', maglia: 0xf4c414, furgone: true },
  { id: 'sacramento', nome: 'MASSERIA SACRAMENTO', sotto: '', chi: 'Chef Enrico', maglia: 0xf4f4f4 },
  { id: 'sublime', nome: 'SUBLIME TENTAZIONE', sotto: 'pasticceria', chi: null, fondo: '#7a2e5d', testo: '#ffffff' },
  { id: 'inlab', nome: 'INLAB', sotto: 'communication', chi: null, fondo: '#141414', testo: '#ffffff' },
  { id: 'padel', nome: 'PALA PADEL', sotto: '', chi: null, fondo: '#0d4f8b', testo: '#ffffff', campo: true },
];

export function attivita({ scena, mete, strade, dentro, libero, trama, persona, cartello }) {
  const m = (color, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.7, ...extra });
  function scatola(padre, w, h, d, materiale, x, y, z) {
    const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), materiale); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; padre.add(o); return o;
  }
  // Direzione della strada nel punto della meta
  function normale([x, z]) {
    let meglio = [1, 0], dist = 1e9;
    for (const s of strade) for (let i = 1; i < s.p.length; i++) for (const [a, b] of [s.p[i - 1], s.p[i]]) {
      const d = Math.hypot(a - x, b - z);
      if (d < dist) { dist = d; const dx = s.p[i][0] - s.p[i - 1][0], dz = s.p[i][1] - s.p[i - 1][1], l = Math.hypot(dx, dz) || 1; meglio = [-dz / l, dx / l]; }
    }
    return meglio;
  }
  for (const a of ATTIVITA) {
    const [px, pz] = mete[a.id];
    let [nx, nz] = normale([px, pz]);
    // Cerca la facciata più vicina su uno dei due lati
    let lontano = 7;
    for (const lato of [1, -1]) for (let d = 3; d < lontano; d += 0.25) if (dentro(px + nx * lato * d, pz + nz * lato * d)) { lontano = d; if (lato < 0) { nx = -nx; nz = -nz; } break; }
    if (a.id !== 'sacramento') {
      const g = new THREE.Group(); scena.add(g);
      g.position.set(px + nx * (lontano - 0.35), 0, pz + nz * (lontano - 0.35)); g.rotation.y = Math.atan2(-nx, -nz);
      if (a.campo) {
        const c = new THREE.Group(); g.add(c); c.position.z = -1;
        scatola(c, 10, 0.06, 6, m(0x1763a6), 0, 0.12, 0);
        for (const z of [-2.9, 0, 2.9]) scatola(c, 10, 0.02, 0.08, m(0xffffff), 0, 0.16, z);
        scatola(c, 0.06, 0.9, 6, m(0x222222, { transparent: true, opacity: 0.7 }), 0, 0.6, 0);
        for (const x of [-5, 5]) scatola(c, 0.08, 3, 6, m(0xaad4ee, { transparent: true, opacity: 0.25 }), x, 1.6, 0);
      }
      const insegna = trama(512, 160, (k) => {
        k.fillStyle = a.fondo; k.fillRect(0, 0, 512, 160); k.fillStyle = a.testo; k.textAlign = 'center';
        k.font = 'bold 66px system-ui'; k.fillText(a.nome, 256, a.sotto ? 82 : 102, 480);
        k.font = '34px system-ui'; k.fillText(a.sotto, 256, 132);
      });
      scatola(g, 6, 3.2, 0.2, m(new THREE.Color(a.fondo)), 0, 1.6, 0);
      scatola(g, 1.3, 2.4, 0.05, m(0x1a2a36, { metalness: 0.8, roughness: 0.1 }), -1.7, 1.2, 0.13);
      scatola(g, 2.8, 1.8, 0.05, m(0x8fb4c8, { metalness: 0.7, roughness: 0.1 }), 1, 1.3, 0.13);
      const t = new THREE.Mesh(new THREE.PlaneGeometry(6, 1.6), new THREE.MeshStandardMaterial({ map: insegna })); t.position.set(0, 3.9, 0.12); g.add(t);
      scatola(g, 6.2, 0.1, 1.1, m(new THREE.Color(a.fondo)), 0, 3, 0.6).rotation.x = 0.25;
      if (a.x) for (const r of [0.75, -0.75]) scatola(g, 0.45, 3.6, 0.2, m(0xff2d55, { emissive: 0x661122 }), 0, 6.5, 0).rotation.z = r;
    }
    if (a.chi) {
      const o = persona(a.maglia, 0x2a2d34);
      o.position.set(px + nx * 2.2 - nz * 1.5, 0, pz + nz * 2.2 + nx * 1.5); o.rotation.y = Math.atan2(-nx, -nz);
      if (a.chi === 'Mariangela') { // capelli lunghi
        const capelli = m(0x3a2214);
        const cupola = new THREE.Mesh(new THREE.SphereGeometry(0.2, 16, 10, 0, 6.29, 0, 1.6), capelli); cupola.position.set(0, 1.82, -0.02); o.corpo.add(cupola);
        scatola(o.corpo, 0.36, 0.5, 0.12, capelli, 0, 1.6, -0.14);
      }
      cartello(a.chi, o.position.x, 2.35, o.position.z, 0.11);
    }
    if (a.furgone) {
      const f = new THREE.Group(); scena.add(f);
      f.position.set(px + nx * 2 + nz * 4.5, 0, pz + nz * 2 - nx * 4.5); f.rotation.y = Math.atan2(nz, -nx);
      const bianco = m(0xf2f2f2, { metalness: 0.3, roughness: 0.35 });
      scatola(f, 2, 2, 3.4, bianco, 0, 1.5, -0.6); scatola(f, 2, 1.4, 1.5, bianco, 0, 1.2, 1.85);
      scatola(f, 1.85, 0.6, 0.05, m(0x1a2a36, { metalness: 0.8, roughness: 0.1 }), 0, 1.55, 2.62);
      scatola(f, 2.04, 0.45, 3.42, m(0xf4c414), 0, 1.5, -0.6);
      for (const x of [-1, 1]) for (const z of [-1.6, 1.7]) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.4, 0.25, 20).rotateZ(Math.PI / 2), m(0x111111)); r.position.set(x, 0.4, z); f.add(r); }
    }
  }
}
