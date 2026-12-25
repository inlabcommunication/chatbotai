// La rotonda della statale, prima di Sacramento: cordolo bianco e nero attorno all'aiuola, cosi' si capisce da lontano anche arrivando forte. Cartelli e frecce sono in veri/zona-m.js, alberi in veri/zona-ro.js.
import * as THREE from 'three';
const C = [189.5, 1851], NATURA = new Set(['natura', 'orto', 'prato', 'campo']), PI = Math.PI;
/** aggiunge tutto a radice; torna {g, bordo(angolo) = raggio dell'aiuola} */
export function creaRotonda(T, radice) {
  const g = new THREE.Group(), N = 180; g.name = 'rotonda';
  // il bordo vero dell'aiuola, cercato nel suolo e lisciato
  let R = Array.from({ length: N }, (_, i) => { const a = i / N * PI * 2; let r = 30; while (r < 60 && NATURA.has(T.tipo(C[0] + Math.sin(a) * r, C[1] + Math.cos(a) * r))) r += .2; return r; }); for (let q = 0; q < 4; q++) R = R.map((r, i) => (R[(i + N - 1) % N] + r * 2 + R[(i + 1) % N]) / 4);
  const bordo = a => { const k = ((a / (PI * 2) * N) % N + N) % N, i = Math.floor(k), f = k - i; return R[i] * (1 - f) + R[(i + 1) % N] * f; }, punto = (a, r) => { const x = C[0] + Math.sin(a) * r, z = C[1] + Math.cos(a) * r; return [x, T.suolo(x, z), z]; };
  // cordolo: faccia verso la strada e sopra, a tratti bianchi e neri
  const P = [], K = [], I = [], M = 360, bianco = [.86, .85, .82], nero = [.07, .07, .075]; for (let i = 0; i < M; i++) { const a0 = i / M * PI * 2, a1 = (i + 1) / M * PI * 2, c = Math.floor(i / 2) % 2 ? nero : bianco, q = [[a0, .05, -.1], [a0, .02, .17], [a0, -.42, .17], [a0, -.46, -.1], [a1, .05, -.1], [a1, .02, .17], [a1, -.42, .17], [a1, -.46, -.1]].map(([a, d, h]) => { const [x, y, z] = punto(a, bordo(a) + d); return [x, y + h, z]; }), b = P.length / 3; for (const v of q) { P.push(...v); K.push(...c); } for (const [u, w] of [[0, 4], [1, 5], [2, 6]]) I.push(b + u, b + w, b + u + 1, b + w, b + w + 1, b + u + 1); }
  const mesh = (geo, mat, x = 0, y = 0, z = 0, r = 0, p = g) => { const o = new THREE.Mesh(geo, mat); o.position.set(x, y, z); o.rotation.y = r; o.castShadow = o.receiveShadow = true; p.add(o); return o; }, mt = o => new THREE.MeshStandardMaterial({ roughness: .7, ...o });
  { const ge = new THREE.BufferGeometry(); ge.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); ge.setAttribute('color', new THREE.Float32BufferAttribute(K, 3)); ge.setIndex(I); const n = ge.toNonIndexed(); n.computeVertexNormals(); ge.dispose(); mesh(n, mt({ vertexColors: true, roughness: .85, side: THREE.DoubleSide })).castShadow = false; }
  g.traverse(o => { if (o.isMesh) { o.updateMatrixWorld(true); o.matrixAutoUpdate = false; } }); radice.add(g); return { g, bordo };
}
