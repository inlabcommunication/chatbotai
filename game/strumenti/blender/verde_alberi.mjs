// Genera risorse/verde/alberi.json (lod0, lod1, lontano) con rami e ciuffi di foglie. Prima: verde_foglie.py (atlanti).
// Uso: node strumenti/blender/verde_alberi.mjs   (vertice: COLOR_0 R = vento, G = occlusione, B = 1)
import { Document } from '@gltf-transform/core';
import { io, impacca } from '../impacca.mjs';
import { build } from 'esbuild'; import { apri, servi } from '../browser.mjs';
import { writeFileSync, readFileSync, mkdirSync, statSync } from 'node:fs'; import { execFileSync } from 'node:child_process';
const G = '/home/user/chatbotai/game', W = '/opt/lavoro/verde/atlas', PY = '/tmp/claude-0/s/284494415429/scratchpad/ov/bin/python';

/* ---------- vettori ---------- */
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]], sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cr = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const len = a => Math.hypot(...a), nor = a => mul(a, 1 / (len(a) || 1)), lerp = (a, b, t) => add(mul(a, 1 - t), mul(b, t)), UP = [0, 1, 0], TAU = Math.PI * 2;
const caso = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const tra = (r, a, b) => a + r() * (b - a), dirCaso = r => { const z = r() * 2 - 1, a = r() * TAU, q = Math.sqrt(1 - z * z); return [q * Math.cos(a), z, q * Math.sin(a)]; };

/* ---------- riquadri dell'atlante (pixel) ---------- */
const R = { ulivo: [0, 0, 512, 512], leccio: [512, 0, 512, 512], pino: [1024, 0, 512, 512], cipresso: [1536, 0, 512, 512], oleandro: [0, 512, 512, 512], agrume: [512, 512, 512, 512], bouga: [1024, 512, 512, 512], vite: [1536, 512, 512, 512],
  cespuglio: [0, 1024, 512, 512], siepe: [512, 1024, 512, 512], palma: [1024, 1024, 1024, 256], erba: [1024, 1280, 256, 256], erbaAlta: [1280, 1280, 256, 256], canna: [1536, 1280, 256, 256], pala: [1808, 1328, 224, 160], arancio: [1800, 1288, 32, 32], viola: [1992, 1288, 32, 32], giallo: [1800, 1480, 32, 32] };
const cella = i => [(i % 8) * 256, 1536 + Math.floor(i / 8) * 256, 256, 256];
const uvr = (r, u, v) => [(r[0] + 1.5 + u * (r[2] - 3)) / 2048, (r[1] + 1.5 + v * (r[3] - 3)) / 2048];

