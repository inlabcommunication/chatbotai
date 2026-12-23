import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import mappa from './mappa.json';

const $ = (id) => document.getElementById(id);
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
document.body.prepend(renderer.domElement);
const scena = new THREE.Scene();
scena.background = new THREE.Color(0x9fd3f5);
scena.fog = new THREE.Fog(0x9fd3f5, 250, 700);
const camera = new THREE.PerspectiveCamera(60, 1, 0.5, 1500);
const ridimensiona = () => { renderer.setSize(innerWidth, innerHeight); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); };
addEventListener('resize', ridimensiona); ridimensiona();
scena.add(new THREE.HemisphereLight(0xffffff, 0x8a7a60, 2.2));
const sole = new THREE.DirectionalLight(0xfff2d6, 1.4); sole.position.set(200, 300, 100); scena.add(sole);

const mat = (c) => new THREE.MeshLambertMaterial({ color: c });
function piano(poligono, y, materiale) {
  const g = new THREE.ShapeGeometry(new THREE.Shape(poligono.map(([x, z]) => new THREE.Vector2(x, -z))));
  g.rotateX(-Math.PI / 2); g.translate(0, y, 0);
  scena.add(new THREE.Mesh(g, materiale));
}
const suolo = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000), mat(0xcdbf98));
suolo.rotation.x = -Math.PI / 2; suolo.position.y = -0.1; scena.add(suolo);
const verde = mat(0x7da65a);
mappa.verde.forEach((p) => piano(p, 0.02, verde));

// Strade: un rettangolo per ogni tratto
const asfalto = [];
for (const s of mappa.strade) for (let i = 1; i < s.p.length; i++) {
  const [ax, az] = s.p[i - 1], [bx, bz] = s.p[i], l = Math.hypot(bx - ax, bz - az);
  const g = new THREE.PlaneGeometry(l + s.w * 0.6, s.w);
  g.rotateX(-Math.PI / 2); g.rotateY(-Math.atan2(bz - az, bx - ax));
  g.translate((ax + bx) / 2, 0.05 + s.w * 0.001, (az + bz) / 2);
  asfalto.push(g);
}
scena.add(new THREE.Mesh(mergeGeometries(asfalto), mat(0x55565a)));

// Edifici: pianta reale, altezza da OSM o stimata
const colori = [0xf1e6d0, 0xe8cfa8, 0xdcb892, 0xf6f1e6, 0xd9a58a].map((c) => new THREE.Color(c));
const muri = [];
mappa.edifici.forEach((e, i) => {
  const g = new THREE.ExtrudeGeometry(new THREE.Shape(e.p.map(([x, z]) => new THREE.Vector2(x, -z))), { depth: e.h || 4 + (i * 7 % 4), bevelEnabled: false });
  g.rotateX(-Math.PI / 2);
  const c = colori[i % colori.length], a = new Float32Array(g.attributes.position.count * 3);
  for (let k = 0; k < a.length; k += 3) c.toArray(a, k);
  g.setAttribute('color', new THREE.BufferAttribute(a, 3));
  muri.push(g);
  e.box = [Math.min(...e.p.map((q) => q[0])), Math.max(...e.p.map((q) => q[0])), Math.min(...e.p.map((q) => q[1])), Math.max(...e.p.map((q) => q[1]))];
});
scena.add(new THREE.Mesh(mergeGeometries(muri), new THREE.MeshLambertMaterial({ vertexColors: true })));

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

function blocco(w, h, d, colore, x, y, z, padre) {
  const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat(colore)); b.position.set(x, y, z); padre.add(b); return b;
}
const omino = new THREE.Group(); scena.add(omino);
const gambe = [-0.18, 0.18].map((x) => blocco(0.25, 0.8, 0.28, 0x23324d, x, 0.4, 0, omino));
blocco(0.75, 0.8, 0.4, 0xc0392b, 0, 1.2, 0, omino);
blocco(0.45, 0.45, 0.45, 0xf0c8a0, 0, 1.85, 0, omino);
const auto = new THREE.Group(); scena.add(auto);
blocco(1.8, 0.7, 4, 0x1565c0, 0, 0.75, 0, auto);
blocco(1.6, 0.65, 2, 0xbbdefb, 0, 1.4, -0.3, auto);
for (const x of [-0.9, 0.9]) for (const z of [-1.3, 1.3]) blocco(0.3, 0.7, 0.7, 0x111111, x, 0.35, z, auto);

