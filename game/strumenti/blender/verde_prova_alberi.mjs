// Foto degli alberi con la luce del gioco, usando COLOR_0 come fara' il gioco (R vento, G occlusione).
// node strumenti/blender/verde_prova_alberi.mjs cartella [nome:da_x,y,z:a_x,y,z ...]
import { build } from 'esbuild'; import { apri, servi } from '../browser.mjs'; import { join, resolve } from 'node:path';
const G = '/home/user/chatbotai/game', dove = resolve(process.argv[2]);
const lab = `import * as THREE from 'three'; import { creaCielo } from './app/motore/cielo.js'; import { modello, BASE } from './app/motore/caricatore.js'; BASE.url='/risorse/';
window.monta = async () => {
 const r = new THREE.WebGLRenderer({antialias:true, preserveDrawingBuffer:true}); r.setSize(1400,850); document.body.append(r.domElement); r.shadowMap.enabled=true; r.shadowMap.type=THREE.PCFSoftShadowMap; r.toneMapping=THREE.ACESFilmicToneMapping;
 const s = new THREE.Scene(), cielo = creaCielo(s, r, {ombre:2048, raggioOmbre:28}), A = await modello('verde/alberi'), tl = new THREE.TextureLoader();
 A.scena.traverse(o => { if (!o.isMesh) return; const m = o.material; if (!m.userData.ok) { m.userData.ok = 1; m.vertexColors = false; m.onBeforeCompile = sh => { sh.vertexShader = 'attribute vec3 color; varying float vAo;\\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\\n vAo = color.g;'); sh.fragmentShader = 'varying float vAo;\\n' + sh.fragmentShader.replace('#include <color_fragment>', 'diffuseColor.rgb *= vAo;'); }; if (m.name === 'foglie') { m.alphaToCoverage = true; } } o.castShadow = true; o.receiveShadow = !/lontano/.test(o.parent.name); });
 const suolo = async (n, w, h, x, z, y) => { const t = async (k, c) => { const q = await tl.loadAsync('/risorse/materiali/'+n+'_'+k+'.webp'); q.wrapS = q.wrapT = 1000; q.repeat.set(w/({erba_secca:2, basole:2.4})[n], h/({erba_secca:2, basole:2.4})[n]); q.anisotropy = 8; if (c) q.colorSpace = THREE.SRGBColorSpace; return q; }; const p = new THREE.Mesh(new THREE.PlaneGeometry(w,h), new THREE.MeshStandardMaterial({map:await t('c',1), normalMap:await t('n'), roughness:.95})); p.rotation.x = -Math.PI/2; p.position.set(x,y,z); p.receiveShadow = true; s.add(p); };
 await suolo('erba_secca', 400, 400, 0, 0, 0); await suolo('basole', 9, 60, 0, 0, .01);
 const gruppo = new THREE.Group(); s.add(gruppo); const cam = new THREE.PerspectiveCamera(42, 1400/850, .1, 800);
 window.scatta = (posti, lod, da, a, ora) => { gruppo.clear(); for (const [nome, x, z, rot] of posti) { const n = A.scena.getObjectByName(nome + '_' + lod).clone(); n.position.set(x,0,z); n.rotation.y = rot||0; gruppo.add(n); } cam.position.set(...da); cam.lookAt(...a); cielo.segui(new THREE.Vector3(a[0],0,a[2])); cielo.imposta(ora||17.6); r.info.autoReset=false; r.render(s,cam); r.info.reset(); r.render(s,cam); return r.info.render.triangles; };
}; window.pronto = true;`;
const js = (await build({ stdin: { contents: lab, resolveDir: G }, bundle: true, write: false, format: 'esm', absWorkingDir: G })).outputFiles[0].contents;
const s = await servi(G, { '/index.html': '<!doctype html><meta charset=utf-8><style>body{margin:0}</style><script type=module src=/lab.js></script>', '/lab.js': js });
const uliveto = [['ulivo_1', -6, 0, 0], ['ulivo_2', 6.5, -2, 1], ['ulivo_3', 3.8, 4, 2], ['erba_ciuffo_1', -3.6, 3, 0], ['erba_alta_1', -4.5, 1.8, 1], ['erba_alta_1', 4.8, 1, 2], ['ulivo_2', -10, -11, 3], ['ulivo_1', 3, -15, 4], ['cipresso_1', -16, -20, 0], ['cipresso_1', -14, -22, 1], ['pino_domestico_1', 14, -18, 0]];
const fila = (nomi, passo, z = 0) => nomi.map((n, i) => [n, (i - (nomi.length - 1) / 2) * passo, z, 0]);
const grandi = ['ulivo_1', 'ulivo_2', 'ulivo_3', 'leccio_1', 'leccio_2', 'pino_domestico_1', 'pino_domestico_2', 'cipresso_1', 'palma_1'];
const medi = ['oleandro_1', 'agrume_1', 'fico_dindia_1', 'bouganvillea_1', 'siepe_1', 'vite_1'], bassi = ['cespuglio_1', 'cespuglio_2', 'canne_1', 'erba_ciuffo_1', 'erba_alta_1'];
const FOTO = { vicino: [uliveto, 'lod0', [-2.5, 1.7, 5.6], [-4.6, 2.0, 0]], lontano40: [uliveto, 'lod0', [2, 1.7, 40], [0, 4, 0]], grandi: [fila(grandi, 8), 'lod0', [0, 6, 52], [0, 3.5, 0], 16], medi: [fila(medi, 3.1), 'lod0', [-.5, 1.9, 11.5], [0, 1.4, 0], 15.5], bassi: [fila(bassi, 2.2), 'lod0', [-.5, 1.7, 7], [0, .9, 0], 15.5], lod1: [fila(grandi, 8), 'lod1', [0, 6, 52], [0, 3.5, 0], 16], cotti: [fila(grandi, 8), 'lontano', [0, 6, 52], [0, 3.5, 0], 16] };
FOTO.sole = [uliveto, 'lod0', [-13.5, 1.7, 3.5], [-6, 2.1, 0]]; FOTO.fronte = [[['palma_1', 0, -4.5, 0], ['oleandro_1', 0, -1.4, 0], ['leccio_1', 1, 3, 0], ['ulivo_3', -1, 7, 1]], 'lod0', [-10.5, 1.7, 1], [0, 2.6, .8], 15.8];
const quali = process.argv.slice(3), b = await apri({ w: 1400, h: 850 });
try { await b.pagina.goto(s.url); await b.pagina.waitForFunction('window.pronto'); await b.pagina.evaluate(() => window.monta());
  for (const n of quali.length ? quali : Object.keys(FOTO)) { const tri = await b.pagina.evaluate(v => window.scatta(...v), FOTO[n]); await b.pagina.locator('canvas').screenshot({ path: join(dove, n + '.jpg'), type: 'jpeg', quality: 90 }); console.log(n, tri); }
  if (b.errori.length) console.log(b.errori.slice(0, 4));
} finally { await b.chiudi(); s.chiudi(); }
