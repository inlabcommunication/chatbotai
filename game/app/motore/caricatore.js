// Carica le risorse del gioco. La pagina pubblica non serve .glb/.bin: i modelli viaggiano in "pacchi" .json (base64).
// Nella versione in un file solo le risorse stanno gia dentro la pagina, in globalThis.__PACCHI[percorso].
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { clone as clonaScheletro } from 'three/examples/jsm/utils/SkeletonUtils.js';

export const progresso = { chiesti: 0, fatti: 0, byte: 0, errori: [], ascolta: [] };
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
        const r = await fetch(BASE.url + percorso); if (!r.ok) throw new Error(r.status + ' ' + percorso);
        return come === 'json' ? await r.json() : await r.arrayBuffer();
      } catch (e) { if (volta >= 2) throw e; await attesa(400 * (volta + 1)); }
    }
  } catch (e) { progresso.errori.push(String(e.message || e)); throw e; }
  finally { progresso.fatti++; avvisa(); }
}
const cache = new Map(), unaVolta = (k, f) => { if (!cache.has(k)) cache.set(k, f().catch(e => { cache.delete(k); throw e; })); return cache.get(k); };
/** Contenuto di risorse/<nome>.json */
export const pacco = nome => unaVolta('p:' + nome, () => prendi(nome + '.json', 'json'));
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
async function stringi(scena, nome) {
  const L = /^persone\/(nico|eroe)/.test(nome) ? LIMITI.eroi : LIMITI.gruppi[nome.split('/')[0]] || LIMITI.tutto, fatte = new Map(), lavori = []; if (L >= 4096) return;
  scena.traverse(o => { if (!o.material) return; for (const m of [].concat(o.material)) for (const k in m) { const t = m[k], i = t?.isTexture && t.image, M = k === 'map' || k === 'emissiveMap' ? L : Math.max(128, L * (LIMITI.altre || 1)); if (!i || !(i.width > M || i.height > M) || fatte.has(t)) continue; const f = M / Math.max(i.width, i.height), w = Math.max(1, Math.round(i.width * f)), h = Math.max(1, Math.round(i.height * f)); fatte.set(t, 1); lavori.push((async () => {
    // senza premoltiplicare, se no i bordi delle foglie diventano neri; dove il browser non sa farlo si usa una tela (solo per le immagini senza trasparenza)
    try { const b = await createImageBitmap(i, { resizeWidth: w, resizeHeight: h, resizeQuality: 'high', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); if (b.width !== w) { b.close?.(); throw 0; } /* c'e' chi accetta la richiesta e poi non riduce */ t.image = b; libera(t, k === 'map'); } catch { const buchi = m.alphaTest > 0 || m.transparent, c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d', { willReadFrequently: buchi }); x.imageSmoothingQuality = 'high'; x.drawImage(i, 0, 0, w, h); if (!buchi) t.image = c; else { // dove l'immagine e' trasparente la tela dimentica il colore: ci si rimette quello medio, se no le foglie hanno il bordo nero
      const D = x.getImageData(0, 0, w, h), d = D.data; let r = 0, g = 0, b = 0, n = 0; for (let j = 0; j < d.length; j += 16) if (d[j + 3] > 128) { r += d[j]; g += d[j + 1]; b += d[j + 2]; n++; } n ||= 1; for (let j = 0; j < d.length; j += 4) if (d[j + 3] < 24) { d[j] = r / n; d[j + 1] = g / n; d[j + 2] = b / n; } t.image = D; } }
    t.needsUpdate = true; })()); } }); await Promise.all(lavori);
}
export const modello = nome => unaVolta('m:' + nome, async () => {
  const p = await pacco(nome), g = await gltf.parseAsync(daBase64(p.dati).buffer, '');
  await stringi(g.scene, nome); cache.delete('p:' + nome); return { scena: g.scene, animazioni: g.animations, meta: p.meta || {}, nome };
});
export const copia = m => clonaScheletro(m.scena || m);
const immagini = new Map();
/** Texture da risorse/<file>. opzioni: {colore:true, ripeti:true, aniso:8} */
export function immagine(file, o = {}) {
  const k = file + JSON.stringify(o); if (immagini.has(k)) return immagini.get(k);
  const dentro = globalThis.__PACCHI?.[file], tipo = file.endsWith('png') ? 'png' : file.endsWith('jpg') ? 'jpeg' : 'webp';
  progresso.chiesti++; const fine = () => { progresso.fatti++; avvisa(); };
  const t = new THREE.TextureLoader().load(dentro ? `data:image/${tipo};base64,${dentro}` : BASE.url + file, fine, undefined, () => { progresso.errori.push('immagine ' + file); fine(); });
  t.colorSpace = o.colore ? THREE.SRGBColorSpace : THREE.NoColorSpace; if (o.ripeti !== false) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = o.aniso || 4; t.flipY = false;
  immagini.set(k, t); return t;
}
/** Suono: ArrayBuffer di risorse/<file> (mp3) */
export const suono = file => unaVolta('s:' + file, () => prendi(file, 'byte'));
