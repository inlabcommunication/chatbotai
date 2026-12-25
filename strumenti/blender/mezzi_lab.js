// Banco foto dei mezzi: piu viste in una tavola, con la luce del gioco; si possono girare nodi (portiere, ruote, sterzo).
import * as THREE from 'three';
import { modello, copia, BASE } from '../../app/motore/caricatore.js';
import { creaCielo } from '../../app/motore/cielo.js';
BASE.url = '/risorse/';
window.tavola = async o => {
  const W = o.w, H = o.h, C = o.colonne, R = Math.ceil(o.viste.length / C), r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(W * C, H * R); document.body.append(r.domElement);
  r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.toneMapping = THREE.ACESFilmicToneMapping; r.setScissorTest(true); const info = [];
  const s = new THREE.Scene(), cielo = creaCielo(s, r, { ombre: 2048, raggioOmbre: 9 }), p = new THREE.Mesh(new THREE.CircleGeometry(300, 64), new THREE.MeshStandardMaterial({ color: '#a39a8c', roughness: .95 })); p.rotation.x = -Math.PI / 2; p.receiveShadow = true; s.add(p);
  // quinta di case chiare, cosi le lamiere hanno qualcosa da riflettere solo in vista
  for (const [i, v] of o.viste.entries()) {
    const M = await modello(v.pacco), g = copia(M); s.add(g);
    g.traverse(n => { if (n.isMesh) { n.castShadow = n.receiveShadow = true; const t = (v.tinte ?? M.meta.tinte)?.[v.tinta || 0]; if (n.material.name === 'vernice' && t) { n.material = n.material.clone(); n.material.color.set(t); } if (n.material.name === 'vetro') n.castShadow = false; } if (n.name === (v.lontano ? 'vicino' : 'lontano')) n.visible = false; });
    for (const [nome, [x, y, z]] of Object.entries(v.gira || {})) { const n = g.getObjectByName(nome); if (n) { n.rotation.x += x; n.rotation.y += y; n.rotation.z += z; } else console.log('manca', nome); }
    const L = Math.max(M.meta.lunghezza || 4, 2), cam = new THREE.PerspectiveCamera(v.fov || 32, W / H, .05, 3000), az = (v.az ?? 35) * Math.PI / 180, d = v.dist ?? L * 1.75, a = v.a || [0, (M.meta.altezza || 1.4) * .42, 0]; cam.position.set(a[0] + Math.sin(az) * d, v.y ?? 1.7, a[2] + Math.cos(az) * d); if (v.da) cam.position.fromArray(v.da); cam.lookAt(...a);
    cielo.segui(new THREE.Vector3()); cielo.imposta(v.ora ?? o.ora ?? 17.3); await new Promise(f => setTimeout(f, 80)); const x = (i % C) * W, y = (R - 1 - Math.floor(i / C)) * H; r.setViewport(x, y, W, H); r.setScissor(x, y, W, H); r.render(s, cam); r.render(s, cam); s.remove(g);
  }
  return info;
};
window.pronto = true;
