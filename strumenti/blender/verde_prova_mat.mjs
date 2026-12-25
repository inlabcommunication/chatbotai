// Prova dei materiali: superfici affiancate viste ad altezza uomo. node strumenti/blender/verde_prova_mat.mjs cartellaFoto
import { build } from 'esbuild'; import { apri, servi } from '../browser.mjs'; import { join, resolve } from 'node:path';
const G = new URL('../..', import.meta.url).pathname.replace(/\/$/, ''), dove = resolve(process.argv[2] || '/opt/lavoro/verde/prove');
const lab = `import * as THREE from 'three'; import { creaCielo } from './app/motore/cielo.js';
window.mostra = async () => {
 const r = new THREE.WebGLRenderer({antialias:true, preserveDrawingBuffer:true}); r.setSize(1600,900); document.body.append(r.domElement); r.shadowMap.enabled=true; r.toneMapping=THREE.ACESFilmicToneMapping;
 const s = new THREE.Scene(), cielo = creaCielo(s, r, {ombre:2048, raggioOmbre:16}), L = await (await fetch('/risorse/materiali/indice.json')).json(), tl = new THREE.TextureLoader();
 const mat = async (n, w, h) => { const t = async (k, col) => { const x = await tl.loadAsync('/risorse/materiali/'+n+'_'+k+'.webp'); x.wrapS = x.wrapT = THREE.RepeatWrapping; x.repeat.set(w/L[n].lato, h/L[n].lato); x.anisotropy = 8; if (col) x.colorSpace = THREE.SRGBColorSpace; return x; };
   if (n === 'acqua') return new THREE.MeshStandardMaterial({color:'#1d4a55', roughness:.06, metalness:.1, normalMap: await t('n')});
   const a = await t('a'); return new THREE.MeshStandardMaterial({map: await t('c',1), normalMap: await t('n'), aoMap:a, roughnessMap:a, metalnessMap:a, roughness:1, metalness:1}); };
 const piano = async (n, x, z, w, h, muro) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w,h), await mat(n,w,h)); if (muro) m.position.set(x, h/2, z); else { m.rotation.x = -Math.PI/2; m.position.set(x, .002, z); } m.receiveShadow = true; s.add(m); };
 const scritta = (t, x, y, z) => { const c = document.createElement('canvas'); c.width=384; c.height=48; const g = c.getContext('2d'); g.fillStyle='#000a'; g.fillRect(0,0,384,48); g.fillStyle='#fff'; g.font='32px sans-serif'; g.textAlign='center'; g.fillText(t,192,35); const sp = new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(c)})); sp.scale.set(1.5,.19,1); sp.position.set(x,y,z); s.add(sp); };
 const muri = ['intonaco','intonaco_scrostato','tufo','pietra_secco','pietra_liscia','coppi','legno','ferro','lamiera','marmo','cementine'];
 const terra = ['asfalto','asfalto_rattoppato','basole','marciapiede','cemento','cordolo','cotto','guaina','ghiaia','terra','terra_rossa','campo_arato','erba','erba_secca','roccia','padel_blu','acqua'];
 for (let i=0;i<muri.length;i++) { const x = (i%6 - 2.5)*2.6, z = i<6 ? -40 : -52; await piano(muri[i], x, z, 2.55, 2.55, true); scritta(muri[i], x, 2.75, z); }
 for (let i=0;i<terra.length;i++) { const x = (i%6 - 2.5)*3, z = -Math.floor(i/6)*4; await piano(terra[i], x, z, 2.95, 3.9, false); scritta(terra[i], x, .25, z-1.7); }
 const cam = new THREE.PerspectiveCamera(50, 16/9, .1, 500);
 window.scatta = (da, a, ora) => { cam.position.set(...da); cam.lookAt(...a); cielo.segui(new THREE.Vector3(a[0],0,a[2])); cielo.imposta(ora); r.render(s,cam); };
};
window.pronto = true;`;
const js = (await build({ stdin: { contents: lab, resolveDir: G }, bundle: true, write: false, format: 'esm', absWorkingDir: G })).outputFiles[0].contents;
const s = await servi(G, { '/index.html': '<!doctype html><meta charset=utf-8><style>body{margin:0}</style><script type=module src=/lab.js></script>', '/lab.js': js });
const b = await apri({ w: 1600, h: 900 });
try { await b.pagina.goto(s.url); await b.pagina.waitForFunction('window.pronto'); await b.pagina.evaluate(() => window.mostra());
  for (const [n, da, a] of [['terra', [0, 4.2, 6.5], [0, 0, -3.5]], ['muri1', [0, 1.7, -32.5], [0, 1.3, -40]], ['muri2', [0, 1.7, -44.5], [0, 1.3, -52]], ['vicino', [-3, 1.7, 2.6], [-1.2, 0, -1]]]) {
    await b.pagina.evaluate(([da, a, n]) => window.scatta(da, a, n.startsWith('muri') ? 13.6 : 17.6), [da, a, n]); await b.pagina.locator('canvas').screenshot({ path: join(dove, 'mat_' + n + '.jpg'), type: 'jpeg', quality: 88 }); }
  if (b.errori.length) console.log(b.errori.slice(0, 4));
} finally { await b.chiudi(); s.chiudi(); }