// Partenza: centro del paese. Si riparte da Sacramento se c'è un salvataggio.
const salvato = JSON.parse(localStorage.getItem('palagianello') || 'null');
const stato = salvato || { soldi: 20, energia: 50, caffe: 0 };
const [px, pz] = salvato ? luoghi[1].pos : suStrada(0, 0);
omino.position.set(px, 0, pz);
// La macchina è parcheggiata qualche metro davanti al personaggio
const posto = [4, -4, 3.5, -3.5].flatMap((d) => [[px, pz + d], [px + d, pz]]).find(([x, z]) => libero(x, z, 1.2)) || [px, pz];
auto.position.set(posto[0], 0, posto[1]);
let inAuto = false, angolo = 0, velocita = 0, pausa = false, avviso = '', finoA = 0;
const dillo = (t) => { avviso = t; finoA = performance.now() + 4000; };
dillo('Vai da Mixò (giallo) per un caffè. A Sacramento (verde) si salva.');

const tasti = {}; const leva = { x: 0, y: 0 };
addEventListener('keydown', (e) => { tasti[e.code] = true; if (e.code === 'KeyE' && !e.repeat) azione(); if (e.code === 'KeyF' && !e.repeat) sali(); if (e.code === 'Space') { e.preventDefault(); if (pausa) ferma(); } });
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

function sali() {
  if (pausa) return;
  if (inAuto) {
    const fuori = [2, -2].map((d) => [auto.position.x + Math.cos(angolo) * d, auto.position.z - Math.sin(angolo) * d]).find(([x, z]) => libero(x, z, 0.4));
    if (!fuori) return dillo('Non c\'è spazio per scendere.');
    inAuto = false; velocita = 0; omino.position.set(fuori[0], 0, fuori[1]); omino.visible = true;
  } else if (omino.position.distanceTo(auto.position) < 5) { inAuto = true; omino.visible = false; angolo = auto.rotation.y; }
  else dillo('Avvicinati alla macchina blu.');
}
const vicino = () => luoghi.find((l) => { const p = (inAuto ? auto : omino).position; return Math.hypot(p.x - l.pos[0], p.z - l.pos[1]) < 6; });
function azione() {
  if (pausa) return;
  const l = vicino();
  if (!l) return dillo('Qui non c\'è niente da fare.');
  if (inAuto) return dillo('Scendi prima dalla macchina.');
  if (l.id === 'sacramento') {
    stato.energia = 100; localStorage.setItem('palagianello', JSON.stringify(stato));
    return dillo('Hai mangiato e dormito. Partita salvata!');
  }
  if (stato.soldi < 1) return dillo('Non hai i soldi per il caffè.');
  pausa = true; $('gioco').style.display = 'flex';
}
let cursore = 0;
function ferma() {
  if (!pausa) return;
  const buono = cursore > 0.42 && cursore < 0.58;
  stato.soldi -= 1; stato.energia = Math.min(100, stato.energia + (buono ? 30 : 10));
  if (buono) stato.caffe++;
  pausa = false; $('gioco').style.display = 'none';
  dillo(buono ? 'Caffè perfetto! +30 energia' : 'Un po\' amaro... +10 energia');
}
$('ferma').onclick = ferma; $('azione').onclick = azione; $('auto').onclick = sali;

