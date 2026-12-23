import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import mappa from './mappa.json';
import { masseria, sgombra } from './masseria.js';
import { monumenti, sgombraCastello, CASTELLO, LOCOMOTIVA } from './monumenti.js';
import { CAPITOLI } from './storia.js';
import { LIBERE, ABILITA, livello, esercita, cambia, scorre, nuovaVita, GIORNI, EVENTI, AUTO_IN_VENDITA, ABITANTI } from './vita.js';
import { costruisci, SCELTE, BASE } from './avatar.js';
import { telefono } from './telefono.js';
import { attivita, ATTIVITA } from './attivita.js';
import { vestiNico, animaNico, nico } from './nico.js';
import { carica, scrivi } from './salvataggio.js';
import { schermata } from './schermata.js';
import { parla, avanti, APERTURA } from './dialoghi.js';
import { cartone, testona } from './stile.js';
import { OutlineEffect } from 'three/examples/jsm/effects/OutlineEffect.js';
mappa.edifici = mappa.edifici.filter(sgombra).filter(sgombraCastello);

const $ = (id) => document.getElementById(id);
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
document.body.prepend(renderer.domElement);
const scena = new THREE.Scene();
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const contorni = new OutlineEffect(renderer, { defaultThickness: 0.0035, defaultColor: [0.08, 0.05, 0.05] });
scena.fog = new THREE.Fog(0xbfe4ff, 250, 900);
const camera = new THREE.PerspectiveCamera(60, 1, 0.5, 1500);
const ridimensiona = () => { renderer.setSize(innerWidth, innerHeight); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); };
addEventListener('resize', ridimensiona); ridimensiona();
const riflessi = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
const cielo = new THREE.Mesh(new THREE.SphereGeometry(1200, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false,
  vertexShader: 'varying vec3 v; void main(){ v = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
  fragmentShader: 'varying vec3 v; void main(){ float h = clamp(normalize(v).y, 0.0, 1.0); gl_FragColor = vec4(mix(vec3(0.62,0.86,1.0), vec3(0.05,0.36,0.85), pow(h,0.6)), 1.0); #include <colorspace_fragment> }'.replace(' #include <colorspace_fragment> ', '\n#include <colorspace_fragment>\n') }));
scena.add(cielo);
scena.add(new THREE.HemisphereLight(0xe8f4ff, 0xc9b291, 2.1));
const sole = new THREE.DirectionalLight(0xfff3d6, 1.9); scena.add(sole, sole.target);
sole.castShadow = true; sole.shadow.mapSize.set(2048, 2048); sole.shadow.bias = -0.0004; sole.shadow.normalBias = 0.05;
Object.assign(sole.shadow.camera, { left: -70, right: 70, top: 70, bottom: -70, near: 1, far: 400 });

// Trame disegnate al volo (nessuna immagine esterna)
function trama(w, h, disegna) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; disegna(c.getContext('2d'));
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = renderer.capabilities.getMaxAnisotropy(); return t;
}
const caso = (i) => { const v = Math.sin(i * 127.1) * 43758.5453; return v - Math.floor(v); };
function grana(k, w, h, base, n, forza) {
  k.fillStyle = base; k.fillRect(0, 0, w, h);
  for (let i = 0; i < n; i++) { k.fillStyle = caso(i) > 0.5 ? `rgba(255,255,255,${forza})` : `rgba(0,0,0,${forza})`; k.fillRect(caso(i + 0.3) * w, caso(i + 0.7) * h, 2, 2); }
}
const suoloReale = (base, ripeti, forza = 0.07) => { const t = trama(256, 256, (k) => grana(k, 256, 256, base, 5000, forza)); t.repeat.set(ripeti, ripeti); return new THREE.MeshStandardMaterial({ map: t, roughness: 0.95 }); };
const mat = (c) => new THREE.MeshLambertMaterial({ color: c });
function piano(poligono, y, materiale) {
  const g = new THREE.ShapeGeometry(new THREE.Shape(poligono.map(([x, z]) => new THREE.Vector2(x, -z))));
  g.rotateX(-Math.PI / 2); g.translate(0, y, 0);
  const m = new THREE.Mesh(g, materiale); m.receiveShadow = true; m.userData.piatto = true; scena.add(m);
}
const suolo = new THREE.Mesh(new THREE.PlaneGeometry(6000, 6000), suoloReale('#e0c48d', 600, 0.035));
suolo.rotation.x = -Math.PI / 2; suolo.position.y = -0.1; suolo.receiveShadow = true; suolo.userData.piatto = true; scena.add(suolo);
const prato = suoloReale('#6cc04a', 0.12, 0.08);
mappa.verde.forEach((p) => piano(p, 0.02, prato));

const asfalto = [], extraurbane = [], marciapiedi = [], righe = [], sterrato = [striscia0()];
function striscia0() { const g = new THREE.PlaneGeometry(5, 26); g.rotateX(-Math.PI / 2); g.translate(630, 0.074, 2228); return g; }
const centri = mappa.edifici.map((e) => e.p[0]);
const campagna = (x, z) => !centri.some(([a, b]) => Math.abs(a - x) < 45 && Math.abs(b - z) < 45) || z > 1300;
function striscia(dove, ax, az, bx, bz, larg, lungo, y) {
  const g = new THREE.PlaneGeometry(lungo, larg);
  const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * lungo / 4, uv.getY(i) * larg / 4);
  g.rotateX(-Math.PI / 2); g.rotateY(-Math.atan2(bz - az, bx - ax)); g.translate((ax + bx) / 2, y, (az + bz) / 2); dove.push(g);
}
for (const s of mappa.strade) for (let i = 1; i < s.p.length; i++) {
  const [ax, az] = s.p[i - 1], [bx, bz] = s.p[i], l = Math.hypot(bx - ax, bz - az);
  const fuori = campagna((ax + bx) / 2, (az + bz) / 2);
  if (s.w <= 3 && Math.hypot((ax + bx) / 2 - 632, (az + bz) / 2 - 2200) < 160) { striscia(sterrato, ax, az, bx, bz, 5, l + 3, 0.075); continue; }
  if (s.w > 3 && !fuori) striscia(marciapiedi, ax, az, bx, bz, s.w + 3, l + 2, 0.03);
  striscia(fuori ? extraurbane : asfalto, ax, az, bx, bz, s.w, l + s.w * 0.6, 0.06 + s.w * 0.002);
  if (s.w >= 6.5) for (let d = 2; d < l - 2; d += 7) {
    const a = d / l, b = (d + 2.5) / l;
    striscia(righe, ax + (bx - ax) * a, az + (bz - az) * a, ax + (bx - ax) * b, az + (bz - az) * b, 0.14, Math.hypot(bx - ax, bz - az) * (b - a), 0.09);
  }
}
for (const [g, m] of [[marciapiedi, suoloReale('#e9e2d2', 1, 0.03)], [asfalto, suoloReale('#7d8088', 1, 0.035)], [extraurbane, suoloReale('#9d9a94', 1, 0.035)], [sterrato, suoloReale('#d6c29c', 1, 0.09)], [righe, new THREE.MeshStandardMaterial({ color: 0xe8e4d8 })]]) {
  const x = new THREE.Mesh(mergeGeometries(g), m); x.receiveShadow = true; x.userData.piatto = true; scena.add(x);
}