/* ---------- costruttore ---------- */
class Maglia {
  constructor() { this.m = { tronco: { p: [], n: [], t: [], c: [], i: [] }, foglie: { p: [], n: [], t: [], c: [], i: [] }, piatte: { p: [], n: [], t: [], c: [], i: [] } }; }
  v(m, p, n, t, vento, ao) { const a = this.m[m]; a.p.push(...p); a.n.push(...n); a.t.push(...t); a.c.push(Math.round(Math.max(0, Math.min(1, vento)) * 255), Math.round(Math.max(0, Math.min(1, ao)) * 255), 255); return a.p.length / 3 - 1; }
  tri(m, a, b, c) { this.m[m].i.push(a, b, c); }
  quad(m, a, b, c, d) { this.tri(m, a, b, c); this.tri(m, a, c, d); }
  get triangoli() { return (this.m.tronco.i.length + this.m.foglie.i.length + this.m.piatte.i.length) / 3; }
  /** tubo lungo i punti; corteccia = colonna 0..3; costole = rilievi per i tronchi contorti */
  tubo(punti, raggi, lati, corteccia = 0, { vento = [0, 0], ao = [1, 1], costole = 0, giro = 0, seme = 1, punta = true, tile = 1.0 } = {}) {
    const r = caso(seme), fasi = [r() * TAU, r() * TAU, r() * TAU]; let s = 0, prima = null, x = null;
    for (let k = 0; k < punti.length; k++) {
      const t = k / (punti.length - 1), d = nor(sub(punti[Math.min(k + 1, punti.length - 1)], punti[Math.max(k - 1, 0)]));
      if (!x) x = nor(cr(d, Math.abs(d[2]) < .9 ? [0, 0, 1] : [1, 0, 0])); x = nor(sub(x, mul(d, dot(x, d)))); const y = cr(d, x);
      if (k) s += len(sub(punti[k], punti[k - 1]));
      const anello = [];
      for (let j = 0; j <= lati; j++) {
        const a = j / lati * TAU, tw = giro * t, q = 1 + costole * (.6 * Math.sin(3 * (a + tw) + fasi[0]) + .45 * Math.sin(5 * (a + tw * 1.4) + fasi[1] + s * 2.3) + .3 * Math.sin(2 * a + s * 5 + fasi[2]));
        const n = add(mul(x, Math.cos(a)), mul(y, Math.sin(a))), aoc = ao[0] + (ao[1] - ao[0]) * t;
        anello.push(this.v('tronco', add(punti[k], mul(n, raggi[k] * q)), n, [(corteccia + j / lati) * .25, s / tile * .25], vento[0] + (vento[1] - vento[0]) * t, aoc * (costole ? Math.min(1, .72 + .28 * q * q) : 1)));
      }
      if (prima) for (let j = 0; j < lati; j++) this.quad('tronco', prima[j], prima[j + 1], anello[j + 1], anello[j]);
      prima = anello;
    }
    if (punta && raggi.at(-1) > .02) { const d = nor(sub(punti.at(-1), punti.at(-2))), c = this.v('tronco', add(punti.at(-1), mul(d, raggi.at(-1))), d, [(corteccia + .5) * .25, s / tile * .25], vento[1], ao[1]); for (let j = 0; j < lati; j++) this.tri('tronco', prima[j], prima[j + 1], c); }
  }
  /** cartoncino di foglie: centro, assi mezzi (destra, su), riquadro; normale(p) gonfiata */
  carta(c, dx, su, riq, normale, vento, ao, fuori, mat = 'foglie') {
    const f = cr(dx, su), gira = fuori && dot(f, fuori) < 0, X = gira ? mul(dx, -1) : dx;
    const q = [[-1, -1, 0, 1], [1, -1, 1, 1], [1, 1, 1, 0], [-1, 1, 0, 0]].map(([a, b, u, v]) => { const p = add(c, add(mul(X, a), mul(su, b))); return this.v(mat, p, normale(p), uvr(riq, u, v), vento, ao(p)); });
    this.quad(mat, ...q); if (mat === 'piatte') this.quad(mat, q[3], q[2], q[1], q[0]);
  }
  /** striscia piegata (fronde, canne, erba): punti della spina, lato, mezze larghezze */
  striscia(punti, lato, larghe, riq, { piega = 0, lungo = 'u', vento = [0, 1], ao = [1, 1], su = UP, piatte = false } = {}) {
    let prima = null; const n = punti.length - 1;
    punti.forEach((p, k) => {
      const t = k / n, L = typeof lato === 'function' ? lato(k) : lato, d = nor(sub(punti[Math.min(k + 1, n)], punti[Math.max(0, k - 1)])); let nn = nor(cr(L, d)); if (dot(nn, su) < 0) nn = mul(nn, -1);
      const alz = mul(nn, piega * larghe[k]), v = vento[0] + (vento[1] - vento[0]) * t, o = ao[0] + (ao[1] - ao[0]) * t, nm = piatte ? nor(add(mul(su, .35), UP)) : nor(add(mul(nn, .6), su)), mat = piatte ? 'piatte' : 'foglie';
      const col = piega ? [-1, 0, 1] : [-1, 1], riga = col.map(s => { const q = add(p, add(mul(L, s * larghe[k]), s ? alz : [0, 0, 0])), w = (s + 1) / 2; return this.v(mat, q, nm, uvr(riq, lungo === 'u' ? t : w, lungo === 'u' ? w : 1 - t), v, o); });
      if (prima) for (let j = 0; j < riga.length - 1; j++) { this.quad(mat, prima[j], prima[j + 1], riga[j + 1], riga[j]); if (piatte) this.quad(mat, riga[j], riga[j + 1], prima[j + 1], prima[j]); }
      prima = riga;
    });
  }
  /** pallina (frutti, grappoli) con il colore di un campione dell'atlante */
  pallina(c, r, riq, vento, ao = 1, sy = 1, tonda = false) {
    let P = [[0, 1, 0], [0, -1, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1]], F = [[0, 4, 2], [0, 2, 5], [0, 5, 3], [0, 3, 4], [1, 2, 4], [1, 5, 2], [1, 3, 5], [1, 4, 3]];
    if (tonda) { const t = 1.618; P = [[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]].map(nor); F = [[0,11,5],[0,5,1],[0,1,7],[0,7,10],[0,10,11],[1,5,9],[5,11,4],[11,10,2],[10,7,6],[7,1,8],[3,9,4],[3,4,2],[3,2,6],[3,6,8],[3,8,9],[4,9,5],[2,4,11],[6,2,10],[8,6,7],[9,8,1]]; }
    const id = P.map((p, i) => this.v('foglie', add(c, [p[0] * r, p[1] * r * sy, p[2] * r]), p, uvr(riq, .25 + .5 * (i % 2), .25 + .5 * ((i >> 1) % 2)), vento, ao * (p[1] < -.5 ? .7 : 1)));
    for (const f of F) this.tri('foglie', id[f[0]], id[f[1]], id[f[2]]);
  }
  /** pala di fico d'india: disco bombato ovale */
  pala(base, su, faccia, h, w, sp, giri, lati, vento) {
    const x = nor(cr(su, faccia)), z = nor(cr(x, su)), c = add(base, mul(su, h / 2)), R0 = R.pala;
    for (const s of [1, -1]) {
      let prima = null;
      for (let k = 0; k <= giri; k++) {
        const f = k / giri, riga = [];
        for (let j = 0; j <= lati; j++) {
          const a = j / lati * TAU, cx = Math.sin(a) * f, cy = -Math.cos(a) * f, stretta = 1 - .22 * Math.max(0, -cy);
          const p = add(c, add(add(mul(x, cx * w / 2 * stretta), mul(su, cy * h / 2)), mul(z, s * sp / 2 * Math.sqrt(Math.max(0, 1 - f * f * .92)))));
          const n = nor(add(mul(z, s * (1.05 - f)), add(mul(x, cx), mul(su, cy))));
          riga.push(this.v('foglie', p, n, uvr(R0, .5 + cx * .48, .5 - cy * .48), vento, .65 + .35 * Math.min(1, (cy + 1) * .8)));
        }
        if (prima) for (let j = 0; j < lati; j++) { const q = [prima[j], riga[j], riga[j + 1], prima[j + 1]]; if (s < 0) q.reverse(); if (k === 1) this.tri('foglie', ...(s < 0 ? [q[1], q[2], q[0]] : [q[0], q[1], q[2]])); else this.quad('foglie', ...q); }
        prima = riga;
      }
    }
  }
}
/** punti di un ramo da a a b, con curvatura e nodi */
function ramo(a, b, n, r, storto, alza = .15) {
  const L = len(sub(b, a)), pts = [];
  const m1 = dirCaso(r), m2 = dirCaso(r);
  for (let k = 0; k <= n; k++) { const t = k / n, q = Math.sin(t * Math.PI); pts.push(add(lerp(a, b, t), add(add(mul(m1, q * storto * L), mul(m2, Math.sin(t * TAU) * storto * L * .5)), [0, q * alza * L, 0]))); }
  return pts;
}
const assottiglia = (n, a, b) => Array.from({ length: n + 1 }, (_, k) => a + (b - a) * Math.pow(k / n, .8));

