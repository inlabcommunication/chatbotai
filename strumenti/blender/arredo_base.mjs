// Attrezzi per l'arredo: forme smussate, tornio, tubi, atlante delle texture e scrittura del GLB.
import * as T from 'three';
import sharp from 'sharp';
import { Document } from '@gltf-transform/core';
import { KHRMaterialsEmissiveStrength } from '@gltf-transform/extensions';

export const V = (x, y, z) => new T.Vector3(x, y, z);
const GREZZI = '/opt/lavoro/arredo';
const lin = c => new T.Color(c); // Color di three lavora gia in lineare
let seme = 7; export const caso = (a = 0, b = 1) => (seme = (seme * 16807) % 2147483647, a + (b - a) * seme / 2147483647);

// ---------- texture ----------
const grezzo = async (s, lato) => (await s.resize(lato, lato, { fit: 'fill' }).removeAlpha().raw().toBuffer());
const daRaw = (b, lato) => sharp(b, { raw: { width: lato, height: lato, channels: 3 } });
function rumore(lato, passo) { const n = Math.ceil(lato / passo), g = Array.from({ length: n * n }, () => caso(-1, 1)); return (x, y) => { const fx = x / passo, fy = y / passo, i = fx | 0, j = fy | 0, a = fx - i, b = fy - j, v = (p, q) => g[(q % n) * n + (p % n)]; return (v(i, j) * (1 - a) + v(i + 1, j) * a) * (1 - b) + (v(i, j + 1) * (1 - a) + v(i + 1, j + 1) * a) * b; }; }
// tinta piatta con grana: {colore, ruvido, metallo, grana}
async function piatta(d, L) {
  const c = Buffer.alloc(L * L * 3), n = Buffer.alloc(L * L * 3), a = Buffer.alloc(L * L * 3), r1 = rumore(L, 32), r2 = rumore(L, 4), k = [1, 3, 5].map(i => parseInt(d.colore.slice(i, i + 2), 16)), g = d.grana ?? 0.06;
  for (let y = 0; y < L; y++) for (let x = 0; x < L; x++) { const i = (y * L + x) * 3, v = 1 + g * (r1(x, y) * 0.8 + r2(x, y) * 0.5); for (let q = 0; q < 3; q++) c[i + q] = Math.max(0, Math.min(255, k[q] * v)); n[i] = 128 + 30 * g * r2(x, y) * 4; n[i + 1] = 128 + 30 * g * r2(y, x) * 4; n[i + 2] = 255; a[i] = 255; a[i + 1] = Math.max(8, Math.min(255, (d.ruvido ?? 0.6) * 255 + 50 * g * r1(y, x) * 3)); a[i + 2] = (d.metallo ?? 0) * 255; }
  return [c, n, a];
}
async function tessera(d, L) {
  if (d.foto) {
    const f = k => sharp(`${GREZZI}/tex/${d.foto}_${k}.jpg`);
    let c = f('diff'); if (d.sat !== undefined || d.luce) c = sharp(await c.modulate({ saturation: d.sat ?? 1, brightness: d.luce ?? 1 }).toBuffer()); if (d.tinta) c = sharp(await c.tint(d.tinta).toBuffer()); if (d.piatto) c = sharp(await c.linear(1 - d.piatto, 170 * d.piatto).toBuffer());
    const a = await grezzo(f('arm'), L); if (d.metallo !== undefined) for (let i = 2; i < a.length; i += 3) a[i] = d.metallo * 255;
    return [await grezzo(c, L), await grezzo(f('nor_gl'), L), a];
  }
  const [c, n, a] = await piatta({ colore: '#808080', ...d }, L);
  if (d.svg) { const s = await sharp(Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${L}" height="${L}" viewBox="0 0 100 100" preserveAspectRatio="none">${d.svg}</svg>`)).png().toBuffer(); return [await daRaw(c, L).composite([{ input: s }]).removeAlpha().raw().toBuffer(), n, a]; }
  return [c, n, a];
}
// atlante: tessere {nome:{lato:pixel, m:metri per ripetizione, ...}}
export async function atlante(tessere, lato) {
  const bordo = 6, posti = {}, col = [], nor = [], arm = [];
  // le tessere "dopo" stanno in coda e non spostano il caso: gli oggetti vecchi restano identici
  const ord = Object.entries(tessere).sort((a, b) => !!a[1].dopo - !!b[1].dopo || b[1].lato - a[1].lato); let ricordo = null;
  let x = 0, y = 0, h = 0; const liberi = [];
  for (const [nome, d] of ord) {
    if (d.dopo && ricordo === null) ricordo = seme;
    const L = d.lato; let p = liberi.findIndex(q => q.l === L), px, py;
    if (p >= 0) { ({ x: px, y: py } = liberi.splice(p, 1)[0]); } else { if (x + L > lato) { x = 0; y += h; h = 0; } px = x; py = y; x += L; h = Math.max(h, L); }
    if (py + L > lato) throw new Error('atlante pieno: ' + nome);
    const I = L - 2 * bordo, t = await tessera(d, I);
    for (const [k, lista] of [[0, col], [1, nor], [2, arm]]) lista.push({ input: await daRaw(t[k], I).extend({ top: bordo, bottom: bordo, left: bordo, right: bordo, extendWith: d.svg ? 'copy' : 'repeat' }).png().toBuffer(), left: px, top: py });
    posti[nome] = { u: (px + bordo) / lato, v: (py + bordo) / lato, s: I / lato, m: d.m || 1 };
  }
  if (ricordo !== null) seme = ricordo;
  const tela = (sf, lista, ridotto) => sharp({ create: { width: lato, height: lato, channels: 3, background: sf } }).composite(lista).png().toBuffer().then(b => ridotto < 1 ? sharp(b).resize(lato * ridotto).png().toBuffer() : b);
  return { posti, col: await tela('#808080', col, 1), nor: await tela('#8080ff', nor, 0.5), arm: await tela('#ffb000', arm, 0.5) };
}

// ---------- geometria ----------
export class Forma {
  constructor(posti, ombra = true) { this.posti = posti; this.parti = {}; this.mat = new T.Matrix4(); this.pila = []; this.ombra = ombra; }
  dentro(at = [0, 0, 0], rot = [0, 0, 0], fn, scala = 1) { this.pila.push(this.mat.clone()); this.mat.multiply(new T.Matrix4().compose(V(...at), new T.Quaternion().setFromEuler(new T.Euler(...rot, 'YXZ')), V(...(Array.isArray(scala) ? scala : [scala, scala, scala])))); fn(); this.mat = this.pila.pop(); }
  // triangolo gia in coordinate locali: punti, normali, uv dell'atlante
  _tri(mat, p, n, u, c) {
    const P = this.parti[mat] ||= { p: [], n: [], u: [], c: [] }, nm = new T.Matrix3().getNormalMatrix(this.mat);
    const q = p.map(v => v.clone().applyMatrix4(this.mat)), m = n.map(v => v.clone().applyMatrix3(nm).normalize());
    const f = q[1].clone().sub(q[0]).cross(q[2].clone().sub(q[0])); if (f.lengthSq() < 1e-14) return;
    const ord = f.dot(m[0].clone().add(m[1]).add(m[2])) < 0 ? [0, 2, 1] : [0, 1, 2];
    for (const i of ord) { P.p.push(q[i].x, q[i].y, q[i].z); P.n.push(m[i].x, m[i].y, m[i].z); P.u.push(u[i][0], u[i][1]); const o = this.ombra && mat === 'atlante' ? 0.66 + 0.34 * Math.min(1, Math.max(0, q[i].y) / 0.3) : 1; P.c.push(c.r * o, c.g * o, c.b * o); }
  }
  // poligono convesso (3 o 4 punti). o: {uv:[[0..1]] nella tessera, n:[normali], c:colore, mat}
  faccia(p, tile, o = {}) {
    const mat = o.mat || 'atlante', col = o.c ? lin(o.c) : new T.Color(1, 1, 1);
    const nf = p[1].clone().sub(p[0]).cross(p[2].clone().sub(p[0])); if (p.length === 4) nf.add(p[2].clone().sub(p[0]).cross(p[3].clone().sub(p[0]))); nf.normalize();
    const n = o.n || p.map(() => nf);
    const t = this.posti[tile], A = v => t ? [t.u + v[0] * t.s, t.v + v[1] * t.s] : v;
    let uv = o.uv;
    if (!uv) {
      const a = Math.abs(nf.x), b = Math.abs(nf.y), c = Math.abs(nf.z), m = t ? t.m : 1;
      uv = p.map(v => b >= a && b >= c ? [v.x / m, v.z / m] : a >= c ? [v.z / m, -v.y / m] : [v.x / m, -v.y / m]);
      if (o.gira) uv = uv.map(q => [q[1], q[0]]);
      const mn = [0, 1].map(k => Math.min(...uv.map(q => q[k]))), sp = [0, 1].map(k => Math.max(...uv.map(q => q[k])) - mn[k]);
      // facce grandi: divido in pezzi
      if (p.length === 4 && (sp[0] > 1.5 || sp[1] > 1.5)) {
        const l = (i, j) => p[i].distanceTo(p[j]), asse = (i, j) => Math.abs(uv[j][0] - uv[i][0]) >= Math.abs(uv[j][1] - uv[i][1]) ? 0 : 1;
        const na = Math.max(1, Math.ceil(sp[asse(0, 1)] / 1.2)), nb = Math.max(1, Math.ceil(sp[asse(1, 2)] / 1.2));
        if (na * nb > 1 && l(0, 1) > 0) { const g = (P, i, j) => { const u = i / na, v = j / nb; return P[0].clone().lerp(P[1], u).lerp(P[3].clone().lerp(P[2], u), v); };
          for (let i = 0; i < na; i++) for (let j = 0; j < nb; j++) { const c4 = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]]; this.faccia(c4.map(q => g(p, ...q)), tile, { ...o, n: o.n && c4.map(q => g(n, ...q).normalize()) }); }
          return; }
      }
      const spost = [0, 1].map(k => sp[k] >= 1 ? 0 : (Math.abs(mn[k] * 0.737) % 1) * (1 - sp[k]));
      uv = uv.map(q => [0, 1].map(k => sp[k] >= 1 ? (q[k] - mn[k]) / sp[k] : q[k] - mn[k] + spost[k]));
    }
    const u = uv.map(A);
    this._tri(mat, [p[0], p[1], p[2]], [n[0], n[1], n[2]], [u[0], u[1], u[2]], col);
    if (p.length === 4) this._tri(mat, [p[0], p[2], p[3]], [n[0], n[2], n[3]], [u[0], u[2], u[3]], col);
  }
  // scatola con spigoli smussati (44 triangoli, 12 se r=0). centro in at
  scatola(w, h, d, tile, o = {}) {
    this.dentro(o.at, o.rot, () => {
      const H = [w / 2, h / 2, d / 2], r = Math.min(o.r ?? 0.012, ...H.map(v => v * 0.8));
      const ang = (sx, sy, sz) => { const s = [sx, sy, sz], j = o.storto || 0, d3 = [caso(-j, j), caso(-j, j), caso(-j, j)]; return [0, 1, 2].map(a => V(...[0, 1, 2].map(k => s[k] * (H[k] - (k === a ? 0 : r)) + d3[k]))); };
      const C = {}; for (const x of [-1, 1]) for (const y of [-1, 1]) for (const z of [-1, 1]) C[[x, y, z]] = ang(x, y, z);
      const asse = (a, s) => V(a === 0 ? s : 0, a === 1 ? s : 0, a === 2 ? s : 0);
      for (let a = 0; a < 3; a++) for (const s of [-1, 1]) {
        if (o.senza?.includes('xyz'[a] + (s > 0 ? '+' : '-'))) continue;
        const b = (a + 1) % 3, c = (a + 2) % 3, q = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, j]) => { const k = []; k[a] = s; k[b] = i; k[c] = j; return C[k][a]; });
        this.faccia(q, tile, { ...o, n: q.map(() => asse(a, s)) });
      }
      if (r <= 0) return;
      for (let a = 0; a < 3; a++) for (const s of [-1, 1]) for (const t of [-1, 1]) { // spigoli
        const b = (a + 1) % 3, c = (a + 2) % 3, k = i => { const q = []; q[a] = i; q[b] = s; q[c] = t; return C[q]; };
        this.faccia([k(-1)[b], k(1)[b], k(1)[c], k(-1)[c]], tile, { ...o, n: [asse(b, s), asse(b, s), asse(c, t), asse(c, t)] });
      }
      for (const x of [-1, 1]) for (const y of [-1, 1]) for (const z of [-1, 1]) this.faccia(C[[x, y, z]], tile, { ...o, n: [asse(0, x), asse(1, y), asse(2, z)] });
    });
  }
  // tornio: profilo [[raggio,y],...] dal basso in alto
  tornio(prof, seg, tile, o = {}) {
    this.dentro(o.at, o.rot, () => {
      const t = this.posti[tile], m = t ? t.m : 1, P = [prof[0]];
      for (let i = 1; i < prof.length; i++) { const a = prof[i - 1], b = prof[i], k = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / m - 0.01) || 1; for (let j = 1; j <= k; j++) P.push([a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k]); }
      const nseg = P.slice(1).map((b, i) => { const a = P[i], dr = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dr, dy) || 1; return [dy / l, -dr / l]; });
      const morbido = (i, j) => { const a = nseg[i], b = nseg[j]; if (!b || a[0] * b[0] + a[1] * b[1] < 0.7) return a; const x = a[0] + b[0], y = a[1] + b[1], l = Math.hypot(x, y); return [x / l, y / l]; };
      const rmax = Math.max(...P.map(p => p[0])), giri = Math.max(1, Math.round(2 * Math.PI * rmax / m)), per = o.liscio === false ? 0 : 1;
      let lung = 0;
      for (let i = 0; i < nseg.length; i++) {
        const [r0, y0] = P[i], [r1, y1] = P[i + 1], n0 = morbido(i, i - 1), n1 = morbido(i, i + 1), l = Math.hypot(r1 - r0, y1 - y0);
        let v0 = (lung % m) / m, v1 = v0 + l / m; if (v1 > 1) { v1 = Math.min(1, l / m); v0 = 0; } lung += l;
        for (let s = 0; s < seg; s++) {
          const ang = k => (k + (o.fase ?? 0)) / seg * Math.PI * 2, p = (r, y, k) => V(Math.sin(ang(k)) * r, y, Math.cos(ang(k)) * r);
          const nn = (n, k) => { const kk = per ? k : s + 0.5; return V(Math.sin(ang(kk)) * n[0], n[1], Math.cos(ang(kk)) * n[0]); };
          let u0 = (s % Math.ceil(seg / giri)) / Math.ceil(seg / giri), u1 = u0 + 1 / Math.ceil(seg / giri);
          let q = [p(r0, y0, s), p(r0, y0, s + 1), p(r1, y1, s + 1), p(r1, y1, s)], nq = [nn(n0, s), nn(n0, s + 1), nn(n1, s + 1), nn(n1, s)], uv = o.uv ? o.uv(s / seg, (s + 1) / seg, i) : [[u0, v1], [u1, v1], [u1, v0], [u0, v0]];
          const col = o.colori ? { c: o.colori(i, s) } : {};
          if (r0 < 1e-5) { q = [q[0], q[2], q[3]]; nq = [nq[0], nq[2], nq[3]]; uv = [uv[0], uv[2], uv[3]]; }
          else if (r1 < 1e-5) { q = q.slice(0, 3); nq = nq.slice(0, 3); uv = uv.slice(0, 3); }
          this.faccia(q, tile, { ...o, ...col, n: nq, uv });
        }
      }
    });
  }
  // tubo lungo una linea di punti
  tubo(punti, raggio, seg, tile, o = {}) {
    const P = punti.map(p => V(...p)), n = P.length, anelli = [], chiuso = o.chiuso;
    let su = null;
    for (let i = 0; i < n; i++) {
      const prima = P[chiuso ? (i + n - 1) % n : Math.max(0, i - 1)], dopo = P[chiuso ? (i + 1) % n : Math.min(n - 1, i + 1)], d = dopo.clone().sub(prima).normalize();
      if (!su) su = Math.abs(d.y) < 0.9 ? V(0, 1, 0) : V(1, 0, 0);
      const a = su.clone().sub(d.clone().multiplyScalar(su.dot(d))).normalize(), b = d.clone().cross(a); su = a;
      const r = Array.isArray(raggio) ? raggio[i] : raggio;
      anelli.push(Array.from({ length: seg }, (_, s) => { const g = s / seg * Math.PI * 2, nn = a.clone().multiplyScalar(Math.cos(g)).addScaledVector(b, Math.sin(g)); return { p: P[i].clone().addScaledVector(nn, r), n: nn, d }; }));
    }
    for (let i = 0; i < (chiuso ? n : n - 1); i++) { const A = anelli[i], B = anelli[(i + 1) % n], v = Math.min(1, P[i].distanceTo(P[(i + 1) % n]) / (this.posti[tile]?.m || 1));
      for (let s = 0; s < seg; s++) { const t = (s + 1) % seg; this.faccia([A[s].p, A[t].p, B[t].p, B[s].p], tile, { ...o, n: [A[s].n, A[t].n, B[t].n, B[s].n], uv: [[s / seg, 0], [(s + 1) / seg, 0], [(s + 1) / seg, v], [s / seg, v]] }); } }
    if (!chiuso && o.tappi !== false) for (const [i, v] of [[0, -1], [n - 1, 1]]) { const A = anelli[i], d = A[0].d.clone().multiplyScalar(v); for (let s = 1; s < seg - 1; s++) this.faccia([A[0].p, A[s].p, A[s + 1].p], tile, { ...o, n: [d, d, d], uv: [[0, 0], [0.3, 0], [0.3, 0.3]] }); }
  }
  // lastra: contorno [[x,y]] spesso "sp" lungo z
  lastra(punti, sp, tile, o = {}) {
    this.dentro(o.at, o.rot, () => {
      const c = punti.map(p => new T.Vector2(...p)); if (T.ShapeUtils.isClockWise(c)) c.reverse();
      const tri = T.ShapeUtils.triangulateShape(c, []), xs = c.map(p => p.x), ys = c.map(p => p.y), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
      for (const [z, s, tt, col] of [[sp / 2, 1, o.fronte || tile, o.cf], [-sp / 2, -1, tile, o.c]]) { if (s < 0 && o.senzaRetro) continue;
        for (const t of tri) { const q = t.map(i => V(c[i].x, c[i].y, z)); this.faccia(q, tt, { ...o, c: col || (s > 0 && o.fronte ? undefined : o.c), mat: s > 0 && o.matFronte ? o.matFronte : o.mat, n: q.map(() => V(0, 0, s)), uv: (s > 0 && o.fronte) || o.stira ? t.map(i => [(c[i].x - x0) / (x1 - x0), (y1 - c[i].y) / (y1 - y0)]) : undefined }); } }
      if (!o.senzaFianchi) for (let i = 0; i < c.length; i++) { const a = c[i], b = c[(i + 1) % c.length], nn = V(b.y - a.y, a.x - b.x, 0).normalize(); this.faccia([V(a.x, a.y, sp / 2), V(a.x, a.y, -sp / 2), V(b.x, b.y, -sp / 2), V(b.x, b.y, sp / 2)], tile, { ...o, n: [nn, nn, nn, nn] }); }
    });
  }
  // barra: sezione rettangolare w (lungo "lato") x h lungo una linea di punti
  barra(punti, w, h, tile, o = {}) {
    const P = punti.map(p => V(...p)), L = V(...(o.lato || [1, 0, 0])).normalize(), n = P.length;
    const S = P.map((p, i) => { const d = P[Math.min(n - 1, i + 1)].clone().sub(P[Math.max(0, i - 1)]).normalize(), u = d.clone().cross(L).normalize(), l = u.clone().cross(d).normalize(), W = (Array.isArray(w) ? w[i] : w) / 2, H = (Array.isArray(h) ? h[i] : h) / 2; return { u, l, d, q: [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => p.clone().addScaledVector(l, a * W).addScaledVector(u, b * H)) }; });
    for (let i = 0; i < n - 1; i++) for (let k = 0; k < 4; k++) { const A = S[i], B = S[i + 1], j = (k + 1) % 4, nn = s => [s.u.clone().negate(), s.l, s.u, s.l.clone().negate()][k]; this.faccia([A.q[k], A.q[j], B.q[j], B.q[k]], tile, { ...o, n: [nn(A), nn(A), nn(B), nn(B)] }); }
    if (o.tappi !== false) for (const [s, v] of [[S[0], -1], [S[n - 1], 1]]) this.faccia(s.q, tile, { ...o, n: s.q.map(() => s.d.clone().multiplyScalar(v)) });
  }
  // foglio: griglia di punti g[riga][colonna], morbida; sp = spessore (0 = una faccia sola, verso "su")
  foglio(g, sp, tile, o = {}) {
    const R = g.length, C = g[0].length, P = g.map(r => r.map(p => V(...p))), a = (i, j) => P[Math.min(R - 1, Math.max(0, i))][Math.min(C - 1, Math.max(0, j))];
    const N = P.map((r, i) => r.map((_, j) => a(i, j + 1).clone().sub(a(i, j - 1)).cross(a(i + 1, j).clone().sub(a(i - 1, j))).normalize().multiplyScalar(o.verso || 1)));
    const uv = (i, j) => o.uvG ? o.uvG(i / (R - 1), j / (C - 1)) : [j / (C - 1), i / (R - 1)], giu = P.map((r, i) => r.map((p, j) => p.clone().addScaledVector(N[i][j], -sp)));
    const K = (i, j) => [[i, j], [i, j + 1], [i + 1, j + 1], [i + 1, j]];
    for (let i = 0; i < R - 1; i++) for (let j = 0; j < C - 1; j++) { const k = K(i, j), U = k.map(q => uv(...q));
      this.faccia(k.map(([x, y]) => P[x][y]), tile, { ...o, uv: U, n: k.map(([x, y]) => N[x][y]) }); if (sp) this.faccia(k.map(([x, y]) => giu[x][y]), tile, { ...o, uv: U, n: k.map(([x, y]) => N[x][y].clone().negate()) }); }
    if (!sp || o.senzaBordo) return;
    const giro = [...Array(C - 1).keys()].map(j => [0, j]).concat([...Array(R - 1).keys()].map(i => [i, C - 1]), [...Array(C - 1).keys()].map(j => [R - 1, C - 1 - j]), [...Array(R - 1).keys()].map(i => [R - 1 - i, 0]));
    const centro = P.flat().reduce((s, p) => s.add(p), V(0, 0, 0)).multiplyScalar(1 / (R * C));
    giro.forEach(([i, j], t) => { const [k, l] = giro[(t + 1) % giro.length], A = P[i][j], B = P[k][l], n = B.clone().sub(A).cross(N[i][j]).normalize(); if (n.dot(A.clone().sub(centro)) < 0) n.negate(); this.faccia([A, B, giu[k][l], giu[i][j]], tile, { ...o, n: [n, n, n, n], uv: [[0, 0], [0.2, 0], [0.2, 0.05], [0, 0.05]] }); });
  }
  // guscio: sezioni rettangolari con angoli tagliati, dal basso in alto [{w,d,y,z,t}] (t = taglio dell'angolo)
  guscio(sez, tile, o = {}) {
    const anello = s => { const W = s.w / 2, D = s.d / 2, t = s.t ?? 0.05, z = s.z || 0; return [[-W + t, D], [W - t, D], [W, D - t], [W, -D + t], [W - t, -D], [-W + t, -D], [-W, -D + t], [-W, D - t]].map(([x, q]) => V(x, s.y, q + z)); };
    const nr = [[0, 1], [0, 1], [1, 0], [1, 0], [0, -1], [0, -1], [-1, 0], [-1, 0]].map(([x, z]) => V(x, 0, z)), A = sez.map(anello), col = i => sez[i + 1].c || sez[i].c || o.c;
    for (let i = 0; i < sez.length - 1; i++) { const dr = (sez[i + 1].w - sez[i].w) / 2, dy = sez[i + 1].y - sez[i].y, l = Math.hypot(dr, dy) || 1; for (let k = 0; k < 8; k++) { const j = (k + 1) % 8, m = q => nr[q].clone().multiplyScalar(dy / l).add(V(0, -dr / l, 0)); this.faccia([A[i][k], A[i][j], A[i + 1][j], A[i + 1][k]], tile, { ...o, c: col(i), n: [m(k), m(j), m(j), m(k)] }); } }
    for (const [i, v] of [[0, -1], [sez.length - 1, 1]]) { if (v < 0 && !o.fondo) continue; const q = A[i], n = V(0, v, 0), c = sez[i].c || o.c; for (const t of [[0, 1, 2, 7], [7, 2, 3, 6], [6, 3, 4, 5]]) this.faccia(t.map(k => q[k]), tile, { ...o, c, n: t.map(() => n) }); }
  }
  // palla (icosaedro, liv 0 = 20 triangoli, 1 = 80), schiacciabile
  palla(r, tile, o = {}) {
    this.dentro(o.at, o.rot, () => {
      const g = new T.IcosahedronGeometry(1, o.liv ?? 0), p = g.attributes.position, s = o.scala || [1, 1, 1];
      for (let i = 0; i < p.count; i += 3) { const d = [0, 1, 2].map(k => V().fromBufferAttribute(p, i + k)); if (o.cupola && d[0].y + d[1].y + d[2].y < -1.9) continue; const q = d.map(v => V(v.x * r * s[0], v.y * r * s[1], v.z * r * s[2]));
        this.faccia(q, tile, { ...o, n: d.map(v => V(v.x / s[0], v.y / s[1], v.z / s[2]).normalize()), uv: d.map(v => [0.5 + v.x * 0.45, 0.5 - v.y * 0.45]) }); }
    });
  }
  // cartoncino per foglie, lampadine, scritte: centro, larghezza, altezza
  carta(c, w, h, rot, tile, mat, o = {}) {
    this.dentro(c, rot, () => { const q = [V(-w / 2, -h / 2, 0), V(w / 2, -h / 2, 0), V(w / 2, h / 2, 0), V(-w / 2, h / 2, 0)];
      this.faccia(q, tile, { mat, uv: o.uv || [[0, 1], [1, 1], [1, 0], [0, 0]], n: o.n && q.map(() => o.n.clone()), c: o.c }); });
  }
  triangoli() { return Object.values(this.parti).reduce((s, P) => s + P.p.length / 9, 0); }
  limiti() { const b = new T.Box3(); for (const P of Object.values(this.parti)) for (let i = 0; i < P.p.length; i += 3) b.expandByPoint(V(P.p[i], P.p[i + 1], P.p[i + 2])); return b; }
}