const mini = $('mini').getContext('2d');
function disegnaMini(p) {
  mini.setTransform(1, 0, 0, 1, 0, 0); mini.fillStyle = '#e9e4d8'; mini.fillRect(0, 0, 280, 280);
  mini.setTransform(0.8, 0, 0, 0.8, 140 - p.x * 0.8, 140 - p.z * 0.8);
  mini.strokeStyle = '#888'; mini.lineCap = 'round';
  for (const s of mappa.strade) { mini.lineWidth = s.w; mini.beginPath(); s.p.forEach(([x, z], i) => (i ? mini.lineTo(x, z) : mini.moveTo(x, z))); mini.stroke(); }
  mini.setTransform(1, 0, 0, 1, 0, 0);
  // Le mete lontane restano sul bordo, per indicare la direzione
  for (const l of luoghi) {
    let dx = (l.pos[0] - p.x) * 0.8, dz = (l.pos[1] - p.z) * 0.8; const k = Math.min(1, 122 / (Math.hypot(dx, dz) || 1));
    mini.fillStyle = '#' + l.colore.toString(16).padStart(6, '0'); mini.beginPath(); mini.arc(140 + dx * k, 140 + dz * k, 11, 0, 7); mini.fill();
  }
  mini.fillStyle = '#c0392b'; mini.beginPath(); mini.arc(140, 140, 8, 0, 7); mini.fill();
}

const orologio = new THREE.Clock(); let tempo = 0;
const premuto = (a, b) => (tasti[a] || tasti[b] ? 1 : 0);
renderer.setAnimationLoop(() => {
  const dt = Math.min(orologio.getDelta(), 0.05); tempo += dt;
  const sx = leva.x + premuto('KeyD', 'ArrowRight') - premuto('KeyA', 'ArrowLeft');
  const av = -leva.y + premuto('KeyW', 'ArrowUp') - premuto('KeyS', 'ArrowDown');
  if (pausa) { cursore = 1 - Math.abs(((tempo * 0.9) % 2) - 1); $('cursore').style.left = cursore * 98 + '%'; }
  else {
    const corpo = inAuto ? auto : omino;
    angolo -= sx * dt * (inAuto ? 1.8 * Math.min(1, Math.abs(velocita) / 6) * Math.sign(velocita) : 2.6);
    const voluta = Math.max(-1, Math.min(1, av)) * (inAuto ? 18 : stato.energia > 0 ? 7 : 3);
    velocita = inAuto ? velocita + (voluta - velocita) * Math.min(1, dt * 1.5) : voluta;
    const x = corpo.position.x + Math.sin(angolo) * velocita * dt, z = corpo.position.z + Math.cos(angolo) * velocita * dt;
    const r = inAuto ? 1.2 : 0.4;
    if (libero(x, z, r)) corpo.position.set(x, 0, z); else velocita = 0;
    corpo.rotation.y = angolo;
    if (!inAuto) {
      gambe.forEach((g, i) => { g.rotation.x = velocita ? Math.sin(tempo * 10 + i * Math.PI) * 0.6 : 0; });
      stato.energia = Math.max(0, stato.energia - Math.abs(velocita) * dt * 0.02);
    }
  }
  const p = (inAuto ? auto : omino).position, d = inAuto ? 14 : 9;
  // La telecamera si avvicina se un edificio la coprirebbe
  let k = 2; while (k < d && !dentro(p.x - Math.sin(angolo) * (k + 1), p.z - Math.cos(angolo) * (k + 1))) k++;
  camera.position.lerp(new THREE.Vector3(p.x - Math.sin(angolo) * k, 5 + (d - k) * 0.9, p.z - Math.cos(angolo) * k), Math.min(1, dt * 6));
  camera.lookAt(p.x, 1.8, p.z);
  const l = vicino();
  $('stato').textContent = `Soldi ${stato.soldi} €  |  Energia ${Math.round(stato.energia)}  |  Caffè perfetti ${stato.caffe}`;
  const testo = l ? `${l.nome}: premi AZIONE (E)` : performance.now() < finoA ? avviso : '';
  $('msg').textContent = testo; $('msg').style.display = testo ? '' : 'none';
  disegnaMini(p);
  renderer.render(scena, camera);
});
window.__gioco = { omino, auto, luoghi, stato };