/** foglie sparse nei mucchi della chioma. mucchi: [centro, raggi[3], quante] */
function chioma(M, lod, r, mucchi, riq, lato, centro, H, { k1 = 6, ingr = 2.2, verso = 0, appesi = .0, ombra = .48 } = {}) {
  const tutte = [];
  for (const [c, rg, n] of mucchi) for (let i = 0; i < n; i++) {
    const d = dirCaso(r), q = Math.pow(r(), .33), p = add(c, [d[0] * rg[0] * q, d[1] * rg[1] * q, d[2] * rg[2] * q]);
    const fuori = nor(add(add(mul(d, 1), mul(nor(sub(p, centro)), .6)), [0, .35, 0]));
    const fn = nor(add(fuori, mul(dirCaso(r), 1.0))); let su = nor(add(dirCaso(r), [0, verso - appesi, 0])); su = nor(sub(su, mul(fn, dot(su, fn)))); const dx = cr(su, fn);
    tutte.push({ p, c, rg, dx, su, q, s: lato * tra(r, .75, 1.2) / 2, fuori: fn, peso: r() });
  }
  const passo = lod ? k1 : 1;
  tutte.forEach((f, i) => {
    if (i % passo) return;
    const s = f.s * (lod ? ingr : 1), normale = p => nor(add(add(mul(nor([(p[0] - f.c[0]) / f.rg[0], (p[1] - f.c[1]) / f.rg[1], (p[2] - f.c[2]) / f.rg[2]]), 1), mul(nor(sub(p, centro)), .8)), [0, .45, 0]));
    const ao = p => { const dc = Math.min(1, Math.hypot((p[0] - f.c[0]) / f.rg[0], (p[1] - f.c[1]) / f.rg[1], (p[2] - f.c[2]) / f.rg[2])); const sotto = Math.max(0, Math.min(1, (p[1] - f.c[1]) / f.rg[1] * .5 + .65)); return ombra + (1 - ombra) * dc * (.45 + .55 * sotto); };
    M.carta(f.p, mul(f.dx, s), mul(f.su, s), riq, normale, .45 + .5 * f.peso, ao, f.fuori);
  });
  return tutte;
}

