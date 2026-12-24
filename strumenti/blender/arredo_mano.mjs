// Gli oggetti che si tengono in mano (mano.json). Origine dove si impugna, +y in alto, +z davanti.
import sharp from 'sharp';
import { V, caso } from './arredo_base.mjs';

const PI = Math.PI;
const svg = (w, h, s) => sharp(Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}">${s}</svg>`)).png().toBuffer();

export async function matMano() {
  const T = {
    liscio: { lato: 128, colore: '#e8e8e8', ruvido: 0.32, grana: 0.02, m: 0.2 },
    lucido: { lato: 128, colore: '#eeeeee', ruvido: 0.1, grana: 0.01, m: 0.2 },
    opaco: { lato: 128, colore: '#e8e8e8', ruvido: 0.85, grana: 0.08, m: 0.15 },
    metallo: { lato: 128, colore: '#d4d6d8', ruvido: 0.24, metallo: 1, grana: 0.04, m: 0.2 },
    legno: { lato: 256, foto: 'oak_veneer_01', m: 0.5 },
    cartone: { lato: 256, colore: '#b48a58', ruvido: 0.88, grana: 0.12, m: 0.4 },
    crosta: { lato: 256, colore: '#c8842e', ruvido: 0.45, grana: 0.3, m: 0.12 },
    pasta: { lato: 256, ruvido: 0.4, colore: '#dca83c', grana: 0.1, m: 0.2, svg: Array.from({ length: 150 }, () => { const x = caso(0, 100), y = caso(0, 100); return `<path d="M${x} ${y}q${caso(-25, 25)} ${caso(-25, 25)} ${caso(-30, 30)} ${caso(-30, 30)}" fill="none" stroke="${['#f4cf6a', '#e8b84a', '#c98f2c'][caso(0, 3) | 0]}" stroke-width="2.4" stroke-linecap="round"/>`; }).join('') },
    corde: { lato: 256, ruvido: 0.5, colore: '#14161a', grana: 0, svg: '<circle cx="50" cy="50" r="50" fill="#16181c"/>' + Array.from({ length: 7 }, (_, j) => Array.from({ length: 7 }, (_, i) => `<circle cx="${14 + i * 12 + (j % 2) * 3}" cy="${14 + j * 12}" r="3.2" fill="#050506" stroke="#c6e832" stroke-width="0.8"/>`).join('')).join('') },
  };
  const app = ['#2f7de1', '#31b86a', '#e8a02c', '#d8443c', '#8a55c8', '#2bb0c0', '#e86090', '#f0f0f0'];
  const schermo = await svg(256, 512, `<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#14325c"/><stop offset="1" stop-color="#d0785a"/></linearGradient></defs><rect width="256" height="512" fill="url(#g)"/><text x="128" y="100" text-anchor="middle" font-family="DejaVu Sans" font-size="62" fill="#fff">18:47</text><text x="128" y="132" text-anchor="middle" font-family="DejaVu Sans" font-size="18" fill="#eee">Palagianello</text>${Array.from({ length: 16 }, (_, i) => `<rect x="${22 + (i % 4) * 56}" y="${180 + (i / 4 | 0) * 62}" width="42" height="42" rx="10" fill="${app[(i * 3) % 8]}"/>`).join('')}<rect x="16" y="430" width="224" height="62" rx="18" fill="#ffffff" opacity=".25"/>${[0, 1, 2, 3].map(i => `<rect x="${30 + i * 54}" y="440" width="42" height="42" rx="10" fill="${app[i]}"/>`).join('')}`);
  return {
    tessere: T, ombra: false,
    materiali: {
      atlante: {},
      schermo: { col: schermo, ruvido: 0.12, emissivo: 0.9 },
      vetro: { colore: [0.8, 0.9, 0.9, 0.24], ruvido: 0.03, alfa: 'BLEND' },
    },
  };
}

