// Animazioni: lettura dei movimenti veri sullo scheletro del gioco, cinematica inversa, tagli, raccordi, piedi. Usato da animazioni_fai.mjs
import { Matrix4, Quaternion as Q, Vector3 as V3 } from 'three'; import { io } from '../impacca.mjs'; import { RIF, OSSO, DIR, riposo } from '../persone/scheletro.mjs';
import { existsSync, readFileSync, writeFileSync, mkdirSync } from 'node:fs';
export { Q, V3, RIF, OSSO, DIR }; export const LAV = '/opt/lavoro/animazioni/', FPS = 30, NOMI = RIF.map(o => o.nome), PADRE = Object.fromEntries(RIF.map(o => [o.nome, o.padre]));
export const v = (x, y, z) => new V3(x, y, z), P0 = Object.fromEntries(RIF.map(o => [o.nome, new V3().fromArray(o.pos)])), OFF = Object.fromEntries(RIF.map(o => [o.nome, o.padre ? P0[o.nome].clone().sub(P0[o.padre]) : P0[o.nome].clone()]));
export const asse = (a, g) => new Q().setFromAxisAngle(a.clone().normalize(), g * Math.PI / 180), mezzo = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
export const LATI = ['l', 'r'], DITA5 = ['thumb', 'index', 'middle', 'ring', 'pinky'];
const incrocia = (a, b) => new V3().crossVectors(a, b).normalize(), base = (d, s) => { const y = d.clone().normalize(), x = s.clone().addScaledVector(y, -s.dot(y)).normalize(), z = incrocia(x, y); return new Q().setFromRotationMatrix(new Matrix4().makeBasis(x, y, z)); };
const cardo = s => incrocia(DIR['upperarm_' + s], DIR['lowerarm_' + s]);
export const PIEGA = {}; for (const s of LATI) for (const f of DITA5) PIEGA[f + s] = incrocia(DIR[`${f}_01_${s}`], P0[`${f}_03_${s}`].clone().sub(P0[`${f}_02_${s}`]).normalize().lerp(DIR[`${f}_03_${s}`], .5)); // asse che chiude il dito
for (const s of LATI) { const m = PIEGA['middle' + s]; for (const f of ['index', 'ring', 'pinky']) PIEGA[f + s] = PIEGA[f + s].dot(m) > 0 ? PIEGA[f + s].lerp(m, .6).normalize() : m.clone(); }
export const PALMO = Object.fromEntries(LATI.map(s => [s, new V3().crossVectors(PIEGA['middle' + s], DIR['hand_' + s]).normalize()])); // esce dal palmo
export const LARGO = Object.fromEntries(LATI.map(s => [s, P0['index_01_' + s].clone().sub(P0['pinky_01_' + s]).normalize()])); // dal mignolo all'indice
const MAPPA_RB = (() => { const m = { 'Bip01 Pelvis': 'pelvis', 'Bip01 Spine': 'spine_01', 'Bip01 Spine1': 'spine_02', 'Bip01 Spine2': 'spine_03', 'Bip01 Neck': 'neck_01', 'Bip01 Head': 'head' }; for (const [L, s] of [['L', 'l'], ['R', 'r']]) { for (const [a, b] of [['Thigh', 'thigh'], ['Calf', 'calf'], ['Foot', 'foot'], ['Toe0', 'ball'], ['Clavicle', 'clavicle'], ['UpperArm', 'upperarm'], ['Forearm', 'lowerarm'], ['Hand', 'hand']]) m[`Bip01 ${L} ${a}`] = `${b}_${s}`; DITA5.forEach((f, i) => ['', '1', '2'].forEach((k, j) => m[`Bip01 ${L} Finger${i}${k}`] = `${f}_0${j + 1}_${s}`)); } return m; })();
let X; const memo = {};
/** Legge un movimento: {n, D:{osso: rotazioni nel mondo}, B: bacino, A:{osso: posizioni vere scalate}} */
export async function sorgente(id) {
  if (memo[id]) return memo[id]; mkdirSync(LAV + 'letti', { recursive: true }); const f = LAV + 'letti/' + id.replace('/', '_') + '.bin'; let S;
  if (existsSync(f)) { const b = readFileSync(f), h = b.readUInt32LE(0), t = JSON.parse(b.subarray(4, 4 + h).toString()), fa = new Float32Array(b.buffer.slice(b.byteOffset + 4 + h)); S = { id, n: t.n, D: {}, A: {} }; let o = 0; for (const k of t.D) { S.D[k] = fa.subarray(o, o += t.n * 4); } for (const k of t.A) { S.A[k] = fa.subarray(o, o += t.n * 3); } }
  else { S = await leggi(id); const D = Object.keys(S.D), A = Object.keys(S.A); let h = JSON.stringify({ n: S.n, D, A }); while ((h.length + 4) % 4) h += ' '; const L = Buffer.alloc(4); L.writeUInt32LE(h.length); writeFileSync(f, Buffer.concat([L, Buffer.from(h), ...D.map(k => Buffer.from(S.D[k].buffer)), ...A.map(k => Buffer.from(S.A[k].buffer))])); }
  return memo[id] = S;
}
async function leggi(id) {
  X ??= await io(); const doc = await X.read(LAV + id + '.glb'), rb = id.startsWith('rb/'), mappa = rb ? MAPPA_RB : { Head: 'head', root: null }, R = riposo(doc, mappa), qu = Object.keys(OSSO).filter(k => R[k] && k !== 'Root');
  const S = {}, d = (a, b) => R[b].p.clone().sub(R[a].p).normalize(), z = v(0, 0, 1), xx = v(1, 0, 0);
  for (const k of qu) { // S: porta il riposo del gioco sul riposo del file
    const s = k.slice(-1), f = OSSO[k].figlio;
    if (/^(upperarm|lowerarm)_/.test(k)) { const t = d(k, f), ds = d('upperarm_' + s, 'lowerarm_' + s), dl = d('lowerarm_' + s, 'hand_' + s); S[k] = base(t, ds.dot(dl) < .97 ? incrocia(ds, dl) : incrocia(t, z)).multiply(base(DIR[k], cardo(s)).invert()); }
    else if (/^hand_/.test(k)) S[k] = R['middle_01_' + s] ? base(d(k, 'middle_01_' + s), d('pinky_01_' + s, 'index_01_' + s)).multiply(base(DIR[k], LARGO[s]).invert()) : S['lowerarm_' + s].clone();
    else if (/^(index|middle|ring|pinky|thumb)_/.test(k)) { const H = S['hand_' + s] ??= base(d('hand_' + s, 'middle_01_' + s), d('pinky_01_' + s, 'index_01_' + s)).multiply(base(DIR['hand_' + s], LARGO[s]).invert()); if (f && R[f]) S[k] = new Q().setFromUnitVectors(DIR[k].clone().applyQuaternion(H), d(k, f)).multiply(H); else S[k] = S[k.replace('_03_', '_02_')].clone(); }
    else if (/^(thigh|calf)_/.test(k)) S[k] = base(d(k, f), xx).multiply(base(DIR[k], xx).invert());
    else S[k] = new Q();
  }
  const an = doc.getRoot().listAnimations()[0], tr = new Map(); let durata = 0; for (const c of an.listChannels()) { const n = c.getTargetNode(), s = c.getSampler(), t = s.getInput().getArray(); if (!n) continue; if (!tr.has(n)) tr.set(n, {}); durata = Math.max(durata, t[t.length - 1]); tr.get(n)[c.getTargetPath()] = { t, i: 0, o: s.getOutput() }; }
  const n = Math.floor(durata * FPS) + 1, k = OSSO.pelvis.pos[1] / R.pelvis.p.y, D = Object.fromEntries(qu.map(o => [o, new Float32Array(n * 4)])), A = Object.fromEntries(qu.filter(o => !/_0[123]_/.test(o)).map(o => [o, new Float32Array(n * 3)])), x = [], y = [];
  const val = (c, T, q) => { while (c.i < c.t.length - 2 && c.t[c.i + 1] < T) c.i++; c.o.getElement(c.i, x); if (c.t.length < 2) return x.slice(); c.o.getElement(c.i + 1, y); const f = Math.min(1, Math.max(0, (T - c.t[c.i]) / (c.t[c.i + 1] - c.t[c.i] || 1))); return q ? new Q().fromArray(x).slerp(new Q().fromArray(y), f).toArray() : x.map((w, i) => w + (y[i] - w) * f); };
  const radici = doc.getRoot().listScenes().flatMap(s => s.listChildren()), inv = Object.fromEntries(qu.map(o => [o, R[o].q.clone().invert()])), p = new V3(), q = new Q(), sc = new V3();
  for (let i = 0; i < n; i++) { const T = i / FPS, W = new Map(), scendi = (nd, m) => { const c = tr.get(nd) || {}, M = new Matrix4().compose(v().fromArray(c.translation ? val(c.translation, T) : nd.getTranslation()), new Q().fromArray(c.rotation ? val(c.rotation, T, 1) : nd.getRotation()).normalize(), v().fromArray(nd.getScale())).premultiply(m); W.set(nd, M); nd.listChildren().forEach(f => scendi(f, M)); }; radici.forEach(r => scendi(r, new Matrix4()));
    for (const o of qu) { W.get(R[o].n).decompose(p, q, sc); D[o].set(q.multiply(inv[o]).multiply(S[o]).normalize().toArray(), i * 4); A[o]?.set([p.x * k, p.y * k, p.z * k], i * 3); } }
  return { id, n, D, A };
}
/** Clip = {n, B:[V3], L:[{osso:Q}] rotazioni locali} */
export function taglia(S, da = 0, a, K) {
  const i0 = Math.round(da * FPS), i1 = Math.min(S.n - 1, a === undefined ? S.n - 1 : Math.round(a * FPS)), c = { B: [], L: [] };
  for (let i = i0; i <= i1; i++) { const W = {}, L = {}; for (const o of RIF) { const k = o.nome, p = o.padre; W[k] = S.D[k] ? new Q().fromArray(S.D[k], i * 4) : p ? W[p].clone() : new Q(); if (K?.[k]) W[k].multiply(K[k]); L[k] = p ? W[p].clone().invert().multiply(W[k]) : W[k].clone(); } c.B.push(new V3().fromArray(S.A.pelvis, i * 3)); c.L.push(L); }
  c.n = c.B.length; return c;
}
export const copia = c => ({ ...c, n: c.n, B: c.B.map(b => b.clone()), L: c.L.map(l => Object.fromEntries(Object.entries(l).map(([k, q]) => [k, q.clone()]))) });
/** posizioni e rotazioni nel mondo di un fotogramma */
export function fk(c, i, solo) { const W = { p: {}, q: {} }; for (const o of RIF) { const k = o.nome, g = o.padre; if (solo && !solo(k)) continue; if (!g) { W.p[k] = v(0, 0, 0); W.q[k] = c.L[i][k].clone(); } else { W.q[k] = W.q[g].clone().multiply(c.L[i][k]); W.p[k] = k === 'pelvis' ? c.B[i].clone() : OFF[k].clone().applyQuaternion(W.q[g]).add(W.p[g]); } } return W; }
const corpo = k => !/_0[123]_[lr]$/.test(k); export const fkc = (c, i) => fk(c, i, corpo);
/** imposta la rotazione nel mondo di un osso */
export function poni(c, i, k, q, W) { const g = PADRE[k], G = W ? W.q[g] : (() => { let r = new Q(); for (let p = g; p; p = PADRE[p]) r.premultiply(c.L[i][p]); return r; })(); c.L[i][k] = G.clone().invert().multiply(q).normalize(); }
/** cinematica inversa a due ossa: arto 'upperarm'|'thigh', lato, bersaglio (polso/caviglia), {q: rotazione mano, polo: punto verso cui va il gomito, peso} */
export function arto(c, i, tipo, s, T, o = {}) {
  const [a, b, e] = tipo === 'thigh' ? ['thigh_' + s, 'calf_' + s, 'foot_' + s] : ['upperarm_' + s, 'lowerarm_' + s, 'hand_' + s], W = fkc(c, i), A = W.p[a], B = W.p[b], E = W.p[e], w = o.peso ?? 1; if (w <= 0) return;
  T = E.clone().lerp(T, w); const l1 = A.distanceTo(B), l2 = B.distanceTo(E), t = T.clone().sub(A), max = (l1 + l2) * .998; let L = t.length(); if (L > max) { t.multiplyScalar(max / L); L = max; } L = Math.max(L, Math.abs(l1 - l2) + .02); const td = t.clone().normalize();
  let pd; const cor = B.clone().sub(A), ce = E.clone().sub(A).normalize(); // direzione del gomito: quella di adesso, portata sul nuovo asse
  pd = cor.clone().addScaledVector(ce, -cor.dot(ce)); if (pd.length() < .015) pd = tipo === 'thigh' ? v(0, 0, 1).applyQuaternion(W.q[a]) : v(0, 0, -1).applyQuaternion(W.q.spine_03); pd.applyQuaternion(new Q().setFromUnitVectors(ce, td));
  if (o.polo) { const m = o.polo.clone().sub(A); m.addScaledVector(td, -m.dot(td)).normalize(); pd.normalize().lerp(m, w * (o.forzaPolo ?? 1)); } pd.addScaledVector(td, -pd.dot(td)).normalize();
  const co = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), g = A.clone().addScaledVector(td, l1 * co).addScaledVector(pd, l1 * Math.sqrt(Math.max(0, 1 - co * co))), fine = A.clone().addScaledVector(td, L);
  const N0 = W.q[a].clone(), h0 = tipo === 'thigh' ? v(1, 0, 0) : cardo(s), d1 = g.clone().sub(A).normalize(), d2 = fine.clone().sub(g).normalize(); let h = incrocia(d1, d2); if (d1.dot(d2) > .9995) h = h0.clone().applyQuaternion(N0);
  // rotazione minima dalle direzioni di prima, poi la torsione segue il cardine
  const uq = new Q().setFromUnitVectors(B.clone().sub(A).normalize(), d1).multiply(N0), lq0 = new Q().setFromUnitVectors(E.clone().sub(B).normalize(), d2).multiply(W.q[b]);
  const torci = (q, d, ref) => { const r = ref.clone().applyQuaternion(q); r.addScaledVector(d, -r.dot(d)).normalize(); const m = h.clone().addScaledVector(d, -h.dot(d)).normalize(); let an = Math.atan2(new V3().crossVectors(r, m).dot(d), r.dot(m)); return q.premultiply(new Q().setFromAxisAngle(d, an)); };
  const flesso = 1 - Math.abs(d1.dot(d2)); let U = uq, D = lq0; if (flesso > .01 && (o.polo || o.torci)) { const kt = w * Math.min(1, flesso / .05); U = uq.clone().slerp(torci(uq.clone(), d1, h0), kt); D = lq0.clone().slerp(torci(lq0.clone(), d2, h0), kt); }
  W.q[a] = N0.clone().slerp(U, 1); poni(c, i, a, U, W); W.q[b] = D; c.L[i][b] = U.clone().invert().multiply(D).normalize(); const eq = o.q ? W.q[e].clone().slerp(o.q, w) : W.q[e]; c.L[i][e] = D.clone().invert().multiply(eq).normalize();
}
/** divide la torsione del polso con l'avambraccio, cosi la manica e il polso non si strizzano */
export function polsi(c, quota = .55) { for (let i = 0; i < c.n; i++) for (const s of LATI) { const h = c.L[i]['hand_' + s], d = DIR['lowerarm_' + s], pr = h.x * d.x + h.y * d.y + h.z * d.z, t = new Q(d.x * pr, d.y * pr, d.z * pr, h.w).normalize(); let an = 2 * Math.atan2(t.x * d.x + t.y * d.y + t.z * d.z, t.w); if (an > Math.PI) an -= 2 * Math.PI; if (an < -Math.PI) an += 2 * Math.PI; const g = new Q().setFromAxisAngle(d, an * quota); c.L[i]['lowerarm_' + s].multiply(g); h.premultiply(g.clone().invert()); } return c; }
/** ruota tutta la clip intorno a y (gradi) attorno a un punto */
export function gira(c, gradi, cx = 0, cz = 0) { const q = asse(v(0, 1, 0), gradi), o = v(cx, 0, cz); for (let i = 0; i < c.n; i++) { c.B[i].sub(o).applyQuaternion(q).add(o); c.L[i].pelvis.premultiply(q); } return c; }
export const verso = (c, i, k = 'pelvis') => { const W = fkc(c, i), f = v(0, 0, 1).applyQuaternion(W.q[k]); return Math.atan2(f.x, f.z) * 180 / Math.PI; };
const media = a => a.reduce((x, y) => x + y, 0) / a.length, mediaAng = a => Math.atan2(media(a.map(x => Math.sin(x * Math.PI / 180))), media(a.map(x => Math.cos(x * Math.PI / 180)))) * 180 / Math.PI;
export function raddrizza(c, i0 = 0, i1 = c.n - 1) { const g = []; for (let i = i0; i <= i1; i++) g.push(verso(c, i)); return gira(c, -mediaAng(g)); }
export function sposta(c, x, y, z) { c.B.forEach(b => b.add(v(x, y, z))); return c; }
export const pezzo = (c, i, j) => ({ n: j - i + 1, B: c.B.slice(i, j + 1).map(b => b.clone()), L: c.L.slice(i, j + 1).map(l => Object.fromEntries(Object.entries(l).map(([k, q]) => [k, q.clone()]))) });
export function mischia(l1, l2, w, filtro) { const o = {}; for (const k of NOMI) o[k] = filtro && !filtro(k) ? l1[k].clone() : l1[k].clone().slerp(l2[k], w); return o; }
/** cambia la velocita: durata nuova n fotogrammi, con curva facoltativa */
export function ritempo(c, n, f = x => x) { const o = { n, B: [], L: [] }; for (let i = 0; i < n; i++) { const t = Math.min(c.n - 1, Math.max(0, f(i / (n - 1)) * (c.n - 1))), a = Math.floor(t), b = Math.min(c.n - 1, a + 1); o.B.push(c.B[a].clone().lerp(c.B[b], t - a)); o.L.push(mischia(c.L[a], c.L[b], t - a)); } return o; }
/** attacca b dopo a con sfumatura di k fotogrammi (allinea la posizione a terra se allinea) */
export function attacca(a, b, k = 8, allinea = true) { b = copia(b); if (allinea) { const d = a.B[a.n - 1].clone().sub(b.B[0]); sposta(b, d.x, 0, d.z); } const o = copia(a), m = Math.min(k, a.n - 1, b.n - 1); for (let i = 0; i < b.n; i++) if (i < m) { const w = mezzo((i + 1) / (m + 1)), j = a.n - m + i; o.L[j] = mischia(o.L[j], b.L[i], w); o.B[j].lerp(b.B[i], w); } else { o.L.push(b.L[i]); o.B.push(b.B[i]); } o.n = o.B.length; return o; }
export const tieni = (c, i, n) => ({ n, B: Array.from({ length: n }, () => c.B[i].clone()), L: Array.from({ length: n }, () => Object.fromEntries(Object.entries(c.L[i]).map(([k, q]) => [k, q.clone()]))) });
/** cerca il taglio che si richiude meglio: durata fra min e max secondi */
const PESI = { thigh_l: 3, thigh_r: 3, calf_l: 2.5, calf_r: 2.5, upperarm_l: 1.5, upperarm_r: 1.5, lowerarm_l: 1, lowerarm_r: 1, spine_01: 1, spine_03: 1, pelvis: 2, head: .7, foot_l: 1, foot_r: 1 };
export function ciclo(c, min, max, { k = 8, via = false, ancheXZ = !via, passo = 1 } = {}) {
  const N = c.n, K = Object.entries(PESI), D = (i, j) => { let s = 0; for (const [b, w] of K) { const x = 1 - Math.abs(c.L[i][b].dot(c.L[j][b])); s += w * x * 8; } const dy = c.B[i].y - c.B[j].y; s += dy * dy * 60; if (ancheXZ) s += ((c.B[i].x - c.B[j].x) ** 2 + (c.B[i].z - c.B[j].z) ** 2) * 25; return s; };
  let best = [1e9]; const a = Math.round(min * FPS), b = Math.round(max * FPS); for (let i = k; i < N - a; i += passo) for (let L = a; L <= b && i + L < N; L += passo) { const e = D(i, i + L) + D(i - 3, i + L - 3) + D(i - k, i + L - k); if (e < best[0]) best = [e, i, i + L]; }
  if (best[0] === 1e9) throw new Error('ciclo impossibile'); const [e, i, j] = best, o = pezzo(c, i, j), n = o.n, S = v().subVectors(c.B[j], c.B[i]); if (via) o.spinta = S.clone(); // tolgo lo spostamento lineare o la deriva
  for (let t = 0; t < n; t++) { o.B[t].x -= S.x * t / (n - 1); o.B[t].z -= S.z * t / (n - 1); if (t >= n - k - 1) { const w = mezzo((t - (n - 1 - k)) / k), src = i - (n - 1 - t); const bb = c.B[src].clone(); bb.x -= S.x * (src - i) / (n - 1); bb.z -= S.z * (src - i) / (n - 1); o.L[t] = mischia(o.L[t], c.L[src], w); o.B[t].lerp(bb, w); } }
  o.L[n - 1] = Object.fromEntries(Object.entries(o.L[0]).map(([a, q]) => [a, q.clone()])); o.B[n - 1].copy(o.B[0]); o.err = e; o.da = i / FPS; o.ciclo = true; return o;
}
// --- piedi
const SUOLA = s => [[`foot_${s}`, v(P0['foot_' + s].x, 0, P0['foot_' + s].z - .055)], [`foot_${s}`, v(P0['ball_' + s].x + (s === 'l' ? .035 : -.035), 0, P0['ball_' + s].z)], [`foot_${s}`, v(P0['ball_' + s].x - (s === 'l' ? .035 : -.035), 0, P0['ball_' + s].z)], [`ball_${s}`, v(P0['ball_' + s].x, 0, P0['ball_' + s].z + .085)]].map(([k, p]) => [k, p.sub(P0[k])]);
const SU = Object.fromEntries(LATI.map(s => [s, SUOLA(s)])); export const suola = (W, s) => SU[s].map(([k, p]) => p.clone().applyQuaternion(W.q[k]).add(W.p[k])); export const bassoPiede = (W, s) => Math.min(...suola(W, s).map(p => p.y));
const liscia = (a, r) => a.map((_, i) => { let s = 0, w = 0; for (let j = -r; j <= r; j++) { const k = i + j, x = a[Math.min(a.length - 1, Math.max(0, k))], g = Math.exp(-2 * j * j / (r * r || 1)); s += x * g; w += g; } return s / w; });
const lisciaC = (a, r) => { const n = a.length - 1; return a.map((_, i) => { let s = 0, w = 0; for (let j = -r; j <= r; j++) { const x = a[((i + j) % n + n) % n], g = Math.exp(-2 * j * j / (r * r || 1)); s += x * g; w += g; } return s / w; }); };
/** mette a terra. modo: 'terra' un piede sempre giu; 'volo' solo quota e niente affondamenti; blocca: piedi fermi non scivolano (vel = velocita del suolo per i cicli) */
export function piedi(c, { modo = 'terra', blocca = true, soglia = .16, vel = null, alza = 0, appoggi, quota } = {}) {
  const n = c.n, li = c.ciclo ? lisciaC : liscia; let W = Array.from({ length: n }, (_, i) => fkc(c, i)), m = W.map(w => Math.min(bassoPiede(w, 'l'), bassoPiede(w, 'r')));
  if (modo === 'terra') { const g = li(m, 3); c.B.forEach((b, i) => b.y -= g[i]); } else if (modo === 'volo') { const s = [...m].sort((a, b) => a - b), g = quota ?? s[Math.floor(s.length * .12)]; c.B.forEach(b => b.y -= g); } if (alza) c.B.forEach(b => b.y += alza);
  W = W.map((_, i) => fkc(c, i)); const T = {}, giu = {};
  for (const s of LATI) { const Pp = W.map(w => suola(w, s)), an = W.map(w => w.p['foot_' + s].clone()), alt = Pp.map(p => Math.min(...p.map(x => x.y)));
    const mov = i => { const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1), q = p => v().addVectors(p[1], p[2]).multiplyScalar(.5), d = q(Pp[b]).sub(q(Pp[a])).multiplyScalar(FPS / (b - a || 1)); if (vel) d.sub(vel); d.y = 0; return d.length(); };
    const G = giu[s] = alt.map((y, i) => (appoggi ? appoggi(s, i / FPS) : y < .035 && mov(i) < (vel ? .55 : soglia))); T[s] = an;
    if (blocca) { let i = 0; const cor = an.map(() => v(0, 0, 0)); while (i < n) { if (!G[i]) { i++; continue; } let j = i; while (j + 1 < n && G[j + 1]) j++; if (j - i >= 2) { const rif = v(0, 0, 0); const pun = t => { const p = Pp[t], r = v().addVectors(p[1], p[2]).multiplyScalar(.5); if (vel) r.addScaledVector(vel, -t / FPS); return r; }; for (let t = i; t <= j; t++) rif.add(pun(t)); rif.multiplyScalar(1 / (j - i + 1)); for (let t = i; t <= j; t++) { cor[t] = rif.clone().sub(pun(t)); cor[t].y = 0; } } i = j + 1; }
      const ass = ['x', 'z'].map(k => { const a = cor.map(x => x[k]); for (let i = 0; i < n; i++) if (!G[i]) { let p = i, q = i; while (p >= 0 && !G[p]) p--; while (q < n && !G[q]) q++; const cp = p >= 0 ? cor[p][k] : 0, cq = q < n ? cor[q][k] : 0, dp = i - p, dq = q - i, R = 7; a[i] = (p >= 0 ? cp * (1 - mezzo(dp / R)) : 0) + (q < n ? cq * (1 - mezzo(dq / R)) : 0); } return a; }); an.forEach((p, i) => { p.x += ass[0][i]; p.z += ass[1][i]; }); }
    const su = li(alt.map((y, i) => G[i] ? -y : Math.max(0, -y + .004)), 1); an.forEach((p, i) => p.y += Math.max(su[i], -alt[i])); }
  for (let i = 0; i < n; i++) { // se la gamba non arriva, il bacino scende
    let giuB = 0; for (const s of LATI) { const a = W[i].p['thigh_' + s], L = OFF['calf_' + s].length() + OFF['foot_' + s].length(), d = T[s][i].distanceTo(a); if (giu[s][i] && d > L * .997) giuB = Math.max(giuB, d - L * .997); } T.b ??= []; T.b.push(giuB); }
  const gb = li(T.b, 3); for (let i = 0; i < n; i++) { c.B[i].y -= Math.max(gb[i], 0); for (const s of LATI) arto(c, i, 'thigh', s, T[s][i], { q: W[i].q['foot_' + s] }); }
  c.giu = giu; return c;
}
// --- mani
export const MANI = { rilassata: [[4, 4, 4], [-4, 8, 5], [0, 11, 7], [3, 14, 8], [6, 16, 10]], pugno: [[28, 34, 40], [72, 88, 60], [76, 90, 62], [78, 90, 62], [80, 88, 60]], volante: [[20, 14, 12], [34, 50, 30], [40, 52, 32], [42, 54, 32], [44, 52, 32]], impugna: [[24, 26, 24], [52, 62, 36], [56, 64, 38], [58, 66, 38], [60, 66, 38]], bicchiere: [[14, 8, 6], [16, 30, 18], [20, 32, 20], [24, 36, 22], [28, 38, 24]], piatta: [[-4, 0, 0], [-22, -6, -3], [-22, -6, -3], [-21, -6, -3], [-18, -4, -2]], indica: [[30, 34, 26], [-20, -5, -2], [68, 82, 52], [74, 84, 54], [76, 84, 54]], telefono: [[14, 6, 4], [8, 26, 14], [14, 32, 18], [18, 36, 20], [22, 38, 22]], pinza: [[22, 16, 10], [36, 36, 14], [42, 44, 22], [50, 52, 28], [54, 54, 30]] };
/** posa delle dita; quale: nome in MANI; peso numero o funzione(t) */
export function mano(c, lati, quale, peso = 1) { const P = MANI[quale]; for (let i = 0; i < c.n; i++) { const w = typeof peso === 'function' ? peso(i / FPS) : peso; if (w <= 0) continue; for (const s of lati) DITA5.forEach((f, a) => { for (let j = 0; j < 3; j++) { const k = `${f}_0${j + 1}_${s}`, vivo = 1 + .06 * Math.sin(i / (c.n - 1 || 1) * 2 * Math.PI + a); c.L[i][k] = c.L[i][k].clone().slerp(asse(PIEGA[f + s], P[a][j] * (quale === 'rilassata' ? vivo : 1)), w); } }); } return c; }
/** rotazione della mano nel mondo: dita = dove puntano le nocche, palmo = dove guarda il palmo */
export const giraMano = (s, dita, palmo) => base(dita, palmo).multiply(base(DIR['hand_' + s], PALMO[s]).invert());
/** specchia destra-sinistra */
export function specchia(c) { const o = { ...c, n: c.n, B: c.B.map(b => v(-b.x, b.y, b.z)), L: [] }; for (const l of c.L) { const m = {}; for (const k of NOMI) { const g = /_l$/.test(k) ? k.slice(0, -1) + 'r' : /_r$/.test(k) ? k.slice(0, -1) + 'l' : k, q = l[g]; m[k] = new Q(q.x, -q.y, -q.z, q.w); } o.L.push(m); } return o; }
/** passa-basso sulle rotazioni (toglie il tremolio) */
export function calma(c, r = 2, filtro) { const o = copia(c), n = c.n; for (let i = 0; i < n; i++) for (const k of NOMI) { if (filtro && !filtro(k)) continue; const s = [0, 0, 0, 0], q0 = c.L[i][k]; for (let j = -r; j <= r; j++) { let t = i + j; t = c.ciclo ? ((t % (n - 1)) + n - 1) % (n - 1) : Math.min(n - 1, Math.max(0, t)); const q = c.L[t][k], g = Math.exp(-2 * j * j / (r * r)) * (q.dot(q0) < 0 ? -1 : 1); s[0] += q.x * g; s[1] += q.y * g; s[2] += q.z * g; s[3] += q.w * g; } o.L[i][k] = new Q(...s).normalize(); } return o; }
/** prende da b solo le ossa scelte (rotazioni nel riferimento del genitore) */
export const SOPRA = k => /^(spine|neck|head|clavicle|upperarm|lowerarm|hand|thumb|index|middle|ring|pinky)/.test(k), BRACCIO = s => k => new RegExp(`^(clavicle|upperarm|lowerarm|hand|thumb|index|middle|ring|pinky).*_${s}$`).test(k);
export function sovrapponi(a, b, filtro, peso = 1) { const o = copia(a); for (let i = 0; i < a.n; i++) { const j = i % (b.ciclo ? b.n - 1 : b.n), w = typeof peso === 'function' ? peso(i / FPS) : peso; if (w > 0) o.L[i] = mischia(a.L[i], b.L[Math.min(j, b.n - 1)], w, filtro); } return o; }
/** piedi per i cicli: lavora su tre giri uniti e tiene quello di mezzo, cosi il raccordo non scatta */
export function piediC(c, o = {}) { const m = c.n - 1, t = { n: 0, B: [], L: [] }; for (let g = 0; g < 3; g++) { const q = copia(c); for (let i = 0; i < m; i++) { t.B.push(q.B[i]); t.L.push(q.L[i]); } } t.n = 3 * m; piedi(t, o); const r = { ...c, n: c.n, B: t.B.slice(m, 2 * m + 1), L: t.L.slice(m, 2 * m + 1), passi: [] }; r.B[m] = r.B[0].clone(); r.L[m] = Object.fromEntries(Object.entries(r.L[0]).map(([k, q]) => [k, q.clone()]));
  for (const s of LATI) for (let i = 0; i < m; i++) if (t.giu[s][m + i] && !t.giu[s][m + i - 1] && t.giu[s][m + i + 2]) r.passi.push([+(i / FPS).toFixed(2), s]); r.passi.sort((a, b) => a[0] - b[0]); return r; }
