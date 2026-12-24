// Le foto della schermata di caricamento, scattate dentro il gioco: node strumenti/locandine.mjs <quale|tutte> [uscita] [w] [h] [q]
import { pagina } from './prove/pagina.mjs'; import sharp from 'sharp';
const [, , quale = 'tutte', out = '/tmp/loc', W = 1600, H = 900, Q = 'alta'] = process.argv;
// auto: [modello,x,z,r,tinta,opzioni]; io: {x,z,r} | {sale:0}; cam/a: [x, quota da terra, z]
const S = {
  1: { ora: 18.55, x: -190, z: -228, auto: [['maggiolina', -176, -231.2, -1.62, '#b3140f']], sale: 0, attesa: 6.5, cam: [-184.6, .8, -229.9], a: [-176.6, 1.35, -232.1], fov: 46 },
  2: { ora: 18.2, x: -200, z: -458, auto: [['toro', -196, -462, .9, null]], io: { x: -199.2, z: -460.2, r: .75 }, cam: [-188.6, .7, -455.6], a: [-200.2, 3.1, -468], fov: 46 },
  3: { ora: 21.4, x: -178, z: -228, moduli: ['gente', 'traffico', 'interni'], auto: [], io: { x: -181.4, z: -231.8, r: .4 }, cam: [-172.6, 1.15, -227.2], a: [-182.5, 1.9, -236.6], fov: 42 },
  4: { ora: 19.1, x: 640, z: 2240, auto: [['sportiva', 641, 2243.5, -2.5, null]], io: { x: 638.4, z: 2245.6, r: -2.9 }, cam: [645.6, .72, 2236.8], a: [633.6, 2.7, 2252.5], fov: 52 }
};
for (const k of quale === 'tutte' ? Object.keys(S) : quale.split(',')) { const s = S[k], t0 = Date.now(), p = await pagina('app/prova-gioco.js', { w: +W, h: +H, attesa: 100000 }), P = p.P;
  await P.evaluate(o => window.avvia(o), { q: Q, w: +W, h: +H, x: s.x, z: s.z, r: 0, moduli: s.moduli || ['gente', 'traffico'], stato: { ora: s.ora, giorno: 2 }, opz: { effetti: false } });
  const r = await P.evaluate(async s => { const a = []; for (const [n, x, z, r, tinta, o] of s.auto) { for (const v of [...G.veicoli.tutti]) if (Math.hypot(v.pos.x - x, v.pos.z - z) < 6) v.via(); a.push(await G.veicoli.crea(n, x, z, r, { ...(tinta ? { tinta } : {}), ...(o || {}) }).pronta); } const P = G.giocatore; if (s.io) P.metti(s.io.x, s.io.z, s.io.r); if (s.sale !== undefined) { const v = a[s.sale], d = v.telaio?.direzione ?? s.auto[s.sale][3]; P.metti(v.pos.x + Math.cos(d) * 1.7, v.pos.z - Math.sin(d) * 1.7, d); } await window.gioca(1.2); if (s.sale !== undefined) { P.sali(a[s.sale]); } await window.gioca(s.attesa || 1); for (const g of G.gente?.tutti || []) if (Math.hypot(g.pos.x - s.cam[0], g.pos.z - s.cam[2]) < 9 && g.persona) g.persona.g.visible = false; const y = (x, z) => G.T.altezza ? G.T.quota(x, z) : 0, c = [s.cam[0], y(s.cam[0], s.cam[2]) + s.cam[1], s.cam[2]], d = [s.a[0], y(s.a[0], s.a[2]) + s.a[1], s.a[2]]; return [await window.foto({ passa: false, cam: c, a: d, fov: s.fov }), P.stato]; }, s);
  await sharp(await P.screenshot({ type: 'png' })).webp({ quality: 74, effort: 6 }).toFile(`${out}-${k}.webp`); console.log(k, JSON.stringify(r), p.errori.slice(0, 3), ((Date.now() - t0) / 1000).toFixed(1) + ' s'); await p.chiudi(); } process.exit(0);