function dentroPianta(p, x, z) {
  let d = false;
  for (let i = 0, j = p.length - 1; i < p.length; j = i++)
    if ((p[i][1] > z) !== (p[j][1] > z) && x < ((p[j][0] - p[i][0]) * (z - p[i][1])) / (p[j][1] - p[i][1]) + p[i][0]) d = !d;
  return d;
}
// Facciate: un modulo di 3,2 x 3 metri per piano
function facciata(k, terra, tipo = 0) {
  grana(k, 256, 256, '#f2eee6', 2500, 0.05);
  k.fillStyle = '#0002'; k.fillRect(0, 0, 256, 6);
  if (terra) {
    k.fillStyle = '#9d9080'; k.fillRect(0, 226, 256, 30);
    k.fillStyle = '#d8cdb8'; k.fillRect(76, 44, 104, 212);
    k.fillStyle = '#5a3b26'; k.fillRect(86, 54, 84, 202);
    k.strokeStyle = '#3b2617'; k.lineWidth = 4; k.strokeRect(92, 62, 34, 180); k.strokeRect(130, 62, 34, 180);
  } else {
    if (tipo === 1) { // portafinestra ad arco, persiane chiuse
      k.fillStyle = '#d6c6a8'; k.beginPath(); k.arc(128, 96, 56, Math.PI, 0); k.fill(); k.fillRect(72, 96, 112, 136);
      k.fillStyle = '#7a5134'; k.beginPath(); k.arc(128, 98, 45, Math.PI, 0); k.fill(); k.fillRect(83, 98, 90, 132);
      k.fillStyle = '#0004'; for (let y = 70; y < 228; y += 11) k.fillRect(86, y, 84, 4); k.fillRect(126, 56, 4, 174);
      return;
    }
    if (tipo === 2) { // finestra piccola con davanzale e tapparella
      k.fillStyle = '#e2dacb'; k.fillRect(66, 60, 124, 132);
      k.fillStyle = '#31414f'; k.fillRect(76, 70, 104, 114);
      k.fillStyle = '#b9b2a4'; k.fillRect(76, 70, 104, 46); k.fillStyle = '#0003'; for (let y = 76; y < 116; y += 8) k.fillRect(76, y, 104, 2);
      k.fillStyle = '#eee'; k.fillRect(125, 116, 6, 68); k.fillStyle = '#bdb3a0'; k.fillRect(58, 190, 140, 12);
      return;
    }
    k.fillStyle = '#ddd3c0'; k.fillRect(70, 46, 116, 172);
    k.fillStyle = '#2c3e50'; k.fillRect(82, 58, 92, 160);
    k.fillStyle = '#ffffff30'; k.fillRect(88, 64, 36, 90);
    k.fillStyle = '#3f6b4f'; k.fillRect(48, 58, 30, 160); k.fillRect(178, 58, 30, 160);
    k.fillStyle = '#0003'; for (let y = 66; y < 214; y += 12) { k.fillRect(52, y, 22, 4); k.fillRect(182, y, 22, 4); }
  }
}
const tinte = [0xffffff, 0xfff1c9, 0xffd9b8, 0xffffff, 0xd9efff, 0xffc9c0].map((c) => new THREE.Color(c));
const alti = [[], [], []], bassi = [], tetti = [];
const rilievi = { solette: [], ferro: [], roba: [] };
const colorati = [], falde = [];
const vivaci = [0xe8433f, 0x2f8fd8, 0x35a853, 0xf2a81d, 0x9b51c9].map((c) => new THREE.Color(c));
const fiori = [0xff4f7b, 0xffd23f, 0xff7a1a].map((c) => new THREE.Color(c));
// Scatola orientata come il muro: u lungo il muro, f in fuori
function sporgenza(dove, a, t, n, u, f, y, lu, al, pr) {
  const g = new THREE.BoxGeometry(lu, al, pr);
  g.rotateY(-Math.atan2(t[1], t[0]));
  g.translate(a[0] + t[0] * u + n[0] * f, y, a[1] + t[1] * u + n[2] * f); dove.push(g);
}
const tinge = (g, c) => { const a = new Float32Array(g.attributes.position.count * 3); for (let k = 0; k < a.length; k += 3) c.toArray(a, k); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; };
function muro(a, b, y0, y1, n, colore) {
  const l = Math.hypot(b[0] - a[0], b[1] - a[1]), u = Math.max(1, Math.round(l / 3.2)), v = (y1 - y0) / 3;
  const g = new THREE.BufferGeometry();
  const P = [a[0], y0, a[1], b[0], y0, b[1], b[0], y1, b[1], a[0], y0, a[1], b[0], y1, b[1], a[0], y1, a[1]];
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, u, 0, u, v, 0, 0, u, v, 0, v], 2));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(Array(6).fill(n).flat(), 3));
  return tinge(g, colore);
}
mappa.edifici.forEach((e, i) => {
  const piani = e.h ? Math.max(1, Math.round(e.h / 3)) : (i % 5 ? 2 : 1), h = piani * 3 + 0.4;
  const colore = tinte[i % tinte.length];
  let area = 0; e.p.forEach(([x, z], k) => { const [X, Z] = e.p[(k + 1) % e.p.length]; area += x * Z - X * z; });
  const p = area > 0 ? e.p : [...e.p].reverse();
  p.forEach((a, k) => {
    const b = p[(k + 1) % p.length], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, n = [dz / l, 0, -dx / l];
    bassi.push(muro(a, b, 0, 3, n, colore));
    const stile = Math.floor(i / 3) % 3;
    if (piani > 1) alti[stile].push(muro(a, b, 3, piani * 3, n, colore));
    const t = [dx / l, dz / l];
    if (l > 1) {
      sporgenza(rilievi.solette, a, t, n, l / 2, 0.1, piani * 3 + 0.05, l + 0.2, 0.22, 0.3); // cornicione
      sporgenza(rilievi.solette, a, t, n, l / 2, 0.04, 3, l, 0.14, 0.16); // marcapiano
    }
    const moduli = Math.max(1, Math.round(l / 3.2)), passo = l / moduli;
    const tinta = (dove, c) => tinge(dove[dove.length - 1], c);
    if (l > 2.6) for (let q = 0; q < moduli; q++) {
      const u = (q + 0.5) * passo, r = caso(i * 17 + k * 5 + q);
      if (r < 0.16) { // tenda a strisce
        for (let z = 0; z < 6; z++) { sporgenza(colorati, a, t, n, u - 0.85 + z * 0.34, 0.45, 2.55, 0.34, 0.09, 0.9); tinta(colorati, z % 2 ? new THREE.Color(0xfffaf0) : vivaci[(i + q) % 5]); }
      }
      if (piani > 1 && r > 0.6) { // fioriera
        sporgenza(colorati, a, t, n, u, 0.2, 3.62, 1.1, 0.22, 0.28); tinta(colorati, new THREE.Color(0xb5562b));
        for (let z = -2; z <= 2; z++) { sporgenza(colorati, a, t, n, u + z * 0.22, 0.2, 3.82 + (z % 2) * 0.04, 0.2, 0.18, 0.22); tinta(colorati, z % 2 ? new THREE.Color(0x3fae3f) : fiori[(i + z + 5) % 3]); }
      }
    }
    if (l > 2.6 && stile < 2) for (let q = 0; q < moduli; q++) for (let pn = 1; pn < piani; pn++) {
      if (caso(i * 31 + k * 7 + q + pn) < 0.3) continue;
      const u = (q + 0.5) * passo, y = pn * 3, w = Math.min(2.4, passo * 0.82);
      sporgenza(rilievi.solette, a, t, n, u, 0.42, y + 0.06, w, 0.14, 0.85);
      sporgenza(rilievi.ferro, a, t, n, u, 0.82, y + 1.05, w, 0.06, 0.06);
      for (const lato of [-w / 2, w / 2]) sporgenza(rilievi.ferro, a, t, n, u + lato, 0.42, y + 1.05, 0.05, 0.05, 0.82);
      for (let x = -w / 2; x <= w / 2 + 0.01; x += w / 8) sporgenza(rilievi.ferro, a, t, n, u + x, 0.82, y + 0.58, 0.035, 0.95, 0.035);
    }
    tetti.push(muro(a, b, piani * 3, h, n, new THREE.Color(0xc9bba2)));
  });
  const tetto = new THREE.ShapeGeometry(new THREE.Shape(p.map(([x, z]) => new THREE.Vector2(x, -z))));
  tetto.rotateX(-Math.PI / 2); tetto.translate(0, piani * 3, 0);
  tetti.push(tinge(tetto.toNonIndexed(), new THREE.Color(i % 3 ? 0xd9603f : 0x4f7fc4)));
  if (p.length === 4 && i % 3) {
    const lato = (k) => Math.hypot(p[(k + 1) % 4][0] - p[k][0], p[(k + 1) % 4][1] - p[k][1]);
    const o = lato(0) + lato(2) > lato(1) + lato(3) ? 0 : 1, [A, B, C, D] = [0, 1, 2, 3].map((k) => p[(k + o) % 4]);
    const colmo = h + Math.min(2.2, lato((o + 1) % 4) * 0.3);
    const M = [(B[0] + C[0]) / 2, colmo, (B[1] + C[1]) / 2], N = [(D[0] + A[0]) / 2, colmo, (D[1] + A[1]) / 2], v = (q) => [q[0], h, q[1]];
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute([v(A), v(B), M, v(A), M, N, v(C), v(D), N, v(C), N, M, v(B), v(C), M, v(D), v(A), N].flat(), 3));
    g.computeVertexNormals();
    falde.push(tinge(g, new THREE.Color([0xd9482f, 0xc8623a, 0x3d74c4][i % 7 < 5 ? i % 2 : 2])));
  }
  // Sul tetto: comignoli, serbatoi e torrini, solo se cadono dentro la pianta
  const xs = p.map((q) => q[0]), zs = p.map((q) => q[1]), cx = xs.reduce((a, b) => a + b) / p.length, cz = zs.reduce((a, b) => a + b) / p.length;
  if (dentroPianta(p, cx, cz) && i % 4 && !(p.length === 4 && i % 3)) {
    const g = i % 4 === 1 ? new THREE.BoxGeometry(2.2, 2.2, 2.2) : i % 4 === 2 ? new THREE.CylinderGeometry(0.6, 0.6, 1.2, 10) : new THREE.BoxGeometry(0.6, 1.3, 0.6);
    g.translate(cx, piani * 3 + (i % 4 === 1 ? 1.1 : 0.65), cz); rilievi.roba.push(g);
  }
  e.box = [Math.min(...e.p.map((q) => q[0])), Math.max(...e.p.map((q) => q[0])), Math.min(...e.p.map((q) => q[1])), Math.max(...e.p.map((q) => q[1]))];
});
for (const [g, m] of [[bassi, trama(256, 256, (k) => facciata(k, true))], ...alti.map((g, t) => [g, trama(256, 256, (k) => facciata(k, false, t))]), [tetti, null]]) {
  const x = new THREE.Mesh(mergeGeometries(g), new THREE.MeshStandardMaterial({ map: m, vertexColors: true, roughness: 0.9, side: THREE.DoubleSide }));
  x.castShadow = x.receiveShadow = true; x.userData.piatto = true; scena.add(x);
}

for (const [g, colore, metalness] of [[rilievi.solette, 0xd9cfbd, 0], [rilievi.ferro, 0x202225, 0.6], [rilievi.roba, 0xcabfae, 0]]) {
  const x = new THREE.Mesh(mergeGeometries(g), new THREE.MeshStandardMaterial({ color: colore, metalness, roughness: 0.75 }));
  x.castShadow = x.receiveShadow = true; scena.add(x);
}

for (const g of [colorati, falde]) {
  const x = new THREE.Mesh(mergeGeometries(g), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.8, side: THREE.DoubleSide }));
  x.castShadow = x.receiveShadow = true; x.userData.piatto = true; scena.add(x);
}

function dentro(x, z) {
  return mappa.edifici.some(({ p, box }) => {
    if (x < box[0] || x > box[1] || z < box[2] || z > box[3]) return false;
    let d = false;
    for (let i = 0, j = p.length - 1; i < p.length; j = i++)
      if ((p[i][1] > z) !== (p[j][1] > z) && x < ((p[j][0] - p[i][0]) * (z - p[i][1])) / (p[j][1] - p[i][1]) + p[i][0]) d = !d;
    return d;
  });
}
const libero = (x, z, r) => ![[0, 0], [r, 0], [-r, 0], [0, r], [0, -r]].some(([a, b]) => dentro(x + a, z + b));
// Punto libero più vicino, sulla strada
function suStrada(x, z) {
  let meglio, dist = 1e9;
  for (const s of mappa.strade) for (const [a, b] of s.p) {
    const d = Math.hypot(a - x, b - z);
    if (d < dist && libero(a, b, 1.5)) { dist = d; meglio = [a, b]; }
  }
  return meglio;
}
// Coordinate geografiche -> metri (stessa origine di mappa.py)
const geo = (lat, lon) => [(lon - 16.9765) * 111320 * Math.cos((40.609 * Math.PI) / 180), (40.609 - lat) * 110950];

function cartello(testo, x, y, z, scala = 1) {
  const c = document.createElement('canvas'); c.width = 512; c.height = 96;
  const k = c.getContext('2d');
  k.fillStyle = '#000b'; k.fillRect(0, 0, 512, 96);
  k.fillStyle = '#fff'; k.font = 'bold 40px system-ui'; k.textAlign = 'center'; k.textBaseline = 'middle';
  k.fillText(testo, 256, 48, 490);
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c) }));
  s.scale.set(16 * scala, 3 * scala, 1); s.position.set(x, y, z); scena.add(s);
}
for (const e of mappa.edifici) if (e.n && e.n !== 'Palagianello') cartello(e.n, (e.box[0] + e.box[1]) / 2, 14, (e.box[2] + e.box[3]) / 2, 0.8);

// Mixò: Via Roma 5 (punto da confermare). Sacramento: nodo OSM dell'agriturismo.
const luoghi = [
  { id: 'mixo', nome: 'Mixò - caffè', pos: suStrada(...geo(40.61105, 16.97650)), colore: 0xffb300 },
  { id: 'sacramento', nome: 'Sacramento - salva', pos: suStrada(...geo(40.5887224, 16.9839727)), colore: 0x2ecc71 },
];
for (const l of luoghi) {
  const [x, z] = l.pos;
  const faro = new THREE.Mesh(new THREE.CylinderGeometry(2.5, 2.5, 12, 20, 1, true), new THREE.MeshBasicMaterial({ color: l.colore, transparent: true, opacity: 0.4, side: THREE.DoubleSide, depthWrite: false }));
  faro.position.set(x, 6, z); scena.add(faro);
  cartello(l.nome, x, 14, z);
}

function istanze(geometria, materiale, punti, scala = () => 1) {
  const m = new THREE.InstancedMesh(geometria, materiale, punti.length), o = new THREE.Object3D();
  punti.forEach(([x, z], i) => { o.position.set(x, 0, z); o.rotation.y = caso(i) * 6.3; o.scale.setScalar(scala(i)); o.updateMatrix(); m.setMatrixAt(i, o.matrix); });
  m.castShadow = true; scena.add(m);
}
const sullAsfalto = (x, z) => mappa.strade.some((s) => s.p.some((a, i) => {
  if (!i) return false;
  const [ax, az] = s.p[i - 1], dx = a[0] - ax, dz = a[1] - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1)));
  return Math.hypot(x - ax - dx * t, z - az - dz * t) < s.w / 2 + 0.4;
}));
const lampioni = [], alberi = [];
for (const s of mappa.strade) if (s.w > 3) for (let i = 1; i < s.p.length; i++) {
  const [ax, az] = s.p[i - 1], [bx, bz] = s.p[i], dx = bx - ax, dz = bz - az, l = Math.hypot(dx, dz);
  for (let d = 8; d < l; d += 28) {
    const x = ax + dx * d / l - dz / l * (s.w / 2 + 0.9), z = az + dz * d / l + dx / l * (s.w / 2 + 0.9);
    if (!dentro(x, z) && !sullAsfalto(x, z)) lampioni.push([x, z]);
  }
}
for (const p of mappa.verde) {
  const xs = p.map((q) => q[0]), zs = p.map((q) => q[1]), x0 = Math.min(...xs), z0 = Math.min(...zs), w = Math.max(...xs) - x0, h = Math.max(...zs) - z0;
  for (let i = 0, n = Math.min(120, w * h / 90); i < n; i++) {
    const x = x0 + caso(i + w) * w, z = z0 + caso(i + h + 0.5) * h;
    if (!dentro(x, z) && !sullAsfalto(x, z)) alberi.push([x, z]);
  }
}
const metallo = new THREE.MeshStandardMaterial({ color: 0x2b2f33, metalness: 0.7, roughness: 0.4 });
istanze(mergeGeometries([new THREE.CylinderGeometry(0.07, 0.11, 5, 8).translate(0, 2.5, 0), new THREE.BoxGeometry(0.9, 0.08, 0.08).translate(0.4, 5, 0)]), metallo, lampioni);
istanze(new THREE.SphereGeometry(0.18, 8, 8).translate(0.85, 4.9, 0), new THREE.MeshStandardMaterial({ color: 0xfff1c0, emissive: 0x665522 }), lampioni);
istanze(new THREE.CylinderGeometry(0.18, 0.3, 2.4, 7).translate(0, 1.2, 0), mat(0x5b4330), alberi);
const chioma = mergeGeometries([[0, 3.3, 0, 1.6], [0.9, 2.9, 0.3, 1.1], [-0.7, 3.1, -0.6, 1.2], [0.1, 4.3, 0.2, 1.1]].map(([x, y, z, r]) => new THREE.IcosahedronGeometry(r, 1).translate(x, y, z)));
istanze(chioma, new THREE.MeshStandardMaterial({ color: 0x3fae3f, roughness: 1 }), alberi, (i) => 0.7 + caso(i + 2) * 0.7);

