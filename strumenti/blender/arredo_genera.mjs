// Genera risorse/arredo/citta.json, mano.json e terrazza.json. Uso: node strumenti/blender/arredo_genera.mjs [citta|mano|terrazza]
import sharp from 'sharp';
import { atlante, Forma, documento, V, caso } from './arredo_base.mjs';
import { citta, matCitta } from './arredo_citta.mjs';
import { mano, matMano } from './arredo_mano.mjs';
import { terrazza, matTerrazza } from './arredo_terrazza.mjs';
import { impacca } from '../impacca.mjs';
import { fileURLToPath } from 'node:url';

const RIS = fileURLToPath(new URL('../../risorse/arredo/', import.meta.url));
for (const [nome, lista, mat, lato] of [['citta', citta, matCitta, 2048], ['mano', mano, matMano, 1024], ['terrazza', terrazza, matTerrazza, 512]]) {
  if (process.argv[2] && process.argv[2] !== nome) continue;
  const { tessere, materiali, oggetti, ombra } = await mat();
  const A = await atlante(tessere, lato), forme = [], meta = { oggetti: {} }, righe = [];
  for (const [n, fn] of Object.entries(lista)) {
    const f = new Forma(A.posti, ombra), m = fn(f) || {};
    forme.push([n, f]);
    const L = f.limiti(), r = v => +v.toFixed(3);
    meta.oggetti[n] = { urto: null, massa: 0, luce: null, siedi: [], misure: [r(L.max.x - L.min.x), r(L.max.y), r(L.max.z - L.min.z)], ...m };
    righe.push(`${n}:${f.triangoli()}`);
  }
  materiali.atlante = { ...materiali.atlante, col: A.col, nor: A.nor, arm: A.arm };
  Object.assign(meta, oggetti || {});
  const usati = new Set(forme.flatMap(([, f]) => Object.keys(f.parti)));
  const d = await documento(forme, Object.fromEntries(Object.entries(materiali).filter(([k]) => usati.has(k))));
  console.log(righe.join(' '));
  console.log(JSON.stringify(await impacca(d, RIS + nome + '.json', { tex: lato, q: 82, meta, bitPos: 14 })));
}
