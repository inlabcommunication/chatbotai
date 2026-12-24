// La versione lontana di un luogo vero in un pezzo solo: il colore medio di ogni materiale passa ai vertici. Da 10 chiamate grafiche a 1.
import * as THREE from 'three';
const tinte = new Map(), _v = new THREE.Vector3(), _n = new THREE.Matrix3();
function media(m) {
  if (tinte.has(m.uuid)) return tinte.get(m.uuid); const c = m.color.clone(), im = m.map?.image; if (im) try { const t = document.createElement('canvas'); t.width = t.height = 16; const k = t.getContext('2d', { willReadFrequently: true }); k.drawImage(im, 0, 0, 16, 16); const d = k.getImageData(0, 0, 16, 16).data; let r = 0, g = 0, b = 0; for (let i = 0; i < d.length; i += 4) { r += d[i]; g += d[i + 1]; b += d[i + 2]; } const n = d.length / 4 * 255; c.multiply(new THREE.Color().setRGB(r / n, g / n, b / n, THREE.SRGBColorSpace)); } catch { } tinte.set(m.uuid, c); return c;
}
export function unisciLontano(g) {
  g.updateMatrixWorld(true); const inv = g.matrixWorld.clone().invert(), l = []; let nv = 0, ni = 0;
  g.traverse(o => { if (!o.isMesh || Array.isArray(o.material) || o.material.transparent || o.material.alphaTest > 0 || o.material.name === 'foglie') return; const n = o.geometry.attributes.position.count; l.push(o); nv += n; ni += o.geometry.index ? o.geometry.index.count : n; }); if (l.length < 2) return g;
  const P = new Float32Array(nv * 3), N = new Float32Array(nv * 3), C = new Float32Array(nv * 3), I = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni); let v = 0, i = 0;
  for (const o of l) { const G = o.geometry, p = G.attributes.position, q = G.attributes.normal, m = inv.clone().multiply(o.matrixWorld), c = media(o.material); _n.getNormalMatrix(m); const b = v; for (let k = 0; k < p.count; k++, v++) { _v.fromBufferAttribute(p, k).applyMatrix4(m).toArray(P, v * 3); if (q) _v.fromBufferAttribute(q, k).applyMatrix3(_n).normalize().toArray(N, v * 3); C[v * 3] = c.r; C[v * 3 + 1] = c.g; C[v * 3 + 2] = c.b; } if (G.index) for (let k = 0; k < G.index.count; k++) I[i++] = b + G.index.getX(k); else for (let k = 0; k < p.count; k++) I[i++] = b + k; o.visible = false; o.removeFromParent(); }
  const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(P, 3)); G.setAttribute('normal', new THREE.BufferAttribute(N, 3)); G.setAttribute('color', new THREE.BufferAttribute(C, 3)); G.setIndex(new THREE.BufferAttribute(I, 1)); const m = new THREE.Mesh(G, new THREE.MeshStandardMaterial({ name: 'lontano', vertexColors: true, roughness: .92, metalness: 0 })); m.receiveShadow = true; m.castShadow = false; g.add(m); return g;
}