// Campagna attorno a Sacramento: guardrail, siepi, lampioni alti e pini
const zincato = new THREE.MeshStandardMaterial({ color: 0xb8bcbf, metalness: 0.75, roughness: 0.45, envMap: riflessi });
const lame = [], paletti = [], cespugli = [], pali = [], pini = [];
const [sacX, sacZ] = geo(40.5887224, 16.9839727);
for (const s of mappa.strade) for (let i = 1; i < s.p.length; i++) {
  const [ax, az] = s.p[i - 1], [bx, bz] = s.p[i], dx = bx - ax, dz = bz - az, l = Math.hypot(dx, dz);
  const mx = (ax + bx) / 2, mz = (az + bz) / 2;
  if (l < 1 || !campagna(mx, mz) || Math.hypot(mx - sacX, mz - sacZ) > 1100) continue;
  const tx = dx / l, tz = dz / l;
  for (const lato of s.w >= 9 ? [-1, 1] : s.w > 3 ? [-1] : []) {
    for (let d = 0; d < l; d += 2.5) {
      const x = ax + tx * (d + 1.25) - tz * lato * (s.w / 2 + 0.7), z = az + tz * (d + 1.25) + tx * lato * (s.w / 2 + 0.7);
      if (sullAsfalto(x, z)) continue;
      paletti.push([x, z]);
      lame.push(new THREE.BoxGeometry(2.55, 0.3, 0.07).rotateY(-Math.atan2(tz, tx)).translate(x, 0.65, z));
    }
  }
  if (s.w > 3 && s.w < 9) for (let d = 0; d < l; d += 1.6) {
    const x = ax + tx * d - tz * (s.w / 2 + 2), z = az + tz * d + tx * (s.w / 2 + 2);
    if (!sullAsfalto(x, z) && !dentro(x, z)) cespugli.push([x, z]);
  }
  if (s.w >= 6) for (let d = 15; d < l; d += 45) {
    const x = ax + tx * d + tz * (s.w / 2 + 1.6), z = az + tz * d - tx * (s.w / 2 + 1.6);
    if (!sullAsfalto(x, z)) { pali.push([x, z]); if (caso(x + z) > 0.6) pini.push([x + tz * 6, z - tx * 6]); }
  }
}
if (lame.length) { const m = new THREE.Mesh(mergeGeometries(lame), zincato); m.castShadow = m.receiveShadow = true; scena.add(m); }
istanze(new THREE.BoxGeometry(0.09, 0.8, 0.09).translate(0, 0.4, 0), zincato, paletti);
istanze(mergeGeometries([[0, 0.6, 0, 0.75], [0.2, 1.3, 0.1, 0.65], [-0.2, 1.8, -0.1, 0.45]].map(([x, y, z, r]) => new THREE.IcosahedronGeometry(r, 1).translate(x, y, z))),
  new THREE.MeshStandardMaterial({ color: 0x57b83c, roughness: 1 }), cespugli, (i) => 0.85 + caso(i) * 0.3);
istanze(mergeGeometries([new THREE.CylinderGeometry(0.1, 0.16, 10, 8).translate(0, 5, 0), new THREE.BoxGeometry(1.8, 0.1, 0.1).translate(0.85, 10, 0), new THREE.BoxGeometry(0.7, 0.16, 0.3).translate(1.8, 9.95, 0)]), zincato, pali);
istanze(new THREE.CylinderGeometry(0.2, 0.32, 4, 7).translate(0, 2, 0), mat(0x5b4330), pini);
istanze(mergeGeometries([[0, 5, 0, 2.3], [1.4, 4.6, 0.4, 1.6], [-1.3, 4.7, -0.5, 1.7], [0.2, 6.1, 0.2, 1.5]].map(([x, y, z, r]) => new THREE.IcosahedronGeometry(r, 1).scale(1, 0.75, 1).translate(x, y, z))),
  new THREE.MeshStandardMaterial({ color: 0x2f9a45, roughness: 1 }), pini);
mappa.edifici.push(...masseria({ scena, trama, grana, istanze, sullAsfalto, caso }));

mappa.edifici.push(...monumenti({ scena, trama, grana }));

const viali = [], panche = [];
for (const s of mappa.strade) if (s.w > 3 && s.w < 9) for (let i = 1; i < s.p.length; i++) {
  const [ax, az] = s.p[i - 1], [bx, bz] = s.p[i], dx = bx - ax, dz = bz - az, l = Math.hypot(dx, dz);
  for (let d = 18; d < l; d += 22) {
    const x = ax + dx * d / l + dz / l * (s.w / 2 + 1.1), z = az + dz * d / l - dx / l * (s.w / 2 + 1.1);
    if (libero(x, z, 1) && !sullAsfalto(x, z)) (caso(x * 3 + z) > 0.8 ? panche : viali).push([x, z]);
  }
}
istanze(new THREE.CylinderGeometry(0.14, 0.2, 2, 7).translate(0, 1, 0), mat(0x8a5a34), viali);
istanze(mergeGeometries([[0, 2.6, 0, 1], [0.55, 2.3, 0.2, 0.7], [-0.5, 2.4, -0.3, 0.75], [0, 3.3, 0, 0.7]].map(([x, y, z, r]) => new THREE.IcosahedronGeometry(r, 2).translate(x, y, z))),
  mat(0x45b83f), viali, (i) => 0.8 + caso(i + 9) * 0.4);
istanze(mergeGeometries([new THREE.BoxGeometry(1.6, 0.12, 0.5).translate(0, 0.45, 0), new THREE.BoxGeometry(1.6, 0.5, 0.1).translate(0, 0.8, -0.22), new THREE.BoxGeometry(0.1, 0.45, 0.4).translate(-0.65, 0.22, 0), new THREE.BoxGeometry(0.1, 0.45, 0.4).translate(0.65, 0.22, 0)]), mat(0xb06a32), panche);
const nuvole = new THREE.Group(); scena.add(nuvole);
const bianco = new THREE.MeshBasicMaterial({ color: 0xffffff, fog: false });
for (let i = 0; i < 16; i++) {
  const a = i * 2.4, r = 500 + caso(i) * 300;
  for (let k = 0; k < 4; k++) { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(18 + caso(i * 4 + k) * 14, 2), bianco); m.position.set(Math.cos(a) * r + k * 28 - 40, 190 + caso(i + 1) * 80 + (k % 2) * 8, Math.sin(a) * r); m.scale.y = 0.5; nuvole.add(m); }
}

// Colline azzurrine all'orizzonte
const colline = new THREE.CylinderGeometry(1100, 1100, 1, 180, 1, true);
const c0 = colline.attributes.position;
for (let i = 0; i < c0.count; i++) { const a = Math.atan2(c0.getZ(i), c0.getX(i)); c0.setY(i, c0.getY(i) > 0 ? 45 + 18 * Math.sin(a * 5) + 9 * Math.sin(a * 13 + 1) : -5); }
const orizzonte = new THREE.Mesh(colline, new THREE.MeshBasicMaterial({ color: 0x8ea6bf, side: THREE.BackSide, fog: false }));
scena.add(orizzonte);

function pezzo(geometria, materiale, x, y, z, padre) {
  const m = new THREE.Mesh(geometria, materiale); m.position.set(x, y, z); m.castShadow = true; padre.add(m); return m;
}
const tessuto = (c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.85 });
const pelle = tessuto(0xd9a47c), scuro = tessuto(0x241a14);
function persona(cMaglia, cPantaloni, cCapelli = scuro, senzaTesta = false) {
  const g0 = new THREE.Group(), corpo = new THREE.Group(); g0.add(corpo); scena.add(g0);
  const giacca = tessuto(cMaglia), jeans = tessuto(cPantaloni);
  function arto(x, y, raggio, lungo, m) {
    const g = new THREE.Group(); g.position.set(x, y, 0); corpo.add(g);
    pezzo(new THREE.CapsuleGeometry(raggio, lungo, 4, 8), m, 0, -(lungo / 2 + raggio * 0.5), 0, g); return g;
  }
  g0.gambe = [-0.13, 0.13].map((x) => { const g = arto(x, 0.92, 0.11, 0.68, jeans); pezzo(new THREE.BoxGeometry(0.19, 0.1, 0.32), scuro, 0, -0.87, 0.06, g); return g; });
  g0.braccia = [-0.34, 0.34].map((x) => { const g = arto(x, 1.5, 0.08, 0.52, giacca); pezzo(new THREE.SphereGeometry(0.07, 8, 6), pelle, 0, -0.68, 0, g); return g; });
  pezzo(new THREE.CapsuleGeometry(0.23, 0.38, 4, 12), giacca, 0, 1.24, 0, corpo).scale.z = 0.7;
  pezzo(new THREE.SphereGeometry(0.17, 14, 10), pelle, 0, 1.79, 0, corpo);
  pezzo(new THREE.SphereGeometry(0.182, 14, 8, 0, 6.29, 0, 1.4), cCapelli, 0, 1.81, -0.015, corpo).rotation.x = -0.35;
  corpo.traverse((o) => { if (o.material === giacca) o.userData.felpa = true; });
  g0.corpo = corpo; if (!senzaTesta) testona(g0, pezzo); return g0;
}
function cammina(g, fase, ampiezza) {
  const a = Math.sin(fase) * ampiezza;
  g.gambe[0].rotation.x = -a; g.gambe[1].rotation.x = a;
  g.braccia[0].rotation.x = a * 0.8; g.braccia[1].rotation.x = -a * 0.8;
}

function macchina(tinta) {
const auto = new THREE.Group(); scena.add(auto);
const vernice = new THREE.MeshPhysicalMaterial({ color: tinta, metalness: 0.5, roughness: 0.3, clearcoat: 1, envMap: riflessi });
const vetro = new THREE.MeshPhysicalMaterial({ color: 0x18242e, metalness: 0.9, roughness: 0.08, envMap: riflessi });
// Profilo laterale (lunghezza, altezza) estruso sulla larghezza
function profilo(punti, largo, materiale) {
  const g = new THREE.ExtrudeGeometry(new THREE.Shape(punti.map(([a, b]) => new THREE.Vector2(a, b))), { depth: largo, bevelThickness: 0.08, bevelSize: 0.08, bevelSegments: 3 });
  g.translate(0, 0, -largo / 2); g.rotateY(-Math.PI / 2); pezzo(g, materiale, 0, 0, 0, auto);
}
profilo([[-2, 0.42], [2, 0.42], [2.08, 0.75], [1.9, 0.95], [0.85, 1.08], [-1.45, 1.1], [-2.05, 0.98]], 1.66, vernice);
profilo([[-1.55, 1.12], [0.9, 1.1], [0.25, 1.6], [-0.95, 1.63]], 1.46, vetro);
pezzo(new RoundedBoxGeometry(1.5, 0.08, 1.25, 2, 0.04), vernice, 0, 1.69, -0.35, auto);
const gomma = tessuto(0x0c0c0c), cerchio = new THREE.MeshStandardMaterial({ color: 0xcfd3d6, metalness: 1, roughness: 0.25, envMap: riflessi });
for (const x of [-0.84, 0.84]) for (const z of [-1.35, 1.35]) {
  pezzo(new THREE.CylinderGeometry(0.4, 0.4, 0.3, 24).rotateZ(Math.PI / 2), gomma, x, 0.4, z, auto);
  pezzo(new THREE.CylinderGeometry(0.24, 0.24, 0.32, 8).rotateZ(Math.PI / 2), cerchio, x, 0.4, z, auto);
}
for (const x of [-0.55, 0.55]) {
  pezzo(new THREE.BoxGeometry(0.34, 0.14, 0.06), new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xbbbbaa }), x, 0.82, 2.13, auto);
  pezzo(new THREE.BoxGeometry(0.34, 0.14, 0.06), new THREE.MeshStandardMaterial({ color: 0xaa0000, emissive: 0x550000 }), x, 0.85, -2.14, auto);
}
auto.v = 0; auto.tinta = tinta; return auto;
}

// Partenza: centro del paese. Si riparte da Sacramento se c'è un salvataggio.
const nuovoStato = () => ({ soldi: 20, energia: 70, caffe: 0, missione: 0, auto: [], ...nuovaVita() });
const stato = nuovoStato();
let ospite = true, inMenu = true;
const [px, pz] = suStrada(0, 0);
// Il protagonista: il modello 3D di Nico
const omino = persona(0x16161a, 0x202229, scuro, true);
omino.position.set(px, 0, pz);
const posto = [4, -4, 3.5, -3.5].flatMap((d) => [[px, pz + d], [px + d, pz]]).find(([x, z]) => libero(x, z, 1.2)) || [px, pz];
const miaAuto = macchina(0x0d3f8f); miaAuto.position.set(posto[0], 0, posto[1]);
// Le auto che hai preso restano tue; quelle lasciate a Sacramento si ritrovano alla riapertura
const mie = [];
// In storia giochi col tuo personaggio (modello provvisorio), da ospite con Nico
const provvisorio = costruisci(BASE); omino.add(provvisorio);

