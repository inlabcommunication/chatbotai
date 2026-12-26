// Mirare e sparare: la telecamera si stringe sulla spalla, il corpo si gira dove si guarda, le due mani tengono l'arma. Serve per il fucile della Forestale e per la lancia dei pompieri.
import * as THREE from 'three'; import { arto } from '../attori/mani.js'; import { cl, giro } from './giochi/fuori-comuni.js';
const V3 = THREE.Vector3, SU = new V3(0, 1, 0), D = new V3(), S = new V3(), T = new V3(), O = new V3(), L = new V3(), Q = new THREE.Quaternion(), M4 = new THREE.Matrix4(), Q1 = new THREE.Quaternion();
const mat = (c, r = .5, m = 0) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m });
/** fucile da caccia a due canne: calcio di legno, canne brunite. Guarda verso +z, l'origine sta sull'impugnatura */
export function fucile() {
  const g = new THREE.Group(), legno = mat('#5a3219', .45), ferro = mat('#1b1d20', .32, .75), add = (geo, m, x, y, z, rx = 0) => { const q = new THREE.Mesh(geo, m); q.position.set(x, y, z); q.rotation.x = rx; q.castShadow = true; g.add(q); return q; };
  const f = new THREE.Shape(); f.moveTo(0, .02); f.lineTo(-.10, .012); f.quadraticCurveTo(-.22, .006, -.36, .012); f.lineTo(-.365, -.112); f.quadraticCurveTo(-.22, -.075, -.12, -.052); f.quadraticCurveTo(-.05, -.040, 0, -.030); f.closePath(); const c = new THREE.ExtrudeGeometry(f, { depth: .030, bevelEnabled: true, bevelSize: .008, bevelThickness: .008, bevelSegments: 3 }); c.translate(0, 0, -.015); c.rotateY(-Math.PI / 2); add(c, legno, 0, 0, 0);
  add(new THREE.BoxGeometry(.044, .052, .15), ferro, 0, .004, .07); for (const x of [-.0105, .0105]) add(new THREE.CylinderGeometry(.0105, .0118, .70, 12).rotateX(Math.PI / 2), ferro, x, .018, .49); add(new THREE.BoxGeometry(.036, .032, .24), legno, 0, -.008, .27); add(new THREE.TorusGeometry(.026, .0035, 6, 18, Math.PI).rotateY(Math.PI / 2), ferro, 0, -.022, .055, Math.PI); add(new THREE.SphereGeometry(.004, 8, 6), mat('#d8b24a', .3, .8), 0, .031, .835); g.userData = { bocca: .85, avanti: .27, presa: -.03 }; return g;
}
/** la lancia dei pompieri: ottone e gomma nera, con la leva */
export function lancia() {
  const g = new THREE.Group(), o = mat('#b08a35', .3, .85), n = mat('#15161a', .7), r = mat('#a5161b', .4), add = (geo, m, x, y, z) => { const q = new THREE.Mesh(geo, m); q.position.set(x, y, z); q.castShadow = true; g.add(q); return q; }, cil = (a, b, l) => new THREE.CylinderGeometry(a, b, l, 18).rotateX(Math.PI / 2);
  add(cil(.030, .030, .16), n, 0, 0, -.02); add(cil(.036, .036, .03), o, 0, 0, .07); add(cil(.026, .034, .24), r, 0, 0, .20); add(cil(.040, .030, .07), n, 0, 0, .345); add(cil(.030, .034, .05), o, 0, 0, -.12); add(new THREE.BoxGeometry(.03, .10, .035), n, 0, -.075, .02); const q = add(new THREE.TorusGeometry(.038, .006, 8, 18, Math.PI).rotateY(Math.PI / 2), o, 0, .012, .05); q.rotation.x = .3; g.userData = { bocca: .39, avanti: .21, presa: -.07 }; return g;
}
/**
 * comincia a mirare. o: { arma: Group, tipo: 'spalla' | 'fianco', cadenza: secondi fra un colpo e l'altro (0 = getto continuo), spara(bocca, verso, dt), icona: testo del pulsante, tiene(): false quando non si puo' mirare }
 * torna { via(), bocca, verso, punto, attiva }
 */