/** interpolazione morbida senza sorpassi (pchip) per canali [[t, a, b, ...], ...] */
export function canale(ch) { const n = ch.length, k = ch[0].length - 1; if (n === 1) return () => ch[0].slice(1); const T = ch.map(x => x[0]), M = []; for (let c = 1; c <= k; c++) { const d = [], m = []; for (let i = 0; i < n - 1; i++) d.push((ch[i + 1][c] - ch[i][c]) / (T[i + 1] - T[i])); for (let i = 0; i < n; i++) m.push(i === 0 || i === n - 1 ? 0 : d[i - 1] * d[i] <= 0 ? 0 : 2 / (1 / d[i - 1] + 1 / d[i])); M.push(m); }
  return t => { if (t <= T[0]) return ch[0].slice(1); if (t >= T[n - 1]) return ch[n - 1].slice(1); let i = 0; while (T[i + 1] < t) i++; const h = T[i + 1] - T[i], u = (t - T[i]) / h, a = 2 * u ** 3 - 3 * u * u + 1, b = u ** 3 - 2 * u * u + u, c = -2 * u ** 3 + 3 * u * u, d = u ** 3 - u * u; return M.map((m, q) => a * ch[i][q + 1] + b * h * m[i] + c * ch[i + 1][q + 1] + d * h * m[i + 1]); }; }
