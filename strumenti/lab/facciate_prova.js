// Prova delle facciate: una fila di sei case montate coi moduli di risorse/kit/facciate.json, con la luce del gioco.
// E' anche il modello da copiare per chi genera il paese. Tre passi:
//   1. muroConFori()  taglia nel muro i fori rettangolari che i moduli dichiarano in meta.moduli[nome].foro
//   2. Montaggio      raccoglie "quale modulo, dove, di che colore" e alla fine crea una InstancedMesh per ogni pezzo
//   3. casa()         mette insieme muro, aperture, balconi, fasce, cantonali, tetto
// Fotografie: node strumenti/blender/facciate_foto.mjs cartella vista [vista...]
import * as THREE from 'three';
import { modello, immagine, BASE, progresso } from '../../app/motore/caricatore.js';
import { creaCielo } from '../../app/motore/cielo.js';
BASE.url = '/risorse/';

// ---------- 1. il muro coi fori veri ----------
/** Muro lungo L e alto H nel piano z=0 (x da 0 a L), guarda verso +z. fori: [{x, y, l, h}] con x = centro, y = bordo basso.
 *  Taglia la parete in una griglia sui bordi dei fori e tiene solo le caselle piene: pochi triangoli e nessuna fessura. */
export function muroConFori(L, H, fori, lato = 2, sporco = 1) {
  const taglia = v => [...new Set(v.map(n => +n.toFixed(4)))].sort((a, b) => a - b);
  const xs = taglia([0, L, ...fori.flatMap(f => [f.x - f.l / 2, f.x + f.l / 2])]), ys = taglia([0, .9, H - .5, H, ...fori.flatMap(f => [f.y, f.y + f.h])].filter(y => y >= 0 && y <= H));
  const pos = [], uv = [], col = [], idx = [], dentro = (x, y) => fori.some(f => Math.abs(x - f.x) < f.l / 2 && y > f.y && y < f.y + f.h);
  const tono = y => { const t = Math.min(1, y / .9), s = 1 - sporco * .30 * (1 - t) ** 1.5, a = 1 - sporco * .10 * Math.max(0, (y - H + .5) / .5); return [s * a, s * a * (.97 + .03 * t), s * a * (.92 + .08 * t)]; }; // umido in basso, ombra sotto il cornicione
  for (let j = 0; j < ys.length - 1; j++) for (let i = 0; i < xs.length - 1; i++) {
    if (dentro((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2)) continue;
    const b = pos.length / 3; for (const [x, y] of [[xs[i], ys[j]], [xs[i + 1], ys[j]], [xs[i + 1], ys[j + 1]], [xs[i], ys[j + 1]]]) { pos.push(x, y, 0); uv.push(x / lato, -y / lato); col.push(...tono(y)); }
    idx.push(b, b + 1, b + 2, b, b + 2, b + 3);
  }
  return geometria(pos, uv, col, idx);
}
function geometria(pos, uv, col, idx) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals(); return g; }