export function creaMira(G, o) {
  const P = G.giocatore, C = G.comandi, K = G.camera, arma = o.arma, u = arma.userData, spalla = o.tipo !== 'fianco', bocca = new V3(), verso = new V3(0, 0, 1), punto = new V3(), lontano = { pos: new V3(), ko: false }; let su = false, t = 0, colpo = 0, peso = 0, morto = false;
  G.scena.add(arma); const croce = document.createElement('div'); croce.style.cssText = 'position:absolute;left:50%;top:50%;width:34px;height:34px;margin:-17px;pointer-events:none;z-index:12;display:none'; croce.innerHTML = `<svg viewBox="0 0 34 34" width="34" height="34" style="filter:drop-shadow(0 0 2px #000)"><g stroke="#fff" stroke-width="2.4" stroke-linecap="round"><path d="M17 3v7M17 24v7M3 17h7M24 17h7"/></g><circle cx="17" cy="17" r="1.8" fill="#fff"/></svg>`; (G.ui || document.body).append(croce);
  const puo = () => !morto && P.stato === 'piedi' && !P.auto && !P.ko && !P.nuota && !P.bloccato && (o.tiene?.() ?? true);
  /** dove guarda il mirino: il primo solido lungo lo sguardo */
  const mira = () => { const c = K.cam; c.getWorldDirection(D); O.copy(c.position); let l = 90; const a = G.citta.urti.raggio3(O.x + D.x * 2.2, O.y + D.y * 2.2, O.z + D.z * 2.2, D.x, D.y, D.z, l, .02) + 2.2; l = Math.min(l, a); for (let k = 2.5; k < l; k += k < 20 ? .7 : 2.5) if (O.y + D.y * k < G.T.altezza(O.x + D.x * k, O.z + D.z * k, O.y + D.y * k + .6)) { l = k; break; } punto.copy(O).addScaledVector(D, Math.max(4, l)); };
  /** dopo l'animazione: l'arma va alla spalla (o al fianco) e le mani la prendono */
  P.persona.arma = dt => {
    peso = cl(peso + (su ? dt : -dt) * 6, 0, 1); arma.visible = !morto && !P.auto && !K.nasconde && P.persona.g.visible !== false; if (!arma.visible) return; const p = P.persona; p.g.updateMatrixWorld(true); const a = p.ossa.get('upperarm_r'); if (!a) return; S.setFromMatrixPosition(a.matrixWorld); const s = Math.sin(P.r), c = Math.cos(P.r), sin = L.set(c, 0, -s), avanti = T.set(s, 0, c);
    if (spalla) S.addScaledVector(sin, .055).addScaledVector(avanti, .34); else S.addScaledVector(sin, .13).addScaledVector(avanti, .24).y -= .36; if (su) D.copy(punto).sub(S).normalize(); else D.copy(avanti); if (!spalla) D.y += .05; else S.y += .02 + D.y * .10;
    /* a riposo il fucile sta di traverso davanti al petto, la lancia verso terra */ if (peso < 1) { const giu = O.copy(avanti).multiplyScalar(.45).addScaledVector(sin, spalla ? .75 : .1); giu.y = spalla ? .55 : -.5; D.lerp(giu.normalize(), 1 - peso); S.addScaledVector(avanti, -.10 * (1 - peso) * (spalla ? 1 : 0)); S.y -= .26 * (1 - peso) * (spalla ? 1 : 0); S.addScaledVector(sin, .05 * (1 - peso)); }
    D.normalize(); colpo = Math.max(0, colpo - dt * 5); S.addScaledVector(D, -colpo * .06); M4.lookAt(O.copy(S).add(D), S, SU); arma.quaternion.setFromRotationMatrix(M4); arma.position.copy(S); if (colpo > 0 && spalla) arma.rotateX(-colpo * .10); arma.updateMatrixWorld(true); verso.copy(D); bocca.set(0, .018, u.bocca).applyMatrix4(arma.matrixWorld);
    /* i polsi: dietro l'impugnatura e sotto l'astina */ T.set(-.018, u.presa - .035, -.055).applyMatrix4(arma.matrixWorld); arto(p, 'braccio', 'r', T); T.set(.030, -.060, u.avanti - .035).applyMatrix4(arma.matrixWorld); arto(p, 'braccio', 'l', T);
    for (const l of ['l', 'r']) for (const [d, g] of [['index', .55], ['middle', .7], ['ring', .75], ['pinky', .8]]) for (const j of ['01', '02', '03']) { const b = p.ossa.get(`${d}_${j}_${l}`); if (b) b.rotation.x += g * (j === '01' ? .7 : 1) * (l === 'r' && d === 'index' && j === '01' ? .3 : 1); }
  };
  const R = {
    bocca, verso, punto, get attiva() { return su; }, /** solo per le prove: guarda un punto e spara */ prova: null,
    aggiorna(dt) {
      const vuole = puo(); if (vuole !== su) { su = vuole; P.armato = su; P.guardia = su; P.persona.guardia = false; P.bersaglio = su ? lontano : null; K.mira = su ? (spalla ? 1 : .6) : 0; croce.style.display = su ? '' : 'none'; if (!su) o.lascia?.(); } if (!su) return; if (R.prova) { const q = R.prova(); if (q) { const dx = q.x - K.cam.position.x, dz = q.z - K.cam.position.z; K.yaw = Math.atan2(dx, dz); K.pitch = Math.atan2(K.cam.position.y - q.y, Math.hypot(dx, dz)); } }
      mira(); lontano.pos.copy(P.pos).addScaledVector(D.set(Math.sin(K.yaw), 0, Math.cos(K.yaw)), 30); P.guardia = true; t -= dt; const dita = o.cadenza ? C.colpo('pugno') : C.tenuto('pugno'), tiro = dita || R.prova?.fuoco; if (tiro && t <= 0 && peso > .8) { t = o.cadenza || 0; if (o.cadenza) colpo = 1; o.spara(bocca, verso, dt); } else if (!o.cadenza) o.lascia?.();
    },
    via() { if (morto) return; morto = true; P.persona.arma = null; P.armato = P.guardia = false; P.bersaglio = null; K.mira = 0; arma.removeFromParent(); arma.traverse(n => { if (n.isMesh) { n.geometry.dispose(); n.material.dispose(); } }); croce.remove(); o.lascia?.(); }
  }; void giro; void Q; void Q1; return R;
}