export const eul = (p = 0, y = 0, r = 0) => asse(v(0, 1, 0), y).multiply(asse(v(1, 0, 0), p)).multiply(asse(v(0, 0, 1), r));
/** aggiunge una flessione al busto e alla testa (gradi: avanti, verso sinistra, inclinato) */
export function piega(l, busto, testa) { if (busto) ['spine_01', 'spine_02', 'spine_03'].forEach(k => l[k].multiply(eul(busto[0] / 3, busto[1] / 3, busto[2] / 3))); if (testa) { l.neck_01.multiply(eul(testa[0] * .4, testa[1] * .4, testa[2] * .4)); l.head.multiply(eul(testa[0] * .6, testa[1] * .6, testa[2] * .6)); } return l; }
/** Costruisce o corregge una clip con canali di pose. base: clip di movimento vero (anche corta: si ripete).
 *  bac [t,x,y,z] bacino; rot [t,avanti,giro,lato]; busto, testa [t,avanti,giro,lato]; pl/pr [t,x,alto,z,giro,punta giu]; ml/mr [t,x,y,z, dita(3), palmo(3), peso]; gomL/gomR punto del gomito; relativo: mani rispetto al bacino */
export function costruisci(dur, base, o) {
  const n = Math.round(dur * FPS) + 1, c = { n, B: [], L: [] }, K = {}; if (o.ciclo && base.ciclo) base = { ...ritempo(base, n), ciclo: true }; for (const k of ['bac', 'rot', 'busto', 'testa', 'pl', 'pr', 'ml', 'mr']) if (o[k]) K[k] = canale(o[k]); const m = base.ciclo ? base.n - 1 : base.n; const passo = base.ciclo || base.n >= n ? i => i % m : i => { const z = 2 * (base.n - 1) || 1, q = i % z; return q < base.n ? q : z - q; };
  for (let i = 0; i < n; i++) { const j = passo(i), t = i / FPS, l = Object.fromEntries(Object.entries(base.L[j]).map(([k, q]) => [k, q.clone()])); const med = o.vivo ?? 1; c.L.push(l); const b = base.B[j].clone(); if (K.bac) { const g = K.bac(t), d = b.clone().sub(base.B[0]).multiplyScalar(med); b.set(...g).add(d); } if (o.dB) b.add(v(...canale(o.dB)(t))); c.B.push(b);
    if (K.rot) { const g = K.rot(t); l.pelvis = eul(...g).multiply(o.pulito ? new Q() : base.L[0].pelvis.clone().invert().slerp(new Q(), 1 - med).multiply(base.L[j].pelvis)); } piega(l, K.busto?.(t), K.testa?.(t));
    for (const s of LATI) { const g = K['p' + s]?.(t); if (!g) continue; const Y = asse(v(0, 1, 0), g[3]), q = Y.clone().multiply(asse(v(1, 0, 0), g[4] || 0)), an = v(g[0], g[1] + P0['foot_' + s].y, g[2]), W = fkc(c, i), a = W.p['thigh_' + s]; if (o.ginocchia !== null) { const f = v(0, 0, 1).applyQuaternion(Y).lerp(v(0, 0, 1).applyQuaternion(W.q.pelvis), .4); const po = a.clone().lerp(an, .5).addScaledVector(f, .6).add(v(0, .25, 0)); if (o.ginocchia) po.add(v((s === 'l' ? 1 : -1) * o.ginocchia, 0, 0)); arto(c, i, 'thigh', s, an, { q, polo: po, forzaPolo: .85 }); } else arto(c, i, 'thigh', s, an, { q }); }
    for (const s of LATI) { const g = K['m' + s]?.(t); if (!g) continue; const w = g[9] ?? 1; if (w <= .001) continue; const W = fkc(c, i), T = v(g[0], g[1], g[2]), dq = o.relativo ? asse(v(0, 1, 0), verso(c, i)) : null; if (o.relativo) T.applyQuaternion(dq).add(W.p.pelvis); let q; if (g[3] || g[4] || g[5]) { q = giraMano(s, v(g[3], g[4], g[5]).normalize(), v(g[6], g[7], g[8]).normalize()); if (dq) q.premultiply(dq); } const sp = W.p['upperarm_' + s], gg = o['gom' + s] || [s === 'l' ? .35 : -.35, -.6, -.35], po = sp.clone().add(v(...gg).applyQuaternion(asse(v(0, 1, 0), verso(c, i, 'spine_03')))); arto(c, i, 'upperarm', s, T, { q, polo: po, peso: w, forzaPolo: .9 }); } }
  if (o.ciclo) { c.ciclo = true; c.L[n - 1] = Object.fromEntries(Object.entries(c.L[0]).map(([k, q]) => [k, q.clone()])); c.B[n - 1] = c.B[0].clone(); } return c;
}
/** porta la postura media del busto di una famiglia di movimenti su quella di riferimento */
export function correzione(da, a) { const med = c => Object.fromEntries(['spine_01', 'spine_02', 'spine_03', 'neck_01', 'head', 'clavicle_l', 'clavicle_r'].map(k => { const s = [0, 0, 0, 0]; for (const l of c.L) { const q = l[k], g = q.w < 0 ? -1 : 1; s[0] += q.x * g; s[1] += q.y * g; s[2] += q.z * g; s[3] += q.w * g; } return [k, new Q(...s).normalize()]; })), A = med(da), B = med(a); return Object.fromEntries(Object.keys(A).map(k => [k, B[k].clone().multiply(A[k].clone().invert())])); }
export function applicaCorr(c, C, w = 1, solo) { for (const l of c.L) for (const k in C) if (!solo || solo(k)) l[k].premultiply(new Q().slerp(C[k], w)); return c; }
/** verticale media del bacino: gradi di pendenza avanti */
export const pendenza = (c, i, k = 'spine_03') => { const u = v(0, 1, 0).applyQuaternion(fkc(c, i).q[k]); return Math.atan2(u.z, u.y) * 180 / Math.PI; };

/** costante per osso che porta la posa media 'da' (in piedi) su 'a': corregge bacino, busto e spalle delle famiglie di movimenti */
export function taratura(da, a) { const med = c => { const S = {}; for (let i = 0; i < c.n; i++) { const W = fkc(c, i), y = asse(v(0, 1, 0), -verso(c, i)); for (const k of ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head', 'clavicle_l', 'clavicle_r']) { const q = y.clone().multiply(W.q[k]), s = S[k] ??= [0, 0, 0, 0], g = q.w < 0 ? -1 : 1; s[0] += q.x * g; s[1] += q.y * g; s[2] += q.z * g; s[3] += q.w * g; } } return Object.fromEntries(Object.entries(S).map(([k, s]) => [k, new Q(...s).normalize()])); }, A = med(da), B = med(a); return Object.fromEntries(Object.keys(A).map(k => [k, A[k].invert().multiply(B[k])])); }
