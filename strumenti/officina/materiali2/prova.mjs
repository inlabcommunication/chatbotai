// Prova del materiale vero del gioco. node prova.mjs qualita(256|512|1024) dettaglio(0|1) uscita viste(terra,muri,sporco,bagnato)
import { createRequire } from 'node:module'; const G = '/home/user/chatbotai/game', { build } = createRequire(G + '/package.json')('esbuild'); const { apri, servi } = await import(G + '/strumenti/browser.mjs'); 
const [, , tx = '512', det = '0', out = '/opt/lavoro/materiali2/prove/p', viste = 'terra,muri,sporco,bagnato'] = process.argv;
const lab = `import * as THREE from 'three'; import { creaCielo } from './app/motore/cielo.js'; import { creaMateriale, comuni } from './app/mondo/materiale.js'; import { S } from './app/mondo/strati.js'; import { BASE } from './app/motore/caricatore.js'; BASE.url = '/risorse/';
window.mostra = async () => { const r = new THREE.WebGLRenderer({antialias:true, preserveDrawingBuffer:true}); r.setSize(1600,900); document.body.append(r.domElement); r.shadowMap.enabled=true; r.toneMapping=THREE.ACESFilmicToneMapping;
 const s = new THREE.Scene(), cielo = creaCielo(s, r, {ombre:2048, raggioOmbre:24}), mat = await creaMateriale({texture:${tx}, aniso:4, dettaglio:${det === '1'}, telefono:${tx !== '1024'}});
 const tela = (P,N,U,st,t,W) => { const g = new THREE.BufferGeometry(), n = 4; g.setAttribute('position', new THREE.Float32BufferAttribute(P,3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N,3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U,2)); g.setAttribute('strato', new THREE.Float32BufferAttribute([st,st,st,st],1)); g.setAttribute('tinta', new THREE.BufferAttribute(new Uint8Array([t,t,t,t].flat().map((v,i)=>v)),4,true)); g.setAttribute('pesi', new THREE.BufferAttribute(new Uint8Array(W.flat()),4,true)); g.setIndex([0,1,2,0,2,3]); const m = new THREE.Mesh(g, mat); m.receiveShadow = m.castShadow = true; s.add(m); };
 const T = (c) => [...c.map(v=>Math.min(255,v*200)),255];
 const terra = (n,x,z,w,h,t=[1,1,1]) => tela([x,0,z, x,0,z+h, x+w,0,z+h, x+w,0,z],[0,1,0,0,1,0,0,1,0,0,1,0],[x,z,x,z+h,x+w,z+h,x+w,z],S[n],T(t),[[0,0,0,0],[0,0,0,0],[0,0,0,0],[0,0,0,0]]);
 const muro = (n,x,z,w,h,t=[1,1,1],g=0,cima=0) => tela([x,0,z, x+w,0,z, x+w,h,z, x,h,z],[0,0,1,0,0,1,0,0,1,0,0,1],[x,0,x+w,0,x+w,-h,x,-h],S[n],T(t),[[128,g*255,0,0],[128,g*255,0,0],[128,g*255,cima*255,0],[128,g*255,cima*255,0]]);
 ['lastre','masselli','mattoncini','cubetti'].forEach((n,i)=>terra(n,-10+i*5,-14,4.96,15)); terra('basole',-30,-14,19.9,15); terra('marciapiede',10,-14,20,15);
 ['conci','mattoni','piastre','tufo'].forEach((n,i)=>muro(n,-10+i*5,-14,4.96,6));
 terra('lastre',-30,-70,70,20); const B=[1.12,1.09,1.02]; [[.35,0],[.7,.0],[1,0],[1,1]].forEach((g,i)=>muro('intonaco',-12+i*6,-68,5.96,8,B,g[0],g[1])); muro('intonaco',12,-68,5.96,8,[1.1,.92,.62],.8,1); muro('conci',18,-68,6,8,[1,1,1],.8,1); muro('mattoni',-18,-68,5.96,8,[1,1,1],.6,1);
 const cam = new THREE.PerspectiveCamera(60, 16/9, .1, 500); window.scatta = (da,a,ora,b) => { comuni.uBagnato.value=b; cam.position.set(...da); cam.lookAt(...a); cielo.segui(new THREE.Vector3(a[0],0,a[2])); cielo.imposta(ora); r.render(s,cam); return r.info.programs.map(p=>p.diagnostics?JSON.stringify(p.diagnostics).slice(0,900):'').filter(Boolean); };
}; window.pronto = true;`;
const js = (await build({ stdin: { contents: lab, resolveDir: G }, bundle: true, write: false, format: 'esm', absWorkingDir: G })).outputFiles[0].contents;
const s = await servi(G, { '/index.html': '<!doctype html><meta charset=utf-8><style>body{margin:0}</style><script type=module src=/lab.js></script>', '/lab.js': js }), b = await apri({ w: 1600, h: 900 });
b.pagina.on('console', m => { if (/error|warn/.test(m.type()) && !/GPU stall|GL Driver/.test(m.text())) console.log(m.text().slice(0, 1500)); });
const V = { terra: [[0, 1.7, 3], [0, .2, -5], 15.5, 0], muri: [[0, 1.7, -6], [0, 2.4, -14], 13, 0], sporco: [[3, 1.7, -56.5], [3, 3.4, -68], 13, 0], bagnato: [[0, 1.7, 3], [0, .4, -7], 15.5, 1], vicino: [[4.5, 1.7, 1.2], [5.3, 0, -2], 15.5, 0], lastre: [[-7.5, 1.7, 1], [-7.5, .3, -4], 15.5, 0] };
try { await b.pagina.goto(s.url); await b.pagina.waitForFunction('window.pronto'); await b.pagina.evaluate(() => window.mostra());
  for (const n of viste.split(',')) { const e = await b.pagina.evaluate(v => window.scatta(...v), V[n]); if (e.length) console.log(e); await b.pagina.locator('canvas').screenshot({ path: `${out}_${n}.jpg`, type: 'jpeg', quality: 88 }); }
  console.log('fatto', tx, det, b.errori.slice(0, 3)); } finally { await b.chiudi(); s.chiudi(); }
process.exit(0);
