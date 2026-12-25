// Il contrario di impacca: node strumenti/spacca.mjs risorse/x/nome.json uscita.glb  (per riaprirlo in Blender: decomprime meshopt e webp->png)
import { io } from './impacca.mjs';
import { readFileSync, writeFileSync } from 'node:fs';
import { textureCompress, dequantize } from '@gltf-transform/functions';
import sharp from 'sharp';
const x = await io(), p = JSON.parse(readFileSync(process.argv[2], 'utf8')), d = await x.readBinary(new Uint8Array(Buffer.from(p.dati, 'base64')));
await d.transform(dequantize(), textureCompress({ encoder: sharp, targetFormat: 'png' }));
for (const e of d.getRoot().listExtensionsUsed()) if (/meshopt|quantization|webp/i.test(e.extensionName)) e.dispose();
writeFileSync(process.argv[3], await x.writeBinary(d)); console.log('scritto', process.argv[3]);