// ---------- 2. i moduli ----------
/** Raccoglie i pezzi e crea una InstancedMesh per ogni (modulo, materiale). Il colore va solo sul materiale "persiane". */
export class Montaggio {
  constructor(kit) { this.kit = kit; this.meta = kit.meta.moduli; this.posti = new Map(); this.scritte = []; }
  /** m4 = dove sta l'origine del modulo (centro in basso del foro, sul piano del muro). o: {tinta:'#..', medio:true, scritta:texture} */
  metti(nome, m4, o = {}) {
    const k = o.medio ? nome + '_medio' : nome; if (!this.posti.has(k)) this.posti.set(k, []); this.posti.get(k).push({ m4: m4.clone(), tinta: o.tinta });
    if (o.scritta) this.scritte.push({ nome: k, m4: m4.clone(), map: o.scritta });
  }
  crea(gruppo) {
    const bianco = new THREE.Color('#fff'), c = new THREE.Color(), M = new THREE.Matrix4(); this.kit.scena.updateMatrixWorld(true);
    for (const [nome, posti] of this.posti) this.kit.scena.getObjectByName(nome).traverse(n => {
      if (!n.isMesh || (n.material.name === 'scritta' && this.scritte.some(s => s.nome === nome))) return;
      const im = new THREE.InstancedMesh(n.geometry, n.material, posti.length); im.castShadow = im.receiveShadow = true; im.name = nome;
      posti.forEach((p, i) => { im.setMatrixAt(i, M.multiplyMatrices(p.m4, n.matrixWorld)); if (n.material.name === 'persiane') im.setColorAt(i, p.tinta ? c.set(p.tinta) : bianco); });
      im.computeBoundingSphere(); gruppo.add(im);
    });
    for (const s of this.scritte) this.kit.scena.getObjectByName(s.nome).traverse(n => { if (n.isMesh && n.material.name === 'scritta') { const m = n.material.clone(); m.map = s.map; m.color.set('#fff'); const q = new THREE.Mesh(n.geometry, m); q.matrixAutoUpdate = false; q.matrix.multiplyMatrices(s.m4, n.matrixWorld); q.receiveShadow = true; gruppo.add(q); } });
  }
}
/** Faccia "scritta" (uv 0-1, origine in alto a sinistra): una tela con flipY = false */
export function scritta(testo, w, h, o = {}) {
  const c = document.createElement('canvas'); c.width = 1024; c.height = Math.round(1024 * h / w / 4) * 4; const g = c.getContext('2d'); g.fillStyle = o.fondo || '#efe6d2'; g.fillRect(0, 0, c.width, c.height); g.fillStyle = o.colore || '#2b2119'; g.textAlign = 'center'; g.textBaseline = 'middle';
  const righe = testo.split('\n'); let px = c.height / righe.length * (o.corpo || .62); g.font = `${o.peso || 700} ${px}px ${o.font || 'Georgia, "Liberation Serif", serif'}`; if (o.spazio) g.letterSpacing = o.spazio + 'px'; const lar = Math.max(...righe.map(r => g.measureText(r).width)); if (lar > c.width * .9) { px *= c.width * .9 / lar; g.font = `${o.peso || 700} ${px}px ${o.font || 'Georgia, "Liberation Serif", serif'}`; }
  righe.forEach((r, i) => g.fillText(r, c.width / 2, c.height * (i + .54) / righe.length)); const t = new THREE.CanvasTexture(c); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

// ---------- 3. la casa ----------
// Il muro: oltre alla trama ripetuta legge kit/patina.webp (R macchie larghe, G colature, B chiazze fini): toglie la ripetizione e l'aria di cartone.
const tinteMuro = new Map();
function pelle(nome, tinta, vecchio = 1) { const k = nome + tinta + vecchio; if (!tinteMuro.has(k)) { const patina = immagine('kit/patina.webp'), m = new THREE.MeshStandardMaterial({ map: immagine(`materiali/${nome}_c.webp`, { colore: true, aniso: 8 }), normalMap: immagine(`materiali/${nome}_n.webp`, { aniso: 8 }), roughnessMap: immagine(`materiali/${nome}_a.webp`), color: tinta, vertexColors: true, normalScale: new THREE.Vector2(.7, -.7) });
  m.onBeforeCompile = s => { s.uniforms.patina = { value: patina }; s.fragmentShader = 'uniform sampler2D patina;\n' + s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
    { vec3 a = texture2D( patina, vMapUv * .29 + .37 ).rgb, b = texture2D( patina, vMapUv * vec2( .55, .21 ) + .11 ).rgb; // il giro della mappa e' 2 m: macchie ogni 7 m, colature ogni 3.6 x 9 m
      float p = clamp( 1. + ( a.r - .5 ) * .6 + ( b.g - .5 ) * .5 + ( b.b - .5 ) * .45, .5, 1.12 ); diffuseColor.rgb *= mix( vec3( 1. ), vec3( p, pow( p, 1.10 ), pow( p, 1.28 ) ), ${vecchio.toFixed(2)} ); }`); }; m.customProgramCacheKey = () => 'muro' + vecchio; tinteMuro.set(k, m); } return tinteMuro.get(k); }
/** o: {x, L (fronte), P (profondita), piani:[altezze], muro:{nome,tinta}, aperture:[{m, x, piano, y?, tinta, balcone?, medio?, scritta?}], pezzi:[{m, x, y, z?, ...}],
 *      zoccolo, marcapiano, cantonali:'sd', tetto:'coppi'|'piano', cornicione} — fronte nel piano z=0 della fila, verso +z */
export function casa(mont, gruppo, o) {
  const H = o.piani.reduce((a, b) => a + b, 0), base = i => o.piani.slice(0, i).reduce((a, b) => a + b, 0), D = { moduli: mont.meta }, m4 = new THREE.Matrix4(), T = (x, y, z = 0, ry = 0) => m4.makeRotationY(ry).setPosition(o.x + x, y, z), mat = pelle(o.muro.nome, o.muro.tinta, o.muro.vecchio ?? .8);
  // i fori: li dice il modulo; la quota e' quella del davanzale sopra il pavimento del piano
  const fori = o.aperture.map(a => { const [l, h, q] = D.moduli[a.m].foro; return { a, x: a.x, y: base(a.piano || 0) + (a.y ?? q) + (a.piano ? .02 : 0), l, h }; });
  const fronte = new THREE.Mesh(muroConFori(o.L, H, fori), mat); fronte.position.x = o.x; gruppo.add(fronte);
  for (const f of fori) { const a = f.a; mont.metti(a.m, T(f.x, f.y), a); if (a.balcone) mont.metti(a.balcone, T(f.x + (a.dx || 0), f.y), a); }
  for (const p of o.pezzi || []) mont.metti(p.m, T(p.x, p.y, p.z || 0, p.ry || 0), p);
  // fianchi e retro
  for (const [px, pz, ry, l] of [[o.L, 0, Math.PI / 2, o.P], [0, -o.P, -Math.PI / 2, o.P], [o.L, -o.P, Math.PI, o.L]]) { const w = new THREE.Mesh(muroConFori(l, H, []), mat); w.position.set(o.x + px, 0, pz); w.rotation.y = ry; gruppo.add(w); }
  // pezzi da un metro ripetuti (l'ultimo si stringe: si scala in x), saltando le porte
  const striscia = (nome, y, salta = []) => { const n = Math.round(o.L), k = o.L / n, tagli = [0, ...salta.flat(), o.L]; for (let t = 0; t < tagli.length; t += 2) { const a = tagli[t], b = tagli[t + 1], q = Math.max(1, Math.round(b - a)), s = (b - a) / q; if (b - a < .08) continue; for (let i = 0; i < q; i++) mont.metti(nome, new THREE.Matrix4().makeScale(s, 1, 1).setPosition(o.x + a + s * (i + .5), y, 0)); } };
  if (o.zoccolo) striscia('zoccolo_pietra', 0, fori.filter(f => f.y < .3).sort((a, b) => a.x - b.x).map(f => { const s = D.moduli[f.a.m]; return [f.x - f.l / 2 - (s.spazio[0] - f.l) / 2 + .0, f.x + f.l / 2 + (s.spazio[0] - f.l) / 2]; }));
  if (o.marcapiano) for (let i = 1; i < o.piani.length; i++) striscia('marcapiano', base(i) - .19 + (o.marcapiano === true ? 0 : o.marcapiano));
  if (o.cornicione) striscia('cornicione', H - .41 + .0);
  for (const s of o.cantonali || '') for (let i = 0; i < Math.floor(H - (o.cornicione ? .41 : 0) + .001); i++) mont.metti('cantonale', s === 'd' ? T(o.L, i) : T(0, i, 0, -Math.PI / 2));
  // pluviale su tutta l'altezza
  if (o.pluviale !== undefined) for (let i = 0; i < Math.floor(H); i++) mont.metti('pluviale', T(o.pluviale, i + (H % 1) * .9));
  tetto(gruppo, o, H, mat); return H;
}
function tetto(gruppo, o, H, mat) {
  if (o.tetto === 'coppi') {
    const s = .45, inc = Math.tan(17 * Math.PI / 180), P = o.P / 2, m = pelle('coppi', o.coppi || '#ffffff'), l = 2.5, pos = [], uv = [], col = [], idx = [], x0 = o.x - .06, x1 = o.x + o.L + .06, h = d => H + .06 + (d + s) * inc, falda = (za, ya, zb, yb, su) => { const b = pos.length / 3, lung = Math.hypot(zb - za, yb - ya); pos.push(x0, ya, za, x1, ya, za, x1, yb, zb, x0, yb, zb); uv.push(x0 / l, 0, x1 / l, 0, x1 / l, -lung / l, x0 / l, -lung / l); for (let i = 0; i < 4; i++) col.push(1, 1, 1); idx.push(...(su ? [b, b + 1, b + 2, b, b + 2, b + 3] : [b, b + 2, b + 1, b, b + 3, b + 2])); };
    falda(s, h(-s), -P, h(P), true); falda(-o.P - s, h(-s), -P, h(P), false); const g = new THREE.Mesh(geometria(pos, uv, col, idx), m); gruppo.add(g);
    // coppi veri sul bordo della gronda: mezzi tubi
    const c = new THREE.CylinderGeometry(.085, .075, .42, 8, 1, true, 0, Math.PI); c.rotateX(Math.PI / 2); c.rotateZ(0); const n = Math.floor(o.L / .2), cm = new THREE.MeshStandardMaterial({ map: immagine('materiali/cotto_c.webp', { colore: true }), roughness: .9, side: THREE.DoubleSide, color: '#e9b59a' }), im = new THREE.InstancedMesh(c, cm, n), mm = new THREE.Matrix4(), e = new THREE.Euler(17 * Math.PI / 180, 0, Math.PI / 2 * 0), q = new THREE.Quaternion().setFromEuler(e);
    c.rotateZ(Math.PI / 2); for (let i = 0; i < n; i++) { mm.compose(new THREE.Vector3(o.x + (i + .5) * o.L / n, h(-s) + .03, s - .17), q, new THREE.Vector3(1, 1, 1)); im.setMatrixAt(i, mm); im.setColorAt(i, new THREE.Color().setHSL(.05, .3, .62 + .25 * Math.abs(Math.sin(i * 7.3)))); } im.castShadow = im.receiveShadow = true; gruppo.add(im);
    const sotto = new THREE.Mesh(new THREE.BoxGeometry(o.L + .1, .05, s), new THREE.MeshStandardMaterial({ color: '#a08468', roughness: .9 })); sotto.position.set(o.x + o.L / 2, H + .02, s / 2); sotto.castShadow = true; gruppo.add(sotto);
  } else { // terrazza con parapetto
    const a = .55, sp = .22, C = pelle('intonaco', '#d8cfbd'); for (const [cx, cz, w, d] of [[o.L / 2, -sp / 2, o.L, sp], [o.L / 2, -o.P + sp / 2, o.L, sp], [sp / 2, -o.P / 2, sp, o.P], [o.L - sp / 2, -o.P / 2, sp, o.P]]) { const g = new THREE.BoxGeometry(w, a, d); g.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(72).fill(1), 3)); const u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * Math.max(w, d) / 2, u.getY(i) * a / 2); const p = new THREE.Mesh(g, mat); p.position.set(o.x + cx, H + a / 2, cz); gruppo.add(p); const c = new THREE.BoxGeometry(w + .06, .05, d + .06); c.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(72).fill(1), 3)); const q = new THREE.Mesh(c, C); q.position.set(o.x + cx, H + a + .025, cz); gruppo.add(q); }
    const t = new THREE.Mesh(new THREE.PlaneGeometry(o.L, o.P), new THREE.MeshStandardMaterial({ color: '#8d8478', roughness: 1 })); t.rotation.x = -Math.PI / 2; t.position.set(o.x + o.L / 2, H + .02, -o.P / 2); gruppo.add(t);
  }
}
/** Per la lontananza: un rettangolo per modulo con le viste kit/lontano_*.webp. meta.lontano = [u0,v0,u1,v1] del rettangolo meta.limiti (v0 = in alto).
 *  lontano_m: R = dove va la tinta, G = ruvidita, B = vetro (si puo accendere di notte). La tinta e' il colore dell'istanza. */
export function materialeLontano() {
  const m = new THREE.MeshStandardMaterial({ map: immagine('kit/lontano_c.webp', { colore: true, ripeti: false }), normalMap: immagine('kit/lontano_n.webp', { ripeti: false }), roughnessMap: immagine('kit/lontano_m.webp', { ripeti: false }), normalScale: new THREE.Vector2(1, -1), alphaTest: .28 });
  m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', '#ifdef USE_COLOR\n float dove = texture2D( roughnessMap, vRoughnessMapUv ).r; diffuseColor.rgb *= mix( vec3( 1. ), vColor, dove );\n#endif'); }; return m;
}
export function quadroLontano(d) { const [a, b] = d.limiti, [u0, v0, u1, v1] = d.lontano, z = .03, g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([a[0], a[1], z, b[0], a[1], z, b[0], b[1], z, a[0], b[1], z], 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1], 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute([u0, v1, u1, v1, u1, v0, u0, v0], 2)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; }

// ---------- la via di prova ----------
const VERDE = '#4d6e58', VERDE2 = '#5f7f6d', BRUNO = '#7a4a2a', GRIGIO = '#a9aaa6', NOCE = '#6a4028';
function vie(S) {
  const F = 3.7, P = 3.4;
  return [
    { L: 9, P: 8, piani: [F, P], muro: { nome: 'intonaco', tinta: '#fff6e8' }, zoccolo: 1, marcapiano: true, cantonali: 's', tetto: 'coppi', cornicione: 0, pluviale: 8.75,
      aperture: [{ m: 'portone_arco', x: 1.75, tinta: VERDE }, { m: 'vetrina', x: 4.9, scritta: S.tabacchi }, { m: 'vetrina_porta', x: 7.35, scritta: S.n88 }, { m: 'portafinestra_persiane', x: 1.75, piano: 1, tinta: VERDE, balcone: 'balcone_ferro' }, { m: 'portafinestra_persiane_chiuse', x: 5.9, piano: 1, tinta: VERDE, balcone: 'balcone_fiori' }],
      pezzi: [{ m: 'lampione_muro', x: 3.15, y: 3.15 }, { m: 'numero_civico', x: 2.98, y: 1.9, scritta: S.n12 }, { m: 'vaso_grande', x: 3.15, y: 0, z: .42 }, { m: 'comignolo', x: 2.6, y: 8.2, z: -2 }, { m: 'antenna', x: 7, y: 8.2, z: -2.6 }] },
    { L: 6.2, P: 8, piani: [F], muro: { nome: 'tufo', tinta: '#fff1d8' }, tetto: 'piano', cornicione: 1,
      aperture: [{ m: 'portoncino_verde', x: 1.3, tinta: VERDE2 }, { m: 'finestra_inferriata', x: 3.2, y: 1.1 }, { m: 'finestrino', x: 5.1, y: 1.75 }], pezzi: [{ m: 'panni_stesi', x: 4.1, y: 2.95 }, { m: 'vaso_grande', x: 5.4, y: 0, z: .4 }, { m: 'contatore', x: 2.2, y: .75 }, { m: 'serbatoio', x: 1.8, y: 3.75, z: -2 }, { m: 'pannelli_solari', x: 4.4, y: 3.75, z: -2.4 }] },
    { L: 10, P: 9, piani: [F, P, P], muro: { nome: 'intonaco', tinta: '#f3dca6' }, zoccolo: 1, marcapiano: true, cantonali: 'sd', tetto: 'piano', cornicione: 1, pluviale: 9.6,
      aperture: [{ m: 'garage', x: 2.2, tinta: BRUNO }, { m: 'portone_legno', x: 5, tinta: NOCE }, { m: 'finestra_persiane_chiuse', x: 7.9, tinta: VERDE, y: 1.1 }, { m: 'portafinestra_persiane', x: 2.6, piano: 1, tinta: VERDE, balcone: 'balcone_ferro_lungo', dx: 1.2 }, { m: 'portafinestra', x: 5, piano: 1 }, { m: 'finestra_persiane_aperte', x: 7.9, piano: 1, tinta: VERDE },
        { m: 'finestra_persiane_aperte', x: 2.6, piano: 2, tinta: VERDE }, { m: 'finestra', x: 5, piano: 2 }, { m: 'finestra_persiane_chiuse', x: 7.9, piano: 2, tinta: VERDE }],
      pezzi: [{ m: 'targa_strada', x: 6.55, y: 2.55, scritta: S.targa }, { m: 'lampione_muro', x: 6.3, y: 3.1, z: 0 }, { m: 'edicola_votiva', x: 9.05, y: 1.75 }, { m: 'numero_civico', x: 5.98, y: 1.8, scritta: S.n14 }, { m: 'parabola', x: 8.6, y: 11.05, z: -.5 }] },
    { L: 7.5, P: 8, piani: [F, P], muro: { nome: 'intonaco_scrostato', tinta: '#fff4e2', vecchio: .7 }, tetto: 'coppi', pluviale: .2,
      aperture: [{ m: 'porta_vetro', x: 1.4 }, { m: 'vetrina_porta', x: 3.4, scritta: S.n88 }, { m: 'finestra_persiane_aperte', x: 5.6, y: 1.05, tinta: VERDE2 }, { m: 'portafinestra_persiane', x: 2.4, piano: 1, tinta: VERDE2, balcone: 'balcone_fiori' }, { m: 'finestra_persiane_chiuse', x: 5.6, piano: 1, tinta: VERDE2 }],
      pezzi: [{ m: 'tenda', x: 2.75, y: 3.3, tinta: '#f3e6c8' }, { m: 'insegna_bandiera', x: 4.55, y: 2.75, scritta: S.bar }, { m: 'vaso_grande', x: 4.5, y: 0, z: .45 }, { m: 'comignolo', x: 5.8, y: 8.2, z: -2 }] },
    { L: 9.5, P: 9, piani: [F, P, P], muro: { nome: 'intonaco', tinta: '#efe3cc' }, zoccolo: 0, tetto: 'piano', pluviale: 9.3,
      aperture: [{ m: 'saracinesca', x: 2, tinta: GRIGIO }, { m: 'vetrina', x: 5.4, scritta: S.forno }, { m: 'portone_legno', x: 8.2, tinta: BRUNO }, { m: 'portafinestra', x: 2.4, piano: 1, balcone: 'balcone_muratura' }, { m: 'finestra_tapparella', x: 5.4, piano: 1, tinta: '#d8cfae' }, { m: 'finestra_tapparella', x: 7.9, piano: 1, tinta: '#d8cfae' }, { m: 'portafinestra', x: 2.4, piano: 2, balcone: 'balcone_muratura' }, { m: 'finestra_tapparella', x: 5.4, piano: 2, tinta: '#d8cfae' }, { m: 'finestrino', x: 7.9, piano: 2 }],
      pezzi: [{ m: 'insegna', x: 5.4, y: 2.95, scritta: S.panificio }, { m: 'condizionatore', x: 6.65, y: 5.0 }, { m: 'antenna', x: 3, y: 11.1, z: -1.5 }, { m: 'serbatoio', x: 7, y: 11.1, z: -2 }] },
    { L: 11, P: 8, piani: [F, P], muro: { nome: 'intonaco', tinta: '#ffffff' }, zoccolo: 1, cantonali: 'd', tetto: 'piano', cornicione: 1,
      aperture: [{ m: 'portoncino_verde', x: 9.8, tinta: VERDE }, { m: 'finestra', x: 1.3, y: 1.1 }, { m: 'finestra_persiane_aperte', x: 1.4, piano: 1, tinta: VERDE }, { m: 'finestra_persiane_aperte', x: 4.6, piano: 1, tinta: VERDE }, { m: 'portafinestra_persiane_chiuse', x: 8.22, y: 3.23, tinta: VERDE }],
      pezzi: [{ m: 'scala_esterna', x: 5.8, y: 0 }, { m: 'lampione_muro', x: 9.4, y: 5.6 }, { m: 'vaso_grande', x: 2.4, y: 0, z: .4 }] }];
}
/** Di notte: i vetri si accendono con la loro stessa immagine. Per averne solo alcuni accesi usa due InstancedMesh, una con vetro e una con questo clone. */
export function vetroAcceso(vetro, forza = 1.6) { const m = vetro.clone(); m.emissiveMap = m.map; m.emissive = new THREE.Color('#ffd7a0'); m.emissiveIntensity = forza; return m; }
export async function via(scena, o = {}) {
  const kit = await modello('kit/facciate'), g = new THREE.Group(), mont = new Montaggio(kit), S = { tabacchi: scritta('TABACCHI', 2.6, .27, { spazio: 24 }), n88: scritta('APERTO', 1, .27, { corpo: .5 }), forno: scritta('FORNO', 2.6, .27, { spazio: 30 }), panificio: scritta('PANIFICIO SAN PIETRO', 2.84, .44, { spazio: 14, fondo: '#5c1f18', colore: '#f0dcae' }), bar: scritta('CAFFÈ\nDEL CORSO', .62, .62, { fondo: '#23382c', colore: '#ecd9a8', corpo: .34 }), targa: scritta('VIA\nROMA', .62, .36, { corpo: .7 }), n12: scritta('12', .15, .12, { colore: '#173a7a', fondo: '#f4f2ea', corpo: .85 }), n14: scritta('14', .15, .12, { colore: '#173a7a', fondo: '#f4f2ea', corpo: .85 }) };
  let x = 0; for (const c of vie(S)) { c.x = x; if (o.medio) for (const a of [...c.aperture, ...c.pezzi]) a.medio = true; casa(mont, g, c); x += c.L + .02; }
  mont.crea(g); if (o.ora > 20.2) { let q = null; g.traverse(n => { if (n.material?.name === 'vetro') n.material = q ||= vetroAcceso(n.material); }); for (const p of mont.posti.get('lampione_muro')) { const l = new THREE.PointLight('#ffc27a', 9, 14, 1.8), [a, b, c] = mont.meta.lampione_muro.luce; l.position.set(a, b - .15, c + .1).applyMatrix4(p.m4); g.add(l); } }
  g.traverse(n => { if (n.isMesh) n.castShadow = n.receiveShadow = true; }); g.position.x = -x / 2; const fila = new THREE.Group(); fila.add(g); fila.rotation.y = o.giro ?? -.7; scena.add(fila);
  if (o.lontano) { // le stesse case viste da lontano: un rettangolo per modulo sul muro pieno
    const ml = materialeLontano(), g2 = new THREE.Group(); let nx = 0; for (const c of vie(S)) { const H = c.piani.reduce((a, b) => a + b, 0), w = new THREE.Mesh(muroConFori(c.L, H, []), pelle(c.muro.nome, c.muro.tinta)); w.position.x = nx; g2.add(w); const metti = (nome, X, Y, tinta, z = 0) => { const q = new THREE.InstancedMesh(quadroLontano(mont.meta[nome]), ml, 1); q.setMatrixAt(0, new THREE.Matrix4().makeTranslation(nx + X, Y, z)); q.setColorAt(0, new THREE.Color(tinta || '#fff')); g2.add(q); }; for (const a of c.aperture) { const b = c.piani.slice(0, a.piano || 0).reduce((p, q) => p + q, 0), y = b + (a.y ?? mont.meta[a.m].foro[2]); metti(a.m, a.x, y, a.tinta); if (a.balcone) metti(a.balcone, a.x + (a.dx || 0), y, a.tinta, .3); } nx += c.L + .02; }
    g2.position.set(-x / 2, 0, o.lontano === true ? 0 : o.lontano); if (o.solo_lontano) g.visible = false; g2.traverse(n => { if (n.isMesh) n.receiveShadow = true; }); fila.add(g2);
  }
  return { fila, lunga: x, mont };
}
window.prova = async o => {
  const W = o.w || 1600, H = o.h || 900, r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(W, H); document.body.replaceChildren(r.domElement); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.toneMapping = THREE.ACESFilmicToneMapping;
  const s = new THREE.Scene(), cielo = creaCielo(s, r, { ombre: 4096, raggioOmbre: 34 }), { fila, lunga, mont } = await via(s, o);
  const terra = new THREE.Mesh(new THREE.PlaneGeometry(160, 160), new THREE.MeshStandardMaterial({ map: immagine('materiali/basole_c.webp', { colore: true, aniso: 8 }), normalMap: immagine('materiali/basole_n.webp', { aniso: 8 }), roughnessMap: immagine('materiali/basole_a.webp'), normalScale: new THREE.Vector2(1, -1) })); const u = terra.geometry.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * 160 / 2.4, u.getY(i) * 160 / 2.4); terra.rotation.x = -Math.PI / 2; terra.receiveShadow = true; s.add(terra);
  cielo.segui(new THREE.Vector3(0, 0, 0)); cielo.imposta(o.ora ?? 18.4); const t0 = performance.now(); while (progresso.fatti < progresso.chiesti && performance.now() - t0 < 20000) await new Promise(f => setTimeout(f, 60)); s.updateMatrixWorld(true);
  window.gira = { cambia: null }; const cam = new THREE.PerspectiveCamera(50, W / H, .05, 900), foto = {};
  // vista: {da:[x lungo la fila (0 = inizio), altezza, distanza dal muro], a:[...], fov}
  window.vista = v => { const P = p => fila.localToWorld(new THREE.Vector3(p[0] - lunga / 2, p[1], p[2])); cam.fov = v.fov || 50; cam.updateProjectionMatrix(); cam.position.copy(P(v.da)); cam.lookAt(P(v.a)); r.info.reset(); r.render(s, cam); return { chiamate: r.info.render.calls, triangoli: r.info.render.triangles }; };
  return { errori: progresso.errori, lunga };
};
window.pronto = true;