/* ---------- specie ---------- */
function ulivo(M, lod, seme, vecchio, o) {
  const r = caso(seme), lati = lod ? 5 : 9;
  const Ht = o.tronco, cima = [tra(r, -.2, .2), Ht, tra(r, -.2, .2)];
  if (vecchio) {
    // fusto fatto di cordoni che si avvitano, con contrafforti alla base
    const nc = 3, a0 = r() * TAU;
    for (let c = 0; c < nc; c++) {
      const a = a0 + c / nc * TAU, n = lod ? 4 : 9, pts = [], rr = [];
      for (let k = 0; k <= n; k++) { const t = k / n, ang = a + t * o.giro + Math.sin(t * 5 + c) * .25, d = o.r * (.42 * Math.pow(1 - t, 2) + .3 + .3 * Math.max(0, t - .7)); pts.push([Math.cos(ang) * d + cima[0] * t + Math.sin(t * 7 + c * 2) * .05, -.08 + (Ht + .15) * t, Math.sin(ang) * d + cima[2] * t]); rr.push(o.r * (.6 - .17 * Math.sin(t * Math.PI) - .1 * t + .14 * Math.pow(1 - t, 3) + .07 * Math.sin(t * 9 + c * 2))); }
      M.tubo(pts, rr, lod ? 5 : 9, 0, { costole: .24, giro: 2.5, seme: seme + c, ao: [.7, .95], tile: 1.1, punta: false });
    }
    if (!lod) for (let k = 0; k < 4; k++) { const a = a0 + 1 + k * 1.6; M.tubo([[Math.cos(a) * o.r * .45, Ht * .3, Math.sin(a) * o.r * .45], [Math.cos(a) * o.r * 1.05, .08, Math.sin(a) * o.r * 1.05], [Math.cos(a + .35) * o.r * 1.75, -.09, Math.sin(a + .35) * o.r * 1.75]], [o.r * .28, o.r * .23, o.r * .07], 6, 0, { costole: .2, seme: seme + 20 + k, ao: [.95, .6], punta: false }); }
    M.tubo([[cima[0] * .5, Ht * .45, cima[2] * .5], [cima[0], Ht + .12, cima[2]]], [o.r * .5, o.r * .62], lati, 0, { costole: .2, seme: seme + 9, tile: 1.1 });
  } else M.tubo(ramo([0, -.05, 0], cima, lod ? 3 : 6, r, .06, 0), assottiglia(lod ? 3 : 6, o.r * 1.35, o.r * .8), lati, 0, { costole: .14, giro: 2, seme, tile: .8 });
  const mucchi = [], centro = [cima[0] * .5, o.centro, cima[2] * .5];
  const nl = o.rami, a1 = r() * TAU;
  for (let i = 0; i < nl; i++) {
    const a = a1 + i / nl * TAU + tra(r, -.35, .35), d = o.largo * tra(r, .45, .72), fine = [cima[0] + Math.cos(a) * d, o.centro + tra(r, -.35, .55), cima[2] + Math.sin(a) * d], n = lod ? 3 : 6;
    const pts = ramo([cima[0] + Math.cos(a) * o.r * .25, Ht - .12, cima[2] + Math.sin(a) * o.r * .25], fine, n, r, .13, .1);
    M.tubo(pts, assottiglia(n, o.r * (vecchio ? .42 : .55), .025), lod ? 4 : 7, 0, { costole: vecchio ? .16 : .08, seme: seme + i * 3, vento: [0, .35], tile: .9 });
    mucchi.push([fine, [o.mu, o.mu * .72, o.mu], o.n]);
    const s0 = pts[Math.round(n * .5)], f2 = add(s0, [Math.cos(a + tra(r, .7, 1.5) * (i % 2 ? 1 : -1)) * d * .6, tra(r, .3, .9), Math.sin(a + tra(r, .7, 1.5) * (i % 2 ? 1 : -1)) * d * .6]);
    if (!lod) M.tubo(ramo(s0, f2, 4, r, .14), assottiglia(4, o.r * .16, .012), 4, 0, { vento: [.1, .4] });
    mucchi.push([f2, [o.mu * .85, o.mu * .65, o.mu * .85], Math.round(o.n * .7)]);
  }
  const alto = [cima[0] * .3, o.centro + o.mu * .9, cima[2] * .3];
  M.tubo(ramo(cima, alto, lod ? 2 : 5, r, .1), assottiglia(lod ? 2 : 5, o.r * .3, .015), lod ? 4 : 6, 0, { vento: [0, .4], seme });
  mucchi.push([alto, [o.mu * 1.15, o.mu * .8, o.mu * 1.15], o.n]);
  chioma(M, lod, r, mucchi, R.ulivo, o.carta, centro, o.centro + o.mu * 2, { k1: 6, ingr: 2.1, ombra: .62 });
}
function pino(M, lod, seme, o) {
  const r = caso(seme), n = lod ? 4 : 10, cima = [o.piega, o.tronco, tra(r, -.3, .3)], fusto = ramo([0, -.1, 0], cima, n, r, .03, 0);
  M.tubo(fusto, assottiglia(n, o.r * 1.15, o.r * .62), lod ? 6 : 10, 1, { costole: .05, seme, tile: 1.6 });
  const mucchi = [], centro = [cima[0], o.tronco - .6, cima[2]];
  const giro = (quanti, da, alt, fase) => { for (let i = 0; i < quanti; i++) {
    const a = fase + i / quanti * TAU + tra(r, -.25, .25), d = o.largo * da * tra(r, .85, 1.1), f = [cima[0] + Math.cos(a) * d, alt + tra(r, -.25, .25), cima[2] + Math.sin(a) * d], k = lod ? 2 : 5;
    const p0 = fusto[Math.max(0, fusto.length - 1 - (i % 3))];
    M.tubo(ramo(p0, f, k, r, .06, -.08), assottiglia(k, o.r * .42, .03), lod ? 4 : 6, 1, { vento: [0, .35], seme: seme + i, tile: 1.4 });
    mucchi.push([add(f, [0, .25, 0]), [o.mu, o.mu * .48, o.mu], o.n]);
  } };
  giro(7, .82, o.tronco + 1.15, r()); giro(4, .42, o.tronco + 1.85, r()); mucchi.push([add(cima, [0, 2.2, 0]), [o.mu * 1.1, o.mu * .5, o.mu * 1.1], o.n]);
  chioma(M, lod, r, mucchi, R.pino, o.carta, centro, o.tronco + 3, { k1: 6, ingr: 2.15, verso: .5, ombra: .42 });
}
function leccio(M, lod, seme, o) {
  const r = caso(seme), n = lod ? 3 : 6, cima = [tra(r, -.08, .08), o.tronco, tra(r, -.08, .08)];
  M.tubo(ramo([0, -.05, 0], cima, n, r, .025, 0), assottiglia(n, o.r * 1.25, o.r * .85), lod ? 6 : 10, 2, { costole: .06, seme });
  const centro = [0, o.centro, 0], mucchi = [[centro, [o.rx * .72, o.ry * .72, o.rx * .72], o.n * 3]];
  for (let i = 0; i < 12; i++) {
    const y = 1 - 2 * (i + .5) / 12 * .82, a = i * 2.4 + r(), q = Math.sqrt(1 - y * y), f = [Math.cos(a) * q * o.rx * .72, o.centro + y * o.ry * .72, Math.sin(a) * q * o.rx * .72], k = lod ? 2 : 5;
    if (i % 2 === 0 || !lod) M.tubo(ramo(add(cima, [0, -.1 * (i % 3), 0]), f, k, r, .1, .08), assottiglia(k, o.r * (i % 2 ? .28 : .48), .015), lod ? 4 : 5, 2, { vento: [0, .35], seme: seme + i, ao: [.9, .6] });
    mucchi.push([f, [o.rx * .4, o.ry * .36, o.rx * .4], o.n]);
  }
  chioma(M, lod, r, mucchi, R.leccio, o.carta, centro, o.centro + o.ry, { k1: 5, ingr: 1.9, ombra: .4 });
}
function cipresso(M, lod, seme) {
  const r = caso(seme), H = 9, RR = .85;
  M.tubo([[0, -.05, 0], [0, H * .45, 0], [0, H * .85, 0]], [.19, .11, .03], lod ? 5 : 8, 2);
  const N = lod ? 90 : 640, centro = y => [0, y, 0];
  for (let i = 0; i < N; i++) {
    const t = Math.pow((i + r()) / N, .95), y = .35 + t * (H - .7), rg = RR * Math.min(1, .55 + t * 2.2) * Math.pow(1 - Math.pow(Math.max(0, t - .35) / .65, 1.7), .75) + .06, a = i * 2.39996 + tra(r, -.2, .2), q = tra(r, .55, 1.0);
    const fuori = [Math.cos(a), 0, Math.sin(a)], p = [fuori[0] * rg * q, y, fuori[2] * rg * q], s = (lod ? 2.3 : 1) * tra(r, .24, .36) * Math.min(1, .45 + (1 - t) * 1.6);
    const su = nor(add(UP, mul(fuori, tra(r, .05, .3)))), fn = nor(add(fuori, mul(dirCaso(r), .35))), dx = nor(cr(su, fn));
    M.carta(p, mul(dx, s * .8), mul(su, s * 1.35), R.cipresso, v => nor(add([v[0], 0, v[2]], [0, rg * .45, 0])), .25 + t * .6, () => .45 + .55 * q * q, fn);
  }
  if (!lod) M.carta([0, H - .25, 0], [.2, 0, 0], [0, .45, 0], R.cipresso, () => nor([0, .5, 1]), 1, () => 1);
}
function palma(M, lod, seme) {
  const r = caso(seme), H = 5.6, n = lod ? 5 : 22, pts = [], rr = [];
  for (let k = 0; k <= n; k++) { const t = k / n; pts.push([Math.sin(t * 2) * .22, -.05 + H * t, 0]); rr.push((.3 - .07 * t + .08 * Math.pow(1 - t, 4)) * (lod ? 1 : (k % 2 ? 1.09 : .95))); }
  M.tubo(pts, rr, lod ? 7 : 11, 3, { costole: .03, tile: .8 });
  const c = [pts.at(-1)[0], H + .2, 0];
  M.tubo([add(c, [0, -.75, 0]), add(c, [0, -.3, 0]), add(c, [0, .15, 0])], [.25, .46, .22], lod ? 7 : 11, 3, { costole: .1, tile: .5, ao: [.6, .9] });
  const N = lod ? 18 : 34;
  for (let i = 0; i < N; i++) {
    const a = i * 2.39996, liv = i / N, el = 1.3 - liv * 1.75 + tra(r, -.1, .1), L = tra(r, 2.7, 3.4) * (liv > .85 ? .8 : 1), seg = lod ? 4 : 9, f = [Math.cos(a), 0, Math.sin(a)], p = [add(c, mul(f, .15))]; let e = el;
    for (let k = 1; k <= seg; k++) { e -= (1.1 + liv * .5) / seg * (k / seg) * 1.7; p.push(add(p.at(-1), mul(add(mul(f, Math.cos(e)), [0, Math.sin(e), 0]), L / seg))); }
    M.striscia(p, [-f[2], 0, f[0]], p.map((_, k) => .5 * (k === seg ? .35 : Math.min(1, .55 + k / seg * 2))), R.palma, { piega: lod ? 0 : .45, vento: [.2, 1], ao: [.45, 1] });
  }
  if (!lod) for (let g = 0; g < 4; g++) { const a = g * 1.6 + .4, q = add(c, [Math.cos(a) * .55, -.55, Math.sin(a) * .55]); for (let i = 0; i < 16; i++) M.pallina(add(q, [tra(r, -.14, .14), tra(r, -.3, .2), tra(r, -.14, .14)]), .055, R.giallo, .4, .85); }
}
function oleandro(M, lod, seme) {
  const r = caso(seme), mucchi = [];
  for (let i = 0; i < 11; i++) { const a = i * 2.4, d = tra(r, .15, .85), f = [Math.cos(a) * d, tra(r, 1.0, 2.0) - d * .35, Math.sin(a) * d], n = lod ? 2 : 4;
    if (!lod || i % 2 === 0) M.tubo(ramo([Math.cos(a) * .12, -.05, Math.sin(a) * .12], f, n, r, .08, .12), assottiglia(n, .035, .01), lod ? 3 : 5, 2, { vento: [0, .5] });
    mucchi.push([f, [.42, .4, .42], 24]); }
  mucchi.push([[0, .65, 0], [.75, .55, .75], 60]);
  chioma(M, lod, r, mucchi, R.oleandro, .52, [0, .9, 0], 2.3, { k1: 6, ingr: 2.1, ombra: .48 });
}
function agrume(M, lod, seme) {
  const r = caso(seme);
  M.tubo(ramo([0, -.05, 0], [.04, .95, 0], 4, r, .04, 0), assottiglia(4, .13, .09), lod ? 5 : 8, 2);
  const c = [0, 1.95, 0], mucchi = [[c, [1.05, .95, 1.05], 150]];
  for (let i = 0; i < 9; i++) { const d = dirCaso(r), f = add(c, [d[0] * .95, d[1] * .75, d[2] * .95]); if (!lod) M.tubo(ramo([.03, .9, 0], f, 4, r, .09), assottiglia(4, .05, .008), 4, 2, { vento: [0, .3] }); mucchi.push([f, [.55, .48, .55], 34]); }
  const F = chioma(M, lod, r, mucchi, R.agrume, .5, c, 3.1, { k1: 6, ingr: 2.1, ombra: .42 }).filter(f => f.q > .8 && len(sub(f.p, c)) > 1.05);
  for (let i = 0; i < (lod ? 18 : 60); i++) { const f = F[Math.floor(r() * F.length)]; M.pallina(add(f.p, add(mul(nor(sub(f.p, c)), .07), [0, -.04, 0])), lod ? .072 : .056, R.arancio, .5, .95, 1, !lod); }
}
function fico(M, lod, seme) {
  const r = caso(seme), giri = lod ? 2 : 3, lati = lod ? 6 : 9; let conta = 0;
  const pad = (base, su, faccia, h, liv) => {
    if (conta >= (lod ? 9 : 21)) return; conta++;
    M.pala(base, su, faccia, h, h * tra(r, .68, .8), h * .15, giri, lati, .1 + liv * .1);
    const x = nor(cr(su, faccia)), cima = add(base, mul(su, h * .9));
    if (liv < 3) for (const s of r() < .8 ? [-1, 1] : [r() < .5 ? -1 : 1]) { const su2 = nor(add(add(mul(su, .8), mul(x, s * tra(r, .35, .8))), mul(faccia, tra(r, -.35, .35)))); coda.push([add(base, add(mul(su, h * .83), mul(x, s * h * .2))), su2, nor(add(faccia, mul(x, tra(r, -.9, .9)))), h * tra(r, .78, .95), liv + 1]); }
    if (liv >= 2 && r() < .75 && !lod) for (let k = 0; k < 4; k++) M.pallina(add(cima, add(mul(x, (k - 1.5) * h * .14), mul(su, h * (.14 - Math.abs(k - 1.5) * .035)))), h * .07, k % 3 ? R.viola : R.arancio, .2, 1, 1.4);
  };
  const coda = [];
  for (let i = 0; i < 4; i++) { const a = i * 1.7 + r(); coda.push([[Math.cos(a) * .3, -.08, Math.sin(a) * .3], nor([Math.cos(a) * .25, 1, Math.sin(a) * .25]), [Math.cos(a + tra(r, .6, 2)), 0, Math.sin(a + tra(r, .6, 2))], tra(r, .55, .66), 0]); }
  while (coda.length) pad(...coda.shift());
}
function siepe(M, lod, seme) {
  const r = caso(seme), N = lod ? 75 : 620, c = [0, .55, 0], tond = v => Math.sign(v) * Math.pow(Math.abs(v), .45);
  for (let i = 0; i < N; i++) {
    const d = dirCaso(r), q = i < N * .18 ? tra(r, .2, .75) : tra(r, .84, 1.0), p = [tond(d[0]) * .9 * (i % 3 ? 1 : q) + (i % 3 ? 0 : 0), c[1] + tond(d[1]) * .45 * q, tond(d[2]) * .24 * q];
    p[0] = tra(r, -.93, .93); const fuori = nor([0, tond(d[1]) / .45, tond(d[2]) / .24]);
    const fn = nor(add(fuori, mul(dirCaso(r), .6))); let su = nor(cr(fn, dirCaso(r))); const dx = cr(su, fn), s = (lod ? .28 : .13) * tra(r, .8, 1.2);
    M.carta(p, mul(dx, s), mul(su, s), R.siepe, v => nor(add([0, (v[1] - c[1]) / .45, v[2] / .3], [Math.abs(v[0]) > .85 ? Math.sign(v[0]) : 0, .35, 0])), .15 + r() * .25, v => Math.min(1, .38 + .42 * q * q * q + .3 * v[1]), fn);
  }
  for (let i = -1; i <= 1; i++) M.tubo([[i * .6, -.03, 0], [i * .6 + .05, .55, 0]], [.035, .015], 4, 2);
}
function bouganville(M, lod, seme) {
  const r = caso(seme), mucchi = [];
  for (let i = 0; i < 3; i++) M.tubo(ramo([(i - 1) * .12, -.05, -.18], [(i - 1) * .75 + tra(r, -.2, .2), tra(r, 2.3, 3.0), -.15], lod ? 4 : 9, r, .09, 0), assottiglia(lod ? 4 : 9, .06, .012), lod ? 4 : 6, 2, { costole: .15, vento: [0, .5], seme: seme + i });
  for (const [x, y, s, n] of [[-.95, 2.75, .55, 42], [-.3, 3.0, .6, 48], [.4, 3.02, .6, 48], [1.05, 2.72, .5, 36], [-.7, 2.35, .52, 36], [.05, 2.5, .6, 40], [.78, 2.25, .52, 34], [-1.1, 1.95, .38, 22], [-.55, 1.8, .42, 24], [.45, 1.75, .42, 24], [1.15, 1.65, .36, 18], [-1.05, 1.3, .3, 14], [.95, 1.1, .3, 14], [-.6, .9, .26, 10], [.1, 2.0, .4, 22], [-.55, .42, .38, 26], [.5, .5, .4, 28], [0, 1.05, .42, 28], [-1.0, .7, .3, 14], [.95, .55, .32, 14], [.55, 1.35, .34, 18], [-.4, 1.45, .36, 18]]) mucchi.push([[x, y, tra(r, -.08, .1)], [s, s * .7, s * .42], n]);
  chioma(M, lod, r, mucchi, R.bouga, .46, [0, 2.2, -.9], 3.6, { k1: 6, ingr: 2.1, ombra: .55, appesi: .3 });
}
function vite(M, lod, seme) {
  const r = caso(seme), lati = lod ? 4 : 6;
  for (const x of [-1, 1]) M.tubo([[x * .98, -.1, 0], [x * .98, 1.75, 0]], [.045, .04], lati, 2, { tile: .4 });
  if (!lod) for (const y of [.95, 1.4]) M.tubo([[-.98, y, 0], [.98, y, 0]], [.005, .005], 3, 1, { punta: false });
  for (const x of [-.5, .5]) M.tubo(ramo([x, -.05, 0], [x + tra(r, -.08, .08), .92, 0], lod ? 3 : 7, r, .09, 0), assottiglia(lod ? 3 : 7, .05, .03), lati, 0, { costole: .2, giro: 3, vento: [0, .15], tile: .5 });
  M.tubo(ramo([-.95, .95, 0], [.95, .95, 0], lod ? 3 : 8, r, .025, 0), assottiglia(lod ? 3 : 8, .025, .022), lati, 0, { costole: .15, vento: [.1, .1] });
  const mucchi = []; for (let i = 0; i < 6; i++) mucchi.push([[-.82 + i * .33, tra(r, 1.22, 1.5), tra(r, -.06, .06)], [.27, .4, .24], 34]);
  chioma(M, lod, r, mucchi, R.vite, .34, [0, 1.3, 0], 1.9, { k1: 5, ingr: 1.9, ombra: .55, appesi: .25 });
  for (let g = 0; g < 7; g++) { const p = [-.8 + g * .26 + tra(r, -.06, .06), tra(r, .82, .92), tra(r, -.13, .13)]; if (lod) M.pallina(p, .06, R.viola, .3, .9, 1.6); else for (let i = 0; i < 12; i++) { const t = i / 12; M.pallina(add(p, [Math.cos(i * 2.4) * .045 * (1 - t), .07 - t * .17, Math.sin(i * 2.4) * .045 * (1 - t)]), .026, R.viola, .3, .9); } }
}
function cespuglio(M, lod, seme, basso) {
  const r = caso(seme), mucchi = basso ? [[[0, .34, 0], [.75, .36, .65], 90], [[-.55, .28, .2], [.42, .3, .4], 45], [[.55, .3, -.15], [.45, .34, .42], 55], [[.1, .55, .05], [.4, .3, .4], 40]] : [[[0, .62, 0], [.55, .6, .55], 110], [[.35, .45, .2], [.4, .42, .4], 50], [[-.35, .5, -.15], [.42, .45, .42], 55], [[0, 1.0, 0], [.35, .35, .35], 40]];
  for (let i = 0; i < (lod ? 3 : 7); i++) { const a = i * 2.4; M.tubo(ramo([0, -.04, 0], [Math.cos(a) * .35, basso ? .4 : .75, Math.sin(a) * .35], lod ? 2 : 3, r, .1), assottiglia(lod ? 2 : 3, .025, .006), 4, 2, { vento: [0, .4] }); }
  chioma(M, lod, r, mucchi, basso ? R.siepe : R.cespuglio, basso ? .3 : .38, [0, basso ? .1 : .4, 0], 1.3, { k1: 5, ingr: 2.0, ombra: .45 });
}
function ciuffi(M, lod, seme, riq, n, alto, largo, raggio, apri, seg) {
  const r = caso(seme);
  for (let i = 0; i < (lod ? Math.ceil(n * .4) : n); i++) {
    const a = i * 2.39996, d = raggio * Math.sqrt((i + .3) / n), o = [Math.cos(a) * d, -.03, Math.sin(a) * d], f = nor([Math.cos(a) + tra(r, -.4, .4), 0, Math.sin(a) + tra(r, -.4, .4)]), h = alto * tra(r, .58, 1), k = lod ? 2 : seg;
    const p = []; for (let j = 0; j <= k; j++) { const t = j / k; p.push(add(o, add(mul(f, apri * h * t * t), [0, h * (t - apri * .25 * t * t), 0]))); }
    M.striscia(p, [-f[2], 0, f[0]], p.map(() => largo / 2 * (lod ? 1.5 : 1)), riq, { lungo: 'v', su: f, piatte: true, vento: [0, 1], ao: [.55, 1] });
  }
}
const SPECIE = {
  ulivo: [(M, l) => ulivo(M, l, 101, true, { tronco: 1.45, r: .5, giro: 2.2, rami: 4, largo: 3.1, centro: 2.95, mu: 1.0, n: 77, carta: .61 }), (M, l) => ulivo(M, l, 207, true, { tronco: 1.15, r: .58, giro: -2.8, rami: 5, largo: 3.0, centro: 2.6, mu: .9, n: 61, carta: .63 }), (M, l) => ulivo(M, l, 311, false, { tronco: 1.35, r: .11, rami: 4, largo: 1.6, centro: 2.45, mu: .62, n: 62, carta: .48 })],
  pino_domestico: [(M, l) => pino(M, l, 41, { tronco: 6.4, r: .3, piega: .5, largo: 4.3, mu: 1.45, n: 58, carta: 1.05 }), (M, l) => pino(M, l, 87, { tronco: 5.2, r: .26, piega: -.8, largo: 3.6, mu: 1.25, n: 58, carta: .95 })],
  leccio: [(M, l) => leccio(M, l, 12, { tronco: 2.3, r: .17, centro: 4.0, rx: 2.3, ry: 1.9, n: 44, carta: .68 }), (M, l) => leccio(M, l, 57, { tronco: 2.1, r: .15, centro: 3.7, rx: 1.9, ry: 1.9, n: 44, carta: .6 })],
  cipresso: [(M, l) => cipresso(M, l, 5)], palma: [(M, l) => palma(M, l, 8)], oleandro: [(M, l) => oleandro(M, l, 21)], agrume: [(M, l) => agrume(M, l, 33)], fico_dindia: [(M, l) => fico(M, l, 6)], siepe: [(M, l) => siepe(M, l, 15)],
  bouganvillea: [(M, l) => bouganville(M, l, 27)], vite: [(M, l) => vite(M, l, 19)], cespuglio: [(M, l) => cespuglio(M, l, 44, false), (M, l) => cespuglio(M, l, 45, true)],
  canne: [(M, l) => ciuffi(M, l, 61, R.canna, 24, 3.1, 1.05, .75, .36, 4)], erba_ciuffo: [(M, l) => ciuffi(M, l, 62, R.erba, 13, .48, .42, .14, .45, 3)], erba_alta: [(M, l) => ciuffi(M, l, 63, R.erbaAlta, 17, .95, .6, .26, .38, 3)],
};
const RAGGIO_TRONCO = { ulivo: .65, pino_domestico: .3, leccio: .18, cipresso: .3, palma: .33, oleandro: .35, agrume: .13, fico_dindia: .45, siepe: .3, bouganvillea: .2, vite: .08, cespuglio: .25, canne: .4, erba_ciuffo: 0, erba_alta: 0 };
const COTTI = ['ulivo_1', 'ulivo_2', 'ulivo_3', 'pino_domestico_1', 'pino_domestico_2', 'leccio_1', 'leccio_2', 'cipresso_1', 'palma_1', 'oleandro_1', 'agrume_1', 'fico_dindia_1', 'siepe_1', 'bouganvillea_1', 'cespuglio_1', 'cespuglio_2'];

