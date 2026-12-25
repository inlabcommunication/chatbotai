// Castello (modello indicativo, da rifare su foto) e locomotiva, nelle posizioni di OpenStreetMap.
import * as THREE from 'three';

export const CASTELLO = [-209, -502];
export const LOCOMOTIVA = [-180, -197];
export const sgombraCastello = (e) => !e.p.some(([x, z]) => Math.abs(x - CASTELLO[0]) < 17 && Math.abs(z - CASTELLO[1]) < 15);

export function monumenti({ scena, trama, grana }) {
  const pietra = new THREE.MeshStandardMaterial({ roughness: 0.95, map: trama(256, 256, (k) => {
    grana(k, 256, 256, '#c3a97f', 3000, 0.09);
    k.fillStyle = '#0003'; for (let y = 0; y < 256; y += 32) { k.fillRect(0, y, 256, 2); for (let x = (y / 32 % 2) * 32; x < 256; x += 64) k.fillRect(x, y, 2, 32); }
  }) });
  pietra.map.repeat.set(4, 2);
  const nero = new THREE.MeshStandardMaterial({ color: 0x17181a, metalness: 0.6, roughness: 0.45 });
  const rosso = new THREE.MeshStandardMaterial({ color: 0x9c1f1a, roughness: 0.6 });
  function metti(g, m, x, y, z) { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; scena.add(o); return o; }
  const scatola = (w, h, d, m, x, y, z) => metti(new THREE.BoxGeometry(w, h, d), m, x, y, z);

  const [cx, cz] = CASTELLO;
  scatola(24, 10, 18, pietra, cx, 5, cz);
  for (let x = -11; x <= 11; x += 2.2) for (const z of [-9, 9]) scatola(1.1, 1, 0.7, pietra, cx + x, 10.5, cz + z);
  for (let z = -8; z <= 8; z += 2.2) for (const x of [-12, 12]) scatola(0.7, 1, 1.1, pietra, cx + x, 10.5, cz + z);
  for (const x of [-12, 12]) for (const z of [-9, 9]) {
    metti(new THREE.CylinderGeometry(3, 3.4, 14, 20), pietra, cx + x, 7, cz + z);
    metti(new THREE.CylinderGeometry(3.4, 3.4, 0.8, 20), pietra, cx + x, 14.4, cz + z);
    for (let a = 0; a < 6.28; a += 0.785) scatola(0.9, 1, 0.9, pietra, cx + x + Math.cos(a) * 2.9, 15.3, cz + z + Math.sin(a) * 2.9);
  }
  for (const x of [-6, 0, 6]) scatola(1, 1.8, 0.1, nero, cx + x, 7, cz + 9.05);
  scatola(3, 4, 0.1, nero, cx, 2, cz + 9.05);

  const [lx, lz] = LOCOMOTIVA;
  scatola(9, 0.3, 3, pietra, lx, 0.15, lz);
  for (const z of [-0.75, 0.75]) scatola(9, 0.12, 0.1, nero, lx, 0.36, lz + z);
  metti(new THREE.CylinderGeometry(0.95, 0.95, 4.4, 24).rotateZ(Math.PI / 2), nero, lx - 0.8, 2.1, lz);
  scatola(2.2, 2.4, 2.2, nero, lx + 2.4, 2.4, lz); scatola(2.6, 0.2, 2.5, nero, lx + 2.4, 3.7, lz);
  scatola(7, 0.35, 2, rosso, lx + 0.2, 1.1, lz);
  metti(new THREE.CylinderGeometry(0.3, 0.22, 1.1, 14), nero, lx - 2.4, 3.5, lz);
  metti(new THREE.SphereGeometry(0.42, 14, 10), nero, lx - 0.7, 3.05, lz);
  for (const x of [-2.3, -0.7, 0.9, 2.5]) for (const z of [-1.05, 1.05]) {
    metti(new THREE.CylinderGeometry(0.7, 0.7, 0.15, 24).rotateX(Math.PI / 2), rosso, lx + x, 1.05, lz + z);
    metti(new THREE.CylinderGeometry(0.2, 0.2, 0.22, 12).rotateX(Math.PI / 2), nero, lx + x, 1.05, lz + z);
  }
  return [[cx - 15, cx + 15, cz - 12.5, cz + 12.5], [lx - 4.5, lx + 4.5, lz - 1.5, lz + 1.5]]
    .map(([a, b, c, d]) => ({ p: [[a, c], [b, c], [b, d], [a, d]], box: [a, b, c, d] }));
}
