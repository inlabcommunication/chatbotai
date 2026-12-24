import { pagina } from '/home/user/chatbotai/game/strumenti/prove/pagina.mjs';
const p = await pagina('app/prova-gioco.js', { w: 640, h: 400, attesa: 110000 }), P = p.P;
await P.evaluate(() => window.avvia({ q: 'media', moduli: [], stato: { ora: 15, giorno: 1 } }));
const r = await P.evaluate(async () => { const C = G.citta, box = [[-126, -470, -90, -430], [305, -45, 430, 140], [630, 180, 745, 290], [88, -20, 172, 96]], O = []; const ALB = []; 
 const piglia = (v, n, prof = 0) => { if (!v || prof > 4) return; };
 for (const [x0, z0, x1, z1] of box) { const P0 = C.pezzi, R = []; for (const id of [C.T.pezzoDi((x0+x1)/2,(z0+z1)/2)]) { const q = Array.isArray(P0) ? P0[id] : P0.get?.(id) ?? P0[id]; O.push(q && Object.entries(q).map(([k, v]) => k + ':' + (Array.isArray(v) ? 'arr' + v.length + ' ' + (typeof v[0] === 'object' ? Object.keys(v[0] || {}).join() : v[0]) : typeof v)).join(' | ')); } 
  const cose = C.cose, e = cose instanceof Map ? [...cose.values()].flat() : Object.values(cose).flat(); O.push(e.filter(o => { const x = o.x ?? o[1], z = o.z ?? o[2]; return x > x0 && x < x1 && z > z0 && z < z1; }).map(o => [o.n || o.nome || o.t || o[0], Math.round(o.x ?? o[1]), Math.round(o.z ?? o[2])].join(':')).join(' ')); }
 O.push(Object.keys(C.lotti.alberi).join(' ')); return O; });
console.log(r.join('\n')); await p.chiudi(); process.exit(0);
