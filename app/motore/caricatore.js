// Carica le risorse del gioco. La pagina pubblica non serve .glb/.bin: i modelli viaggiano in "pacchi" .json (base64).
// Nella versione in un file solo le risorse stanno gia dentro la pagina, in globalThis.__PACCHI[percorso].
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { clone as clonaScheletro } from 'three/examples/jsm/utils/SkeletonUtils.js';

/** peso e impronta di ogni file, scritti nella pagina quando si costruisce il gioco: {file: [byte, impronta]}. L'impronta nell'indirizzo lascia al browser tenersi i file finche' non cambiano */
export const PESI = globalThis.__PESI || {}; export const indirizzo = f => BASE.url + f + (PESI[f] ? '?v=' + PESI[f][1] : '');
const piano = new Map(), arrivati = new Map(); let attesi = 0;
export const progresso = { chiesti: 0, fatti: 0, byte: 0, errori: [], ascolta: [], /** dei file che servono per cominciare, quanta parte e' gia' arrivata (0..1), in byte veri */ get quota() { return attesi ? Math.min(1, progresso.byte / attesi) : null; } };
/** questi file servono per cominciare: contano per la barra */ export function serve(file) { for (const f of file) if (PESI[f] && !piano.has(f)) { piano.set(f, PESI[f][0]); attesi += PESI[f][0]; progresso.byte += arrivati.get(f) || 0; } }
export function arrivato(f, n) { if (!PESI[f]) return; n = Math.min(n, PESI[f][0]); const d = n - (arrivati.get(f) || 0); if (d <= 0) return; arrivati.set(f, n); if (piano.has(f)) { progresso.byte += d; avvisa(); } }
/** scarica contando i byte; se per 20 secondi non arriva niente si smette e si riprova: mai fermi per sempre a meta' */
async function scarica(f, daCapo) {
  const C = new AbortController(); let t; const vivo = () => { clearTimeout(t); t = setTimeout(() => C.abort(), 20000); }; vivo(); try {
    const r = await fetch(indirizzo(f), { signal: C.signal, /* se la prima volta e' arrivato rotto non ci si fida della copia del browser */ cache: daCapo ? 'reload' : 'default' }); if (!r.ok) throw new Error(r.status + ' ' + f); const tot = PESI[f]?.[0]; if (!r.body?.getReader) return await r.arrayBuffer();
    let b = new Uint8Array(tot || 65536), n = 0; const l = r.body.getReader(); for (; ;) { const { done, value } = await l.read(); if (done) break; vivo(); if (n + value.length > b.length) { const g = new Uint8Array((n + value.length) * 2); g.set(b.subarray(0, n)); b = g; } b.set(value, n); n += value.length; arrivato(f, n); } if (tot) arrivato(f, tot); return n === b.length ? b.buffer : b.buffer.slice(0, n);
  } finally { clearTimeout(t); }
}
const avvisa = () => progresso.ascolta.forEach(f => f(progresso));
export const BASE = { url: './risorse/' };
const attesa = ms => new Promise(r => setTimeout(r, ms));