// Grafo delle strade, per traffico, passanti e carabinieri
const nodi = new Map();
const nodo = (p) => { const k = p.join(); if (!nodi.has(k)) nodi.set(k, { x: p[0], z: p[1], v: [] }); return nodi.get(k); };
for (const s of mappa.strade) if (s.w > 3 && s.w < 9) for (let i = 1; i < s.p.length; i++) {
  const a = nodo(s.p[i - 1]), b = nodo(s.p[i]); if (a !== b) { a.v.push(b); b.v.push(a); }
}
const tutti = [...nodi.values()];
const aCaso = (min, max) => {
  const c = tutti.filter((n) => { const d = Math.hypot(n.x - omino.position.x, n.z - omino.position.z); return d > min && d < max; });
  return (c.length ? c : tutti)[Math.floor(Math.random() * (c.length || tutti.length))];
};
function metti(o, scarto) {
  const n = aCaso(20, 140); o.da = n; o.a = n.v[Math.floor(Math.random() * n.v.length)]; o.position.set(n.x, 0, n.z); o.scarto = scarto;
}
// Avanza lungo le strade, sul lato destro; ritorna la direzione
function segui(o, v, dt) {
  const dx = o.a.x - o.da.x, dz = o.a.z - o.da.z, l = Math.hypot(dx, dz) || 1;
  const tx = o.a.x - (dz / l) * o.scarto - o.position.x, tz = o.a.z + (dx / l) * o.scarto - o.position.z, d = Math.hypot(tx, tz);
  if (d < 1.2) { const s = o.a.v.filter((n) => n !== o.da); const n = s.length ? s[Math.floor(Math.random() * s.length)] : o.da; o.da = o.a; o.a = n; return; }
  const meta = Math.atan2(tx, tz); o.rotation.y += giro(meta - o.rotation.y) * Math.min(1, dt * 7);
  o.position.x += (tx / d) * v * dt; o.position.z += (tz / d) * v * dt;
}
const giro = (a) => Math.atan2(Math.sin(a), Math.cos(a));

const maglie = [0x2e6b8f, 0x3d7a44, 0xc9a227, 0x6a4a8c, 0xd9d9d9, 0x333333, 0xb5562b];
const passanti = Array.from({ length: 22 }, (_, i) => {
  const g = persona(maglie[i % 7], maglie[(i + 3) % 7]); g.velo = 0.8 + Math.random() * 0.9; g.giu = 0; g.paura = 0; g.vita = 2; g.fermo = 0;
  // Corporature diverse; i primi hanno un nome e tornano sempre uguali
  const k = 0.9 + ((i * 7) % 10) / 45; g.scale.set(k * (0.94 + (i % 3) * 0.07), k, k);
  g.nome = ABITANTI[i];
  metti(g, 3.9); return g;
});
const traffico = Array.from({ length: 9 }, (_, i) => {
  const c = macchina([0xb02a2a, 0xe5e5e5, 0x2b2b2b, 0x9aa3ab, 0x1f6f4a, 0xd59a1c][i % 6]); metti(c, 1.6); return c;
});

// Auto parcheggiate lungo il marciapiede (si possono rubare)
const parcheggiate = [];
for (let i = 3; i < tutti.length && parcheggiate.length < 24; i += 7) {
  const n = tutti[i], m = n.v[0]; if (!m) continue;
  const dx = m.x - n.x, dz = m.z - n.z, l = Math.hypot(dx, dz);
  if (l < 9 || Math.hypot(n.x - px, n.z - pz) > 400) continue;
  const x = n.x + dx / 2 - (dz / l) * 2.4, z = n.z + dz / 2 + (dx / l) * 2.4;
  if (!libero(x, z, 1.1)) continue;
  const c = macchina([0x7d1f1f, 0xf0f0f0, 0x1c1c1e, 0x8b9299, 0x243b6b][i % 5]); c.position.set(x, 0, z); c.rotation.y = Math.atan2(dx, dz); parcheggiate.push(c);
}

// Carabinieri: arrivano quando si combinano guai
let stelle = 0, calma = 0, arresto = 0;
const pattuglie = [];
function reato(n = 1) {
  stelle = Math.min(3, stelle + n); calma = 25;
  while (pattuglie.length < stelle) {
    const c = macchina(0x0a1445); metti(c, 1.6);
    const luce = new THREE.Mesh(new THREE.BoxGeometry(1, 0.16, 0.3), new THREE.MeshStandardMaterial({ color: 0x2255ff, emissive: 0x2255ff }));
    luce.position.set(0, 1.83, -0.35); c.add(luce); c.luce = luce; c.pensa = 0; pattuglie.push(c);
  }
}
function viaPattuglie() { stelle = 0; arresto = 0; for (const c of pattuglie) scena.remove(c); pattuglie.length = 0; }
// Prossimo incrocio verso il giocatore (ricerca in ampiezza)
function verso(da, p) {
  let meta = da, m = 1e9; for (const n of tutti) { const d = (n.x - p.x) ** 2 + (n.z - p.z) ** 2; if (d < m) { m = d; meta = n; } }
  const prima = new Map([[meta, meta]]), coda = [meta];
  for (let i = 0; i < coda.length && !prima.has(da); i++) for (const n of coda[i].v) if (!prima.has(n)) { prima.set(n, coda[i]); coda.push(n); }
  return prima.get(da) || da.v[0];
}

const mete = {
  mixo: luoghi[0].pos, sacramento: luoghi[1].pos,
  ottica: suStrada(-40, -120), arteoro: suStrada(60, 60), diram: suStrada(150, -150), padel: suStrada(180, 90),
  sublime: suStrada(-150, 30), inlab: suStrada(100, -40),
  locomotiva: suStrada(...LOCOMOTIVA), castello: suStrada(CASTELLO[0], CASTELLO[1] + 20),
  santuario: suStrada(-225, -715), comune: suStrada(53, -287),
};
attivita({ scena, mete, strade: mappa.strade, dentro, libero, trama, persona, cartello });
const faroMeta = new THREE.Mesh(new THREE.CylinderGeometry(2, 2, 40, 20, 1, true), new THREE.MeshBasicMaterial({ color: 0xff2d95, transparent: true, opacity: 0.35, side: THREE.DoubleSide, depthWrite: false }));
scena.add(faroMeta);
stato.missione ||= 0;
let tappa = 0, resta = 0, colpi = 0, serve = 0;
const missione = () => (ospite ? undefined : CAPITOLI[stato.missione]);
const meta = () => missione() && mete[missione().tappe[tappa].dove];
const allaMeta = () => { const m = meta(), p = corpoAttivo().position; return m && Math.hypot(p.x - m[0], p.z - m[1]) < 10; };
const tappaOra = () => missione()?.tappe[tappa];
function messaggio(da, testo) { stato.messaggi.push({ da, testo }); if (stato.messaggi.length > 30) stato.messaggi.shift(); }
// Chiude la tappa; a fine capitolo paga, sblocca e fa telefonare Nico
function avanza(dice) {
  const m = missione(); tappa++;
  if (tappa >= m.tappe.length) {
    const indice = stato.missione;
    const nuove = Object.values(LIBERE).filter((a) => a.dopo === indice).map((a) => a.nome);
    stato.soldi += m.premio; stato.missione++; tappa = 0; resta = 0; registra();
    dillo(`Capitolo «${m.titolo}» completato: +${m.premio} €.${nuove.length ? ' Sbloccato: ' + nuove.join(', ') + '.' : ''} ${dice || ''}`);
    const poi = missione();
    if (poi?.chiamata) { poi.chiamata.forEach((t) => messaggio('Nico', t)); daChiamare = 3.5; }
    return;
  }
  resta = tappaOra().tempo || 0; dillo(dice || tappaOra().testo);
}
function miniGioco(titolo, n, abilita) {
  serve = n; colpi = 0; pausa = true;
  // Più sei bravo, più largo il verde
  zona = 0.08 + (abilita ? livello(stato, abilita) : 0) * 0.008;
  $('zona').style.left = (0.5 - zona) * 100 + '%'; $('zona').style.width = zona * 200 + '%';
  $('titolo').textContent = titolo; $('istruzioni').textContent = n > 1 ? `Ferma il segno nel verde per ${n} volte di fila.` : 'Ferma il segno quando è nel verde.';
  $('gioco').style.display = 'flex';
}
function scegli(titolo, voci) {
  pausa = true; $('menu').style.display = 'flex';
  $('menu-titolo').textContent = titolo;
  const box = $('menu-voci'); box.textContent = '';
  for (const [testo, f, spento] of voci) {
    const b = document.createElement('button'); b.textContent = testo; b.disabled = !!spento;
    b.onclick = () => { chiudiMenu(); f?.(); }; box.appendChild(b);
  }
}
function chiudiMenu() { $('menu').style.display = 'none'; pausa = false; }
function dialogo(battute, fine) {
  pausa = true;
  const fila = (i) => (i >= battute.length ? (pausa = false, fine?.()) : parla(battute[i][0], [battute[i][1]], () => fila(i + 1), i === battute.length - 1));
  fila(0);
}
// Cosa succede quando arrivi alla tappa e premi AZIONE
function giocaTappa() {
  const t = tappaOra();
  const concludi = () => {
    if (t.regalaOcchiali) { stato.look.occhiali = 'sole'; vesti(); }
    const chiudi = () => avanza(t.dice);
    if (t.scelta === 'conoscenza') return scegli('Chi vuoi conoscere?', [['Giulia', () => conosci('Giulia')], ['Luca', () => conosci('Luca')], ['Solo amici, per ora', () => chiudi()]]);
    if (t.scelta === 'regalo') return scegli('Il regalo', [
      ['Braccialetto pronto (10 €)', () => { stato.soldi -= 10; chiudi(); }, stato.soldi < 10],
      ['Collana d\'oro (25 €)', () => { stato.soldi -= 25; affiatamento(15); chiudi(); }, stato.soldi < 25],
      ['Lo creo io con Stefano (gratis)', () => { daFare = chiudi; miniGioco('Gioiello fatto a mano', 3, 'carisma'); }]]);
    chiudi();
  };
  const conosci = (n) => { stato.amica = n; stato.relazioni[n] = { punti: 30, numero: true }; messaggio(n, 'È stato un piacere conoscerti! A presto.'); avanza(`Hai il numero di ${n}.`); };
  const esegui = () => {
    if (!t.colpi) return concludi();
    daFare = () => { if (t.abilita) esercita(stato, t.abilita, 6); if (t.dove === 'mixo') cambia(stato, 'energia', 30); t.dopo ? dialogo(t.dopo, concludi) : concludi(); };
    miniGioco(t.testo, t.colpi, t.abilita);
  };
  if (t.righe) return dialogo(t.righe, () => (!t.colpi && t.dopo ? dialogo(t.dopo, concludi) : esegui()));
  esegui();
}
const affiatamento = (quanto) => { const r = stato.relazioni[stato.amica]; if (r) r.punti = Math.min(100, r.punti + quanto); };

let contorniAttivi = true, qualita = 'alta';
let guida = null, pausa = true, avviso = '', finoA = 0, zona = 0.08, daFare = null, daChiamare = 0;
const dillo = (t) => { avviso = t; finoA = performance.now() + 4000; };
dillo('Vai da Mixò (giallo) per un caffè. A Sacramento (verde) si salva.');
const corpoAttivo = () => guida || omino;