/* ---------- glb ---------- */
function documento(nodi, atlante) {
  const d = new Document(), buf = d.createBuffer(), scena = d.createScene();
  const tex = (n, f) => d.createTexture(n).setImage(readFileSync(f)).setMimeType('image/png');
  const mat = {
    tronco: d.createMaterial('tronco').setBaseColorTexture(tex('cortC', W + '/corteccia_c.png')).setNormalTexture(tex('cortN', W + '/corteccia_n.png')).setRoughnessFactor(.95).setMetallicFactor(0),
    foglie: d.createMaterial('foglie').setBaseColorTexture(tex('foglie', atlante)).setRoughnessFactor(.8).setMetallicFactor(0).setAlphaMode('MASK').setAlphaCutoff(.38).setDoubleSided(true),
  };
  mat.piatte = d.createMaterial('foglie').setBaseColorTexture(mat.foglie.getBaseColorTexture()).setRoughnessFactor(.85).setMetallicFactor(0).setAlphaMode('MASK').setAlphaCutoff(.38);
  const acc = (tipo, arr, norm) => d.createAccessor().setType(tipo).setArray(arr).setBuffer(buf).setNormalized(!!norm);
  for (const [nome, M] of nodi) {
    const mesh = d.createMesh(nome);
    for (const k of ['tronco', 'foglie', 'piatte']) { const a = M.m[k]; if (!a.i.length) continue;
      mesh.addPrimitive(d.createPrimitive().setMaterial(mat[k]).setIndices(acc('SCALAR', new Uint16Array(a.i))).setAttribute('POSITION', acc('VEC3', new Float32Array(a.p))).setAttribute('NORMAL', acc('VEC3', new Float32Array(a.n))).setAttribute('TEXCOORD_0', acc('VEC2', new Float32Array(a.t))).setAttribute('COLOR_0', acc('VEC3', new Uint8Array(a.c), true))); }
    scena.addChild(d.createNode(nome).setMesh(mesh));
  }
  return d;
}