const L = 'liscio', G = 'lucido', M = 'metallo';
const cer = '#f6f2ea';
const m = (massa, presa, extra = {}) => ({ massa, presa, ...extra });
const asta = (f, a, b, r, tile, c, seg = 8) => f.tubo([a, b], r, seg, tile, { c });
const giro = (n, r, y, x0 = 0, z0 = 0) => Array.from({ length: n }, (_, i) => [x0 + Math.cos(i / n * 2 * PI) * r, y, z0 + Math.sin(i / n * 2 * PI) * r]);
const cornetto = f => { // mezzaluna a sfoglie
  const n = 25, P = [], R = [], ang = i => -1.5 + i / (n - 1) * 3;
  for (let i = 0; i < n; i++) { const a = ang(i), r = 0.004 + 0.024 * Math.pow(Math.max(0, Math.cos(a / 1.6 * PI / 2)), 1.3), strato = Math.abs(Math.sin(i / (n - 1) * PI * 5));
    P.push([Math.sin(a) * 0.052, r * 0.8, Math.cos(a) * 0.058 - 0.038]); R.push(r * (0.82 + 0.25 * Math.pow(strato, 0.5))); }
  f.tubo(P, R, 12, 'crosta', { c: '#ffdcaa' });
};

export const mano = {
  tazzina(f) {
    f.tornio([[0, 0.002], [0.032, 0.002], [0.036, 0], [0.062, 0.011], [0.063, 0.014], [0.058, 0.0135], [0.035, 0.0055], [0, 0.0065]], 28, G, { c: cer });
    f.tornio([[0, 0.0065], [0.019, 0.0065], [0.021, 0.012], [0.03, 0.05], [0.032, 0.058], [0.029, 0.058], [0.027, 0.05], [0.019, 0.016], [0, 0.014]], 24, G, { c: cer });
    f.tornio([[0.0265, 0.048], [0, 0.0482]], 24, G, { c: '#3a1c0a' });
    f.tornio([[0.022, 0.0484], [0, 0.0486]], 16, 'opaco', { c: '#a8682c' });
    f.tubo([[0.026, 0.049, 0], [0.043, 0.048, 0], [0.048, 0.035, 0], [0.04, 0.023, 0], [0.024, 0.022, 0]], 0.0042, 8, G, { c: cer });
    asta(f, [-0.045, 0.014, 0.025], [0.01, 0.009, 0.05], 0.0022, M, undefined, 6); f.palla(0.008, M, { at: [0.018, 0.0095, 0.051], scala: [1.3, 0.3, 0.9], liv: 1 });
    return m(0.25, 'piattino, al centro sotto');
  },
  bicchiere_spritz(f) {
    f.tornio([[0, -0.028], [0.016, -0.03], [0.042, -0.072], [0.028, -0.031], [0, -0.0]].slice(0, 0).concat([[0.036, -0.075], [0.035, -0.072], [0.006, -0.067], [0.0042, -0.02], [0.0045, 0.02], [0.012, 0.032], [0.038, 0.052], [0.049, 0.085], [0.046, 0.128], [0.043, 0.14]]), 24, null, { mat: 'vetro', uv: () => [[0, 0], [1, 0], [1, 1], [0, 1]] });
    f.tornio([[0, 0.036], [0.015, 0.038], [0.036, 0.055], [0.0455, 0.083], [0.0455, 0.102]], 24, G, { c: '#e8520e' });
    f.tornio([[0.0455, 0.102], [0, 0.103]], 24, G, { c: '#ff7a1c' });
    for (const [x, z, a] of [[0.015, 0.01, 0.4], [-0.018, -0.008, 1.2], [0, -0.022, 2]]) f.scatola(0.022, 0.022, 0.022, L, { at: [x, 0.107, z], rot: [0.3, a, 0.2], r: 0.005, c: '#ffcf9a' });
    f.dentro([0.028, 0.125, 0.012], [0, 0.5, -0.5], () => { f.lastra(Array.from({ length: 9 }, (_, i) => [Math.cos(i / 8 * PI) * 0.028, Math.sin(i / 8 * PI) * 0.028]), 0.006, L, { c: '#ffa318' }); });
    asta(f, [-0.012, 0.06, 0.005], [-0.04, 0.2, 0.012], 0.003, L, '#20242a', 6);
    return m(0.35, 'stelo');
  },
  bottiglia(f) {
    const y = -0.11;
    f.tornio([[0, y + 0.012], [0.028, y], [0.037, y + 0.004], [0.038, y + 0.016], [0.038, y + 0.185], [0.034, y + 0.21], [0.018, y + 0.24], [0.0145, y + 0.255], [0.0145, y + 0.295], [0.0165, y + 0.298], [0.0165, y + 0.306]], 24, G, { c: '#1d3a1c' });
    f.tornio([[0.015, y + 0.262], [0.0158, y + 0.264], [0.0162, y + 0.31], [0.015, y + 0.313], [0, y + 0.3135]], 20, M, { c: '#a8322a' });
    f.tornio([[0.0386, y + 0.055], [0.0386, y + 0.145]], 24, 'opaco', { c: '#efe6d0' });
    f.tornio([[0.039, y + 0.068], [0.039, y + 0.08]], 24, 'opaco', { c: '#8c1c22' });
    return m(1.2, 'corpo della bottiglia');
  },
  smartphone(f) {
    const w = 0.072, h = 0.15, r = 0.011, cont = [];
    for (const [sx, sy, a0] of [[1, 1, 0], [-1, 1, PI / 2], [-1, -1, PI], [1, -1, -PI / 2]]) for (let i = 0; i <= 4; i++) { const a = a0 + i / 4 * PI / 2; cont.push([sx * (w / 2 - r) + Math.cos(a) * r, sy * (h / 2 - r) + Math.sin(a) * r]); }
    f.lastra(cont, 0.008, M, { c: '#7c8088' });
    const piano = (z, s, k, mat, tile, c, uvf) => f.lastra(cont.map(p => [p[0] * k, p[1] * (1 - (1 - k) * w / h)]), 0.0002, tile, { at: [0, 0, z], rot: [0, s > 0 ? 0 : PI, 0], mat, c, senzaRetro: true, senzaFianchi: true, stira: uvf });
    piano(0.0042, 1, 0.985, 'atlante', G, '#08090b');
    piano(0.0045, 1, 0.93, 'schermo', null, undefined, true);
    piano(-0.0042, -1, 0.985, 'atlante', L, '#1c2e48');
    f.scatola(0.026, 0.03, 0.0025, G, { at: [0.018, 0.05, -0.0052], c: '#16223a', r: 0.001 });
    for (const y of [0.057, 0.043]) f.tornio([[0.0052, 0], [0.0045, 0.0018], [0, 0.0019]], 14, G, { c: '#050608', at: [0.018, y, -0.0062], rot: [-PI / 2, 0, 0] });
    for (const [x, y, l] of [[w / 2, 0.028, 0.022], [-w / 2, 0.035, 0.014], [-w / 2, 0.016, 0.014]]) f.scatola(0.0018, l, 0.003, M, { at: [x, y, 0], c: '#888c94', r: 0.0006 });
    return m(0.2, 'centro');
  },
  racchetta_padel(f) {
    const cont = [[-0.02, 0.085], [-0.07, 0.12], [-0.112, 0.17], [-0.128, 0.23], [-0.118, 0.3], [-0.078, 0.35], [-0.03, 0.368], [0.03, 0.368], [0.078, 0.35], [0.118, 0.3], [0.128, 0.23], [0.112, 0.17], [0.07, 0.12], [0.02, 0.085]];
    const dentro = cont.map(([x, y]) => [x * 0.86, 0.228 + (y - 0.228) * 0.83]);
    f.lastra(cont, 0.034, L, { c: '#15171c' });
    for (const s of [1, -1]) f.lastra(dentro, 0.0002, 'corde', { at: [0, 0, s * 0.0173], rot: [0, s > 0 ? 0 : PI, 0], stira: true, senzaRetro: true, senzaFianchi: true });
    f.tubo(cont.map(p => [p[0], p[1], 0]), 0.0185, 8, G, { c: '#b8e01c', tappi: false });
    for (const s of [-1, 1]) f.tubo([[s * 0.012, 0.045, 0], [s * 0.022, 0.075, 0], [s * 0.05, 0.11, 0]], 0.014, 8, G, { c: '#15171c' });
    f.tornio([[0, -0.085], [0.018, -0.084], [0.019, -0.072], [0.0155, -0.068], [0.0155, 0.05], [0.012, 0.062]], 10, 'opaco', { c: '#e8e8e2' });
    for (let i = 0; i < 6; i++) f.tubo(giro(10, 0.0158, -0.058 + i * 0.019).map((p, k) => [p[0], p[1] + k * 0.0009, p[2]]), 0.0009, 4, 'opaco', { c: '#9a9a96' });
    f.tubo([[-0.008, -0.085, 0], [-0.03, -0.125, 0], [0, -0.155, 0], [0.03, -0.125, 0], [0.008, -0.085, 0]], 0.0032, 6, 'opaco', { c: '#15171c' });
    return m(0.37, 'centro del manico, testa verso +y, piatto verso +z');
  },
  pallina_padel(f) {
    f.palla(0.0325, 'opaco', { c: '#d2ea2a', liv: 2 });
    f.tubo(Array.from({ length: 36 }, (_, i) => { const t = i / 36 * 2 * PI, a = 0.72, b = 0.28; const v = V(a * Math.cos(t) + b * Math.cos(3 * t), a * Math.sin(t) - b * Math.sin(3 * t), 2 * Math.sqrt(a * b) * Math.sin(2 * t)).normalize().multiplyScalar(0.0322); return v.toArray(); }), 0.0012, 4, 'opaco', { chiuso: true, c: '#f8faf0' });
    return m(0.058, 'centro');
  },
  scatola(f) {
    f.scatola(0.4, 0.3, 0.4, 'cartone', { at: [0, 0, 0], r: 0.006 });
    f.scatola(0.075, 0.0015, 0.402, G, { at: [0, 0.1505, 0], c: '#a07438', r: 0 });
    for (const s of [-1, 1]) f.scatola(0.075, 0.08, 0.0015, G, { at: [0, 0.11, s * 0.2008], c: '#a07438', r: 0 });
    f.scatola(0.13, 0.09, 0.001, 'opaco', { at: [0.09, 0.02, 0.2006], c: '#f4f1e8', r: 0 });
    for (let i = 0; i < 14; i++) f.scatola(i % 3 ? 0.002 : 0.004, 0.026, 0.0008, L, { at: [0.045 + i * 0.0065, 0.0, 0.2014], c: '#151515', r: 0 });
    for (const y of [0.048, 0.033]) f.scatola(0.09, 0.005, 0.0008, L, { at: [0.08, y, 0.2014], c: '#333', r: 0 });
    return m(3, 'centro della scatola, due mani');
  },
  sacchetto(f) {
    const n = 16, liv = [[-0.36, 0.09, 0.05], [-0.355, 0.125, 0.075], [-0.28, 0.14, 0.088], [-0.19, 0.135, 0.07], [-0.11, 0.14, 0.03], [-0.085, 0.142, 0.022]];
    const P = liv.map(([y, w, d], j) => Array.from({ length: n }, (_, i) => { const a = (i + 0.5) / n * 2 * PI, c = Math.cos(a), s = Math.sin(a), k = 1 + (j > 0 && j < 4 ? caso(-0.07, 0.07) : 0); return V(Math.sign(c) * Math.pow(Math.abs(c), 0.45) * w * k, y + (j ? caso(-0.006, 0.006) : 0), Math.sign(s) * Math.pow(Math.abs(s), 0.7) * d * k); }));
    for (let j = 0; j < liv.length - 1; j++) for (let i = 0; i < n; i++) { const q = [P[j][i], P[j][(i + 1) % n], P[j + 1][(i + 1) % n], P[j + 1][i]], nn = q[1].clone().sub(q[0]).cross(q[3].clone().sub(q[0])).normalize(); if (nn.dot(V(q[0].x, 0, q[0].z)) < 0) nn.negate(); f.faccia(q, 'opaco', { c: '#d9c29a', n: Array(4).fill(nn) }); }
    for (let i = 1; i < n - 1; i++) f.faccia([P[0][0], P[0][i], P[0][i + 1]], 'opaco', { c: '#b8a078', n: Array(3).fill(V(0, -1, 0)) });
    for (const s of [-1, 1]) f.tubo([[-0.06, -0.09, s * 0.022], [-0.045, -0.03, s * 0.012], [0, 0, s * 0.004], [0.045, -0.03, s * 0.012], [0.06, -0.09, s * 0.022]], 0.004, 6, 'opaco', { c: '#8a6a42' });
    f.tornio([[0.03, 0], [0, 0.0005]], 16, 'opaco', { c: '#8c2a24', at: [0, -0.23, 0.088], rot: [PI / 2, 0, 0] });
    return m(0.8, 'manici, in cima (il sacchetto pende sotto)');
  },
  anello(f) {
    f.tubo(giro(32, 0.0095, 0), 0.0012, 8, M, { chiuso: true, c: '#f0c35a' });
    f.tornio([[0.0014, 0.0102], [0.0028, 0.0128]], 8, M, { c: '#f0c35a', liscio: false });
    f.tornio([[0, 0.0108], [0.0032, 0.0132], [0.0022, 0.0146], [0, 0.0148]], 8, G, { c: '#eef8ff', liscio: false });
    return m(0.005, 'centro del cerchio (dito)');
  },
  occhiali(f) {
    const c = '#2a1a12';
    for (const s of [-1, 1]) {
      const o = Array.from({ length: 24 }, (_, i) => { const a = i / 24 * 2 * PI, x = Math.cos(a), y = Math.sin(a); return [s * 0.035 + Math.sign(x) * Math.pow(Math.abs(x), 0.75) * 0.027, Math.sign(y) * Math.pow(Math.abs(y), 0.75) * 0.019 + (y > 0 ? 0.002 : 0), 0]; });
      f.tubo(o, 0.0024, 6, G, { chiuso: true, c });
      f.lastra(o.map(p => [p[0], p[1]]), 0.0008, null, { mat: 'vetro', senzaFianchi: true, senzaRetro: true, stira: true });
      f.tubo([[s * 0.061, 0.01, 0], [s * 0.068, 0.012, -0.012], [s * 0.069, 0.012, -0.09], [s * 0.067, 0.002, -0.12], [s * 0.064, -0.02, -0.14]], 0.0022, 6, G, { c });
      f.palla(0.0035, M, { at: [s * 0.012, -0.008, -0.006], scala: [0.6, 1.4, 0.8] });
    }
    f.tubo([[-0.009, 0.008, 0], [0, 0.014, 0.002], [0.009, 0.008, 0]], 0.0022, 6, G, { c });
    return m(0.03, 'ponte davanti; aste verso -z');
  },
  chiave_inglese(f) {
    const testa = (y, r, a0) => { const P = []; for (let i = 0; i <= 12; i++) { const a = a0 + 0.55 + i / 12 * (2 * PI - 1.1); P.push([Math.cos(a) * r, y + Math.sin(a) * r]); } for (const k of [-0.55, 0.55]) { } const d = [Math.cos(a0), Math.sin(a0)], q = [-d[1], d[0]], w = r * 0.5; P.push([d[0] * r * 0.8 - q[0] * w, y + d[1] * r * 0.8 - q[1] * w], [-d[0] * r * 0.25 - q[0] * w, y - d[1] * r * 0.25 - q[1] * w], [-d[0] * r * 0.25 + q[0] * w, y - d[1] * r * 0.25 + q[1] * w], [d[0] * r * 0.8 + q[0] * w, y + d[1] * r * 0.8 + q[1] * w]); f.lastra(P, 0.008, M, { c: '#c4c8cc' }); };
    testa(0.14, 0.027, PI / 2 + 0.26); testa(-0.085, 0.021, -PI / 2 + 0.26);
    f.lastra([[-0.009, -0.07], [0.009, -0.07], [0.012, 0.118], [-0.012, 0.118]], 0.006, M, { c: '#b8bcc2' });
    f.scatola(0.008, 0.12, 0.0005, L, { at: [0, 0.02, 0.0032], c: '#8a8e94', r: 0 });
    return m(0.3, 'gambo');
  },
  martelletto(f) {
    f.tornio([[0, -0.07], [0.015, -0.068], [0.016, -0.05], [0.011, -0.035], [0.012, 0.03], [0.009, 0.15], [0.01, 0.185]], 14, 'legno', { c: '#8a5030' });
    f.tornio([[0, -0.052], [0.022, -0.05], [0.025, -0.04], [0.021, -0.032], [0.021, -0.022], [0.026, -0.014], [0.026, 0.014], [0.021, 0.022], [0.021, 0.032], [0.025, 0.04], [0.022, 0.05], [0, 0.052]], 18, 'legno', { c: '#7a4428', at: [0, 0.195, 0], rot: [PI / 2, 0, 0] });
    for (const z of [-0.027, 0.027]) f.tornio([[0.0222, -0.004], [0.0222, 0.004]], 18, M, { c: '#d8b060', at: [0, 0.195, z], rot: [PI / 2, 0, 0] });
    return m(0.3, 'manico, testa verso +y');
  },
  piatto_pasta(f) {
    f.tornio([[0, 0.004], [0.075, 0.004], [0.082, 0], [0.09, 0.006], [0.135, 0.026], [0.137, 0.03], [0.128, 0.03], [0.088, 0.014], [0, 0.012]], 32, G, { c: cer });
    f.tornio([[0.074, 0.012], [0.066, 0.02], [0.046, 0.03], [0.022, 0.039], [0, 0.041]], 20, 'pasta', { c: '#d8c090' });
    const alto = r => r > 0.066 ? 0.017 : r > 0.046 ? 0.02 + (0.066 - r) / 0.02 * 0.01 : r > 0.022 ? 0.03 + (0.046 - r) / 0.024 * 0.009 : 0.04;
    for (let i = 0; i < 46; i++) { const a = i * 2.39, r = Math.sqrt((i + 0.5) / 46) * 0.067, x = Math.cos(a) * r, z = Math.sin(a) * r, d = a + PI / 2 + caso(-0.9, 0.9), curva = caso(-0.01, 0.01), su = caso(0.001, 0.005);
      f.tubo([0, 1, 2, 3].map(k => { const t = (k - 1.5) * 0.014, c = (k === 1 || k === 2) ? curva : 0, px = x + Math.cos(d) * t - Math.sin(d) * c, pz = z + Math.sin(d) * t + Math.cos(d) * c; return [px, alto(Math.hypot(px, pz)) + su, pz]; }), 0.0019, 3, 'pasta', { c: i % 3 ? '#ffe9a8' : '#f0c870' }); }
    for (let i = 0; i < 16; i++) { const a = i * 2.39, r = Math.sqrt((i + 0.5) / 16) * 0.034; f.palla(caso(0.007, 0.011), G, { at: [Math.cos(a) * r, alto(r) + 0.004, Math.sin(a) * r], scala: [1.2, 0.45, 1], rot: [0, a, 0], c: i % 3 ? '#a81c0a' : '#c8381a' }); }
    for (const [x, a] of [[-0.008, 0.6], [0.01, 2.4]]) f.palla(0.014, L, { at: [x, 0.053, 0.004], scala: [1, 0.14, 0.55], rot: [0, a, 0.25], c: '#3f7a22', liv: 1 });
    return m(0.7, 'sotto il piatto, al centro');
  },
  forchetta(f) {
    f.tubo([[0, -0.075, 0], [0, -0.06, 0], [0, 0.0, 0], [0, 0.04, 0.002], [0, 0.058, 0.006]], [0.0062, 0.0065, 0.0035, 0.003, 0.0035], 8, M);
    f.lastra([[-0.003, 0.056], [0.003, 0.056], [0.012, 0.072], [0.012, 0.082], [-0.012, 0.082], [-0.012, 0.072]], 0.0022, M, { at: [0, 0, 0.0065] });
    for (const x of [-0.0098, -0.0033, 0.0033, 0.0098]) f.tubo([[x, 0.081, 0.0065], [x, 0.104, 0.0085], [x, 0.122, 0.0125]], [0.0022, 0.0018, 0.0005], 6, M);
    return m(0.05, 'manico, punte verso +y');
  },
  cornetto(f) { f.dentro([0, -0.022, 0], [0, 0, 0], () => cornetto(f)); return m(0.07, 'centro'); },
  vassoio(f) {
    f.tornio([[0, -0.004], [0.17, -0.004], [0.185, 0.0], [0.192, 0.018], [0.186, 0.02], [0.178, 0.004], [0, 0.004]], 36, M, { c: '#c8ccd0' });
    f.tubo(giro(36, 0.189, 0.019), 0.0035, 6, M, { chiuso: true });
    return m(0.45, 'sotto, al centro (piano a y=0.004)');
  },
  bastone(f) {
    f.tubo([[0, -0.86, 0], [0, -0.4, 0], [0, -0.04, 0], [0, 0.0, 0.002], [0, 0.03, 0.02], [0, 0.038, 0.055], [0, 0.022, 0.088], [0, -0.008, 0.096]], [0.0095, 0.011, 0.013, 0.014, 0.0145, 0.014, 0.0135, 0.013], 10, 'legno', { c: '#8a5830' });
    f.tornio([[0, -0.89], [0.015, -0.888], [0.016, -0.87], [0.012, -0.845]], 10, 'opaco', { c: '#181818' });
    f.tornio([[0.0145, -0.07], [0.0145, -0.05]], 12, M, { c: '#d8b060' });
    return m(0.4, 'manico ricurvo; punta a y=-0.89');
  },
  valvola_ruota(f) {
    const c = '#b02a20';
    f.tubo(giro(28, 0.11, 0).map(p => [p[0], p[2], 0]), 0.014, 8, G, { chiuso: true, c });
    for (let i = 0; i < 5; i++) { const a = i / 5 * 2 * PI + PI / 2; f.tubo([[0, 0, -0.02], [Math.cos(a) * 0.06, Math.sin(a) * 0.06, -0.006], [Math.cos(a) * 0.105, Math.sin(a) * 0.105, 0]], 0.008, 6, G, { c }); }
    f.tornio([[0, -0.01], [0.026, -0.008], [0.024, 0.022], [0.012, 0.03], [0, 0.031]], 12, G, { c, at: [0, 0, -0.02], rot: [PI / 2, 0, 0] });
    f.tornio([[0.011, -0.09], [0.011, 0], [0.018, 0.002], [0.018, 0.012], [0, 0.013]], 6, M, { c: '#8a8c8e', at: [0, 0, -0.02], rot: [PI / 2, 0, 0], liscio: false });
    return m(1.1, 'centro della ruota, asse lungo z');
  },
  macchina_foto(f) {
    f.scatola(0.13, 0.072, 0.045, 'opaco', { at: [0, 0, 0], c: '#181a1c', r: 0.008 });
    f.scatola(0.131, 0.018, 0.046, M, { at: [0, 0.043, 0], c: '#b8bcc0', r: 0.005 });
    f.scatola(0.028, 0.076, 0.016, 'opaco', { at: [0.05, -0.001, 0.028], c: '#101010', r: 0.007 });
    f.scatola(0.042, 0.02, 0.038, M, { at: [-0.008, 0.059, 0], c: '#a8acb0', r: 0.006 });
    f.scatola(0.02, 0.012, 0.002, G, { at: [-0.008, 0.059, -0.0195], c: '#0a0c10', r: 0 });
    f.tornio([[0.035, 0], [0.035, 0.008], [0.031, 0.01], [0.031, 0.03], [0.033, 0.032], [0.033, 0.05], [0.027, 0.053], [0.024, 0.047]], 24, L, { c: '#141416', at: [-0.008, -0.004, 0.02], rot: [PI / 2, 0, 0] });
    f.tornio([[0.0352, 0.001], [0.0352, 0.006]], 24, M, { at: [-0.008, -0.004, 0.02], rot: [PI / 2, 0, 0] });
    f.tornio([[0.024, 0.047], [0.014, 0.052], [0, 0.0535]], 24, G, { c: '#1a2c48', at: [-0.008, -0.004, 0.02], rot: [PI / 2, 0, 0] });
    f.tornio([[0.008, 0], [0.008, 0.008], [0, 0.009]], 14, M, { at: [0.046, 0.051, 0.004] });
    f.tornio([[0.012, 0], [0.012, 0.007], [0, 0.0075]], 16, M, { c: '#888', at: [-0.046, 0.051, 0] });
    f.scatola(0.07, 0.046, 0.001, G, { at: [-0.012, -0.004, -0.0232], c: '#0c141c', r: 0 });
    return m(0.55, 'centro; obiettivo verso +z (chi fotografa la tiene davanti al viso)');
  },
};
