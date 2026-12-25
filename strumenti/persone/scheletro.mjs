// Porta personaggi e animazioni sullo scheletro unico del gioco (scheletro.json): a riposo ogni osso ha rotazione identita,
// arti nella stessa direzione per tutti, piedi a terra. Cosi ogni animazione va bene per ogni persona.
//   node strumenti/persone/scheletro.mjs persona entrata.glb uscita.glb [--mappa mappa.json] [--ossa ridotte|piene]
//   node strumenti/persone/scheletro.mjs animazione entrata.glb uscita.glb [--mappa mappa.json] [--da s] [--a s] [--nome x]
// mappa.json: {"nome osso nel file": "nome osso del gioco" | null}. Senza mappa valgono i nomi uguali.
import { Document } from '@gltf-transform/core'; import { Matrix4, Quaternion, Vector3 } from 'three'; import { io } from '../impacca.mjs';
import { readFileSync, writeFileSync } from 'node:fs'; import { fileURLToPath } from 'node:url'; import { dirname, join } from 'node:path';
export const RIF = JSON.parse(readFileSync(join(dirname(fileURLToPath(import.meta.url)), 'scheletro.json'), 'utf8')).ossa;
export const OSSO = Object.fromEntries(RIF.map(o => [o.nome, o]));
export const DITA = /^(thumb|index|middle|ring|pinky)_/;
const V = a => new Vector3().fromArray(a), dir = (a, b) => V(b).sub(V(a)).normalize();
export const DIR = Object.fromEntries(RIF.map(o => [o.nome, o.figlio ? dir(o.pos, OSSO[o.figlio].pos) : dir(o.pos, o.coda)]));
const FERMI = new Set(['Root', 'foot_l', 'foot_r', 'ball_l', 'ball_r']); // questi non si raddrizzano: la suola resta com'e'
const mondo = n => new Matrix4().fromArray(n.getWorldMatrix());
/** riposo mondiale dei giunti della prima pelle: {nome:{n,p,q}} */
export function riposo(doc, mappa = {}) {
  const sk = doc.getRoot().listSkins()[0], r = {}; if (!sk) { for (const n of doc.getRoot().listNodes()) { const k = n.getName() in mappa ? mappa[n.getName()] : n.getName(); if (OSSO[k]) { const m = mondo(n), p = new Vector3(), q = new Quaternion(); m.decompose(p, q, new Vector3()); r[k] = { n, p, q }; } } return r; }
  const ib = sk.getInverseBindMatrices(), e = []; sk.listJoints().forEach((n, i) => { const k = n.getName() in mappa ? mappa[n.getName()] : n.getName(); if (!OSSO[k]) return; const m = ib ? new Matrix4().fromArray(ib.getElement(i, e)).invert() : mondo(n), p = new Vector3(), q = new Quaternion(); m.decompose(p, q, new Vector3()); r[k] = { n, p, q, i }; }); return r;
}
export function normalizzaPersona(doc, { mappa = {}, ossa = 'piene', aTerra = true } = {}) {
  const root = doc.getRoot(), sk = root.listSkins()[0]; if (!sk) throw new Error('nessuna pelle nel file');
  const R = riposo(doc, mappa), giunti = sk.listJoints(), nomeDi = giunti.map(n => { let x = n; for (; x; x = x.getParentNode()) { const k = x.getName() in mappa ? mappa[x.getName()] : x.getName(); if (OSSO[k] && R[k]) return ossa === 'ridotte' && DITA.test(k) ? 'hand_' + k.slice(-1) : k; } return 'Root'; });
  const uso = RIF.filter(o => (R[o.nome] || o.nome === 'Root') && !(ossa === 'ridotte' && DITA.test(o.nome))), P = {}, A = {}, N = {};
  for (const o of uso) P[o.nome] = R[o.nome]?.p.clone() || new Vector3();
  const padre = n => { let p = OSSO[n].padre; while (p && !P[p]) p = OSSO[p].padre; return p; };
  for (const o of uso) { // raddrizza: stessa direzione degli arti per tutti
    const n = o.nome, p = padre(n), f = o.figlio && P[o.figlio] ? P[o.figlio] : null;
    A[n] = FERMI.has(n) || !f ? (p && !FERMI.has(n) ? A[p].clone() : new Quaternion()) : new Quaternion().setFromUnitVectors(f.clone().sub(P[n]).normalize(), DIR[n]);
    N[n] = p ? N[p].clone().add(P[n].clone().sub(P[p]).applyQuaternion(A[p])) : P[n].clone();
  }
  const idx = Object.fromEntries(uso.map((o, i) => [o.nome, i])), a = [], j = [], w = [], v = new Vector3(), t = new Vector3(), s = new Vector3(); let minY = Infinity;
  const pelli = root.listNodes().filter(n => n.getSkin() && n.getMesh()), fatti = new Set();
  for (const nd of pelli) for (const pr of nd.getMesh().listPrimitives()) {
    if (fatti.has(pr)) continue; fatti.add(pr); const pos = pr.getAttribute('POSITION'), nor = pr.getAttribute('NORMAL'), J = pr.getAttribute('JOINTS_0'), W = pr.getAttribute('WEIGHTS_0'), pn = pos.clone().setArray(new Float32Array(pos.getCount() * 3)).setNormalized(false), nn = nor && nor.clone().setArray(new Float32Array(nor.getCount() * 3)).setNormalized(false), jn = J.clone().setArray(new Uint8Array(J.getCount() * 4)).setNormalized(false), wn = W.clone().setArray(new Float32Array(W.getCount() * 4)).setNormalized(false);
    const mor = pr.listTargets().map(T => ({ T, p: T.getAttribute('POSITION') })).filter(x => x.p).map(x => ({ ...x, o: x.p.clone().setArray(new Float32Array(x.p.getCount() * 3)).setNormalized(false) }));
    for (let i = 0; i < pos.getCount(); i++) {
      J.getElement(i, j); W.getElement(i, w); const m = {}; let tot = 0; for (let k = 0; k < 4; k++) if (w[k] > 0) { const n = nomeDi[j[k]]; m[n] = (m[n] || 0) + w[k]; tot += w[k]; } if (!tot) { m.Root = 1; tot = 1; }
      const L = Object.entries(m).sort((x, y) => y[1] - x[1]).slice(0, 4), sm = L.reduce((q, x) => q + x[1], 0); pos.getElement(i, a); s.set(0, 0, 0); for (const [n, q] of L) s.addScaledVector(t.fromArray(a).sub(P[n]).applyQuaternion(A[n]).add(N[n]), q / sm); pn.setElement(i, s.toArray()); minY = Math.min(minY, s.y);
      if (nor) { nor.getElement(i, a); s.set(0, 0, 0); for (const [n, q] of L) s.addScaledVector(t.fromArray(a).applyQuaternion(A[n]), q / sm); nn.setElement(i, s.normalize().toArray()); }
      for (const x of mor) { x.p.getElement(i, a); s.set(0, 0, 0); for (const [n, q] of L) s.addScaledVector(t.fromArray(a).applyQuaternion(A[n]), q / sm); x.o.setElement(i, s.toArray()); }
      jn.setElement(i, [0, 1, 2, 3].map(k => L[k] ? idx[L[k][0]] : 0)); wn.setElement(i, [0, 1, 2, 3].map(k => L[k] ? L[k][1] / sm : 0));
    }
    pr.setAttribute('POSITION', pn).setAttribute('JOINTS_0', jn).setAttribute('WEIGHTS_0', wn); if (nn) pr.setAttribute('NORMAL', nn); pr.setAttribute('TANGENT', null); pr.setAttribute('JOINTS_1', null); pr.setAttribute('WEIGHTS_1', null); for (const x of mor) { x.T.setAttribute('POSITION', x.o); x.T.setAttribute('NORMAL', null); x.T.setAttribute('TANGENT', null); }
    pr.__p = pn;
  }
  const su = aTerra && isFinite(minY) ? -minY : 0; for (const pr of fatti) { const p = pr.getAttribute('POSITION'); for (let i = 0; i < p.getCount(); i++) { p.getElement(i, a); a[1] += su; p.setElement(i, a); } } for (const n in N) if (n !== 'Root') N[n].y += su; N.Root.set(0, 0, 0);
  const scena = root.getDefaultScene() || root.listScenes()[0], buf = root.listBuffers()[0], nodi = {}; const vecchi = new Set(giunti);
  for (const o of uso) { const p = padre(o.nome), n = nodi[o.nome] = doc.createNode(o.nome).setTranslation(N[o.nome].clone().sub(p ? N[p] : new Vector3()).toArray()); if (p) nodi[p].addChild(n); }
  const pelle = doc.createSkin('pelle').setSkeleton(nodi.Root).setInverseBindMatrices(doc.createAccessor('riposo').setType('MAT4').setBuffer(buf).setArray(new Float32Array(uso.flatMap(o => new Matrix4().makeTranslation(-N[o.nome].x, -N[o.nome].y, -N[o.nome].z).toArray())))); uso.forEach(o => pelle.addJoint(nodi[o.nome]));
  const corpo = doc.createNode('persona'); corpo.addChild(nodi.Root); for (const nd of pelli) corpo.addChild(doc.createNode(nd.getName()).setMesh(nd.getMesh()).setSkin(pelle).setExtras(nd.getExtras())); for (const c of scena.listChildren()) scena.removeChild(c); scena.addChild(corpo); vecchi.forEach(n => n.dispose()); pelli.forEach(n => n.dispose()); sk.dispose(); root.listAnimations().forEach(x => x.dispose());
  return { ossa: uso.length, alto: +(su ? 0 : 0).toFixed(3), bacino: +N.pelvis.y.toFixed(4), saliti: +su.toFixed(4) };
}
/** Campiona le animazioni di un file su qualunque scheletro -> [{nome, fps, n, bacino:Float32Array(n*3) metri del RIF, rot:{osso:Float32Array(n*4)}}] rotazioni locali sullo scheletro del gioco */
export function campiona(doc, { mappa = {}, fps = 30, da = 0, a: fine } = {}) {
  const R = riposo(doc, mappa), ossa = RIF.filter(o => R[o.nome]), radici = doc.getRoot().listScenes().flatMap(s => s.listChildren()), S = {}, esce = [];
  for (const o of ossa) { const f = o.figlio && R[o.figlio]; S[o.nome] = FERMI.has(o.nome) || !f ? null : new Quaternion().setFromUnitVectors(DIR[o.nome], f.p.clone().sub(R[o.nome].p).normalize()); }
  for (const o of ossa) if (!S[o.nome]) { let p = OSSO[o.nome].padre; while (p && !(p in S)) p = OSSO[p]?.padre; S[o.nome] = FERMI.has(o.nome) || !p ? new Quaternion() : S[p].clone(); }
  const k = OSSO.pelvis.pos[1] / R.pelvis.p.y;
  for (const an of doc.getRoot().listAnimations()) {
    const tr = new Map(); let durata = 0; for (const c of an.listChannels()) { const n = c.getTargetNode(), s = c.getSampler(); if (!n) continue; if (!tr.has(n)) tr.set(n, {}); const t = s.getInput().getArray(); durata = Math.max(durata, t[t.length - 1]); tr.get(n)[c.getTargetPath()] = { t, s, i: 0, o: s.getOutput(), l: s.getInterpolation() }; }
    const fin = Math.min(fine ?? durata, durata), n = Math.max(2, Math.round((fin - da) * fps) + 1), B = new Float32Array(n * 3), rot = Object.fromEntries(ossa.map(o => [o.nome, new Float32Array(n * 4)])), x = [], y = [];
    const val = (c, T, q) => { while (c.i < c.t.length - 2 && c.t[c.i + 1] < T) c.i++; while (c.i > 0 && c.t[c.i] > T) c.i--; const g = c.l === 'CUBICSPLINE' ? 3 : 1, z = c.l === 'CUBICSPLINE' ? 1 : 0; c.o.getElement(c.i * g + z, x); if (c.t.length < 2) return x.slice(); c.o.getElement((c.i + 1) * g + z, y); const f = Math.min(1, Math.max(0, (T - c.t[c.i]) / (c.t[c.i + 1] - c.t[c.i] || 1))); if (q) return new Quaternion().fromArray(x).slerp(new Quaternion().fromArray(y), f).toArray(); return x.map((v, i) => v + (y[i] - v) * f); };
    for (let i = 0; i < n; i++) {
      const T = da + i / fps, W = new Map(); const scendi = (nd, m) => { const c = tr.get(nd) || {}, M = new Matrix4().compose(V(c.translation ? val(c.translation, T) : nd.getTranslation()), new Quaternion().fromArray(c.rotation ? val(c.rotation, T, 1) : nd.getRotation()).normalize(), V(c.scale ? val(c.scale, T) : nd.getScale())).premultiply(m); W.set(nd, M); nd.listChildren().forEach(f => scendi(f, M)); }; radici.forEach(r => scendi(r, new Matrix4()));
      const D = {}, p = new Vector3(), q = new Quaternion(), z = new Vector3(); for (const o of ossa) { W.get(R[o.nome].n).decompose(p, q, z); D[o.nome] = q.clone().multiply(R[o.nome].q.clone().invert()).multiply(S[o.nome]); if (o.nome === 'pelvis') B.set([(p.x - R.pelvis.p.x) * k, p.y * k, (p.z - R.pelvis.p.z) * k], i * 3); }
      for (const o of ossa) { let g = o.padre; while (g && !D[g]) g = OSSO[g].padre; const L = g ? D[g].clone().invert().multiply(D[o.nome]) : D[o.nome].clone(); const r = rot[o.nome]; if (i && L.x * r[i * 4 - 4] + L.y * r[i * 4 - 3] + L.z * r[i * 4 - 2] + L.w * r[i * 4 - 1] < 0) L.set(-L.x, -L.y, -L.z, -L.w); r.set(L.normalize().toArray(), i * 4); }
    }
    esce.push({ nome: an.getName() || 'clip', fps, n, durata: (n - 1) / fps, bacino: B, rot });
  }
  return esce;
}
/** Scrive un documento glTF con lo scheletro del gioco e le clip date (formato di campiona) */
export function scriviClip(clip) {
  const d = new Document(), b = d.createBuffer(), s = d.createScene('animazioni'), N = {}; for (const o of RIF) { const p = o.padre && OSSO[o.padre].pos; N[o.nome] = d.createNode(o.nome).setTranslation(p ? o.pos.map((v, i) => v - p[i]) : o.pos); o.padre ? N[o.padre].addChild(N[o.nome]) : s.addChild(N[o.nome]); }
  for (const c of clip) { const an = d.createAnimation(c.nome), t = d.createAccessor().setType('SCALAR').setBuffer(b).setArray(new Float32Array(c.n).map((_, i) => i / c.fps)); const agg = (n, via, arr, tipo) => { const sm = d.createAnimationSampler().setInput(t).setOutput(d.createAccessor().setType(tipo).setBuffer(b).setArray(arr)); an.addSampler(sm).addChannel(d.createAnimationChannel().setTargetNode(N[n]).setTargetPath(via).setSampler(sm)); }; for (const [n, r] of Object.entries(c.rot)) agg(n, 'rotation', r, 'VEC4'); agg('pelvis', 'translation', c.bacino, 'VEC3'); }
  return d;
}
if (process.argv[1]?.endsWith('scheletro.mjs')) {
  const [cosa, en, us, ...r] = process.argv.slice(2), op = n => { const i = r.indexOf('--' + n); return i < 0 ? undefined : r[i + 1]; }, mappa = op('mappa') ? JSON.parse(readFileSync(op('mappa'), 'utf8')) : {}, x = await io();
  const d = await x.read(en);
  if (cosa === 'persona') { console.log(JSON.stringify(normalizzaPersona(d, { mappa, ossa: op('ossa') || 'piene' }))); writeFileSync(us, await x.writeBinary(d)); }
  else if (cosa === 'animazione') { const c = campiona(d, { mappa, da: +(op('da') || 0), a: op('a') && +op('a') }); if (op('nome')) c[0].nome = op('nome'); writeFileSync(us, await x.writeBinary(scriviClip(c))); console.log(c.map(q => `${q.nome} ${q.durata.toFixed(2)}s ossa ${Object.keys(q.rot).length}`).join('\n')); }
  else console.log('uso: persona|animazione entrata uscita');
}
