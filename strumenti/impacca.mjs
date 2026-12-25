// Prepara un modello per il gioco: node strumenti/impacca.mjs entrata.glb risorse/categoria/nome.json [--tex 1024] [--q 82] [--meta meta.json] [--tieni-nodi] [--senza-meshopt]
// Pulisce, comprime (meshopt + webp) e scrive un "pacco": un file .json con dentro il GLB in base64 (la pagina non serve i .glb).
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, prune, weld, resample, textureCompress, meshopt, flatten, join } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import sharp from 'sharp';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { dirname, basename } from 'node:path';
export async function io() { await MeshoptEncoder.ready; await MeshoptDecoder.ready; return new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder }); }
export async function impacca(entra, esce, o = {}) {
  const x = await io(), d = typeof entra === 'string' ? await x.read(entra) : entra;
  await d.transform(dedup(), ...(o.tieniNodi === false ? [flatten(), join()] : []), prune({ keepLeaves: true, keepAttributes: true, keepExtras: true }), weld(), ...(d.getRoot().listAnimations().length ? [resample({ tolerance: 1e-4 })] : []));
  // la compressione sposta l'origine dei nodi con geometria: la metto in un nodo figlio, cosi cerniere e mozzi restano al loro posto
  for (const n of d.getRoot().listNodes()) if (n.getMesh() && !n.getSkin()) { n.addChild(d.createNode('').setMesh(n.getMesh())); n.setMesh(null); }
  const lato = o.tex || 1024;
  if (d.getRoot().listTextures().length) await d.transform(textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [lato, lato], quality: o.q || 82, effort: 5 }));
  if (o.meshopt !== false) await d.transform(meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: o.bitPos || 14, quantizeNormal: 10, quantizeTexcoord: 12, quantizeWeight: 8 }));
  const b = Buffer.from(await x.writeBinary(d));
  let tri = 0, chiamate = 0; for (const m of d.getRoot().listMeshes()) for (const p of m.listPrimitives()) { tri += (p.getIndices() ? p.getIndices().getCount() : p.getAttribute('POSITION').getCount()) / 3; chiamate++; }
  const info = { nome: basename(esce).replace(/\.json$/, ''), triangoli: Math.round(tri), chiamate, texture: d.getRoot().listTextures().length, kb: Math.round(b.length / 1024) };
  mkdirSync(dirname(esce), { recursive: true });
  writeFileSync(esce, JSON.stringify({ tipo: 'glb', ...info, meta: o.meta || {}, dati: b.toString('base64') }));
  return info;
}
if (process.argv[1]?.endsWith('impacca.mjs')) {
  const a = process.argv.slice(2), op = n => { const i = a.indexOf('--' + n); return i < 0 ? undefined : a[i + 1]; };
  if (a.length < 2) { console.error('uso: impacca.mjs entrata.glb uscita.json [--tex N] [--q N] [--meta file.json] [--unisci] [--senza-meshopt] [--bit N]'); process.exit(1); }
  console.log(JSON.stringify(await impacca(a[0], a[1], { tex: +op('tex') || 0, q: +op('q') || 0, bitPos: +op('bit') || 0, meta: op('meta') ? JSON.parse(readFileSync(op('meta'), 'utf8')) : {}, tieniNodi: a.includes('--unisci') ? false : true, meshopt: !a.includes('--senza-meshopt') })));
}
