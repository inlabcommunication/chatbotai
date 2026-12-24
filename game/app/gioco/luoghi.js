// Dove stanno le cose della storia. I nomi sono quelli del gioco vecchio; i punti veri li danno, se ci sono, gli altri moduli (interni, attivita) e i luoghi della citta.
const giro = a => Math.atan2(Math.sin(a), Math.cos(a));
/** nome da mostrare, dove cercarlo (nomi usati dagli altri moduli) e, solo di riserva, un punto vicino a cui prendere il portone piu vicino */
export const LUOGHI = {
  mixo: { nome: 'Mixò', cerca: ['mixo'], riserva: [-8, -227] }, ottica: { nome: 'VisionOttica', cerca: ['ottica', 'visionottica'], riserva: [-60, -293] }, arteoro: { nome: 'Arte Oro', cerca: ['arteoro', 'arte_oro', 'orafo'], riserva: [-214, -330] }, diram: { nome: 'DIRAM', cerca: ['diram'], riserva: [110, -172] },
  sublime: { nome: 'Sublime Tentazione', cerca: ['sublime', 'pasticceria'], riserva: [-150, -59] }, inlab: { nome: 'InLab Communication', cerca: ['inlab'], riserva: [100, -228] }, sacramento: { nome: 'Masseria Sacramento', luogo: 'masseria', porta: 'ristorante' }, casa: { nome: 'Casa tua', luogo: 'masseria', porta: 'casa' }, masseria: { nome: 'Masseria Sacramento', luogo: 'masseria', porta: 'ristorante' },
  padel: { nome: 'Pala Padel', luogo: 'padel' }, castello: { nome: 'Castello', luogo: 'castello' }, comune: { nome: 'Comune', luogo: 'comune' }, chiesa: { nome: 'Chiesa Madre', luogo: 'chiesa_madre' }, stazione: { nome: 'Stazione', luogo: 'stazione' }, locomotiva: { nome: 'Locomotiva', punto: [-180, -186] }, arrivo: { nome: 'Piazza della locomotiva', punto: [-205, -226], r: 1.57 }, santuario: { nome: 'Santuario', punto: [-225, -715] }, distributore: { nome: 'Distributore', punto: [-5, 500] }, viadotto: { nome: 'Ponte sulla gravina', punto: [-268, -201] },
};
const memo = new Map();
/** cerca un'attivita fra quelle messe dagli altri moduli */
function daiModuli(G, id, L) { for (const M of [G.attivita, G.interni]) for (const k of L.cerca || [id]) { const q = M?.luogo?.(k) || M?.posto?.(k) || M?.luoghi?.[k] || M?.posti?.[k] || M?.negozi?.[k]; const p = q?.porta || q; if (p && isFinite(p.x) && isFinite(p.z)) return { x: p.x, z: p.z, y: p.y, r: p.r ?? q.r ?? 0 }; } return null; }
/** {x,z,r,nome,via, porta:{x,z,r}}: il punto davanti all'ingresso dove ci si mette; r = verso la porta */
export function posto(G, id) {
  if (typeof id === 'object') return { nome: '', r: 0, ...id }; const L = LUOGHI[id] || { nome: id, cerca: [id] }; let porta = L.cerca ? daiModuli(G, id, L) : null; const k = id + (porta ? '+' + porta.x.toFixed(1) : ''); if (memo.get(k)?.G === G) return memo.get(k).p;
  let p; if (!porta && L.luogo) { const q = G.citta.posti[L.luogo]; porta = q?.porte.find(a => a.nome === L.porta) || q?.porte[0]; if (!porta && q) porta = { x: q.x, z: q.z, r: q.r }; }
  if (!porta && L.riserva) { let m = 1e9; for (const a of G.citta.porte) { const d = Math.hypot(a.x - L.riserva[0], a.z - L.riserva[1]); if (d < m && a.r !== undefined) { m = d; porta = a; } } }
  if (porta) { const d = 1.9, x = porta.x + Math.sin(porta.r) * d, z = porta.z + Math.cos(porta.r) * d; p = { x, z, r: giro(porta.r + Math.PI), porta: { x: porta.x, z: porta.z, r: porta.r } }; } else { const [x, z] = L.punto || [G.fuoco.x, G.fuoco.z], v = G.rete.vicina(x, z, 3); p = { x, z, r: L.r ?? (v ? Math.atan2(v.x - x, v.z - z) : 0) }; }
  p.nome = L.nome; p.id = id; p.via = G.rete.nomeVia(p.x, p.z); memo.set(k, { G, p }); return p;
}
/** punto della strada piu vicino a un luogo, con la direzione di marcia; lato = scarto verso destra */
export function strada(G, id, lato = 0) { const p = posto(G, id), v = G.rete.vicina(p.x, p.z, 4, A => A.k !== 'vicolo' || A.c >= 3) || G.rete.vicina(p.x, p.z, 8); if (!v) return { x: p.x, z: p.z, r: 0, dx: 0, dz: 1 }; const q = G.rete.lungo(v.arco, v.d); return { x: v.x - q.dz * lato, z: v.z + q.dx * lato, r: Math.atan2(q.dx, q.dz), dx: q.dx, dz: q.dz, arco: v.arco, d: v.d, nome: p.nome }; }
/** posto per lasciare un veicolo vicino a un luogo: prima i parcheggi veri, poi il bordo della strada */
export function parcheggio(G, id, auto, salta = 0) {
  const p = posto(G, id), occ = q => G.veicoli.tutti.some(v => Math.hypot(v.pos.x - q[0], v.pos.z - q[1]) < 4.6), l = G.rete.posti.map(q => [Math.hypot(q[0] - p.x, q[1] - p.z), q]).filter(([d, q]) => d < 60 && d > 3 && !occ(q)).sort((a, b) => a[0] - b[0]); for (const [, q] of l.slice(salta, salta + 6)) if (puntoLibero(G, q[0], q[1], { auto, r: q[2], giri: 0 })) return { x: q[0], z: q[1], r: q[2] };
  const s = strada(G, id); for (const d of [8, -8, 14, -14, 20, -20, 28]) { const q = G.rete.lungo(s.arco, s.d + d), lato = Math.max(1, s.arco.c / 2 - 1), x = q.x - q.dz * lato, z = q.z + q.dx * lato; if (!occ([x, z]) && puntoLibero(G, x, z, { auto, r: Math.atan2(q.dx, q.dz), giri: 0 })) return { x, z, r: Math.atan2(q.dx, q.dz) }; } return { x: s.x, z: s.z, r: s.r };
}
/** un punto libero da muri e auto vicino a (x,z). o.auto = scheda del veicolo (altrimenti persona), giri=0 prova solo li */
export function puntoLibero(G, x, z, o = {}) {
  const U = G.citta.urti, y = G.T.altezza(x, z), a = o.auto, prova = (X, Z) => { const h = G.T.altezza(X, Z, y + 2); if (Math.abs(h - y) > 3) return false; const R = a ? a.larghezza / 2 + .1 : o.raggio || .35, s = Math.sin(o.r || 0), c = Math.cos(o.r || 0); for (const k of a ? [-1, 0, 1] : [0]) { const l = a ? (a.lunghezza / 2 - R) * k : 0, q = { x: X + s * l, z: Z + c * l }; if (U.respingi(q, R, h, h + 1.5, .3, 1) > .02) return false; if (!a && G.veicoli?.respingi({ x: X, z: Z }, R, h)) return false; } return !o.no?.({ x: X, z: Z }); };
  if (prova(x, z)) return { x, z }; for (let g = 1; g <= (o.giri ?? 14); g++) for (let i = 0; i < 8 + g * 2; i++) { const t = i / (8 + g * 2) * 6.283 + g, d = g * (a ? 1.1 : .55), X = x + Math.sin(t) * d, Z = z + Math.cos(t) * d; if (prova(X, Z)) return { x: X, z: Z }; } return null;
}
/** strada a piedi (marciapiedi e strisce) da un punto all'altro: elenco [x,z] */
export function percorsoPiedi(G, da, a) {
  const R = G.rete, pn = R.pn, i0 = R.nodoPedone(da.x, da.z, 2), i1 = R.nodoPedone(a.x, a.z, 2), dir = Math.hypot(da.x - a.x, da.z - a.z); if (i0 < 0 || i1 < 0 || dir < 14) return [[da.x, da.z], [a.x, a.z]];
  const h = i => Math.hypot(pn[i].x - pn[i1].x, pn[i].z - pn[i1].z), g = new Map([[i0, 0]]), da_ = new Map(), ap = [[h(i0), i0]], ch = new Set(); let ok = i0 === i1; while (ap.length && ch.size < 4000) { let b = 0; for (let i = 1; i < ap.length; i++) if (ap[i][0] < ap[b][0]) b = i; const i = ap[b][1]; ap[b] = ap.at(-1); ap.pop(); if (ch.has(i)) continue; ch.add(i); if (i === i1) { ok = true; break; } for (const e of pn[i].v) { const j = e.a === i ? e.b : e.a, c = g.get(i) + e.l; if (ch.has(j) || (g.has(j) && g.get(j) <= c)) continue; g.set(j, c); da_.set(j, [i, e]); ap.push([c + h(j), j]); } }
  if (!ok) return R.percorso(da, a, false); const p = [[a.x, a.z]]; let i = i1; p.push([pn[i].x, pn[i].z]); while (da_.has(i) && i !== i0) { const [j, e] = da_.get(i), q = e.a === j ? [...e.p].reverse() : e.p; p.push(...q.slice(1).map(v => [v[0], v[1]])); i = j; } p.push([da.x, da.z]); p.reverse(); // via gli avanti e indietro all'inizio e alla fine
  while (p.length > 3 && Math.hypot(p[0][0] - p[2][0], p[0][1] - p[2][1]) < Math.hypot(p[1][0] - p[2][0], p[1][1] - p[2][1])) p.splice(1, 1); while (p.length > 3 && Math.hypot(p.at(-1)[0] - p.at(-3)[0], p.at(-1)[1] - p.at(-3)[1]) < Math.hypot(p.at(-2)[0] - p.at(-3)[0], p.at(-2)[1] - p.at(-3)[1])) p.splice(-2, 1); return p;
}
