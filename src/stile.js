// Stile "cartone 3D": ombre a gradini, colori vivi, contorni neri, teste grandi.
import * as THREE from 'three';

const scala = new THREE.DataTexture(new Uint8Array([120, 185, 255]), 3, 1, THREE.RedFormat);
scala.needsUpdate = true;
const fatti = new WeakMap();
const senzaContorno = { visible: false };

function toon(m) {
  if (fatti.has(m)) return fatti.get(m);
  const t = new THREE.MeshToonMaterial({ gradientMap: scala, map: m.map, color: m.color.clone(), vertexColors: m.vertexColors, side: m.side, transparent: m.transparent, opacity: m.opacity });
  if (m.emissive) { t.emissive = m.emissive; t.emissiveIntensity = m.emissiveIntensity; }
  const hsl = t.color.getHSL({});
  if (hsl.s > 0.08 && !m.userData.originale) t.color.setHSL(hsl.h, Math.min(1, hsl.s * 1.35), Math.min(0.92, hsl.l * 1.15 + 0.03));
  if (t.transparent) t.userData.outlineParameters = senzaContorno;
  fatti.set(m, t); fatti.set(t, t); return t;
}

export function cartone(scena) {
  scena.traverse((o) => {
    if ((!o.isMesh && !o.isSprite) || o.userData.originale) return;
    const m = o.material;
    if (o.isMesh && m.isMeshStandardMaterial | m.isMeshLambertMaterial) o.material = toon(m);
    // Niente contorno su cielo, cartelli, terreno, fogliame e ripetizioni
    else if (!m.isMeshToonMaterial) m.userData.outlineParameters = senzaContorno;
    if (o.isInstancedMesh || o.userData.piatto) o.material.userData.outlineParameters = senzaContorno;
  });
}

// Testa più grande e occhi, come nei giochi a cartoni
export function testona(persona, pezzo, occhiali) {
  const corpo = persona.corpo, perno = 1.6, k = 1.5;
  if (!occhiali) for (const x of [-0.065, 0.065]) {
    pezzo(new THREE.SphereGeometry(0.038, 10, 8), new THREE.MeshLambertMaterial({ color: 0xffffff }), x, 1.815, 0.145, corpo).scale.z = 0.5;
    pezzo(new THREE.SphereGeometry(0.02, 8, 8), new THREE.MeshLambertMaterial({ color: 0x14100c }), x, 1.81, 0.168, corpo);
  }
  for (const o of corpo.children) {
    if (!o.isMesh || o.position.y < 1.6) continue;
    o.position.set(o.position.x * k, perno + (o.position.y - perno) * k, o.position.z * k); o.scale.multiplyScalar(k);
  }
}
