// Ogni luogo si raggiunge a piedi dalla strada? E in auto il parcheggio della Masseria?   node strumenti/prove/ingressi.mjs [parte del nome,altra]
import { pagina } from './pagina.mjs';
const t0 = Date.now(), p = await pagina('strumenti/prove/ingressi-pagina.js', { attesa: 250000 }), P = p.P; let male = 0;
await P.evaluate(() => window.avvia({ x: -205, z: -226, r: 1.57, q: 'bassa', w: 320, h: 180, stato: { ora: 11 } })); const o = await P.evaluate(s => window.ingressi(s), process.argv[2] || '');
for (const [id, r] of Object.entries(o)) { if (!r.ok) male++; console.log((r.ok ? '  ok ' : '  NO ') + id.padEnd(30), JSON.stringify(r)); } console.log(male ? 'DA CORREGGERE: ' + male : 'TUTTO RAGGIUNGIBILE', ((Date.now() - t0) / 1000).toFixed(0) + ' s'); await p.chiudi(); process.exit(male ? 1 : 0);
