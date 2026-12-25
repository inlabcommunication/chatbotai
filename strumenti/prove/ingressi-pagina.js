// Pagina per ingressi.mjs: cerca a piedi (e in auto dove serve) una via libera dalla strada fino a ogni ingresso
import '../../app/prova-gioco.js'; import { posto, LUOGHI } from '../../app/gioco/luoghi.js';
const attesa = ms => new Promise(r => setTimeout(r, ms));
/** allarga a macchia d'olio da (x0,z0) finche' tocca (x1,z1): passo della griglia .5 m, persona larga 2R */
function cerca(G, x0, z0, x1, z1, R, arrivo, passo = .5, margine = 45) {
  const U = G.citta.urti, T = G.T, ax = Math.min(x0, x1) - margine, az = Math.min(z0, z1) - margine, nx = Math.ceil((Math.abs(x1 - x0) + margine * 2) / passo), nz = Math.ceil((Math.abs(z1 - z0) + margine * 2) / passo), visto = new Uint8Array(nx * nz), quota = new Float32Array(nx * nz), da = new Int32Array(nx * nz).fill(-1);
  const libero = (X, Z, h) => { const q = { x: X, z: Z }; return U.respingi(q, R, h, h + 1.5, .34, 1) <= .03; }, ind = (x, z) => Math.round((x - ax) / passo) + Math.round((z - az) / passo) * nx, coda = [ind(x0, z0)]; visto[coda[0]] = 1; quota[coda[0]] = T.altezza(x0, z0); let meglio = 1e9, dove = null;
  for (let c = 0; c < coda.length; c++) { const k = coda[c], i = k % nx, j = (k / nx) | 0, X = ax + i * passo, Z = az + j * passo, d = Math.hypot(X - x1, Z - z1); if (d < meglio) { meglio = d; dove = [+X.toFixed(1), +Z.toFixed(1)]; } if (d < arrivo) { let n = 0, q = k; while (da[q] >= 0) { q = da[q]; n++; } return { ok: true, metri: +(n * passo).toFixed(0), celle: coda.length }; }
    for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const I = i + a, J = j + b; if (I < 0 || J < 0 || I >= nx || J >= nz) continue; const m = I + J * nx; if (visto[m]) continue; const XX = ax + I * passo, ZZ = az + J * passo, h = T.altezza(XX, ZZ, quota[k] + .6); if (Math.abs(h - quota[k]) > .5) continue; if (!libero(XX, ZZ, h)) continue; visto[m] = 1; quota[m] = h; da[m] = k; coda.push(m); } }
  return { ok: false, manca: +meglio.toFixed(1), dove, celle: coda.length };
}
window.ingressi = async solo => {
  const G = window.G || globalThis.G, o = {}, voci = {}; for (const id in LUOGHI) voci[id] = posto(G, id);
  for (const id in G.citta.locali || {}) { const L = G.citta.locali[id]; voci['locale ' + id] = { x: L.davanti?.x ?? L.x, z: L.davanti?.z ?? L.z }; }
  for (const id in G.citta.posti || {}) for (const p of G.citta.posti[id].porte || []) voci['porta ' + id + ' ' + (p.nome || '')] = { x: p.x + Math.sin(p.r || 0) * 1.6, z: p.z + Math.cos(p.r || 0) * 1.6 };
  for (const id in voci) { if (solo && !solo.split(',').some(s => id.includes(s))) continue; const q = voci[id]; if (!q || !isFinite(q.x)) { o[id] = 'senza posto'; continue; } G.fuoco.set(q.x, 0, q.z); await G.citta.prepara(q.x, q.z); for (let i = 0; i < 6; i++) { G.passo(1 / 30); await attesa(5); }
    let v = G.rete.vicina(q.x, q.z, 3), da = v ? { x: v.x, z: v.z } : q; const P = G.rete.percorso({ x: -205, z: -226 }, q, true); if (P.length > 1) { const u = P.at(-1); da = { x: u[0], z: u[1] }; }
    const R = cerca(G, da.x, da.z, q.x, q.z, .3, 1.2); o[id] = { x: +q.x.toFixed(1), z: +q.z.toFixed(1), strada: [+da.x.toFixed(1), +da.z.toFixed(1)], ...R }; }
  // l'auto fino al parcheggio della Masseria, dalla fine dell'asfalto
  if (!solo || 'auto'.includes(solo)) { G.fuoco.set(625, 0, 2200); await G.citta.prepara(625, 2200); for (let i = 0; i < 6; i++) { G.passo(1 / 30); await attesa(5); } const P = G.rete.percorso({ x: 500, z: 1950 }, { x: 630, z: 2240 }, true); o['auto Masseria'] = { punti: P.slice(-6).map(p => p.map(v => +v.toFixed(1))), ...cerca(G, 618.7, 2130.4, P.at(-1)[0], P.at(-1)[1], 1.05, 1.5) }; }
  return o;
};
