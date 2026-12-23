// Unisce i materiali in strisce verticali (una casella per strato) per la texture a strati del paese.
// node strumenti/mondo/strisce.mjs -> risorse/materiali/strati_c_512.webp, strati_n_512.webp e le versioni 1024 in tre pezzi
import sharp from 'sharp'; import { STRATI } from '../../app/mondo/strati.js'; import { existsSync } from 'node:fs';
const M = 'risorse/materiali/', leggi = async (f, n, c) => (await sharp(M + f).resize(n, n, { kernel: 'lanczos3' }).removeAlpha().toColourspace('srgb').raw().toBuffer({ resolveWithObject: true })).data;
async function striscia(da, a, n, suff) {
  const L = STRATI.slice(da, a), C = Buffer.alloc(n * n * 3 * L.length), N = Buffer.alloc(n * n * 3 * L.length);
  await Promise.all(L.map(async ([nome], i) => {
    const o = i * n * n * 3, [c, r, x] = await Promise.all([leggi(nome + '_c.webp', n), existsSync(M + nome + '_n.webp') ? leggi(nome + '_n.webp', n) : null, existsSync(M + nome + '_a.webp') ? leggi(nome + '_a.webp', n) : null]);
    for (let p = 0; p < n * n; p++) { const ao = x ? .45 + .55 * x[p * 3] / 255 : 1; for (let k = 0; k < 3; k++) C[o + p * 3 + k] = c[p * 3 + k] * ao; N[o + p * 3] = r ? r[p * 3] : 128; N[o + p * 3 + 1] = r ? r[p * 3 + 1] : 128; N[o + p * 3 + 2] = x ? x[p * 3 + 1] : 220; }
  }));
  const s = { raw: { width: n, height: n * L.length, channels: 3 } };
  const a1 = await sharp(C, s).webp({ quality: n > 600 ? 78 : 84, effort: 5 }).toFile(`${M}strati_c_${suff}.webp`), b1 = await sharp(N, s).webp({ quality: n > 600 ? 80 : 86, effort: 5, smartSubsample: true }).toFile(`${M}strati_n_${suff}.webp`); console.log(suff, a1.size >> 10, b1.size >> 10, 'KB');
}
const n = STRATI.length; await striscia(0, n, 256, '256'); await striscia(0, n, 512, '512'); for (let k = 0; k < n; k += 8) await striscia(k, Math.min(n, k + 8), 1024, '1024_' + k / 8);
