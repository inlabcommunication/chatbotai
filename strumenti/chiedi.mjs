// Una domanda al mondo gia costruito: node strumenti/chiedi.mjs 'espressione con S.citta'
import { build } from 'esbuild'; import { apri, servi } from './browser.mjs';
const b = await build({ entryPoints: ['app/prova-citta.js'], bundle: true, write: false, format: 'iife', logLevel: 'error' }); const s = await servi('.', { '/index.html': '<!doctype html><meta charset=utf-8><body style="margin:0"><script src="/x.js"></script>', '/x.js': b.outputFiles[0].text }), br = await apri({ w: 320, h: 180 }), P = br.pagina; P.setDefaultTimeout(100000); await P.goto(s.url); await P.waitForFunction(() => window.pronto); await P.evaluate(o => window.avvia(o), { w: 320, h: 180, q: 'bassa' });
console.log(await P.evaluate(process.argv[2])); await br.chiudi(); s.chiudi(); process.exit(0);