export function daBase64(s) {
  if (Uint8Array.fromBase64) return Uint8Array.fromBase64(s);
  const t = atob(s), u = new Uint8Array(t.length); for (let i = 0; i < t.length; i++) u[i] = t.charCodeAt(i); return u;
}
async function prendi(percorso, come) {
  progresso.chiesti++; avvisa();
  try {
    const dentro = globalThis.__PACCHI?.[percorso];
    if (dentro !== undefined) return come === 'json' ? (typeof dentro === 'string' ? JSON.parse(dentro) : dentro) : daBase64(dentro).buffer;
    for (let volta = 0; ; volta++) {
      try {
        const b = await scarica(percorso, volta > 0); return come === 'json' ? JSON.parse(new TextDecoder().decode(b)) : b;
      } catch (e) { if (volta >= 2) throw e; await attesa(400 * (volta + 1)); }
    }
  } catch (e) { progresso.errori.push(String(e.message || e)); throw e; }
  finally { progresso.fatti++; avvisa(); }
}
/** Un'immagine che non arriva si richiede: dopo mezzo secondo, poi sempre piu' di rado. Prima si chiedeva una volta sola, e quella superficie restava nera per tutta la partita. Con internet lento l'immagine ha tutto il tempo che le serve: si rinuncia solo se per 20 secondi non arriva piu' nessun dato (scarica) */
export function foto(file, volte = 7, tieni = false) {
  const d = globalThis.__PACCHI?.[file], tipo = file.endsWith('png') ? 'png' : file.endsWith('jpg') ? 'jpeg' : 'webp'; let n = 0;
  return new Promise((si, no) => { const prova = () => { const i = new Image(); let chiusa = false, u = null; const male = () => { if (chiusa) return; chiusa = true; if (u) URL.revokeObjectURL(u); i.onload = i.onerror = null; if (++n >= volte) { progresso.errori.push('immagine ' + file); return no(new Error('immagine ' + file)); } setTimeout(prova, Math.min(20000, 500 * 2.2 ** (n - 1))); }; i.onload = () => { if (chiusa) return; if (!i.naturalWidth) return male(); chiusa = true; if (u && !tieni) URL.revokeObjectURL(u); si(i); }; i.onerror = male; if (d) i.src = `data:image/${tipo};base64,${d}`; else scarica(file, n > 0).then(b => { i.src = u = URL.createObjectURL(new Blob([b], { type: 'image/' + tipo })); }, male); }; prova(); });
}
const cache = new Map(), unaVolta = (k, f) => { if (!cache.has(k)) cache.set(k, f().catch(e => { cache.delete(k); throw e; })); return cache.get(k); };
/** Contenuto di risorse/<nome>.json */
export const pacco = nome => unaVolta('p:' + nome, () => prendi(nome + '.json', 'json'));
/** comincia subito a scaricare i pacchi che serviranno fra poco, invece di aspettare il proprio turno */
export function precarica(nomi) { serve(nomi.map(n => n + '.json')); for (const n of nomi) if (!cache.has('m:' + n)) pacco(n).catch(() => { }); }
export const dimentica = nome => { cache.delete('p:' + nome); cache.delete('m:' + nome); };

