// Crea un unico file giocabile: dist/vita-a-palagianello.html
import { build } from 'esbuild';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
const r = await build({ entryPoints: ['src/gioco.js'], bundle: true, loader: { '.glb': 'binary' }, minify: true, write: false });
const js = r.outputFiles[0].text.replace(/<\/script/g, '<\\/script');
const html = readFileSync('src/pagina.html', 'utf8').replace('<script src="gioco.js"></script>', () => `<script>${js}</script>`);
mkdirSync('dist', { recursive: true });
writeFileSync('dist/vita-a-palagianello.html', html);
