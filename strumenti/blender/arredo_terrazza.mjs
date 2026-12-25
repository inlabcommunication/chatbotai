// Tavoli apparecchiati, sedie intrecciate e lampade da terra per le terrazze dei ristoranti: tutto disegnato da noi, senza fotografie di partenza.
import sharp from 'sharp'; import { V } from './arredo_base.mjs';
const PI = Math.PI, BI = '#f4efe6', SC = '#2e2a29', cil = (r, h, e = {}) => ({ urto: { tipo: 'cilindro', r, h }, ...e }), sca = (x, y, z, e = {}) => ({ urto: { tipo: 'scatola', m: [x, y, z] }, ...e });
export async function matTerrazza() {
  const q = 12.5; let s = `<rect width="100" height="100" fill="#1d1a19"/>`; for (let j = 0; j < 8; j++) for (let i = 0; i < 8; i++) { const x = i * q, y = j * q; s += (i + j) % 2 ? `<rect x="${x + .6}" y="${y + 2}" width="${q - 1.2}" height="8.5" rx="2" fill="#f0ece8"/><rect x="${x + .6}" y="${y + 3}" width="${q - 1.2}" height="2.2" fill="#ffffff"/>` : `<rect x="${x + 2}" y="${y + .6}" width="8.5" height="${q - 1.2}" rx="2" fill="#c9c4bf"/><rect x="${x + 3}" y="${y + .6}" width="2.2" height="${q - 1.2}" fill="#e2ddd8"/>`; }
  const luce = await sharp({ create: { width: 16, height: 16, channels: 3, background: '#fff6e6' } }).png().toBuffer();
  return { tessere: { intreccio: { lato: 256, m: .16, ruvido: .55, grana: .02, svg: s }, stoffa: { lato: 128, colore: '#ececec', ruvido: .9, grana: .05, m: .5 }, liscio: { lato: 64, colore: '#ececec', ruvido: .4, grana: .02, m: 1 } }, ombra: false, materiali: { atlante: { nome: 'terrazza' }, luce: { col: luce, ruvido: .5, emissivo: 1.1 } } };
}
/** tovaglia: piano piu' orlo che scende a onde; r(a) = raggio del bordo del tavolo nella direzione a */
function tovaglia(f, r, y, giu) {
  const N = 40, P = (i, k) => { const a = i / N * 2 * PI, R = r(a) + .012 + k * (.035 + .022 * Math.sin(a * 12)); return V(Math.sin(a) * R, y - k * (giu + .05 * Math.cos(a * 4)), Math.cos(a) * R); }, nn = i => { const a = i / N * 2 * PI, d = .5 * Math.cos(a * 12); return V(Math.sin(a) + Math.cos(a) * d, .12, Math.cos(a) - Math.sin(a) * d).normalize(); }, su = V(0, 1, 0), c = V(0, y, 0);
  for (let i = 0; i < N; i++) { f.faccia([c, P(i, 0), P(i + 1, 0)], 'stoffa', { c: BI, n: [su, su, su] }); f.faccia([P(i, 1), P(i + 1, 1), P(i + 1, 0), P(i, 0)], 'stoffa', { c: BI, n: [nn(i), nn(i + 1), nn(i + 1), nn(i)] }); }
}
const coperto = (f, x, z, y) => { f.tornio([[.07, y], [.115, y + .012], [.12, y + .016], [0, y + .008]], 14, 'liscio', { c: '#ffffff', at: [x, 0, z] }); f.tornio([[.028, y], [.006, y + .008], [.006, y + .07], [.034, y + .11], [.032, y + .16], [0, y + .12]], 8, 'liscio', { c: '#dfe8ea', at: [x + .16, 0, z * .55] }); };
export const terrazza = {
  tavolo_tovaglia(f) { const q = .42; tovaglia(f, a => q / Math.max(Math.abs(Math.sin(a)), Math.abs(Math.cos(a))), .755, .3); for (const x of [-1, 1]) for (const z of [-1, 1]) f.scatola(.055, .72, .055, 'liscio', { at: [x * .34, .36, z * .34], c: '#4a3423', r: .006 }); for (const s of [-1, 1]) coperto(f, 0, s * .25, .756); f.tornio([[.03, .756], [.03, .83], [0, .83]], 10, 'luce', { mat: 'luce' }); return sca(.43, .38, .43, { massa: 14 }); },
  tavolo_tondo(f) { tovaglia(f, () => .6, .755, .28); f.tornio([[.26, 0], [.26, .03], [.05, .06], [.05, .73]], 12, 'liscio', { c: '#4a3423' }); for (const a of [0, PI / 2, PI, PI * 1.5]) coperto(f, Math.sin(a) * .4, Math.cos(a) * .4, .756); f.tornio([[.03, .756], [.03, .83], [0, .83]], 10, 'luce', { mat: 'luce' }); return cil(.6, .76, { massa: 20 }); },
  sedia_intreccio(f) {
    const c = SC; for (const x of [-1, 1]) { f.barra([[x * .2, .44, .2], [x * .215, 0, .22]], [.034, .024], [.034, .024], 'liscio', { c }); f.barra([[x * .2, .44, -.2], [x * .215, 0, -.25]], [.034, .024], [.034, .024], 'liscio', { c }); f.barra([[x * .205, .42, -.2], [x * .21, .66, -.235], [x * .205, .9, -.285]], .034, .03, 'liscio', { c }); }
    f.scatola(.46, .05, .46, 'intreccio', { at: [0, .445, 0], c: '#4a4442', r: .012 }); f.scatola(.4, .4, .022, 'intreccio', { at: [0, .69, -.242], rot: [-.15, 0, 0], c: '#4a4442', r: .006 }); f.scatola(.44, .04, .034, 'liscio', { at: [0, .9, -.283], c, r: .01 }); return cil(.25, .9, { massa: 4, siedi: [[0, .47, 0, 0]] });
  },
  lampada_terra(f) { f.tornio([[.17, 0], [.17, .015], [.02, .03], [.018, 1.3]], 18, 'liscio', { c: '#fbfbf9' }); f.tornio([[.22, 1.26], [.13, 1.64], [0, 1.65]], 20, 'luce', { mat: 'luce' }); f.tornio([[0, 1.262], [.215, 1.264]], 20, 'luce', { mat: 'luce' }); return cil(.17, 1.65, { luce: [0, 1.4, 0], massa: 6 }); },
};
