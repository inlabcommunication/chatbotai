// Attrezzi delle facciate dei locali: atlante con parti luminose, cornici a giro, lettere a rilievo, vetrine e luce cotta nei colori dei vertici.
import * as T from 'three'; import sharp from 'sharp'; import { readFileSync } from 'node:fs'; import { Document } from '@gltf-transform/core'; import { KHRMaterialsUnlit, KHRMaterialsEmissiveStrength } from '@gltf-transform/extensions';
import opentype from 'three/examples/jsm/libs/opentype.module.js'; import { Forma, V, caso } from './arredo_base.mjs';
export { V, caso, T }; const PI = Math.PI, RIS = new URL('../../risorse/materiali/', import.meta.url).pathname, OFF = '/opt/lavoro/locali/', TEX = '/opt/lavoro/arredo/tex/';
const grezzo = (s, L) => s.resize(L, L, { fit: 'fill' }).removeAlpha().raw().toBuffer(), daRaw = (b, L) => sharp(b, { raw: { width: L, height: L, channels: 3 } });
const svgPng = (s, L, W = 100, H = 100) => sharp(Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${L}" height="${L}" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none">${s}</svg>`)).png().toBuffer();
async function tessera(d, L) {
  let c, n, a;
  if (d.mat || d.foto) { const f = k => d.mat ? sharp(`${RIS}${d.mat}_${k}.webp`) : sharp(`${TEX}${d.foto}_${{ c: 'diff', n: 'nor_gl', a: 'arm' }[k]}.jpg`); c = f('c'); if (d.gira) c = sharp(await c.rotate(90).png().toBuffer()); if (d.sat !== undefined || d.lum) c = sharp(await c.modulate({ saturation: d.sat ?? 1, brightness: d.lum ?? 1 }).png().toBuffer()); if (d.piatto) c = sharp(await c.linear(1 - d.piatto, (d.verso ?? 200) * d.piatto).png().toBuffer()); c = await grezzo(c, L); n = await grezzo(d.gira ? sharp(await f('n').rotate(90).png().toBuffer()) : f('n'), L); a = await grezzo(f('a'), L); if (d.gira) for (let i = 0; i < n.length; i += 3) { const x = n[i]; n[i] = n[i + 1]; n[i + 1] = 255 - x; } if (d.liscia) for (let i = 1; i < a.length; i += 3) a[i] *= d.liscia; if (d.ferro === 0) for (let i = 2; i < a.length; i += 3) a[i] = 0; }
  else { c = Buffer.alloc(L * L * 3); n = Buffer.alloc(L * L * 3); a = Buffer.alloc(L * L * 3); const k = [1, 3, 5].map(i => parseInt((d.colore || '#ffffff').slice(i, i + 2), 16)); for (let i = 0; i < L * L; i++) { const v = 1 - (d.grana ?? .03) * caso(); for (let q = 0; q < 3; q++) c[i * 3 + q] = k[q] * v; n[i * 3] = n[i * 3 + 1] = 128; n[i * 3 + 2] = 255; a[i * 3] = 255; a[i * 3 + 1] = (d.ruvido ?? .55) * 255; a[i * 3 + 2] = (d.metallo ?? 0) * 255; } }
  if (d.svg) c = await sharp(await daRaw(c, L).png().toBuffer()).composite([{ input: await svgPng(d.svg, L, d.W, d.H) }]).removeAlpha().raw().toBuffer();
  let e = null; if (d.emi) e = await sharp(await svgPng(d.emi, L, d.W, d.H)).flatten({ background: '#000' }).removeAlpha().raw().toBuffer();
  return [c, n, a, e];
}
export async function atlante(tess, lato = 1024) {
  const posti = {}, L4 = [[], [], [], []], libero = new Uint8Array((lato / 32) ** 2), N = lato / 32;
  for (const [nome, d] of Object.entries(tess).sort((a, b) => b[1].lato - a[1].lato)) {
    const L = d.lato, k = L / 32; let px = -1, py; cerca: for (let y = 0; y + k <= N; y += k) for (let x = 0; x + k <= N; x += k) { let ok = 1; for (let j = 0; j < k && ok; j++) for (let i = 0; i < k; i++) if (libero[(y + j) * N + x + i]) { ok = 0; break; } if (ok) { px = x; py = y; break cerca; } }
    if (px < 0) throw new Error('atlante pieno: ' + nome); for (let j = 0; j < k; j++) for (let i = 0; i < k; i++) libero[(py + j) * N + px + i] = 1; px *= 32; py *= 32;
    const b = L > 40 ? 5 : 4, I = L - 2 * b, t = await tessera(d, I), est = d.mat || d.foto ? 'repeat' : 'copy';
    for (let q = 0; q < 4; q++) if (t[q]) L4[q].push({ input: await daRaw(t[q], I).extend({ top: b, bottom: b, left: b, right: b, extendWith: est }).png().toBuffer(), left: px, top: py });
    posti[nome] = { u: (px + b) / lato, v: (py + b) / lato, s: I / lato, m: d.m || 1 };
  }
  const tela = async (sf, l, r) => { const b = await sharp({ create: { width: lato, height: lato, channels: 3, background: sf } }).composite(l).png().toBuffer(); return r < 1 ? sharp(b).resize(lato * r).png().toBuffer() : b; };
  return { posti, col: await tela('#777', L4[0], 1), nor: await tela('#8080ff', L4[1], .5), arm: await tela('#ff9000', L4[2], .5), emi: await tela('#000', L4[3], .5) };
}
const font = {}; export const carattere = n => font[n] ||= (b => opentype.parse(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)))(readFileSync(`${OFF}font/${n}.woff`));
/** scritta come tracciato svg: per le tessere */
export function svgTesto(t, n, h, cx, y, o = {}) { const f = carattere(n), sp = (o.sp || 0) * h, k = h / f.unitsPerEm; let w = 0; const gl = [...t].map(c => { const g = f.charToGlyph(c), x = w; w += g.advanceWidth * k + sp; return [g, x]; }); w -= sp; const x0 = cx - w * (o.al === 's' ? 0 : .5) * (o.stira || 1); return gl.map(([g, x]) => `<g transform="translate(${x0} 0) scale(${o.stira || 1} 1)"><path d="${g.getPath(x, y, h).toPathData(2)}" fill="${o.c || '#000'}"${o.x || ''}/></g>`).join(''); }
export class Locale extends Forma {
  constructor(posti, lod = 0) { super(posti, false); this.base = 'atlante'; this.lod = lod; this.lum = []; this._l = 0; }
  _tri(m, ...r) { super._tri(m, ...r); const P = this.parti[m]; if (!P) return; P.l ||= []; while (P.l.length < P.p.length / 9) P.l.push(this._l); }
  faccia(p, tile, o = {}) { this._l = o.lus || 0; super.faccia(p, tile, o.mat ? o : { ...o, mat: this.base }); }
  /** assicella: davanti smussato, niente retro (dietro:1 per farlo). Tutto in metri */
  asse(x0, x1, y0, y1, z0, z1, tile, o = {}) {
    const k = this.lod ? 0 : Math.min(o.k ?? .006, (x1 - x0) * .4, (y1 - y0) * .4, z1 - z0), A = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], B = [[x0 + k, y0 + k], [x1 - k, y0 + k], [x1 - k, y1 - k], [x0 + k, y1 - k]], N = [[0, -1], [1, 0], [0, 1], [-1, 0]], z = V(0, 0, 1);
    for (let i = 0; i < 4; i++) { if (o.senza?.includes('brts'[i])) continue; const j = (i + 1) % 4, n = V(...N[i], 0); this.faccia([V(...A[j], z0), V(...A[i], z0), V(...A[i], z1 - k), V(...A[j], z1 - k)].reverse(), tile, { ...o, n: [n, n, n, n] }); if (k) { const m = V(...N[i], 1).normalize(); this.faccia([V(...A[i], z1 - k), V(...A[j], z1 - k), V(...B[j], z1), V(...B[i], z1)], tile, { ...o, n: [m, m, m, m] }); } }
    this.faccia(B.map(q => V(...q, z1)), o.fronte || tile, { ...o, n: [z, z, z, z], uv: o.fronte ? [[0, 1], [1, 1], [1, 0], [0, 0]] : undefined }); if (o.dietro) this.faccia(A.map(q => V(...q, z0)), tile, { ...o, n: [1, 1, 1, 1].map(() => V(0, 0, -1)) });
  }
  /** parete a riquadri continui: origine, direzioni unitarie u e v, lunghezze; k riquadri per tessera */
  muro(o0, u, Lu, v, Lv, tile, o = {}) {
    const m = this.posti[tile].m, k = this.lod ? 1 : o.passi || 2, P = V(...o0), U = V(...u), W = V(...v), n = U.clone().cross(W); if (o.gira) n.negate(); const tagli = L => { const r = []; for (let i = 0; i * m / k < L - 1e-4; i++) r.push([i * m / k, Math.min(L, (i + 1) * m / k), (i % k) / k, 0]); r.forEach(q => q[3] = q[2] + (q[1] - q[0]) / m); return r; };
    for (const a of tagli(Lu)) for (const b of tagli(Lv)) { const p = (x, y) => P.clone().addScaledVector(U, x).addScaledVector(W, y); this.faccia([p(a[0], b[0]), p(a[1], b[0]), p(a[1], b[1]), p(a[0], b[1])], tile, { ...o, n: [n, n, n, n], uv: [[a[2], 1 - b[2]], [a[3], 1 - b[2]], [a[3], 1 - b[3]], [a[2], 1 - b[3]]] }); }
  }
  /** cornice a portale (sinistra, sopra, destra) attorno a un vano: profilo [[verso fuori, z],...] dall'interno all'esterno */
  portale(x0, x1, y0, y1, prof, tile, o = {}) {
    const S = prof.map(([a, z]) => [V(x0 - a, y0, z), V(x0 - a, y1 + a, z), V(x1 + a, y1 + a, z), V(x1 + a, y0, z)]), D = [[-1, 0], [0, 1], [1, 0]];
    for (let i = 0; i < prof.length - 1; i++) { const da = prof[i + 1][0] - prof[i][0], dz = prof[i + 1][1] - prof[i][1], l = Math.hypot(da, dz); if (!l) continue; for (let j = 0; j < 3; j++) { const n = V(D[j][0] * -dz / l, D[j][1] * -dz / l, da / l); if (n.z < 0 && Math.abs(da) > 1e-6 && da < 0) n.negate(); this.faccia([S[i][j], S[i][j + 1], S[i + 1][j + 1], S[i + 1][j]], tile, { ...o, n: [n, n, n, n], gira: j === 1 ? !o.gira : o.gira }); } }
  }
  /** cornice orizzontale: profilo [[z,y],...] dal basso in alto, con le due testate */
  fascia(x0, x1, prof, tile, o = {}) {
    for (let i = 0; i < prof.length - 1; i++) { const [z0, y0] = prof[i], [z1, y1] = prof[i + 1], l = Math.hypot(z1 - z0, y1 - y0), n = V(0, -(z1 - z0) / l, (y1 - y0) / l); this.faccia([V(x0, y0, z0), V(x1, y0, z0), V(x1, y1, z1), V(x0, y1, z1)], tile, { ...o, n: [n, n, n, n] }); }
    for (const [x, s] of [[x0, -1], [x1, 1]]) { const q = prof.map(([z, y]) => V(x, y, z)), n = V(s, 0, 0); for (let i = 1; i < q.length - 1; i++) this.faccia([q[0], q[i], q[i + 1]], tile, { ...o, n: [n, n, n] }); }
  }
  /** tornito, anche solo una parte del giro (angoli da +z): profilo [[r,y]] */
  giro(prof, seg, tile, o = {}) {
    const a0 = o.da ?? 0, a1 = o.a ?? PI * 2; if (this.lod) seg = Math.max(5, seg >> 1);
    this.dentro(o.at, o.rot, () => {
      const N = prof.slice(1).map((b, i) => { const a = prof[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[1] - a[1]) / l, -(b[0] - a[0]) / l]; }), mor = (i, j) => { const a = N[i], b = N[j]; if (!b || a[0] * b[0] + a[1] * b[1] < .6) return a; const l = Math.hypot(a[0] + b[0], a[1] + b[1]); return [(a[0] + b[0]) / l, (a[1] + b[1]) / l]; };
      for (let i = 0; i < N.length; i++) for (let s = 0; s < seg; s++) {
        const g = k => a0 + (a1 - a0) * k / seg, on = k => o.onda ? 1 + o.onda[0] * Math.cos(g(k) * o.onda[1]) : 1, p = (q, k) => V(Math.sin(g(k)) * q[0] * on(k), q[1], Math.cos(g(k)) * q[0] * on(k)), nn = (n, k) => V(Math.sin(g(k)) * n[0], n[1], Math.cos(g(k)) * n[0]).normalize(), A = prof[i], B = prof[i + 1], n0 = mor(i, i - 1), n1 = mor(i, i + 1), oo = { ...o, ...(o.colori ? { c: o.colori(i, s) } : {}) }, uv = [[s / seg, 1], [(s + 1) / seg, 1], [(s + 1) / seg, 0], [s / seg, 0]];
        if (B[0] < 1e-5) this.faccia([p(A, s), p(A, s + 1), p(B, s)], tile, { ...oo, n: [nn(n0, s), nn(n0, s + 1), nn(n1, s + .5)], uv: uv.slice(0, 3) }); else if (A[0] < 1e-5) this.faccia([p(A, s), p(B, s + 1), p(B, s)], tile, { ...oo, n: [nn(n0, s + .5), nn(n1, s + 1), nn(n1, s)], uv: [uv[0], uv[2], uv[3]] });
        else this.faccia([p(A, s), p(A, s + 1), p(B, s + 1), p(B, s)], tile, { ...oo, n: [nn(n0, s), nn(n0, s + 1), nn(n1, s + 1), nn(n1, s)], uv });
      }
    });
  }
  /** lettere a rilievo in materiale "scritta": centro x, base y, altezza maiuscole h. Torna la larghezza */
  lettere(t, nome, h, cx, y, z, sp, o = {}) {
    const f = carattere(nome), H = f.charToGlyph('H').getBoundingBox(), k = h / (H.y2 - H.y1), pass = (o.sp || 0) * h, c = o.c || '#ffffff', cf = o.cf || '#333333', seg = o.seg || 3; let w = 0; const gl = [...t].map((ch, i, a) => { const g = f.charToGlyph(ch), x = w; w += g.advanceWidth * k + pass; if (a[i + 1]) w += f.getKerningValue(g, f.charToGlyph(a[i + 1])) * k; return [g, x]; }); w -= pass; const x0 = o.al === 's' ? cx : cx - w / 2;
    for (const [g, x] of gl) {
      const sh = new T.ShapePath(); for (const q of g.path.commands) { const X = v => x0 + x + v * k, Y = v => y + v * k; if (q.type === 'M') sh.moveTo(X(q.x), Y(q.y)); else if (q.type === 'L') sh.lineTo(X(q.x), Y(q.y)); else if (q.type === 'Q') sh.quadraticCurveTo(X(q.x1), Y(q.y1), X(q.x), Y(q.y)); else if (q.type === 'C') sh.bezierCurveTo(X(q.x1), Y(q.y1), X(q.x2), Y(q.y2), X(q.x), Y(q.y)); }
      if (!sh.subPaths.length) continue; const area = Math.max(...sh.subPaths.map(p => Math.abs(T.ShapeUtils.area(p.getPoints(2))))), gr = sh.subPaths.find(p => Math.abs(T.ShapeUtils.area(p.getPoints(2))) === area);
      for (const s of sh.toShapes(T.ShapeUtils.area(gr.getPoints(2)) > 0)) {
        const pul = q => { const r = []; for (const p of q) { const u = r.at(-1); if (!u || u.distanceTo(p) > h * .004) r.push(p); } if (r.length > 1 && r[0].distanceTo(r.at(-1)) < h * .004) r.pop(); for (let g = 0; g < 3; g++) for (let i = 0; i < r.length && r.length > 4; i++) { const a = r[(i + r.length - 1) % r.length], b = r[(i + 1) % r.length], p = r[i], L = a.distanceTo(b) || 1; if (Math.abs((b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x)) / L < h * (h < .1 ? .03 : .011)) r.splice(i, 1); } return r; }, E = s.extractPoints(seg), C = pul(E.shape), Hh = E.holes.map(pul).filter(q => q.length > 2); if (C.length < 3) continue; if (T.ShapeUtils.isClockWise(C)) C.reverse(); Hh.forEach(q => { if (!T.ShapeUtils.isClockWise(q)) q.reverse(); }); const tutti = [...C, ...Hh.flat()], n = V(0, 0, 1);
        for (const t3 of T.ShapeUtils.triangulateShape(C, Hh)) this.faccia(t3.map(i => V(tutti[i].x, tutti[i].y, z + sp)), this.posti['acc' + c] ? 'acc' + c : 'acceso', { c: this.posti['acc' + c] ? undefined : c, mat: o.mat || 'scritta', n: [n, n, n], uv: [[.4, .4], [.6, .4], [.5, .6]] });
        if (!this.lod && h > .1) for (const a of [C, ...Hh]) for (let i = 0; i < a.length; i++) { const p = a[i], q = a[(i + 1) % a.length], m = V(q.y - p.y, p.x - q.x, 0).normalize(); this.faccia([V(p.x, p.y, z), V(q.x, q.y, z), V(q.x, q.y, z + sp), V(p.x, p.y, z + sp)], 'liscio', { c: cf, mat: 'atlante', n: [m, m, m, m] }); }
      }
    } return w;
  }
  vetro(x0, x1, y0, y1, z, o = {}) { const n = V(0, 0, 1); this.faccia([V(x0, y0, z), V(x1, y0, z), V(x1, y1, z), V(x0, y1, z)], null, { mat: 'vetrob', n: [n, n, n, n], uv: [[0, 0], [1, 0], [1, 1], [0, 1]], ...o }); }
  /** vetrata a campi con telaio vero */
  vetrata(x0, x1, y0, y1, z, campi, o = {}) {
    const s = o.s ?? .045, p = o.p ?? .06, tl = o.tile || 'liscio', q = { c: o.c, lus: 0, k: .005, gira: true }, w = (x1 - x0) / campi;
    this.asse(x0, x1, y0, y0 + s * (o.zocco || 1), z - p / 2, z + p / 2, tl, { ...q, gira: false }); this.asse(x0, x1, y1 - s, y1, z - p / 2, z + p / 2, tl, { ...q, gira: false }); for (let i = 0; i <= campi; i++) { const x = x0 + w * i, a = i === 0 ? x : x - s / 2, b = i === campi ? x : x + s / 2; this.asse(a, b === x0 ? b + s : b + (i === 0 ? s / 2 : 0), y0, y1, z - p / 2, z + p / 2 + .002, tl, { ...q, senza: 'bt' }); }
    if (o.trav) this.asse(x0, x1, o.trav - s / 2, o.trav + s / 2, z - p / 2, z + p / 2, tl, { ...q, gira: false }); for (let i = 0; i < campi; i++) this.vetro(x0 + w * i, x0 + w * (i + 1), y0, y1, z - .01);
  }
  /** porta a vetro con maniglione verticale e battiscopa */
  porta(xc, w, h, z, o = {}) {
    const s = o.s ?? .075, tl = o.tile || 'liscio', q = { c: o.c, k: .006 }, x0 = xc - w / 2, x1 = xc + w / 2, y = o.y ?? .02;
    for (const [a, b] of [[x0 + .008, x0 + s], [x1 - s, x1 - .008]]) this.asse(a, b, y, h, z - .02, z + .03, tl, { ...q, gira: true }); this.asse(x0 + s, x1 - s, y, y + (o.zocco ?? .22), z - .02, z + .028, tl, q); this.asse(x0 + s, x1 - s, h - s, h, z - .02, z + .028, tl, q); this.vetro(x0 + s, x1 - s, y + (o.zocco ?? .22), h - s, z);
    const m = x0 + (o.sx ? s / 2 : w - s / 2), hz = z + .085; if (!this.lod) { this.tubo([[m, y + .75, hz], [m, y + 1.45, hz]], .016, 8, null, { mat: 'metallo', c: o.cm || '#d8b56a' }); for (const yy of [.85, 1.35]) this.tubo([[m, y + yy, z + .02], [m, y + yy, hz]], .009, 5, null, { mat: 'metallo', c: o.cm || '#d8b56a', tappi: false }); this.giro([[.0, .012], [.022, .012], [.024, 0]].reverse(), 10, null, { at: [m, y + .62, z + .03], rot: [PI / 2, 0, 0], mat: 'metallo', c: o.cm || '#d8b56a' }); }
  }
  stanza(x0, x1, y0, y1, z0, z1, t, passi = 3) { // t: {muro, lato, pav, soffitto:[tessera,colore]}
    const b = this.base; this.base = 'interno'; const g = (o, u, L, v, H, [tl, c, p]) => this.muro(o, u, L, v, H, tl, { c, passi: p || passi });
    if (t.muro) g([x0, y0, z0], [1, 0, 0], x1 - x0, [0, 1, 0], y1 - y0, t.muro); g([x0, y0, z1], [0, 0, -1], z1 - z0, [0, 1, 0], y1 - y0, t.lato || t.muro); g([x1, y0, z0], [0, 0, 1], z1 - z0, [0, 1, 0], y1 - y0, t.lato || t.muro); if (t.pav) g([x0, y0, z1], [1, 0, 0], x1 - x0, [0, 0, -1], z1 - z0, t.pav); g([x0, y1, z0], [1, 0, 0], x1 - x0, [0, 0, 1], z1 - z0, t.soffitto); this.base = b;
  }
  faretto(x, y, z, i = 1, c = [1, .86, .66], o = {}) { this.giro([[.034, 0], [.045, -.004], [.05, 0]], 10, 'liscio', { at: [x, y, z], mat: 'interno', c: '#cfcac0', lus: 'cromo' }); const n = V(0, -1, 0), g = []; for (let k = 0; k < 8; k++) g.push(V(x + .036 * Math.sin(k * PI / 4), y - .002, z + .036 * Math.cos(k * PI / 4))); for (let k = 1; k < 7; k++) this.faccia([g[0], g[k], g[k + 1]], 'liscio', { mat: 'interno', lus: 'em', n: [n, n, n] }); this.lum.push({ p: [x, y - .06, z], i, c, d: o.d || [0, -1, 0], cono: o.cono ?? .55 }); }
  cespo(c, rx, ry, rz, n, tipo, lato) { const [u, v] = { verde: [0, 0], fiori: [.5, 0] }[tipo]; if (this.lod) { n = 3; lato *= 1.6; } for (let i = 0; i < n; i++) { const a = i * 2.4 + caso(-.3, .3), h = -.7 + 1.7 * (i + .5) / n, r = Math.sqrt(Math.max(.05, 1 - h * h * .8)) * caso(.4, .9), d = V(Math.sin(a) * r, h, Math.cos(a) * r), l = lato * caso(.8, 1.15), t = tipo !== 'fiori' && i % 1 === 0 ? [0, 0] : [u, v]; this.carta([c[0] + d.x * rx, c[1] + d.y * ry, c[2] + d.z * rz], l, l, [caso(-.7, .1), a, caso(-.6, .6)], null, 'foglie', { uv: [[t[0] + .004, .99], [t[0] + .496, .99], [t[0] + .496, .01], [t[0] + .004, .01]], c: ['#ffffff', '#c8d0b0', '#9fb088'][i % 3], n: d.clone().add(V(0, .8, .3)).normalize() }); } }
}
// ---------- luce cotta ----------
function albero(tri) { // tri: Float32Array 9 per triangolo
  const n = tri.length / 9, id = Array.from({ length: n }, (_, i) => i), c = i => [0, 1, 2].map(k => (tri[i * 9 + k] + tri[i * 9 + 3 + k] + tri[i * 9 + 6 + k]) / 3), cen = id.map(c);
  const fai = l => { const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9]; for (const i of l) for (let v = 0; v < 9; v++) { const k = v % 3, x = tri[i * 9 + v]; if (x < mn[k]) mn[k] = x; if (x > mx[k]) mx[k] = x; } if (l.length <= 6) return { mn, mx, l }; const d = [0, 1, 2].map(k => mx[k] - mn[k]), a = d.indexOf(Math.max(...d)); l.sort((p, q) => cen[p][a] - cen[q][a]); const m = l.length >> 1; return { mn, mx, a: fai(l.slice(0, m)), b: fai(l.slice(m)) }; }, R = fai(id), pila = [];
  return (o, d, max) => { let best = max; pila.length = 0; pila.push(R); const inv = d.map(v => 1 / (v || 1e-9)); while (pila.length) { const q = pila.pop(); let t0 = 0, t1 = best; for (let k = 0; k < 3; k++) { let a = (q.mn[k] - o[k]) * inv[k], b = (q.mx[k] - o[k]) * inv[k]; if (a > b) [a, b] = [b, a]; if (a > t0) t0 = a; if (b < t1) t1 = b; } if (t0 > t1) continue; if (!q.l) { pila.push(q.a, q.b); continue; }
    for (const i of q.l) { const j = i * 9, ax = tri[j], ay = tri[j + 1], az = tri[j + 2], e1x = tri[j + 3] - ax, e1y = tri[j + 4] - ay, e1z = tri[j + 5] - az, e2x = tri[j + 6] - ax, e2y = tri[j + 7] - ay, e2z = tri[j + 8] - az, px = d[1] * e2z - d[2] * e2y, py = d[2] * e2x - d[0] * e2z, pz = d[0] * e2y - d[1] * e2x, det = e1x * px + e1y * py + e1z * pz; if (Math.abs(det) < 1e-12) continue; const iv = 1 / det, tx = o[0] - ax, ty = o[1] - ay, tz = o[2] - az, u = (tx * px + ty * py + tz * pz) * iv; if (u < 0 || u > 1) continue; const qx = ty * e1z - tz * e1y, qy = tz * e1x - tx * e1z, qz = tx * e1y - ty * e1x, v = (d[0] * qx + d[1] * qy + d[2] * qz) * iv; if (v < 0 || u + v > 1) continue; const t = (e2x * qx + e2y * qy + e2z * qz) * iv; if (t > 1e-4 && t < best) best = t; } } return best; };
}
const DIR = Array.from({ length: 24 }, (_, i) => { const r = Math.sqrt((i + .5) / 24), a = i * 2.39996; return [r * Math.cos(a), r * Math.sin(a), Math.sqrt(1 - r * r)]; });
export function cuoci(f, amb = [.2, .19, .18], suoloY = null, lum = f.lum) {
  const tri = []; for (const [m, P] of Object.entries(f.parti)) { if (['vetrob', 'foglie', 'luce'].includes(m)) continue; for (let i = 0; i < P.l.length; i++) if (P.l[i] !== 'em') for (let k = 0; k < 9; k++) tri.push(P.p[i * 9 + k]); }
  if (suoloY !== null) tri.push(-40, suoloY, -.0, 40, suoloY, -.0, 40, suoloY, 40, -40, suoloY, 0, 40, suoloY, 40, -40, suoloY, 40); const raggio = albero(new Float32Array(tri)), occhio = [0, 1.6, 4], mem = new Map();
  for (const [m, P] of Object.entries(f.parti)) { if (['vetrob', 'luce', 'foglie', 'metallo'].includes(m)) continue;
    for (let t = 0; t < P.l.length; t++) { const lus = P.l[t]; if (lus === 'em') continue; const c = [0, 1, 2].map(k => (P.p[t * 9 + k] + P.p[t * 9 + 3 + k] + P.p[t * 9 + 6 + k]) / 3);
      for (let v = 0; v < 3; v++) { const j = t * 9 + v * 3, p = [0, 1, 2].map(k => P.p[j + k]), n = [0, 1, 2].map(k => P.n[j + k]), ch = m + lus + p.map(x => Math.round(x * 300)) + n.map(x => Math.round(x * 6)); let L = mem.get(ch);
        if (!L) { const o = p.map((x, k) => x + (c[k] - x) * .06 + n[k] * .006), u = Math.abs(n[1]) < .9 ? [0, 1, 0] : [1, 0, 0], a = [u[1] * n[2] - u[2] * n[1], u[2] * n[0] - u[0] * n[2], u[0] * n[1] - u[1] * n[0]], la = Math.hypot(...a); a.forEach((x, k) => a[k] = x / la); const b = [n[1] * a[2] - n[2] * a[1], n[2] * a[0] - n[0] * a[2], n[0] * a[1] - n[1] * a[0]]; let ao = 0; const R = m === 'interno' ? .9 : 1.6; for (const [x, y, z] of DIR) { const h = raggio(o, [0, 1, 2].map(k => a[k] * x + b[k] * y + n[k] * z), R); ao += Math.sqrt(h / R); } ao /= DIR.length;
          if (m !== 'interno') { const q = .32 + .68 * ao ** 1.2; L = [q, q, q]; } else {
            L = amb.map(x => x * ao); const vi = occhio.map((x, k) => (k ? x : p[0] * .55) - p[k]), lv = Math.hypot(...vi); vi.forEach((x, k) => vi[k] = x / lv); let sp = [0, 0, 0];
            for (const l of lum) { const d = l.p.map((x, k) => x - o[k]), r = Math.hypot(...d), e = d.map(x => x / r), nl = e[0] * n[0] + e[1] * n[1] + e[2] * n[2]; if (nl <= 0 && !lus) continue; let k = l.i / (r * r + .12); if (l.d) { const cs = -(e[0] * l.d[0] + e[1] * l.d[1] + e[2] * l.d[2]) / Math.hypot(...l.d); k *= T.MathUtils.smoothstep(cs, l.cono - .25, l.cono + .3); } if (k < .003) continue; if (raggio(o, e, r - .02) < r - .021) k *= .06; const hh = e.map((x, q) => x + vi[q]), lh = Math.hypot(...hh), nh = Math.max(0, (hh[0] * n[0] + hh[1] * n[1] + hh[2] * n[2]) / lh); for (let q = 0; q < 3; q++) { L[q] += k * Math.max(0, nl) * l.c[q]; if (lus) sp[q] += k * l.c[q] * nh ** (lus === 'lucido' ? 30 : 14); } }
            if (lus === 'oro' || lus === 'cromo') { const nv = 2 * (n[0] * vi[0] + n[1] * vi[1] + n[2] * vi[2]), r = n.map((x, k) => nv * x - vi[k]), s = T.MathUtils.smoothstep, amb1 = .14 + .7 * s(r[1], .25, .8) + .45 * s(r[2], .5, 1) + .55 * Math.max(0, Math.sin(r[0] * 7 + r[1] * 5)) ** 3; L = L.map((x, k) => (.25 * x + amb1 * (.35 + .65 * ao)) + 1.2 * sp[k]); } else if (lus === 'vetro') L = L.map((x, k) => .55 * x + .16 + 1.6 * sp[k]); else if (lus) L = L.map((x, k) => x + .5 * sp[k]);
            L = L.map(x => x / (1 + .22 * x)); } mem.set(ch, L); }
        for (let k = 0; k < 3; k++) P.c[j + k] *= L[k]; } } }
}
/** toglie i triangoli che da fuori, attraverso la vetrina, non si vedono mai (dietro agli altri o voltati) */
export function sfoltisci(f, sagoma, tieni = ['vetrob', 'foglie', 'luce', 'metallo']) {
  const tri = []; for (const [m, P] of Object.entries(f.parti)) if (!['vetrob', 'foglie', 'luce'].includes(m)) { for (const v of P.p) tri.push(v); } for (const [x0, x1, y0, y1] of sagoma || []) tri.push(x0, y0, -.02, x1, y0, -.02, x1, y1, -.02, x0, y0, -.02, x1, y1, -.02, x0, y1, -.02);
  const raggio = albero(new Float32Array(tri)), OC = []; for (const x of [-5, -2.6, -1.3, 0, 1.3, 2.6, 5]) for (const [y, z] of [[1.6, 3.5], [1.7, .7], [.7, 2], [3, 5], [2.6, 1.4], [.3, .8]]) OC.push([x, y, z]); let via = 0;
  for (const [m, P] of Object.entries(f.parti)) { if (tieni.includes(m)) continue; const o = { p: [], n: [], u: [], c: [], l: [] };
    for (let t = 0; t < P.l.length; t++) { const i = t * 9, a = [0, 1, 2].map(k => [P.p[i + k * 3], P.p[i + k * 3 + 1], P.p[i + k * 3 + 2]]), e1 = a[1].map((v, k) => v - a[0][k]), e2 = a[2].map((v, k) => v - a[0][k]), n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]], ln = Math.hypot(...n) || 1, c = [0, 1, 2].map(k => (a[0][k] + a[1][k] + a[2][k]) / 3); let v = 0;
      const lm = Math.max(Math.hypot(...e1), Math.hypot(...e2)), g = Math.min(7, Math.ceil(lm / .12)), PT = [c, ...a.map(p => p.map((x, k) => x + (c[k] - x) * .2))]; if (g > 1) for (let i = 0; i <= g; i++) for (let j = 0; j <= g - i; j++) { const u = (i + .15) / (g + .5), w = (j + .15) / (g + .5); PT.push(a[0].map((x, k) => x + e1[k] * u + e2[k] * w)); } cerca: for (const q of PT) { const s = q.map((x, k) => x + n[k] / ln * .002); for (const O of OC) { const d = O.map((x, k) => x - s[k]); if (d[0] * n[0] + d[1] * n[1] + d[2] * n[2] <= 0) continue; const r = Math.hypot(...d), e = d.map(x => x / r); if (raggio(s, e, r) >= r - .001) { v = 1; break cerca; } } }
      if (!v) { via++; continue; } for (const [k, w] of [['p', 9], ['n', 9], ['c', 9], ['u', 6]]) for (let j = 0; j < w; j++) o[k].push(P[k][t * w + j]); o.l.push(P.l[t]); } Object.assign(P, o); }
  return via;
}
// ---------- GLB ----------
const DEF0 = { atlante: { col: 1, nor: 1, arm: 1 }, interno: { col: 1, unlit: 1 }, scritta: { col: 1, emi: 1, ru: .45 }, metallo: { ru: .24, me: 1 }, luce: { cc: [1, .9, .72, 1], ru: .4 }, vetrob: { cc: [.86, .93, .95, .13], ru: .03, me: 1, alfa: 'BLEND' }, stoffa: { col: 1, ru: .95, doppio: 1 }, foglie: { fo: 1, ru: .8, alfa: 'MASK', doppio: 1 }, lontano: { im: 1, unlit: 1 } };
export async function documento(forme, A, o = {}) {
  const DEF = { ...DEF0, ...(o.def || {}) };
  const d = new Document(), buf = d.createBuffer(), sc = d.createScene(), un = d.createExtension(KHRMaterialsUnlit), es = d.createExtension(KHRMaterialsEmissiveStrength), tx = {}, mm = {}, tex = (k, b) => tx[k] ||= d.createTexture(k).setImage(b).setMimeType('image/png');
  const foglie = await sharp(OFF + 'tex/foglie.webp').extract({ left: 0, top: 0, width: 1024, height: 512 }).resize(512, 256).png().toBuffer();
  const mat = k => { if (mm[k]) return mm[k]; const D = DEF[k], x = mm[k] = d.createMaterial(k).setRoughnessFactor(D.ru ?? 1).setMetallicFactor(D.me ?? 0); if (D.col) x.setBaseColorTexture(tex('col', A.col)); if (D.nor) x.setNormalTexture(tex('nor', A.nor)); if (D.arm) x.setMetallicRoughnessTexture(tex('arm', A.arm)).setMetallicFactor(1); if (D.emi) x.setEmissiveTexture(tex('emi', A.emi)).setEmissiveFactor([1, 1, 1]).setExtension('KHR_materials_emissive_strength', es.createEmissiveStrength().setEmissiveStrength(o.forza ?? 1.2)); if (D.fo) x.setBaseColorTexture(tex('foglie', foglie)); if (D.im) x.setBaseColorTexture(tex('lontano', o.lontano)); if (D.cc) x.setBaseColorFactor(D.cc.length === 4 ? D.cc : [...D.cc, 1]); if (D.alfa) x.setAlphaMode(D.alfa); if (D.alfa === 'MASK') x.setAlphaCutoff(.42); if (D.doppio) x.setDoubleSided(true); if (D.unlit) x.setExtension('KHR_materials_unlit', un.createUnlit()); return x; };
  const mesh = (nome, f) => { const m = d.createMesh(nome); for (const [k, P] of Object.entries(f.parti)) { const acc = (a, t) => d.createAccessor().setArray(new Float32Array(a)).setType(t).setBuffer(buf), pr = d.createPrimitive().setAttribute('POSITION', acc(P.p, 'VEC3')).setAttribute('NORMAL', acc(P.n, 'VEC3')).setMaterial(mat(k)); if (!['metallo', 'luce', 'vetrob'].includes(k)) pr.setAttribute('TEXCOORD_0', acc(P.u, 'VEC2')); if (!['luce', 'vetrob', 'lontano'].includes(k) && !DEF[k].piano) pr.setAttribute('COLOR_0', d.createAccessor().setArray(Uint8Array.from(P.c, v => Math.round(Math.min(1, v) * 255))).setType('VEC3').setNormalized(true).setBuffer(buf)); m.addPrimitive(pr); } return d.createNode(nome).setMesh(m); };
  const tri = {}; for (const [nome, f, padre] of forme) { const n = mesh(nome, f); tri[nome] = f.triangoli(); if (padre) sc.listChildren().find(c => c.getName() === padre).addChild(n); else sc.addChild(n); } return [d, tri];
}
