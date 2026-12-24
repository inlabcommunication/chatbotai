import { io } from '/home/user/chatbotai/game/strumenti/impacca.mjs'; import { readFileSync } from 'node:fs';
const x = await io(), L = async p => { const j = JSON.parse(readFileSync(p)), d = await x.readBinary(new Uint8Array(Buffer.from(j.dati, 'base64'))), o = {}; for (const n of d.getRoot().listNodes()) { const m = n.getMesh(); if (!m) continue; const nome = n.getName() || n.getParentNode()?.getName(); o[nome] = m.listPrimitives().map(q => { const a = q.getAttribute('POSITION'), b = [], v = [], mx = n.getWorldMatrix(); let s = 0; for (let i = 0; i < a.getCount(); i++) { a.getElement(i, v); s += (v[0] * mx[0] + mx[12]) + 2 * (v[1] * mx[5] + mx[13]) + 3 * (v[2] * mx[10] + mx[14]); } return [q.getMaterial().getName(), a.getCount(), s.toFixed(1)] + ''; }) + ''; } return [o, j.meta.oggetti]; };
const [a, ma] = await L(process.argv[2]), [b, mb] = await L(process.argv[3]); let diversi = 0;
for (const k in a) if (a[k] !== b[k] || JSON.stringify(ma[k]) !== JSON.stringify(mb[k])) { diversi++; console.log(k, a[k], b[k]); }
console.log('vecchi', Object.keys(a).length, 'diversi', diversi, 'ora', Object.keys(b).length);

