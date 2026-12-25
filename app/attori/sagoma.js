// Chi guida visto da lontano: la stessa persona ferma nella posa di guida, cotta una volta sola in una mesh senza ossa e condivisa da tutti i mezzi. Costa pochissimo, cosi' nessun mezzo gira vuoto.
import * as THREE from 'three'; import { Persona } from './persona.js'; import { regola } from './seduta.js';
const cotte = new Map(), _a = new THREE.Vector3(), _b = new THREE.Vector3();
async function cuoci(chi, posa) {
  const P = await Persona.crea(chi); P.fai(posa, { ciclo: true, subito: true, da: .4 }); P.aggiorna(.01, 0); P.g.position.set(0, 0, 0); P.g.updateMatrixWorld(true); const b = P.ossa.get('pelvis')?.position || new THREE.Vector3(), l = P.lod[1] ? 'lod1' : 'lod0', pezzi = [];
  P.g.traverse(n => { if (!n.isMesh) return; let k = 'lod0'; for (let p = n; p && p !== P.g; p = p.parent) if (p.name === 'lod1') k = 'lod1'; if (k !== l) return;
    const da = n.geometry, g = new THREE.BufferGeometry(), A = da.attributes, N = A.position.count, p = new Float32Array(N * 3), q = new Float32Array(N * 3); for (const k in A) if (!/^(position|normal|tangent|skin)/.test(k)) g.setAttribute(k, A[k]); if (da.index) g.setIndex(da.index); for (const r of da.groups) g.addGroup(r.start, r.count, r.materialIndex);
    for (let i = 0; i < N; i++) { _a.fromBufferAttribute(A.position, i); _b.copy(_a); if (A.normal) { _b.x += A.normal.getX(i); _b.y += A.normal.getY(i); _b.z += A.normal.getZ(i); } if (n.isSkinnedMesh) { n.applyBoneTransform(i, _a); n.applyBoneTransform(i, _b); } _a.applyMatrix4(n.matrixWorld); _b.applyMatrix4(n.matrixWorld).sub(_a).normalize(); _a.sub(b).toArray(p, i * 3); _b.toArray(q, i * 3); }
    g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(q, 3)); g.computeBoundingSphere(); pezzi.push([g, n.material]); });
  P.mx.stopAllAction(); P.mx.uncacheRoot(P.g); return { pezzi, tinte: P.tinte, P };
}
/** ritorna { g, tinte }: g e' un oggetto nuovo (forme e colori in comune) con il bacino nell'origine */
export async function sagoma(chi, posa) { const k = chi + '|' + posa; let c = cotte.get(k); if (!c) { cotte.set(k, c = cuoci(chi, posa)); c.catch(() => cotte.delete(k)); } const { pezzi, tinte, P } = await c, g = new THREE.Group(); for (const [f, m] of pezzi) { const n = new THREE.Mesh(f, m); n.castShadow = false; n.receiveShadow = true; g.add(n); } return { g, tinte, regola: (vista, sed) => regola(P, vista, sed, posa) }; }
