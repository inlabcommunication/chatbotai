// Dal GLB di Blender al pacco del gioco: scheletro unico, materiale giusto, meta. node strumenti/persone/persona_finale.mjs nome
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs'; import { execFileSync } from 'node:child_process'; import { join, dirname } from 'node:path'; import { fileURLToPath } from 'node:url';
import sharp from 'sharp'; import { io, impacca } from '../impacca.mjs'; import { normalizzaPersona } from './scheletro.mjs';
const QUI = dirname(fileURLToPath(import.meta.url)), L = '/opt/lavoro/persone/lav/', nome = process.argv[2];
const C = JSON.parse(execFileSync('python3', ['-c', `import sys,json;sys.path.insert(0,${JSON.stringify(join(QUI, '../blender'))});from persone_elenco import ELENCO;print(json.dumps(ELENCO[${JSON.stringify(nome)}]))`], { encoding: 'utf8' })), M = JSON.parse(readFileSync(L + nome + '_misure.txt', 'utf8'));
const x = await io(), d = await x.read(L + nome + '.glb'), r = normalizzaPersona(d, { ossa: C.ossa || 'ridotte' });
for (const m of d.getRoot().listMaterials()) if (m.getName() === 'persona') m.setAlphaMode('MASK').setAlphaCutoff(.4).setDoubleSided(true).setMetallicFactor(0).setNormalScale(1);
// senza zone tingibili la maschera COLOR_0 non serve (three la userebbe come colore: tutto nero)
if (!C.tinte && !C.zone) for (const m of d.getRoot().listMeshes()) for (const p of m.listPrimitives()) p.setAttribute('COLOR_0', null);
for (const m of d.getRoot().listMeshes()) for (const p of m.listPrimitives()) { const a = p.getAttribute('NORMAL').getArray(); for (let i = 0; i < a.length; i++) a[i] = Math.round(a[i] * 100) / 100; } // normali arrotondate: pesano meta
for (const n of d.getRoot().listNodes()) n.setExtras({}); for (const n of d.getRoot().listMeshes()) n.setExtras({});
const meta = { sesso: C.sesso, eta: C.eta, altezza: M.altezza, ruolo: C.ruolo || null, tinte: C.tinte || {}, ...(C.meta || {}) };
const esce = join(QUI, '../../risorse/persone', nome + '.json'), i = await impacca(d, esce, { tex: C.lato || 1024, q: C.q || 80, bitPos: C.ossa === 'piene' ? 13 : 12, meta, tieniNodi: true });
// le immagini le ricomprimo io dai PNG: impacca le farebbe tre volte piu pesanti (trasparenza)
{ const pc = JSON.parse(readFileSync(esce, 'utf8')), b = Buffer.from(pc.dati, 'base64'), l = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + l)), bin = b.subarray(28 + l), nuove = new Map(), pezzi = []; let o = 0;
  for (const g of j.images) nuove.set(g.bufferView, await sharp(L + g.name + '.png').webp({ quality: g.name.endsWith('_c') ? C.q || 84 : 80, alphaQuality: 95, effort: 6 }).toBuffer());
  j.bufferViews.forEach((v, k) => { const e = v.extensions?.EXT_meshopt_compression || v, q = nuove.get(k) || bin.subarray(e.byteOffset || 0, (e.byteOffset || 0) + e.byteLength); e.byteOffset = o; e.byteLength = q.length; const r = (4 - q.length % 4) % 4; pezzi.push(q, Buffer.alloc(r)); o += q.length + r; });
  j.buffers[0].byteLength = o; let t = Buffer.from(JSON.stringify(j)); t = Buffer.concat([t, Buffer.alloc((4 - t.length % 4) % 4, 32)]); const h = Buffer.alloc(20), h2 = Buffer.alloc(8); h.write('glTF', 0); h.writeUInt32LE(2, 4); h.writeUInt32LE(28 + t.length + o, 8); h.writeUInt32LE(t.length, 12); h.write('JSON', 16); h2.writeUInt32LE(o, 0); h2.write('BIN\0', 4);
  const f = Buffer.concat([h, t, h2, ...pezzi]); pc.kb = i.kb = Math.round(f.length / 1024); pc.dati = f.toString('base64'); writeFileSync(esce, JSON.stringify(pc)); }
console.log(nome, 'tri', M.triangoli, M.lod1, 'kb', i.kb, 'ossa', r.ossa, 'alto', M.altezza);