/** Vettori numerici: {vie:{nome:{t:'f32',o:byte,n:quanti}}, dati:base64[, compresso:'deflate']} -> {nome: Float32Array...} */
const TIPI = { f32: Float32Array, i16: Int16Array, u16: Uint16Array, i8: Int8Array, u8: Uint8Array, u32: Uint32Array, i32: Int32Array };
export async function vettori(p) {
  let b = daBase64(p.dati);
  if (p.compresso) b = new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream(p.compresso))).arrayBuffer());
  const r = {}; for (const [k, v] of Object.entries(p.vie)) { const T = TIPI[v.t]; r[k] = new T(b.buffer.slice(b.byteOffset + v.o, b.byteOffset + v.o + v.n * T.BYTES_PER_ELEMENT)); }
  return r;
}
const gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
// le immagini dei modelli passano da <img>, non da fetch(blob:), che la pagina pubblica potrebbe rifiutare
gltf.register(parser => { parser.textureLoader = new THREE.TextureLoader(parser.options.manager); return { name: 'IMMAGINI_DA_IMG' }; });
/** risorse/<nome>.json -> {scena, animazioni, meta}. La scena e' condivisa: usa copia() per metterla nel mondo piu volte. */
/** lato massimo delle immagini dei modelli: lo decide la qualita' (i telefoni hanno poca memoria video) */
export const LIMITI = { tutto: 4096, gruppi: {}, eroi: 4096 };
export function limita(q, telefono, leggero) {
  if (q === 'bassa') Object.assign(LIMITI, { tutto: 512, gruppi: { kit: 1024, arredo: 1024, verde: 1024 }, eroi: 1024 }); else if (q === 'media') Object.assign(LIMITI, { tutto: 1024, gruppi: { kit: 2048, arredo: 1024 }, eroi: 1024 });
  /* sul telefono la grafica divide la memoria con tutto il resto: se la si finisce, il sistema la spegne e lo schermo resta nero. Colori a 512, rilievi e lucidi a 256 */
  if (telefono) Object.assign(LIMITI, { tutto: 512, gruppi: { kit: 1024, arredo: 512, verde: 512 }, eroi: q === 'bassa' ? 512 : 1024, altre: .5 }); if (leggero) Object.assign(LIMITI, { tutto: 256, gruppi: { kit: 512, arredo: 256, verde: 512 }, eroi: 512, altre: .5 });
}
/** tinta media di un'immagine (0..255, su sedicesimi): serve alle sagome lontane anche dopo che l'immagine e' stata liberata */
export function tintaMedia(im) { const t = document.createElement('canvas'); t.width = t.height = 16; const k = t.getContext('2d', { willReadFrequently: true }); k.drawImage(im, 0, 0, 16, 16); return k.getImageData(0, 0, 16, 16).data; }
/** l'immagine ridotta, arrivata alla scheda video, non serve piu' al browser: su un telefono sono circa 50 MB in meno. Resta solo la misura */
const inAttesa = new Map(); /* immagine -> texture che la usano e non sono ancora arrivate */
function libera(t, colore) { const s = t.source; if (!inAttesa.has(s)) inAttesa.set(s, new Set()); inAttesa.get(s).add(t); t.onUpdate = () => { t.onUpdate = null; const q = inAttesa.get(s); q?.delete(t); if (q?.size) return; inAttesa.delete(s); setTimeout(() => { const b = t.image; if (!b?.close || inAttesa.has(s)) return; if (colore) try { t.userData.media = tintaMedia(b); } catch { return; } t.image = { width: b.width, height: b.height, complete: true, liberata: true }; b.close(); }, 1500); }; }
/** immagini ridotte e poi liberate, per nome del modello: dopo una caduta della grafica si ripescano dal pacco */
const ridotte = new Map();
/** l'immagine numero k di un modello, com'e' nel file */
function immagineDalGlb(u8, k) { const v = new DataView(u8.buffer, u8.byteOffset, u8.byteLength), n = v.getUint32(12, true), j = JSON.parse(new TextDecoder().decode(u8.subarray(20, 20 + n))), t = j.textures[k], s = t.extensions?.EXT_texture_webp?.source ?? t.extensions?.EXT_texture_avif?.source ?? t.source, im = j.images[s], b = j.bufferViews[im.bufferView], o = 20 + n + 8 + (b.byteOffset || 0); return new Blob([u8.subarray(o, o + b.byteLength)], { type: im.mimeType }); }
export async function rimettiImmagini() {
  let n = 0; const lavori = [...ridotte].filter(([, l]) => l.some(r => r.t.image?.liberata)).map(([nome, l]) => async () => { const p = await prendi(nome + '.json', 'json'), u8 = daBase64(p.dati); for (const r of l) { if (!r.t.image?.liberata) continue; r.t.image = await createImageBitmap(immagineDalGlb(u8, r.k), { resizeWidth: r.w, resizeHeight: r.h, resizeQuality: 'high', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); libera(r.t, false); r.t.needsUpdate = true; n++; } });
  await Promise.all([0, 1, 2, 3].map(async () => { while (lavori.length) await lavori.shift()(); })); return n;
}
async function stringi(scena, nome, parser) {
  const L = /^persone\/(nico|eroe)/.test(nome) ? LIMITI.eroi : LIMITI.gruppi[nome.split('/')[0]] || LIMITI.tutto, fatte = new Map(), lavori = []; if (L >= 4096) return;
  scena.traverse(o => { if (!o.material) return; for (const m of [].concat(o.material)) for (const k in m) { const t = m[k], i = t?.isTexture && t.image, M = k === 'map' || k === 'emissiveMap' ? L : Math.max(128, L * (LIMITI.altre || 1)); if (!i || !(i.width > M || i.height > M) || fatte.has(t)) continue; const f = M / Math.max(i.width, i.height), w = Math.max(1, Math.round(i.width * f)), h = Math.max(1, Math.round(i.height * f)); fatte.set(t, 1); lavori.push((async () => {
    // senza premoltiplicare, se no i bordi delle foglie diventano neri; dove il browser non sa farlo si usa una tela (solo per le immagini senza trasparenza)
    try { const b = await createImageBitmap(i, { resizeWidth: w, resizeHeight: h, resizeQuality: 'high', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); if (b.width !== w) { b.close?.(); throw 0; } /* c'e' chi accetta la richiesta e poi non riduce */ t.image = b; { const a = parser?.associations?.get(t)?.textures; if (a !== undefined) { let l = ridotte.get(nome); if (!l) ridotte.set(nome, l = []); l.push({ t, k: a, w, h }); libera(t, k === 'map'); } } } catch { const buchi = m.alphaTest > 0 || m.transparent, c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d', { willReadFrequently: buchi }); x.imageSmoothingQuality = 'high'; x.drawImage(i, 0, 0, w, h); if (!buchi) t.image = c; else { // dove l'immagine e' trasparente la tela dimentica il colore: ci si rimette quello medio, se no le foglie hanno il bordo nero
      const D = x.getImageData(0, 0, w, h), d = D.data; let r = 0, g = 0, b = 0, n = 0; for (let j = 0; j < d.length; j += 16) if (d[j + 3] > 128) { r += d[j]; g += d[j + 1]; b += d[j + 2]; n++; } n ||= 1; for (let j = 0; j < d.length; j += 4) if (d[j + 3] < 24) { d[j] = r / n; d[j + 1] = g / n; d[j + 2] = b / n; } t.image = D; } }
    t.needsUpdate = true; })()); } }); await Promise.all(lavori);
}
export const modello = nome => unaVolta('m:' + nome, async () => {
  const p = await pacco(nome), g = await gltf.parseAsync(daBase64(p.dati).buffer, '');
  await stringi(g.scene, nome, g.parser); cache.delete('p:' + nome); return { scena: g.scene, animazioni: g.animations, meta: p.meta || {}, nome };
});
export const copia = m => clonaScheletro(m.scena || m);
const immagini = new Map();
/** Texture da risorse/<file>. opzioni: {colore:true, ripeti:true, aniso:8} */
export function immagine(file, o = {}) {
  const k = file + JSON.stringify(o); if (immagini.has(k)) return immagini.get(k);
  progresso.chiesti++; const fine = () => { progresso.fatti++; avvisa(); };
  /* finche' l'immagine non c'e' si mette una tinta di mezzo: senza, la scheda video disegna nero */ const tinta = document.createElement('canvas'); tinta.width = tinta.height = 4; { const x = tinta.getContext('2d'); x.fillStyle = o.colore ? '#a89e90' : /_n\.\w+$/.test(file) ? '#8080ff' : '#ffe000'; x.fillRect(0, 0, 4, 4); } tinta.complete = false;
  const t = new THREE.Texture(tinta); t.needsUpdate = true; foto(file).then(i => { t.dispose(); t.image = i; t.needsUpdate = true; fine(); }, fine);
  t.colorSpace = o.colore ? THREE.SRGBColorSpace : THREE.NoColorSpace; if (o.ripeti !== false) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = o.aniso || 4; t.flipY = false;
  immagini.set(k, t); return t;
}
/** Suono: ArrayBuffer di risorse/<file> (mp3) */
export const suono = file => unaVolta('s:' + file, () => prendi(file, 'byte'));