const nodi = [], tabella = [], meta = {}, misure = {};
for (const [sp, var_] of Object.entries(SPECIE)) {
  meta[sp] = { varianti: var_.length, alto: [], raggioTronco: RAGGIO_TRONCO[sp], raggioChioma: [] };
  var_.forEach((f, i) => {
    const nome = `${sp}_${i + 1}`, m = [0, 1].map(l => { const M = new Maglia(); f(M, l); return M; });
    const p = [...m[0].m.tronco.p, ...m[0].m.foglie.p, ...m[0].m.piatte.p]; let y1 = 0, x0 = 0, x1 = 0, z0 = 0, z1 = 0; for (let k = 0; k < p.length; k += 3) { x0 = Math.min(x0, p[k]); x1 = Math.max(x1, p[k]); y1 = Math.max(y1, p[k + 1]); z0 = Math.min(z0, p[k + 2]); z1 = Math.max(z1, p[k + 2]); }
    misure[nome] = { m, y1, x0, x1, z0, z1 };
    meta[sp].alto.push(+y1.toFixed(2)); meta[sp].raggioChioma.push(+Math.max(-x0, x1, -z0, z1).toFixed(2));
    nodi.push([nome + '_lod0', m[0]], [nome + '_lod1', m[1]]); tabella.push(`${nome} ${m[0].triangoli}/${m[1].triangoli} h${y1.toFixed(1)}`);
  });
}
console.log(tabella.join(' | '));