// Comandi
const tasti = {}; const leva = { x: 0, y: 0 };
addEventListener('keydown', (e) => {
  if (inMenu) return;
  if (scena_) { if (['Enter', 'Space', 'KeyE'].includes(e.code)) { e.preventDefault(); avanti(); } return; }
  if (tel.aperto()) { if (e.code === 'Escape' || e.code === 'KeyT') tel.chiudi(); return; }
  if (e.code === 'Escape') return apriMenu();
  if (e.code === 'KeyT') return apriTelefono();
  if (e.code === 'KeyH') clacson();
  tasti[e.code] = true;
  if (e.code === 'Space') e.preventDefault();
  if (e.repeat) return;
  if (e.code === 'KeyE') azione();
  if (e.code === 'KeyF') sali();
  if (e.code === 'KeyJ') pugno();
  if (e.code === 'Space') { if (pausa) ferma(); else salta(); }
});
addEventListener('keyup', (e) => { tasti[e.code] = false; });
addEventListener('blur', () => { for (const k in tasti) tasti[k] = false; });
const joy = $('joy'), pomello = $('pomello'); let dito = null;
function muoviLeva(e) {
  const r = joy.getBoundingClientRect();
  let x = (e.clientX - r.left - 60) / 50, y = (e.clientY - r.top - 60) / 50;
  const l = Math.max(1, Math.hypot(x, y)); leva.x = x / l; leva.y = y / l;
  pomello.style.transform = `translate(${leva.x * 35}px,${leva.y * 35}px)`;
}
joy.onpointerdown = (e) => { dito = e.pointerId; joy.setPointerCapture(dito); muoviLeva(e); };
joy.onpointermove = (e) => { if (e.pointerId === dito) muoviLeva(e); };
joy.onpointerup = joy.onpointercancel = () => { dito = null; leva.x = leva.y = 0; pomello.style.transform = ''; };
// Visuale: trascina col mouse o col dito; clic breve = pugno
let vista = 0, alzo = 0.28, mira = null, fermoDa = 9;
const tela = renderer.domElement;
tela.addEventListener('pointerdown', (e) => { mira = { id: e.pointerId, x: e.clientX, y: e.clientY, mosso: 0, mouse: e.pointerType === 'mouse' }; tela.setPointerCapture(e.pointerId); });
tela.addEventListener('pointermove', (e) => {
  if (!mira || e.pointerId !== mira.id) return;
  const dx = e.clientX - mira.x, dy = e.clientY - mira.y; mira.x = e.clientX; mira.y = e.clientY; mira.mosso += Math.abs(dx) + Math.abs(dy);
  vista -= dx * 0.006; alzo = Math.max(0.05, Math.min(1.1, alzo + dy * 0.004)); fermoDa = 0;
});
tela.addEventListener('pointerup', (e) => { if (mira && e.pointerId === mira.id) { if (mira.mouse && mira.mosso < 6) pugno(); mira = null; } });
tela.addEventListener('pointercancel', () => { mira = null; });

let alto = 0, vy = 0, colpo = 0, gesto = 0;
function salta() { if (!guida && alto === 0 && !pausa) vy = 5.2; }
function pugno() {
  if (guida || pausa || colpo > 0) return;
  colpo = 0.35;
  const f = omino.rotation.y;
  for (const g of passanti) {
    const dx = g.position.x - omino.position.x, dz = g.position.z - omino.position.z, d = Math.hypot(dx, dz);
    if (g.giu > 0 || d > 1.8 || Math.abs(giro(Math.atan2(dx, dz) - f)) > 1.2) continue;
    g.paura = 8; if (--g.vita <= 0) g.giu = 6;
    g.position.x += (dx / d) * 0.5; g.position.z += (dz / d) * 0.5;
    reato();
  }
}
function sali() {
  if (pausa) return;
  if (guida) {
    const c = guida, a = c.rotation.y;
    const fuori = [2, -2].map((d) => [c.position.x + Math.cos(a) * d, c.position.z - Math.sin(a) * d]).find(([x, z]) => libero(x, z, 0.4));
    if (!fuori) return dillo('Non c\'è spazio per scendere.');
    guida = null; c.v = 0; omino.position.set(fuori[0], 0, fuori[1]); omino.visible = true; return;
  }
  const libere = [miaAuto, ...mie, ...parcheggiate, ...traffico, ...pattuglie].filter((c) => omino.position.distanceTo(c.position) < 4.5);
  if (!libere.length) return dillo('Avvicinati a una macchina.');
  const c = libere.sort((a, b) => omino.position.distanceTo(a.position) - omino.position.distanceTo(b.position))[0];
  const i = traffico.indexOf(c), j = pattuglie.indexOf(c), k = parcheggiate.indexOf(c);
  if (k >= 0) { parcheggiate.splice(k, 1); reato(); dillo('Hai rubato una macchina!'); }
  if (i >= 0 || j >= 0) {
    if (i >= 0) traffico.splice(i, 1); else pattuglie.splice(j, 1);
    const autista = persona(0x2e6b8f, 0x333333); autista.velo = 2; autista.giu = 0; autista.paura = 10; autista.vita = 2;
    metti(autista, 3.9); autista.position.set(c.position.x + 2, 0, c.position.z); passanti.push(autista);
    reato(j >= 0 ? 2 : 1); dillo('Hai rubato una macchina!');
  }
  if (c !== miaAuto && !mie.includes(c)) mie.push(c);
  guida = c; c.v = 0; omino.visible = false; vista = c.rotation.y;
}
const SALUTI = {
  mixo: 'Antonio: ciao Nico!', ottica: 'Mariangela: ciao Nico!', arteoro: 'Stefano: ciao Nico!', diram: 'Gianmarco: ciao Nico!',
  padel: 'Il campo è ancora chiuso.', sublime: 'La pasticceria aprirà presto per te.', inlab: 'Ufficio InLab Communication.',
};
// Il posto in cui ti trovi (le attività hanno un raggio comodo di 10 metri)
const qui = () => { const p = corpoAttivo().position; return Object.keys(LIBERE).find((id) => Math.hypot(p.x - mete[id][0], p.z - mete[id][1]) < 10); };
const sbloccata = (id) => ospite || stato.missione > LIBERE[id].dopo;

// Salvataggio automatico di soldi e progressi; le auto si registrano solo dormendo a casa
// Gli ospiti non salvano mai, per non toccare la partita di chi gioca la storia
function registra() { return !ospite && scrivi(stato); }
function salva() {
  if (ospite) return dillo('Da ospite non si salva. Crea il tuo personaggio dal menu ☰.');
  const [sx, sz] = mete.sacramento;
  cambia(stato, 'energia', 100);
  stato.giorno++; stato.ora = 450; // si dorme fino a domattina
  stato.auto = [miaAuto, ...mie].filter((c) => Math.hypot(c.position.x - sx, c.position.z - sz) < 45)
    .map((c) => ({ x: c.position.x, z: c.position.z, r: c.rotation.y, t: c.tinta, mia: c === miaAuto }));
  if (!registra()) return dillo('Attenzione: questo browser non permette di salvare.');
  dillo(`Buongiorno! È ${GIORNI[stato.giorno % 7]}. Partita salvata, auto a casa: ${stato.auto.length}`);
}
let scommessa = null;
function scommetti(id) {
  if (!ospite && stato.soldi < 1) return dillo('Ti serve 1 € per giocare.');
  if (!ospite) stato.soldi -= 1;
  const a = LIBERE[id];
  scommessa = id; miniGioco(a.nome, a.colpi, a.abilita);
  $('istruzioni').textContent += ospite ? ' Prova libera: non si vincono soldi.' : ` Hai puntato 1 €: se riesci ne ricevi ${premio(a)}.`;
}
// Il premio cresce col livello dell'abilità: 2, 3, 4 €
const premio = (a) => 2 + Math.floor(livello(stato, a.abilita) / 4);

function casa() {
  if (ospite) return scegli('Masseria Sacramento', [['Prova la cucina', () => scommetti('sacramento')], ['Tuffo in piscina', () => dillo('Che fresco!')], ['Esci', null]]);
  const fai = (testo, effetti, minuti, extra = '') => () => { for (const [k, v] of Object.entries(effetti)) cambia(stato, k, v); stato.ora = (stato.ora + minuti) % 1440; dillo(testo + extra); };
  scegli('Masseria Sacramento · casa tua', [
    ['🛏️ Dormi e salva', salva],
    ['🚿 Doccia', fai('Doccia fatta.', { igiene: 100 }, 20)],
    ['🪥 Lavati i denti', fai('Denti puliti.', { igiene: 15, salute: 3 }, 5)],
    ['🥪 Mangia (2 €)', () => { stato.soldi -= 2; fai('Che buono!', { fame: 45, energia: 10 }, 30)(); }, stato.soldi < 2],
    ['📺 Guarda la TV', fai('Un po\' di relax.', { divertimento: 25, energia: 5 }, 60)],
    ['🏊 Nuota in piscina', () => fai('Bella nuotata.', { divertimento: 20, salute: 8, energia: -8, igiene: 10 }, 45, esercita(stato, 'forma', 5))()],
    ['👕 Guardaroba', () => apriEditor(true)],
    ...(sbloccata('sacramento') ? [['🍝 Cucina con Enrico (1 €)', () => scommetti('sacramento')]] : []),
    [`🏆 Trofei: ${stato.missione}/10 capitoli`, casa],
    ['Esci', null]]);
}

// Abitanti: avvicinati e premi AZIONE
function parlaCon(g) {
  const n = g.nome, r = (stato.relazioni[n] ||= { punti: 0, numero: false });
  g.fermo = 6;
  const atto = (testo, punti, effetto = {}) => () => {
    r.punti = Math.max(0, Math.min(100, r.punti + punti + Math.floor(livello(stato, 'carisma') / 3)));
    for (const [k, v] of Object.entries(effetto)) cambia(stato, k, v);
    dillo(`${n}: ${testo}${esercita(stato, 'carisma', 2)}`);
  };
  scegli(`${n} · amicizia ${r.punti}%`, [
    ['👋 Saluta', atto('Ciao! Tutto bene?', 3, { socialita: 5 })],
    ['🗣️ Fai conversazione', atto('Hai sentito? In piazza si parla della festa.', 6, { socialita: 15 })],
    ['😄 Racconta una barzelletta', Math.random() < 0.7 ? atto('Ahaha, questa me la segno!', 8, { divertimento: 10, socialita: 8 }) : atto('Mmh... l\'ho già sentita.', -2)],
    ['☕ Offri un caffè (1 €)', () => { stato.soldi -= 1; atto('Volentieri, grazie!', 12, { socialita: 20 })(); }, stato.soldi < 1],
    ['🎁 Fai un regalo (8 €)', () => { stato.soldi -= 8; atto('Ma non dovevi!', 22, { socialita: 10 })(); }, stato.soldi < 8],
    ['📞 Scambia il numero', () => { r.numero = true; messaggio(n, 'Ecco il mio numero. Sentiamoci!'); dillo(`Hai il numero di ${n}.`); }, r.punti < 25 || r.numero],
    ['Ciao', null]]);
}
const abitanteVicino = () => passanti.find((g) => g.nome && g.giu <= 0 && g.visible && g.position.distanceTo(omino.position) < 2.4);

function azione() {
  if (pausa) return;
  if (!guida) gesto = 1.4;
  const id = qui();
  if (allaMeta() && !tappaOra().segui && !tappaOra().passaggio && !tappaOra().foto) {
    if (guida) return dillo('Scendi prima dalla macchina.');
    if (stelle) return dillo('Prima semina i carabinieri!');
    return giocaTappa();
  }
  const g = !guida && abitanteVicino();
  if (g && !ospite) return parlaCon(g);
  if (g) return dillo(`${g.nome}: benvenuto a Palagianello!`);
  // Distributore e officina
  if (guida && !ospite) {
    if (Math.hypot(guida.position.x - AGIP[0], guida.position.z - AGIP[1]) < 14) {
      if (stato.soldi < 5) return dillo('Ti servono 5 € per il pieno.');
      stato.soldi -= 5; stato.carburante = 100; return dillo('Pieno fatto (5 €).');
    }
    if (qui() === 'diram') {
      if (stato.danni < 1) return dillo('L\'auto è a posto.');
      if (stato.soldi < 5) return dillo('Ti servono 5 € per riparare.');
      stato.soldi -= 5; stato.danni = 0; return dillo('Gianmarco ha riparato l\'auto (5 €).');
    }
  }
  const ora = missione() ? ` Adesso: ${tappaOra().testo}.` : '';
  if (!id) return dillo('Qui non c\'è niente da fare.' + ora);
  if (guida) return dillo('Scendi prima dalla macchina.');
  if (stelle) return dillo('Prima semina i carabinieri!');
  if (id === 'sacramento') return casa();
  if (sbloccata(id)) return scommetti(id);
  dillo(SALUTI[id].replace('Nico', ospite ? 'Nico' : stato.nome || 'amico') + ora);
}
let cursore = 0;
function ferma() {
  if (!pausa || $('gioco').style.display !== 'flex') return;
  const buono = Math.abs(cursore - 0.5) < zona;
  if (buono && ++colpi < serve) { $('istruzioni').textContent = `Bene! Ancora ${serve - colpi}.`; return; }
  pausa = false; $('gioco').style.display = 'none';
  if (scommessa) {
    const id = scommessa, a = LIBERE[id]; scommessa = null;
    if (ospite) return dillo(buono ? 'Riuscito!' : 'Sbagliato! Riprova quando vuoi.');
    if (!buono) { registra(); return dillo('Sbagliato! Hai perso 1 €.'); }
    const vinti = premio(a);
    stato.soldi += vinti; stato.record[id] = (stato.record[id] || 0) + 1;
    cambia(stato, 'divertimento', 8);
    if (id === 'mixo') { cambia(stato, 'energia', 30); stato.caffe++; }
    if (id === 'sublime' || id === 'sacramento') cambia(stato, 'fame', 30);
    if (id === 'padel') { esercita(stato, 'forma', 3); cambia(stato, 'socialita', 10); cambia(stato, 'energia', -10); }
    const salito = esercita(stato, a.abilita, 4);
    registra();
    return dillo(`Riuscito! Hai vinto ${vinti} €.${salito}`);
  }
  const f = daFare; daFare = null;
  if (!buono) return dillo('Sbagliato! Premi AZIONE per riprovare.');
  f?.();
}
$('ferma').onclick = ferma;

