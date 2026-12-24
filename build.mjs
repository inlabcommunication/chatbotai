// Prepara il gioco da consegnare.
//   node build.mjs            -> dist/sito/   (cartella da mettere online: index.html, gioco.js, risorse/)
//   node build.mjs unico      -> anche dist/gta-palagianello.html (tutto in un file solo, si apre col doppio clic)
import { build } from 'esbuild'; import { readFileSync, writeFileSync, mkdirSync, rmSync, readdirSync, statSync, copyFileSync } from 'node:fs'; import { join, dirname, extname } from 'node:path';
import { NOME } from './app/nome.js';
const FUORI = /^(prova|scarti)\//, SITO = 'dist/sito', unico = process.argv.includes('unico'), veloce = process.argv.includes('veloce');
const tutti = (d, b = '') => readdirSync(d, { withFileTypes: true }).flatMap(f => f.isDirectory() ? tutti(join(d, f.name), b + f.name + '/') : [b + f.name]), KB = n => (n / 1024).toFixed(0) + ' KB', MB = n => (n / 1048576).toFixed(1) + ' MB';
const r = await build({ entryPoints: ['app/avvio.js'], bundle: true, minify: true, write: false, format: 'iife', target: ['es2022', 'safari16'], legalComments: 'none', logLevel: 'error' }), js = r.outputFiles[0].text;
const [a, ...b] = NOME.split(' '), base = readFileSync('app/pagina.html', 'utf8').replaceAll('__NOME__', NOME).replace('__TITOLO__', b.length ? `${a} <em>${b.join(' ')}</em>` : a);
// dei materiali sciolti servono solo quelli delle stanze; quelli delle strade viaggiano gia' dentro gli "strati"
const stanze = readdirSync('app/mondo').filter(f => /^(stanze|interni|arredi|merci)/.test(f)).map(f => readFileSync('app/mondo/' + f, 'utf8')).join('\n'), serve = f => { const m = /^materiali\/(?!strati_)(.+)_[a-z]\.webp$/.exec(f); return !m || stanze.includes(`'${m[1]}'`); };
const res = tutti('risorse').filter(f => !FUORI.test(f) && serve(f)); rmSync(SITO, { recursive: true, force: true }); mkdirSync(SITO, { recursive: true });
writeFileSync(SITO + '/gioco.js', js); writeFileSync(SITO + '/index.html', base.replace('__TITOLI__', 'risorse/caratteri/titoli.woff2').replace('__TESTI__', 'risorse/caratteri/barlow-600.woff2').replace('__PACCHI__', ''));
let peso = 0; for (const f of res) { const d = `${SITO}/risorse/${f}`; mkdirSync(dirname(d), { recursive: true }); copyFileSync('risorse/' + f, d); peso += statSync(d).size; }
// i ringraziamenti alle opere altrui viaggiano sempre col gioco
const cred = readdirSync('crediti').filter(f => f.endsWith('.json')); mkdirSync(SITO + '/crediti', { recursive: true }); for (const f of cred) copyFileSync('crediti/' + f, `${SITO}/crediti/${f}`);
console.log(`${SITO}: ${res.length + cred.length + 2} file, codice ${KB(js.length)}, risorse ${MB(peso)}`);
const grossi = res.map(f => [statSync('risorse/' + f).size, f]).sort((x, y) => y[0] - x[0]); if (!veloce) console.log('i piu pesanti: ' + grossi.slice(0, 6).map(([n, f]) => `${f} ${MB(n)}`).join(', '));
if (unico) {
  // nel file unico niente immagini da 1024: la qualita' alta usa quelle da 512 (se ne accorge da sola)
  const b64 = f => readFileSync('risorse/' + f).toString('base64'), pezzi = res.filter(f => !/strati_._1024/.test(f)).map(f => `<script type="text/plain" data-p="${f}">${extname(f) === '.json' ? readFileSync('risorse/' + f, 'utf8').replaceAll('</', '<\\/') : b64(f)}</script>`);
  // i pacchi restano testo fermo nella pagina e si leggono solo quando servono
  const chiave = `<script>globalThis.__PACCHI=new Proxy({},{get(_,k){if(typeof k!=='string')return;const e=document.querySelector('script[data-p="'+k+'"]');return e?e.textContent:undefined}});</script>`;
  const h = base.replace('__TITOLI__', 'data:font/woff2;base64,' + b64('caratteri/titoli.woff2')).replace('__TESTI__', 'data:font/woff2;base64,' + b64('caratteri/barlow-600.woff2')).replace('__PACCHI__', () => pezzi.join('\n') + chiave).replace('<script src="gioco.js"></script>', () => `<script>${js.replace(/<\/script/g, '<\\/script')}</script>`);
  const nome = 'dist/' + NOME.toLowerCase().normalize('NFD').replace(/[^a-z0-9]+/g, '-') + '.html'; writeFileSync(nome, h); console.log(`${nome}: ${MB(Buffer.byteLength(h))}`);
}