/* ---------- cottura dei lontani dal lod0 ---------- */
mkdirSync(W + '/lontani', { recursive: true });
const x = await io(); await x.write(W + '/lod0.glb', documento(COTTI.map(n => [n, misure[n].m[0]]), W + '/foglie.png'));
const lab = `import * as THREE from 'three'; import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
window.cuoci = async (voci) => { const g = await new GLTFLoader().loadAsync('/lod0.glb'); const r = new THREE.WebGLRenderer({alpha:true, antialias:true, preserveDrawingBuffer:true, premultipliedAlpha:false}); r.setSize(512,512); r.setClearColor(0,0); const s = new THREE.Scene(), out = {};
 for (const v of voci) { const n = g.scene.getObjectByName(v.nome); n.traverse(o => { if (o.isMesh) { const c = o.geometry.attributes.color, nn = o.geometry.attributes.normal, a = new Float32Array(c.count*3); for (let i=0;i<c.count;i++) { const k = (.25 + .75*c.getY(i)) * (.73 + .18*nn.getY(i)); a[i*3]=a[i*3+1]=a[i*3+2]=k; } o.geometry.setAttribute('color', new THREE.BufferAttribute(a,3)); o.material = new THREE.MeshBasicMaterial({map:o.material.map, vertexColors:true, alphaTest:.38, side:THREE.DoubleSide}); } });
  s.clear(); s.add(n); const cam = new THREE.OrthographicCamera(-v.w/2, v.w/2, v.h, 0, .1, 100); cam.position.set(0,0,50); r.render(s, cam); out[v.nome] = r.domElement.toDataURL(); }
 return out; }; window.pronto = true;`;
