// I vigneti a tendone attorno alla statale: un mare di teli bianchi a due metri e mezzo da terra, a schiena d'asino, tutti in una sola chiamata di disegno.
import * as THREE from 'three';
export function tendoni(T, quadri, alto = 2.55, passo = 2.6) {
  const p = [], c = [], ix = [];
  for (const Q of quadri) { const L = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(Math.max(L(Q[0], Q[1]), L(Q[3], Q[2])) / passo)) * 2, m = Math.max(1, Math.round(Math.max(L(Q[1], Q[2]), L(Q[0], Q[3])) / 24)), o = p.length / 3;
    for (let j = 0; j <= m; j++) for (let i = 0; i <= n; i++) { const u = i / n, v = j / m, x = (Q[0][0] * (1 - u) + Q[1][0] * u) * (1 - v) + (Q[3][0] * (1 - u) + Q[2][0] * u) * v, z = (Q[0][1] * (1 - u) + Q[1][1] * u) * (1 - v) + (Q[3][1] * (1 - u) + Q[2][1] * u) * v, su = i % 2; p.push(x, T.quota(x, z) + alto + (su ? .34 : 0), z); const k = su ? .86 : .56; c.push(k, k * 1.01, k); }
    for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const a = o + j * (n + 1) + i, b = a + n + 1; ix.push(a, b, a + 1, b, b + 1, a + 1); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); g.setIndex(ix); g.computeVertexNormals();
  const M = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ name: 'tendoni', vertexColors: true, roughness: .8, side: THREE.DoubleSide })); M.name = 'tendoni'; M.matrixAutoUpdate = false; M.receiveShadow = M.castShadow = false; return M;
}