function vesti() {
  omino.corpo.visible = !nico && ospite;
  if (nico) {
    if (ospite) { omino.add(nico); nico.position.set(0, 0, 0); nico.rotation.y = 0; nico.visible = true; }
    else { scena.add(nico); nico.visible = false; }
  }
  provvisorio.visible = !ospite;
  if (!ospite) costruisci(stato.look, provvisorio);
}
function prepara(dati, daOspite) {
  viaPattuglie();
  for (const c of mie) scena.remove(c); mie.length = 0;
  for (const k of Object.keys(stato)) delete stato[k];
  Object.assign(stato, nuovoStato(), dati);
  ospite = daOspite; inMenu = false; pausa = false; scommessa = null; guida = null;
  tappa = 0; resta = 0; vy = 0; alto = 0; colpo = 0; gesto = 0;
  for (const k of Object.keys(tasti)) delete tasti[k];
  miaAuto.position.set(posto[0], 0, posto[1]); miaAuto.rotation.y = 0; miaAuto.v = 0; miaAuto.tinta = 0x0d3f8f;
  stato.look = { ...BASE, ...(dati.felpa ? { felpa: dati.felpa } : {}), ...dati.look };
  daFare = null; daChiamare = 0; lavoro = null;
  for (const a of stato.auto) {
    const c = a.mia ? miaAuto : macchina(a.t);
    c.position.set(a.x, 0, a.z); c.rotation.y = a.r; if (!a.mia) mie.push(c);
  }
  // Chi riprende la partita si sveglia a casa
  const [x, z] = 'soldi' in dati ? mete.sacramento : [px, pz];
  omino.position.set(x, 0, z); omino.visible = true; vista = 0;
  vernicia(miaAuto, stato.tintaMia ?? 0x0d3f8f);
  vesti();
  $('nome-giocatore').textContent = ospite ? 'NICO' : stato.nome || 'TU';
  $('faccia-nico').style.display = ospite ? '' : 'none';
  $('iniziale').style.display = ospite ? 'none' : ''; $('iniziale').textContent = (stato.nome || 'T')[0].toUpperCase();
}
const menu = schermata({
  crea: () => apriEditor(false),
  continua: () => { prepara(carica() || {}, false); dillo(`Bentornato${stato.nome ? ', ' + stato.nome : ''}!`); },
  ospite: () => { prepara({}, true); dillo('Esplora il paese e prova le attività.'); },
  qualita: (q) => {
    qualita = q;
    renderer.setPixelRatio(Math.min(devicePixelRatio, { bassa: 1, media: 1.5, alta: 2 }[q] || 2));
    sole.castShadow = q !== 'bassa'; contorniAttivi = q === 'alta';
    renderer.setSize(innerWidth, innerHeight);
  },
});
// Scena di apertura: Nico ti viene incontro (telecamera sopra la spalla)
let scena_ = null;
function incontraNico(nome) {
  const x = omino.position.x, z = omino.position.z;
  // Si gira dalla parte libera: né muri né la macchina di mezzo
  const lato = [0, Math.PI, Math.PI / 2, -Math.PI / 2].find((a) => [1.2, 2.3, 3].every((d) => {
    const nx = x + Math.sin(a) * d, nz = z + Math.cos(a) * d;
    return libero(nx, nz, 0.5) && Math.hypot(nx - miaAuto.position.x, nz - miaAuto.position.z) > 2.8;
  })) ?? 0;
  const fx = Math.sin(lato), fz = Math.cos(lato);
  omino.rotation.y = lato; vista = lato; pausa = true;
  if (nico) { nico.visible = true; nico.position.set(x + fx * 2.3, 0, z + fz * 2.3); nico.rotation.y = lato + Math.PI; }
  // telecamera dietro la spalla destra, di lato quanto basta perché il giocatore non copra Nico
  scena_ = { da: [x - fx * 1.7 - fz * 1.6, 2.05, z - fz * 1.7 + fx * 1.6], verso: [x + fx * 1.7, 1.05, z + fz * 1.7] };
  parla('Nico', APERTURA(nome), () => { scena_ = null; pausa = false; dillo('Vai da Antonio al Mixò (punto giallo).'); });
}
// ---------- editor del personaggio, con anteprima che ruota ----------
let editor = null;
function apriEditor(daCasa) {
  const look = { ...BASE, ...(daCasa ? stato.look : {}) };
  editor = { daCasa, look, giro: 0 };
  inMenu = !daCasa; pausa = true; document.body.classList.add('in-menu');
  ospite = false; vesti(); costruisci(look, provvisorio);
  $('editor').hidden = false; $('nome').hidden = daCasa; $('inizia').textContent = daCasa ? 'Fatto' : 'Inizia la storia';
  const box = $('voci-editor'); box.textContent = '';
  for (const [k, [nome, valori]] of Object.entries(SCELTE)) {
    const l = document.createElement('label'); l.textContent = nome;
    const sel = document.createElement('select'); sel.id = 'look-' + k;
    for (const [v, t] of valori) sel.add(new Option(t, v));
    sel.value = look[k];
    sel.onchange = () => { look[k] = sel.value; costruisci(look, provvisorio); };
    l.appendChild(sel); box.appendChild(l);
  }
}
function chiudiEditor() { $('editor').hidden = true; document.body.classList.remove('in-menu'); editor = null; }
let conferma = false;
$('inizia').onclick = () => {
  const { daCasa, look } = editor;
  if (daCasa) { stato.look = look; chiudiEditor(); pausa = false; vesti(); registra(); return dillo('Bel look!'); }
  const nome = $('nome').value.trim().slice(0, 16);
  if (!nome) return $('nome').focus();
  if (carica() && !conferma) { conferma = true; $('inizia').textContent = 'Tocca ancora: cancella la partita salvata'; return; }
  conferma = false; document.activeElement?.blur(); chiudiEditor();
  prepara({ nome, look }, false); registra(); incontraNico(nome);
};
$('annulla').onclick = () => {
  const daCasa = editor.daCasa; chiudiEditor(); conferma = false;
  if (daCasa) { pausa = false; return vesti(); }
  ospite = true; vesti(); menu.apri();
};

// ---------- telefono ----------
const soggetti = [['castello', 'Castello'], ['locomotiva', 'Locomotiva'], ['santuario', 'Santuario'], ['comune', 'Comune'], ['mixo', 'Mixò'], ['ottica', 'VisionOttica'], ['arteoro', 'Arte Oro'], ['diram', 'DIRAM'], ['padel', 'Pala Padel'], ['sublime', 'Sublime Tentazione'], ['sacramento', 'Masseria Sacramento']];
const AGIP = suStrada(-5, 500);
function scatta() {
  const p = corpoAttivo().position;
  const trovato = soggetti.find(([id]) => Math.hypot(p.x - mete[id][0], p.z - mete[id][1]) < 25);
  $('lampo').classList.remove('via-lampo'); void $('lampo').offsetWidth; $('lampo').classList.add('via-lampo');
  if (!trovato) return dillo('Bella foto, ma non c\'è un soggetto dell\'album.');
  const [id, nome] = trovato;
  if (tappaOra()?.foto && tappaOra().dove === id) { if (!stato.album.includes(id)) stato.album.push(id); return avanza(`Foto scattata: ${nome}.`); }
  if (stato.album.includes(id)) return dillo(`${nome} è già nell'album.`);
  stato.album.push(id);
  if (ospite) return dillo(`Foto aggiunta: ${nome}.`);
  stato.soldi += 3; dillo(`Foto venduta: ${nome}, +3 €.${esercita(stato, 'fotografia', 6)}`); registra();
}
// Consegne e gara
let lavoro = null;
function consegna() {
  if (ospite) return dillo('I lavori pagati sono nella modalità storia.');
  const posti = ['mixo', 'ottica', 'arteoro', 'diram', 'padel', 'comune', 'castello', 'santuario', 'sublime'];
  const p = corpoAttivo().position;
  const lontani = posti.filter((id) => Math.hypot(p.x - mete[id][0], p.z - mete[id][1]) > 80);
  const a = lontani[Math.floor(Math.random() * lontani.length)];
  const dist = Math.hypot(p.x - mete[a][0], p.z - mete[a][1]);
  lavoro = { mete: [a], resta: 30 + dist / 3, paga: 4 + Math.round(dist / 80), nome: 'Consegna' };
  dillo(`Consegna a: ${soggetti.find(([id]) => id === a)?.[1] || a}. Segui il punto azzurro.`);
}
function gara() {
  lavoro = { mete: ['castello', 'locomotiva', 'mixo'], resta: 150, paga: 15, nome: 'Gara', inizio: tempo };
  dillo('Via! Castello, locomotiva e traguardo al Mixò.');
}
function avanzaLavoro(dt) {
  if (!lavoro) return;
  lavoro.resta -= dt;
  if (lavoro.resta <= 0) { lavoro = null; return dillo('Tempo scaduto, lavoro perso.'); }
  const p = corpoAttivo().position, m = mete[lavoro.mete[0]];
  if (Math.hypot(p.x - m[0], p.z - m[1]) > 9) return;
  lavoro.mete.shift();
  if (lavoro.mete.length) return dillo('Passaggio preso!');
  const l = lavoro; lavoro = null;
  if (l.nome === 'Gara') { const t = Math.round(tempo - l.inizio); if (!stato.record.gara || t < stato.record.gara) stato.record.gara = t; }
  if (!ospite) { stato.soldi += l.paga; esercita(stato, 'guida', 6); registra(); }
  dillo(`${l.nome} completata!${ospite ? '' : ` +${l.paga} €`}`);
}
function vernicia(auto, tinta) {
  auto.tinta = tinta;
  const primo = auto.children[0]; // la carrozzeria
  if (primo?.material) { const vecchio = primo.material.color.getHex(); auto.traverse((o) => { if (o.isMesh && o.material.color.getHex() === vecchio) o.material.color.setHex(tinta); }); }
}
const tel = telefono({
  get stato() { return stato; }, get ospite() { return ospite; }, get tappa() { return tappa; }, soggetti,
  chiuso: () => { pausa = false; },
  scatta: () => { pausa = false; scatta(); },
  consegna: () => consegna(), gara: () => gara(),
  taxi: () => {
    if (guida) return dillo('Scendi prima dalla macchina.');
    if (stelle) return dillo('Prima semina i carabinieri!');
    stato.soldi -= 2; const [x, z] = mete.sacramento; omino.position.set(x, 0, z); dillo('Eccoti a casa.');
  },
  recupera: () => {
    if (guida) return dillo('Scendi prima dalla macchina.');
    const p = omino.position, posto2 = [[3.5, 0], [-3.5, 0], [0, 3.5], [0, -3.5]].map(([x, z]) => [p.x + x, p.z + z]).find(([x, z]) => libero(x, z, 1.1));
    if (!posto2) return dillo('Qui non c\'è spazio per l\'auto.');
    stato.soldi -= 3; miaAuto.position.set(posto2[0], 0, posto2[1]); miaAuto.v = 0; dillo('La tua auto è arrivata.');
  },
  vernicia: () => {
    const tinte = [0x0d3f8f, 0xb02a2a, 0x1f6f4a, 0xf4c414, 0x1c1c1e, 0xf0f0f0];
    stato.soldi -= 5; stato.tintaMia = tinte[(tinte.indexOf(miaAuto.tinta) + 1) % tinte.length]; vernicia(miaAuto, stato.tintaMia); dillo('Nuovo colore!'); registra(); return 'resta';
  },
  compra: (i) => {
    const a = AUTO_IN_VENDITA[i], [sx, sz] = mete.sacramento;
    stato.soldi -= a.prezzo; stato.acquisti.push(i);
    const n = stato.acquisti.length;
    const posto2 = [[6, 0], [-6, 0], [0, 7], [0, -7], [10, 4], [-10, -4]].map(([x, z]) => [sx + x, sz + z]).filter(([x, z]) => libero(x, z, 1.1))[n % 3] || [sx + 6, sz];
    const c = macchina(a.tinta); c.position.set(posto2[0], 0, posto2[1]); mie.push(c);
    stato.auto.push({ x: posto2[0], z: posto2[1], r: 0, t: a.tinta, mia: false });
    registra(); dillo(`${a.nome} comprata: ti aspetta alla Masseria.`);
  },
  pianta: (tela2) => {
    const k = tela2.getContext('2d'), sc = 520 / 1800, ox = 260, oz = 130;
    k.fillStyle = '#e9e4d8'; k.fillRect(0, 0, 520, 520); k.save();
    k.translate(ox, oz); k.scale(sc * 0.72, sc * 0.72);
    k.strokeStyle = '#888'; for (const v of mappa.strade) { k.lineWidth = v.w; k.beginPath(); v.p.forEach(([x, z], j) => (j ? k.lineTo(x, z) : k.moveTo(x, z))); k.stroke(); }
    const bollo = (q, colore) => { k.fillStyle = colore; k.beginPath(); k.arc(q[0], q[1], 40, 0, 7); k.fill(); };
    bollo(mete.sacramento, '#2ecc71'); bollo(mete.mixo, '#ffb300'); if (meta()) bollo(meta(), '#ff2d95');
    const p = corpoAttivo().position; bollo([p.x, p.z], '#c0392b'); k.restore();
  },
});
function apriTelefono() { if (inMenu || pausa) return; pausa = true; tel.apri(); }
$('cellulare').onclick = apriTelefono;
function clacson() {
  if (!guida) return;
  try {
    const a = (clacson.audio ||= new AudioContext()), o = a.createOscillator(), v = a.createGain();
    o.type = 'square'; o.frequency.value = 330; v.gain.value = 0.06; o.connect(v).connect(a.destination); o.start(); o.stop(a.currentTime + 0.35);
  } catch {}
  for (const g of passanti) if (g.position.distanceTo(guida.position) < 12) g.paura = 2;
}
$('clacson').onpointerdown = clacson;