const js = (await build({ stdin: { contents: lab, resolveDir: G }, bundle: true, write: false, format: 'esm', absWorkingDir: G })).outputFiles[0].contents;
const srv = await servi(W, { '/index.html': '<!doctype html><script type=module src=/lab.js></script>', '/lab.js': js }), br = await apri({ w: 600, h: 600 });
const larghezze = {};
try { await br.pagina.goto(srv.url); await br.pagina.waitForFunction('window.pronto', null, { timeout: 60000 });
  const voci = COTTI.map(n => { const m = misure[n]; return { nome: n, w: larghezze[n] = 2 * Math.max(-m.x0, m.x1), h: m.y1 }; });
  const out = await br.pagina.evaluate(v => window.cuoci(v), voci);
  for (const [n, u] of Object.entries(out)) writeFileSync(`${W}/lontani/${n}.png`, Buffer.from(u.split(',')[1], 'base64'));
  if (br.errori.length) console.log(br.errori.slice(0, 4));
} finally { await br.chiudi(); srv.chiudi(); }
writeFileSync(W + '/componi.py', `from PIL import Image
import numpy as np
from scipy import ndimage
A=Image.open('${W}/foglie.png').convert('RGBA')
for i,n in enumerate(${JSON.stringify(COTTI)}):
    im=np.asarray(Image.open('${W}/lontani/%s.png'%n).convert('RGBA').resize((256,256),Image.LANCZOS)).copy()
    m=im[...,3]>100
    _,(y,x)=ndimage.distance_transform_edt(~m,return_indices=True)
    im[...,:3]=im[y,x,:3]
    im[...,3]=np.clip((im[...,3].astype(float)-90)*1.9+90,0,255)
    A.paste(Image.fromarray(im,'RGBA'),((i%8)*256,1536+(i//8)*256))
A.save('${W}/foglie_finale.png')
`);
execFileSync(PY, ['-I', W + '/componi.py']);

/* lontani: 2 piani incrociati */
for (const [sp, var_] of Object.entries(SPECIE)) var_.forEach((_, i) => {
  const nome = `${sp}_${i + 1}`, m = misure[nome], M = new Maglia(), i0 = COTTI.indexOf(nome), h = m.y1;
  const riq = i0 >= 0 ? cella(i0) : sp === 'vite' ? R.vite : sp === 'canne' ? R.canna : sp === 'erba_ciuffo' ? R.erba : R.erbaAlta;
  const w = larghezze[nome] ?? 2 * Math.max(-m.x0, m.x1);
  const piano = (c, ax, mw, y0, y1, r2 = riq) => M.carta(add(c, [0, (y0 + y1) / 2, 0]), mul(ax, mw / 2), [0, (y1 - y0) / 2, 0], r2, p => nor([p[0] / w * 1.1, .55 + (p[1] - h * .5) / h * .5, p[2] / w * 1.1]), .25, () => 1, null, 'piatte');
  if (sp === 'siepe') { piano([0, 0, .18], [1, 0, 0], w, 0, h); piano([0, 0, -.18], [1, 0, 0], w, 0, h); }
  else if (sp === 'bouganvillea') { piano([0, 0, 0], [1, 0, 0], w, 0, h); piano([0, 0, -.12], [1, 0, 0], w * .9, 0, h); }
  else if (sp === 'vite') { for (const x0 of [-.55, .05, .6]) piano([x0, 0, 0], [1, 0, 0], .85, .75, 1.85); M.tubo([[-.5, 0, 0], [-.5, .95, 0]], [.05, .03], 3, 0); M.tubo([[.5, 0, 0], [.5, .95, 0]], [.05, .03], 3, 0); }
  else { piano([0, 0, 0], [1, 0, 0], w, 0, h); piano([0, 0, 0], [0, 0, 1], w, 0, h); }
  nodi.push([nome + '_lontano', M]);
});
nodi.sort((a, b) => a[0].localeCompare(b[0]));
const info = await impacca(documento(nodi, W + '/foglie_finale.png'), G + '/risorse/verde/alberi.json', { tex: 2048, q: 76, bitPos: 14, meta });
writeFileSync(G + '/crediti/verde.json', JSON.stringify([
  ...['LeafSet001', 'LeafSet004', 'LeafSet010', 'LeafSet015', 'LeafSet022', 'LeafSet024'].map(n => ({ nome: n, autore: 'ambientCG', licenza: 'CC0', url: 'https://ambientcg.com/a/' + n, modifiche: 'foglie ritagliate, ricolorate e ricomposte in rametti', file: 'risorse/verde/alberi.json' })),
  ...['bark_willow_02', 'pine_bark', 'bark_brown_02', 'palm_bark'].map(n => ({ nome: n, autore: 'Poly Haven', licenza: 'CC0', url: 'https://polyhaven.com/a/' + n, modifiche: 'ridotta, ricolorata, in atlante', file: 'risorse/verde/alberi.json' })),
  { nome: 'forme degli alberi, aghi, cipresso, fronde, erbe, canne, fiori, pale', autore: 'fatti da noi', licenza: 'CC0', url: '', modifiche: '', file: 'strumenti/blender/verde_alberi.mjs' }], null, 1));
console.log(JSON.stringify(info), 'file', (statSync(G + '/risorse/verde/alberi.json').size / 1e6).toFixed(2), 'MB');
