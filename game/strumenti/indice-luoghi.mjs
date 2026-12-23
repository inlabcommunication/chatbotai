// Raccoglie le schede dei luoghi e dei mezzi in due indici leggeri: risorse/luoghi/indice.json e risorse/auto/indice.json
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
for (const c of ['luoghi', 'auto']) { const o = {}; for (const f of readdirSync(`risorse/${c}`)) { if (!f.endsWith('.json') || f === 'indice.json') continue; const p = JSON.parse(readFileSync(`risorse/${c}/${f}`, 'utf8')); o[f.slice(0, -5)] = p.meta; } writeFileSync(`risorse/${c}/indice.json`, JSON.stringify(o)); console.log(c, Object.keys(o).join(' ')); }
