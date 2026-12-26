// Fisica vera (Rapier): auto, oggetti che rotolano, muri, alberi, pali e terreno. Niente passa attraverso niente.
import R from '@dimforge/rapier3d-compat';
import * as THREE from 'three';
const TERRA = 1, FERMI = 2, AUTO = 4, OGGETTI = 8, PERSONE = 16, gruppo = (io, con) => (io << 16) | con;
export const G_TERRA = gruppo(TERRA, 0xffff), G_FERMI = gruppo(FERMI, 0xffff), G_AUTO = gruppo(AUTO, TERRA | FERMI | AUTO | OGGETTI), /** auto con le ruote per terra: il suolo lo sentono le ruote */ G_AUTO_SU = gruppo(AUTO, FERMI | AUTO | OGGETTI), G_OGGETTI = gruppo(OGGETTI, TERRA | FERMI | AUTO | OGGETTI);
const _q = new THREE.Quaternion(), _p = new THREE.Vector3(), _e = new THREE.Euler();
export async function creaFisica(citta) {
  await R.init(); const W = new R.World({ x: 0, y: -9.81, z: 0 }); W.timestep = 1 / 60; const coda = new R.EventQueue(true), di = new Map(), T = citta.T, terre = new Map(), F = { R, W, di, urti: [], oggetti: [], passo: 1 / 60, tempo: 0, passi: [] }; let resto = 0;
  // --- solidi fermi: seguono la lista unica del paese
  function fermo(o) {
    if (o.senzaFisica) return; const h = Math.max(.05, (o.y1 - o.y0) / 2), y = (o.y0 + o.y1) / 2; let d;
    if (o.k === 's') d = R.ColliderDesc.cuboid(o.l / 2 + o.r * .5, h, Math.max(.1, o.r)).setTranslation((o.x1 + o.x2) / 2, y, (o.z1 + o.z2) / 2).setRotation(_q.setFromEuler(_e.set(0, Math.atan2(-o.dz, o.dx), 0)));
    else if (o.k === 'c') d = R.ColliderDesc.cylinder(h, o.r).setTranslation(o.x, y, o.z);
    else d = R.ColliderDesc.cuboid(o.a, h, o.b).setTranslation(o.x, y, o.z).setRotation(_q.setFromEuler(_e.set(0, Math.atan2(-o.uz, o.ux), 0)));
    d.setFriction(.35).setRestitution(.12).setCollisionGroups(G_FERMI); o.col = W.createCollider(d); di.set(o.col.handle, { tipo: 'fermo', o });
  }
  F.sincronizza = () => { const U = citta.urti; if (U.nuovi.length) { for (const o of U.nuovi) if (!o.morto) fermo(o); U.nuovi.length = 0; } if (U.tolti.length) { for (const o of U.tolti) { if (o.col) { di.delete(o.col.handle); W.removeCollider(o.col, true); o.col = null; } else o.morto = true; } U.tolti.length = 0; } };
  // --- terreno: solo i pezzi vicini a qualcosa che si muove
  function terra(id) { let c = terre.get(id); if (c !== undefined) return; const t = T.triangoli(id); if (!t || !t.i.length) { terre.set(id, null); return; } c = W.createCollider(R.ColliderDesc.trimesh(t.v, t.i).setFriction(.7).setRestitution(.05).setCollisionGroups(G_TERRA)); di.set(c.handle, { tipo: 'terra' }); terre.set(id, c); }
  F.terraVicino = (x, z, r = 12) => { for (const [a, b] of [[-r, -r], [r, -r], [-r, r], [r, r]]) terra(T.pezzoDi(x + a, z + b)); };
  F.pulisci = (x, z, R2 = 420) => { for (const [id, c] of terre) { const [ox, oz] = T.origine(id); if (Math.hypot(ox + 60 - x, oz + 60 - z) > R2) { if (c) { di.delete(c.handle); W.removeCollider(c, false); } terre.delete(id); } } };
  // --- impalcati dei ponti e piani rialzati: ci si guida sopra
  F.piani = () => { for (const m of citta.meshFisse || []) { if (m.fatta) continue; m.fatta = true; const c = W.createCollider(R.ColliderDesc.trimesh(m.v, m.i).setFriction(.7).setRestitution(.05).setCollisionGroups(G_TERRA)); di.set(c.handle, { tipo: 'terra' }); } }; F.piani();
  // --- oggetti leggeri che volano via
  const F0 = [], geoDi = new Map();
  F.lancia = (o, vx, vy, vz, extra = {}) => { // o: cosa del paese (n,x,y,z,r) gia staccata
    const d = citta.oggetti[o.n], u = d.urto, m = Math.max(1, d.massa || 5); let c, alto; if (u?.tipo === 'cilindro') { alto = u.h / 2; c = R.ColliderDesc.cylinder(alto, u.r); } else if (u) { alto = u.m[1]; c = R.ColliderDesc.cuboid(...u.m.map(v => Math.max(.03, v))); } else { alto = .15; c = R.ColliderDesc.ball(.15); }
    F.terraVicino(o.x, o.z); const b = W.createRigidBody(R.RigidBodyDesc.dynamic().setTranslation(o.x, o.y + alto + .04, o.z).setRotation(_q.setFromEuler(_e.set(0, o.r, 0))).setLinvel(vx, vy, vz).setAngvel({ x: (Math.random() - .5) * 5 + vz * .4, y: (Math.random() - .5) * 4, z: (Math.random() - .5) * 5 - vx * .4 }).setLinearDamping(.25).setAngularDamping(.6).setCcdEnabled(true)); const q = W.createCollider(c.setMass(m).setFriction(.6).setRestitution(.25).setCollisionGroups(G_OGGETTI), b); const g = { b, alto, n: o.n, vita: 0, nodo: null, ...extra }; di.set(q.handle, { tipo: 'oggetto', g }); F.oggetti.push(g);
    if (!extra.senzaNodo) { const s = citta.scena.getObjectByName(o.n); if (s) { g.nodo = s.clone(); g.nodo.position.set(0, 0, 0); const w = new THREE.Group(); w.add(g.nodo); w.traverse(x => { if (x.isMesh) { x.castShadow = x.receiveShadow = true; } }); g.nodo = w; citta.radice.add(w); } } if (F.oggetti.length > 40) F.via(F.oggetti[0]); return g; };
  F.via = g => { const i = F.oggetti.indexOf(g); if (i >= 0) F.oggetti.splice(i, 1); for (let k = 0; k < g.b.numColliders(); k++) di.delete(g.b.collider(k).handle); W.removeRigidBody(g.b); g.nodo?.removeFromParent(); };
  /** un'auto sta per toccare un oggetto leggero: lo stacchiamo dal suolo prima che faccia da muro */
  F.spazza = (cosa) => { const { x, z, vx, vz, r } = cosa, v = Math.hypot(vx, vz); if (v < 1.2) return 0; let n = 0; citta.urti.vicini(x - r - 1, z - r - 1, x + r + 1, z + r + 1, o => { if (!(o.massa > 0) || !o.cosa || o.cosa.via || !cosa.tocca(o)) return; if (o.massa > 60 && v < 4) return; if (o.massa > 220 && v < 9) return; F0.push(o.cosa); }); for (const c of F0) if (citta.stacca(c)) { const m = citta.oggetti[c.n].massa, k = Math.min(1, 1200 / (1200 + m * 3)); F.lancia(c, vx * (.9 + Math.random() * .3) * k, 1 + v * .16 * k, vz * (.9 + Math.random() * .3) * k); n += m; for (const f of F.suRotto || []) f(c, v); } F0.length = 0; return n; };
  // --- passo a tempo fisso
  F.aggiorna = dt => { F.sincronizza(); resto = Math.min(resto + dt, .1); let n = 0; F.urti.length = 0; while (resto >= W.timestep - 1e-6) { resto -= W.timestep; for (const f of F.passi) f(W.timestep); W.step(coda); F.tempo += W.timestep; n++; coda.drainContactForceEvents(e => { const a = di.get(e.collider1()), b = di.get(e.collider2()); if (a || b) F.urti.push({ a, b, forza: e.maxForceMagnitude(), dir: e.maxForceDirection() }); }); for (const f of F.dopo || []) f(W.timestep); if (n >= 5) { resto = 0; break; } }
    F.alfa = resto / W.timestep; for (let i = F.oggetti.length - 1; i >= 0; i--) { const g = F.oggetti[i]; g.vita += dt; const t = g.b.translation(); if (g.vita > 90 || t.y < -200) { F.via(g); continue; } if (g.nodo) { const q = g.b.rotation(); g.nodo.quaternion.set(q.x, q.y, q.z, q.w); g.nodo.position.set(0, -g.alto, 0).applyQuaternion(g.nodo.quaternion).add(_p.set(t.x, t.y, t.z)); } } return n; };
  return F;
}