function apriMenu() {
  if (inMenu || pausa) return;
  registra(); inMenu = true; pausa = true; menu.apri();
}
$('pausa').onclick = apriMenu;
menu.apri();
for (const [id, f] of [['azione', azione], ['auto', sali], ['pugno', pugno], ['salta', salta]]) $(id).onpointerdown = f;

const mini = $('mini').getContext('2d');
function punto(p, x, z, colore, r, bordo) {
  let dx = (x - p.x) * 0.8, dz = (z - p.z) * 0.8; const d = Math.hypot(dx, dz) || 1;
  if (d > 122) { if (!bordo) return; dx *= 122 / d; dz *= 122 / d; }
  mini.fillStyle = colore; mini.beginPath(); mini.arc(140 + dx, 140 + dz, r, 0, 7); mini.fill();
}
function disegnaMini(p) {
  mini.setTransform(1, 0, 0, 1, 0, 0); mini.fillStyle = '#e9e4d8'; mini.fillRect(0, 0, 280, 280);
  mini.setTransform(0.8, 0, 0, 0.8, 140 - p.x * 0.8, 140 - p.z * 0.8);
  mini.strokeStyle = '#888'; mini.lineCap = 'round';
  for (const s of mappa.strade) { mini.lineWidth = s.w; mini.beginPath(); s.p.forEach(([x, z], i) => (i ? mini.lineTo(x, z) : mini.moveTo(x, z))); mini.stroke(); }
  mini.setTransform(1, 0, 0, 1, 0, 0);
  for (const l of luoghi) punto(p, l.pos[0], l.pos[1], '#' + l.colore.toString(16).padStart(6, '0'), 11, true);
  if (meta()) punto(p, meta()[0], meta()[1], '#ff2d95', 12, true);
  punto(p, miaAuto.position.x, miaAuto.position.z, '#0d3f8f', 7, true);
  for (const c of pattuglie) punto(p, c.position.x, c.position.z, '#f00', 9, true);
  punto(p, p.x, p.z, '#c0392b', 8);
}

// Nome della via in cui ti trovi: la più vicina entro 14 metri
const vie = mappa.strade.filter((s) => s.n);
function distanza(p, a, b) {
  const dx = b[0] - a[0], dz = b[1] - a[1], t = Math.max(0, Math.min(1, ((p.x - a[0]) * dx + (p.z - a[1]) * dz) / (dx * dx + dz * dz || 1)));
  return Math.hypot(p.x - a[0] - dx * t, p.z - a[1] - dz * t);
}
function mostraVia(p) {
  let nome = '', minima = 14;
  for (const s of vie) for (let i = 1; i < s.p.length; i++) { const d = distanza(p, s.p[i - 1], s.p[i]); if (d < minima) { minima = d; nome = s.n; } }
  if ($('via').textContent !== nome) $('via').textContent = nome;
}

function guidaAuto(c, av, sx, dt) {
  const frena = tasti.Space;
  if (frena) c.v *= Math.max(0, 1 - dt * 4);
  else if (av > 0.1) c.v += av * (c.v < 0 ? 25 : 10) * dt;
  else if (av < -0.1) c.v += av * (c.v > 0 ? 22 : 6) * dt;
  else c.v *= Math.max(0, 1 - dt * 0.7);
  c.v = Math.max(-6, Math.min(26, c.v));
  c.rotation.y -= sx * dt * (frena ? 3 : 2) * Math.max(-1, Math.min(1, c.v / 7)) * (1 - Math.min(0.5, Math.abs(c.v) / 60));
  const x = c.position.x + Math.sin(c.rotation.y) * c.v * dt, z = c.position.z + Math.cos(c.rotation.y) * c.v * dt;
  if (libero(x, z, 1.1)) c.position.set(x, 0, z);
  else { if (!ospite && Math.abs(c.v) > 9) { stato.danni = Math.min(100, stato.danni + Math.abs(c.v)); dillo('Botta! Ripara da DIRAM.'); } c.v *= -0.25; }
  if (!ospite) {
    stato.carburante = Math.max(0, stato.carburante - (Math.abs(c.v) * dt) / 180);
    // Riserva o auto malconcia: si va piano
    const tetto = stato.carburante <= 0 ? 4 : stato.danni >= 80 ? 10 : 26;
    c.v = Math.max(-6, Math.min(tetto, c.v));
  }
  // Derapata: col freno a mano in curva l'auto scivola verso l'esterno
  c.lato = (c.lato || 0) * Math.max(0, 1 - dt * 3) + (frena ? sx * Math.abs(c.v) * dt * 2.5 : 0);
  const lx = c.position.x + Math.cos(c.rotation.y) * c.lato * dt, lz = c.position.z - Math.sin(c.rotation.y) * c.lato * dt;
  if (libero(lx, lz, 1.1)) c.position.set(lx, 0, lz);
  for (const o of [miaAuto, ...mie, ...parcheggiate, ...traffico, ...pattuglie]) if (o !== c) {
    const dx = c.position.x - o.position.x, dz = c.position.z - o.position.z, d = Math.hypot(dx, dz);
    if (d < 2.6 && d > 0) { c.position.x += (dx / d) * (2.6 - d); c.position.z += (dz / d) * (2.6 - d); c.v *= 0.9; }
  }
  for (const g of passanti) if (g.giu <= 0 && Math.abs(c.v) > 4 && g.position.distanceTo(c.position) < 2) { g.giu = 7; g.paura = 8; reato(); }
}

