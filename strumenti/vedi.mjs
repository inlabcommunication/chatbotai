// Fotografa uno o piu pacchi con la luce del gioco:
//   node strumenti/vedi.mjs foto.png auto/berlina persone/uomo01@cammina:0.4:persone/animazioni ...
//   ogni voce: pacco[#nodo][@animazione[:tempo[:paccoAnimazioni]]]   opzioni: --ora 17.6 --azimut 25 --elev 12 --fov 35 --w 1200 --h 800 --colonne 6 --passo 1.5 --da x,y,z --a x,y,z --senza-suolo --lod 1 --tinte '{"vernice":"#a11"}' --rot 90
import { build } from 'esbuild'; import { apri, servi } from './browser.mjs'; import { dirname, join, resolve } from 'node:path'; import { fileURLToPath } from 'node:url';
const QUI = dirname(fileURLToPath(import.meta.url)), GIOCO = join(QUI, '..'), a = process.argv.slice(2), op = (n, d) => { const i = a.indexOf('--' + n); return i < 0 ? d : a[i + 1]; }, num = (n, d) => op(n) === undefined ? d : +op(n), vet = n => op(n)?.split(',').map(Number);
const valori = new Set(); a.forEach((v, i) => { if (v.startsWith('--') && v !== '--senza-suolo') valori.add(i + 1); });
const voci = a.filter((v, i) => !v.startsWith('--') && !valori.has(i)), foto = voci.shift();
const modelli = voci.map(v => { const [p, an] = v.split('@'), [pacco, nodo] = p.replace(/\.json$/, '').replace(/^.*risorse\//, '').split('#'), [anim, t, animDa] = (an || '').split(':'); return { pacco, nodo, anim: anim || undefined, t: t ? +t : 0, animDa, lod: num('lod'), rot: num('rot'), tinte: op('tinte') ? JSON.parse(op('tinte')) : undefined }; });
const js = (await build({ entryPoints: [join(QUI, 'lab/lab.js')], bundle: true, write: false, format: 'esm', absWorkingDir: GIOCO })).outputFiles[0].contents;
const s = await servi(GIOCO, { '/index.html': '<!doctype html><meta charset=utf-8><style>body{margin:0;background:#000}</style><script type=module src=/lab.js></script>', '/lab.js': js });
const o = { modelli, w: num('w', 1200), h: num('h', 800), ora: num('ora', 17.6), azimut: num('azimut', 25), elevazione: num('elev', 12), fov: num('fov', 35), colonne: num('colonne', 6), passo: num('passo'), aria: num('aria'), da: vet('da'), a: vet('a'), suolo: !a.includes('--senza-suolo') };
const b = await apri({ w: o.w, h: o.h });
try { await b.pagina.goto(s.url); await b.pagina.waitForFunction('window.pronto', null, { timeout: 60000 }); const r = await b.pagina.evaluate(o => window.mostra(o), o); await b.pagina.locator('canvas').screenshot({ path: resolve(foto) }); console.log(JSON.stringify(r)); if (b.errori.length) console.log('ERRORI', b.errori.slice(0, 5)); }
catch (e) { console.log('FALLITO', e.message.slice(0, 600), b.errori.slice(0, 5)); process.exitCode = 1; } finally { await b.chiudi(); s.chiudi(); }
