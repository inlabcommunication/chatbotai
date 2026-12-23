// Dal GLB di Blender al pacco del gioco: scheletro unico, materiale giusto, meta. node strumenti/persone/persona_finale.mjs nome
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs'; import { execFileSync } from 'node:child_process'; import { join, dirname } from 'node:path'; import { fileURLToPath } from 'node:url';
import { io, impacca } from '../impacca.mjs'; import { normalizzaPersona } from './scheletro.mjs';
const QUI = dirname(fileURLToPath(import.meta.url)), L = '/opt/lavoro/persone/lav/', nome = process.argv[2];
const C = JSON.parse(execFileSync('python3', ['-c', `import sys,json;sys.path.insert(0,${JSON.stringify(join(QUI, '../blender'))});from persone_elenco import ELENCO;print(json.dumps(ELENCO[${JSON.stringify(nome)}]))`], { encoding: 'utf8' })), M = JSON.parse(readFileSync(L + nome + '_misure.txt', 'utf8'));
const x = await io(), d = await x.read(L + nome + '.glb'), r = normalizzaPersona(d, { ossa: C.ossa || 'ridotte' });
for (const m of d.getRoot().listMaterials()) if (m.getName() === 'persona') m.setAlphaMode('MASK').setAlphaCutoff(.4).setDoubleSided(true).setMetallicFactor(0).setNormalScale(1);
for (const m of d.getRoot().listMeshes()) for (const p of m.listPrimitives()) { const a = p.getAttribute('NORMAL').getArray(); for (let i = 0; i < a.length; i++) a[i] = Math.round(a[i] * 100) / 100; } // normali arrotondate: pesano meta
for (const n of d.getRoot().listNodes()) n.setExtras({}); for (const n of d.getRoot().listMeshes()) n.setExtras({});
const meta = { sesso: C.sesso, eta: C.eta, altezza: M.altezza, ruolo: C.ruolo || null, tinte: C.tinte || {}, ...(C.meta || {}) };
const i = await impacca(d, join(QUI, '../../risorse/persone', nome + '.json'), { tex: C.lato || 1024, q: C.q || 80, bitPos: C.ossa === 'piene' ? 13 : 12, meta, tieniNodi: true });
console.log(nome, 'tri', M.triangoli, M.lod1, 'kb', i.kb, 'ossa', r.ossa, 'alto', M.altezza);