const orologio = new THREE.Clock(); let tempo = 0, passo = 0, ultimoStile = 0;
cartone(scena);
vestiNico(omino, () => vesti());
const premuto = (a, b) => (tasti[a] || tasti[b] ? 1 : 0);
// Oggetti nascosti: 15, sempre negli stessi posti
const gemme = Array.from({ length: 15 }, (_, i) => {
  const n = tutti[(i * 997 + 131) % tutti.length];
  const o = new THREE.Mesh(new THREE.OctahedronGeometry(0.35), new THREE.MeshBasicMaterial({ color: 0x35f0ff }));
  o.userData.originale = true; o.material.userData.outlineParameters = { visible: false };
  o.position.set(n.x + 2, 0.9, n.z + 1); scena.add(o); return o;
});
const faroLavoro = new THREE.Mesh(new THREE.CylinderGeometry(1.8, 1.8, 30, 16, 1, true), new THREE.MeshBasicMaterial({ color: 0x20d0ff, transparent: true, opacity: 0.4, side: THREE.DoubleSide, depthWrite: false }));
scena.add(faroLavoro);
const emisfero = scena.children.find((o) => o.isHemisphereLight);
const NOTTE = new THREE.Color(0x0b1430), GIORNO = new THREE.Color(0xbfe4ff);
let mezzogiorno = 1;
function luceDelGiorno() {
  const ora = inMenu || ospite ? 660 : stato.ora;
  // 1 di giorno, scende al tramonto, 0.25 di notte
  mezzogiorno = Math.max(0.25, Math.min(1, Math.min(ora - 330, 1230 - ora) / 120));
  emisfero.intensity = 2.1 * (0.35 + 0.65 * mezzogiorno); sole.intensity = 1.9 * mezzogiorno;
  scena.fog.color.copy(NOTTE).lerp(GIORNO, mezzogiorno);
  if (cielo.material.userData.base === undefined) cielo.material.userData.base = Object.entries(cielo.material.uniforms || {}).filter(([, u]) => u.value?.isColor).map(([n, u]) => [n, u.value.clone()]);
  for (const [n, colore] of cielo.material.userData.base) cielo.material.uniforms[n].value.copy(NOTTE).lerp(colore, mezzogiorno);
}
// Nico che cammina davanti a te, sulle strade
let scorta = null;
function percorso(da, a) {
  const piuVicino = (x, z) => tutti.reduce((m, n) => ((n.x - x) ** 2 + (n.z - z) ** 2 < (m.x - x) ** 2 + (m.z - z) ** 2 ? n : m));
  const inizio = piuVicino(da.x, da.z), fine = piuVicino(a[0], a[1]), prima = new Map([[fine, null]]), coda = [fine];
  for (let i = 0; i < coda.length && !prima.has(inizio); i++) for (const n of coda[i].v) if (!prima.has(n)) { prima.set(n, coda[i]); coda.push(n); }
  const passi = []; for (let n = prima.has(inizio) ? inizio : fine; n; n = prima.get(n)) passi.push([n.x, n.z]);
  passi.push(a); return passi;
}
function guidaNico(dt) {
  const t = tappaOra();
  if (!nico || scena_) return;
  if (!t?.segui) { scorta = null; return; }
  if (!scorta) { scorta = { passi: percorso(omino.position, mete[t.dove]), detto: 0 }; if (!nico.visible) { nico.visible = true; nico.position.copy(omino.position); } }
  const io = corpoAttivo().position, dist = Math.hypot(nico.position.x - io.x, nico.position.z - io.z);
  let v = 0;
  const meta2 = scorta.passi[0];
  if (meta2 && dist < 9) {
    const dx = meta2[0] - nico.position.x, dz = meta2[1] - nico.position.z, d = Math.hypot(dx, dz);
    if (d < 0.6) scorta.passi.shift();
    else { v = 2.4; nico.position.x += (dx / d) * v * dt; nico.position.z += (dz / d) * v * dt; nico.rotation.y += giro(Math.atan2(dx, dz) - nico.rotation.y) * Math.min(1, dt * 8); }
    // Lungo la strada racconta il paese
    const soglia = [0.75, 0.5, 0.25][scorta.detto];
    scorta.totale ||= scorta.passi.length;
    if (t.strada?.[scorta.detto] && scorta.passi.length / scorta.totale < soglia) dillo('Nico: ' + t.strada[scorta.detto++]);
  } else if (dist >= 9) nico.rotation.y = Math.atan2(io.x - nico.position.x, io.z - nico.position.z);
  animaNico(dt, { velocita: v });
  if (allaMeta() && !guida && !scorta.passi.length) { scorta = null; avanza('Eccoci! Premi AZIONE.'); }
}
function passaggio() {
  const t = tappaOra();
  pausa = true;
  dialogo([['Nico', 'Salta su, ti do un passaggio!']], () => {
    const [x, z] = mete[t.dove]; omino.position.set(x, 0, z); guida = null; omino.visible = true;
    miaAuto.position.set(x + 6, 0, z);
    if (nico) { nico.visible = true; nico.position.set(x, 0, z + 2.3); nico.rotation.y = Math.PI; }
    vista = 0; dialogo(t.righe, () => avanza());
  });
}
renderer.setAnimationLoop(() => {
  const dt = Math.min(orologio.getDelta(), 0.05); tempo += dt; fermoDa += dt;
  if (editor) {
    editor.giro += dt * 0.6; provvisorio.rotation.y = editor.giro;
    const p = omino.position;
    camera.position.set(p.x - 0.9, 1.45, p.z - 2.9); camera.lookAt(p.x - 0.9, 0.95, p.z);
    omino.rotation.y = Math.PI;
    omino.visible = true;
    contorni.render(scena, camera); return;
  }
  provvisorio.rotation.y = 0;
  if (!inMenu && !pausa && !ospite) {
    scorre(stato, dt);
    if (tappaOra()?.passaggio) passaggio();
    if (daChiamare > 0 && (daChiamare -= dt) <= 0) { const c2 = missione()?.chiamata; if (c2) dialogo(c2.map((t) => ['📞 Nico', t])); }
  }
  if (!ospite) guidaNico(pausa ? 0 : dt);
  luceDelGiorno();
  const sx = leva.x + premuto('KeyD', 'ArrowRight') - premuto('KeyA', 'ArrowLeft');
  const av = -leva.y + premuto('KeyW', 'ArrowUp') - premuto('KeyS', 'ArrowDown');
  if (inMenu) vista += dt * 0.07;
  if (!ospite && nico?.visible && !scorta) {
    animaNico(dt, { velocita: 0 });
    // Quando te ne sei andato, anche Nico va per la sua strada
    if (!scena_ && nico.position.distanceTo(omino.position) > 25) nico.visible = false;
  }
  if (pausa) { cursore = 1 - Math.abs(((tempo * 0.9) % 2) - 1); $('cursore').style.left = cursore * 98 + '%'; }
  else {
    if (guida) {
      guidaAuto(guida, Math.max(-1, Math.min(1, av)), Math.max(-1, Math.min(1, sx)), dt);
      if (fermoDa > 1.5) vista += giro(guida.rotation.y - vista) * Math.min(1, dt * 3);
    } else {
      const forza = Math.min(1, Math.hypot(sx, av));
      const corre = stato.energia > 0 && (tasti.ShiftLeft || tasti.ShiftRight || Math.hypot(leva.x, leva.y) > 0.95);
      const fiacco = !ospite && (stato.fame < 10 || stato.salute < 30) ? 0.75 : 1;
      const v = forza > 0.1 ? (corre ? 7 : 2.8) * forza * fiacco : 0;
      if (v) {
        // La direzione è relativa alla visuale, come in terza persona
        const meta = vista + Math.atan2(-sx, av);
        omino.rotation.y += giro(meta - omino.rotation.y) * Math.min(1, dt * 12);
        const x = omino.position.x + Math.sin(meta) * v * dt, z = omino.position.z + Math.cos(meta) * v * dt;
        if (libero(x, omino.position.z, 0.4)) omino.position.x = x;
        if (libero(omino.position.x, z, 0.4)) omino.position.z = z;
        if (fermoDa > 1.5 && av > 0.3) vista += giro(meta - vista) * Math.min(1, dt * 1.5);
        stato.energia = Math.max(0, stato.energia - (corre ? 0.5 : 0.02) * dt);
      }
      passo += v * dt * (v > 4 ? 1.7 : 2.6);
      cammina(omino, passo, v > 4 ? 1.1 : v ? 0.6 : 0);
      omino.corpo.rotation.x = v > 4 ? 0.18 : 0;
      cammina(provvisorio, passo, v > 4 ? 1.1 : v ? 0.6 : 0);
      provvisorio.corpo.rotation.x = v > 4 ? 0.18 : 0;
      if (colpo > 0) provvisorio.braccia[1].rotation.x = -1.6 * Math.sin(colpo / 0.35 * Math.PI);
      vy -= 14 * dt; alto = Math.max(0, alto + vy * dt); if (!alto) vy = 0; omino.position.y = alto;
      if (colpo > 0) { colpo -= dt; omino.braccia[1].rotation.x = -1.6 * Math.sin(Math.max(0, colpo) / 0.35 * Math.PI); }
      gesto = v ? 0 : Math.max(0, gesto - dt);
      if (ospite) animaNico(dt, { velocita: v, salto: alto > 0, pugno: colpo > 0, gesto: gesto > 0 });
    }
    const io = corpoAttivo().position;
    for (const g of passanti) {
      if (g.giu > 0) { g.giu -= dt; g.corpo.rotation.x = -Math.PI / 2; g.corpo.position.y = 0.25; if (g.giu <= 0) { g.vita = 2; g.corpo.rotation.x = 0; g.corpo.position.y = 0; } continue; }
      g.paura = Math.max(0, g.paura - dt);
      // Ogni tanto si fermano a guardarsi intorno o a chiacchierare
      g.fermo -= dt;
      if (!g.paura && g.fermo <= 0 && Math.random() < dt / 25) g.fermo = 3 + Math.random() * 6;
      if (!g.paura && g.fermo > 0) { cammina(g, 0, 0); continue; }
      const v = g.paura ? 5 : g.velo; segui(g, v, dt); cammina(g, tempo * v * 2.4, g.paura ? 1 : 0.55);
      if (g.position.distanceTo(io) > 180) metti(g, 3.9);
    }
    const quanti = Math.round(passanti.length * (mezzogiorno < 0.5 ? 0.3 : 1) * (qualita === 'bassa' ? 0.6 : 1));
    passanti.forEach((g, i) => { g.visible = i < quanti; });
    avanzaLavoro(dt);
    for (const g of gemme) if (g.visible && !ospite && Math.hypot(g.position.x - io.x, g.position.z - io.z) < 2) {
      stato.raccolti.push(gemme.indexOf(g)); stato.soldi += 5; g.visible = false; dillo(`Oggetto nascosto trovato! +5 € (${stato.raccolti.length}/15)`); registra();
    }
    for (const c of traffico) {
      // Si ferma se ha qualcuno davanti
      const fx = Math.sin(c.rotation.y), fz = Math.cos(c.rotation.y);
      const davanti = [io, omino.position, miaAuto.position, ...traffico.map((o) => o.position)].some((o) => {
        const dx = o.x - c.position.x, dz = o.z - c.position.z, a = dx * fx + dz * fz;
        return a > 0.5 && a < 7 && Math.abs(dx * fz - dz * fx) < 1.6;
      });
      if (!davanti) segui(c, 7, dt);
      if (c.position.distanceTo(io) > 220) metti(c, 1.6);
    }
    if (stelle) {
      let preso = false;
      for (const c of pattuglie) {
        c.luce.material.emissive.setHex(Math.floor(tempo * 6) % 2 ? 0x2255ff : 0xff2222);
        const d = c.position.distanceTo(io);
        if (d < 14) {
          calma = 25;
          if (d > 3.2) { const x = c.position.x + (io.x - c.position.x) / d * 8 * dt, z = c.position.z + (io.z - c.position.z) / d * 8 * dt; if (libero(x, z, 1)) c.position.set(x, 0, z); c.rotation.y = Math.atan2(io.x - c.position.x, io.z - c.position.z); }
          if (d < 4.5 && (!guida || Math.abs(guida.v) < 2)) preso = true;
        } else {
          c.pensa -= dt;
          if (c.pensa <= 0 || Math.hypot(c.a.x - c.position.x, c.a.z - c.position.z) < 3) { const n = c.a; c.da = n; c.a = verso(n, io); c.pensa = 4; }
          segui(c, 9 + stelle * 2, dt);
        }
      }
      arresto = preso ? arresto + dt : Math.max(0, arresto - dt);
      calma -= dt;
      if (arresto > 2.5) { viaPattuglie(); stato.soldi = Math.max(0, stato.soldi - 5); dillo('Arrestato! Multa di 5 €.'); }
      else if (calma <= 0) { viaPattuglie(); dillo('Li hai seminati!'); }
    }
  }
  const p = corpoAttivo().position, d = guida ? 9 + Math.abs(guida.v) * 0.12 : 4.8;
  sole.position.set(p.x + 60, 90, p.z + 40); sole.target.position.copy(p); cielo.position.copy(p); nuvole.position.set(p.x, 0, p.z); orizzonte.position.set(p.x, 0, p.z);
  // La telecamera si avvicina se un edificio la coprirebbe
  const oriz = Math.cos(alzo) * d;
  let k = 1.2; while (k < oriz && !dentro(p.x - Math.sin(vista) * (k + 0.6), p.z - Math.cos(vista) * (k + 0.6))) k += 0.4;
  camera.position.lerp(new THREE.Vector3(p.x - Math.sin(vista) * k, (guida ? 2 : 1.7) + Math.sin(alzo) * d + (oriz - k) * 0.5, p.z - Math.cos(vista) * k), Math.min(1, dt * 10));
  camera.lookAt(p.x, guida ? 1.4 : 1.7, p.z);
  if (scena_) { camera.position.set(...scena_.da); camera.lookAt(...scena_.verso); }
  gemme.forEach((g, i) => { g.rotation.y = tempo * 2; g.visible = !ospite && !stato.raccolti.includes(i); });
  faroLavoro.visible = !!lavoro; if (lavoro) faroLavoro.position.set(mete[lavoro.mete[0]][0], 15, mete[lavoro.mete[0]][1]);
  const l = qui();
  if (resta > 0 && !pausa) { resta -= dt; if (resta <= 0) { tappa = 0; resta = 0; dillo('Tempo scaduto! Ricomincia la missione.'); } }
  faroMeta.visible = !!meta(); if (meta()) faroMeta.position.set(meta()[0], 20, meta()[1]);
  $('obiettivo').textContent = (lavoro ? `${lavoro.nome} · ${Math.ceil(lavoro.resta)} s — ` : '') + (ospite ? 'Ospite · esplora Palagianello' : missione() ? `Cap. ${stato.missione + 1}/10 · ${tappaOra().testo}${resta > 0 ? ` · ${Math.ceil(resta)} s` : ''}` : 'Storia finita: vita libera!');
  $('soldi').textContent = ospite ? 'Visita guidata' : `${stato.soldi} € · ${GIORNI[stato.giorno % 7].slice(0, 3)} ${String(Math.floor(stato.ora / 60)).padStart(2, '0')}:${String(Math.floor(stato.ora % 60)).padStart(2, '0')}`;
  $('clacson').hidden = !guida;
  $('barra-vita').style.width = `${Math.round(stato.energia)}%`;
  $('extra').textContent = `${guida ? Math.round(Math.abs(guida.v) * 3.6) + ' km/h ' : ''}${'★'.repeat(stelle)}`;
  const testo = allaMeta() && tappaOra().foto ? 'Fotocamera dal telefono 📱 (T)' : allaMeta() && !tappaOra().segui ? 'Missione: premi AZIONE (E)' : l && !guida && performance.now() >= finoA && (l === 'sacramento' || sbloccata(l)) ? `${l === 'sacramento' ? (ospite ? 'Masseria Sacramento' : 'Casa tua') : LIBERE[l].nome + (ospite ? ' (prova)' : ' (1 €)')}: premi AZIONE (E)` : performance.now() < finoA ? avviso : '';
  $('msg').textContent = testo; $('msg').style.display = testo ? '' : 'none';
  disegnaMini(p);
  mostraVia(p);
  if (tempo - ultimoStile > 0.5) { ultimoStile = tempo; cartone(scena); }
  if (contorniAttivi) contorni.render(scena, camera); else renderer.render(scena, camera);
});
window.__gioco = { calmati: viaPattuglie, accorcia: () => { if (scorta && nico) { const f = scorta.passi.at(-1); if (f) { scorta.passi = [f]; nico.position.set(f[0], 0, f[1]); omino.position.set(f[0] + 1, 0, f[1]); } else omino.position.set(nico.position.x + 1, 0, nico.position.z); } }, tappa: () => tappaOra(), scatta, tel, editor: apriEditor, mie, passanti2: passanti, entra: (tipo) => { $('schermata').hidden = true; document.body.classList.remove('in-menu'); prepara(tipo === 'storia' ? carica() || { nome: 'Prova' } : {}, tipo !== 'storia'); }, meta, mete, camera, gira: (a) => { vista = a; fermoDa = 0; }, strade: mappa.strade, omino, auto: miaAuto, luoghi, stato, passanti, traffico, pattuglie, info: () => ({ stelle, guida: guida && Math.round(guida.v * 3.6) }) };
