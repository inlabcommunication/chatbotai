// L'ombra di contatto: la macchia scura e morbida che appoggia a terra mezzi e persone. Serve dove l'ombra del sole non arriva: all'ombra delle case, di notte, col cielo coperto e in qualita' bassa. Due disegni in tutto.
import * as THREE from 'three';
const cl = THREE.MathUtils.clamp, sfuma = (a, b, x) => { x = cl((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }, AUTO = [1.5, 1.24], GENTE = .92, MA = 90, MG = 110;
const _m = new THREE.Matrix4(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), _q = new THREE.Quaternion(), _su = new THREE.Vector3(), ZERO = new THREE.Quaternion();
/** disegna la macchia punto per punto: f(u, v) da' lo scuro 0..1, con u e v da -1 a 1 */
function macchia(w, h, f) { const d = new Uint8Array(w * h * 4); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) d[(y * w + x) * 4 + 3] = Math.round(255 * cl(f((x + .5) / w * 2 - 1, (y + .5) / h * 2 - 1), 0, 1)); const t = new THREE.DataTexture(d, w, h); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t; }
export function creaAppoggio(G) {
  const hx = 1 / AUTO[0], hz = 1 / AUTO[1], bordo = (a, h, k) => Math.max(0, Math.abs(a) - h * k) / (1 - h * k), colpo = (u, v, a, b) => .3 * Math.exp(-((Math.abs(u) - a) ** 2) / .012 - ((Math.abs(v) - b) ** 2) / .01);
  const T = { auto: macchia(48, 96, (u, v) => .62 * (1 - sfuma(0, 1, Math.hypot(bordo(u, hx, .7), bordo(v, hz, .86)))) + colpo(u, v, hx * .82, hz * .56)), gente: macchia(32, 32, (u, v) => .5 * (1 - sfuma(.05, 1, Math.hypot(u, v)))) };
  const piano = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), fai = (t, n) => { const I = new THREE.InstancedMesh(piano, new THREE.MeshBasicMaterial({ color: '#000', map: t, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }), n); I.frustumCulled = false; I.count = 0; I.renderOrder = 1; I.instanceMatrix.setUsage(THREE.DynamicDrawUsage); I.name = 'appoggio'; G.scena.add(I); return I; };
  const auto = fai(T.auto, MA), gente = fai(T.gente, MG);
  /** chiamato prima di ogni disegno, a posizioni definitive */
  function aggiorna() {
    const c = G.cam.position; let n = 0, k = 0;
    for (const v of G.veicoli?.tutti || []) { const g = v.vista?.g; if (!g?.visible || g.parent !== G.scena || n >= MA) continue; const p = g.position; if ((p.x - c.x) ** 2 + (p.z - c.z) ** 2 > 7200) continue; const t = v.telaio; if (t && !(t.ruote.filter(r => r.tocca).length > 1) && !t.b?.isSleeping?.()) continue; _su.set(0, 1, 0).applyQuaternion(g.quaternion); if (_su.y < .6) continue; const m = v.meta, due = m.tipo === 'moto' || m.tipo === 'bici'; _m.compose(_p.copy(p).addScaledVector(_su, .035), due ? _q.setFromAxisAngle(_su.set(0, 1, 0), v.r) : g.quaternion, _s.set(Math.max(.6, due ? .62 : m.larghezza) * AUTO[0], 1, m.lunghezza * AUTO[1])); auto.setMatrixAt(n++, _m); }
    const P = G.giocatore; for (const g of G.scena.children) { const q = g.userData.persona; if (!q || !g.visible || k >= MG || q.velo.value < .6) continue; const p = g.position; if ((p.x - c.x) ** 2 + (p.z - c.z) ** 2 > 2000 || (P && P.persona === q && (P.stato !== 'piedi' && P.stato !== 'posa' || !P.aTerra))) continue; _m.compose(_p.set(p.x, p.y + .03, p.z), ZERO, _s.set(GENTE, 1, GENTE)); gente.setMatrixAt(k++, _m); }
    auto.count = n; gente.count = k; if (n) auto.instanceMatrix.needsUpdate = true; if (k) gente.instanceMatrix.needsUpdate = true;
  }
  return { aggiorna, auto, gente };
}