// ---------- GLB ----------
export async function documento(forme, materiali) {
  const d = new Document(), buf = d.createBuffer(), scena = d.createScene(), es = d.createExtension(KHRMaterialsEmissiveStrength), mm = {};
  const tx = async (nome, b, q) => d.createTexture(nome).setImage(await sharp(b).webp({ quality: q, alphaQuality: 90, effort: 5 }).toBuffer()).setMimeType('image/webp');
  for (const [k, m] of Object.entries(materiali)) {
    const x = d.createMaterial(m.nome || k).setRoughnessFactor(m.ruvido ?? 1).setMetallicFactor(m.metallo ?? 0); mm[k] = x;
    if (m.col) { const t = await tx(k + '_c', m.col, 84); x.setBaseColorTexture(t); if (m.emissivo) { x.setEmissiveTexture(t).setEmissiveFactor([1, 1, 1]).setExtension('KHR_materials_emissive_strength', es.createEmissiveStrength().setEmissiveStrength(m.emissivo)); } }
    if (m.nor) x.setNormalTexture(await tx(k + '_n', m.nor, 80));
    if (m.arm) { const t = await tx(k + '_a', m.arm, 80); x.setMetallicRoughnessTexture(t).setOcclusionTexture(t).setMetallicFactor(1); }
    if (m.colore) x.setBaseColorFactor(m.colore);
    if (m.alfa) x.setAlphaMode(m.alfa).setAlphaCutoff(0.4);
    if (m.doppio) x.setDoubleSided(true);
  }
  for (const [nome, f] of forme) {
    const mesh = d.createMesh(nome);
    for (const [k, P] of Object.entries(f.parti)) {
      const acc = (a, tipo, C = Float32Array) => d.createAccessor().setArray(new C(a)).setType(tipo).setBuffer(buf);
      const prim = d.createPrimitive().setAttribute('POSITION', acc(P.p, 'VEC3')).setAttribute('NORMAL', acc(P.n, 'VEC3')).setAttribute('TEXCOORD_0', acc(P.u, 'VEC2')).setMaterial(mm[k]);
      if (P.c.some(v => v < 0.999)) prim.setAttribute('COLOR_0', d.createAccessor().setArray(Uint8Array.from(P.c, v => Math.round(Math.min(1, v) * 255))).setType('VEC3').setNormalized(true).setBuffer(buf));
      mesh.addPrimitive(prim);
    }
    scena.addChild(d.createNode(nome).setMesh(mesh));
  }
  return d;
}
