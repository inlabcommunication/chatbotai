// Laboratorio: mostra i pacchi con la stessa luce del gioco. Lo guida strumenti/vedi.mjs
import * as THREE from 'three';
import { modello, copia, BASE, progresso } from '../../app/motore/caricatore.js';
import { creaCielo } from '../../app/motore/cielo.js';
BASE.url = '/risorse/';
window.mostra = async o => {
  const W = o.w || 1200, H = o.h || 800, r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(W, H); document.body.append(r.domElement);
  r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.toneMapping = THREE.ACESFilmicToneMapping; r.outputColorSpace = THREE.SRGBColorSpace;
  const s = new THREE.Scene(), cielo = creaCielo(s, r, { ombre: 2048, raggioOmbre: o.raggioOmbre || 14 }), box = new THREE.Box3(), info = [];
  if (o.suolo !== false) { const p = new THREE.Mesh(new THREE.CircleGeometry(300, 64), new THREE.MeshStandardMaterial({ color: o.coloreSuolo || '#8f8a82', roughness: .95 })); p.rotation.x = -Math.PI / 2; p.receiveShadow = true; s.add(p); }
  let x = 0; const N = o.colonne || 6;
  for (const [i, m] of o.modelli.entries()) {
    const M = await modello(m.pacco), g = copia(M); s.add(g); const radice = m.nodo ? g.getObjectByName(m.nodo) : g; if (m.nodo) { s.remove(g); if (!radice) throw new Error('nodo mancante: ' + m.nodo + ' tra ' + g.children.map(c => c.name).join(',')); radice.position.set(0, 0, 0); s.add(radice); }
    radice.traverse(n => { if (n.isMesh) { n.castShadow = n.receiveShadow = true; if (n.isSkinnedMesh) n.frustumCulled = false; } if (m.nascondi?.some(q => n.name.includes(q))) n.visible = false; if (n.name && /_?lod[1-9]/i.test(n.name) && !m.lod) n.visible = false; });
    if (m.lod) { radice.traverse(n => { if (/_?lod[0-9]/i.test(n.name)) n.visible = n.name.toLowerCase().includes('lod' + m.lod); }); }
    if (m.tinte) radice.traverse(n => { if (n.isMesh) for (const mt of [].concat(n.material)) if (m.tinte[mt.name]) mt.color.set(m.tinte[mt.name]); });
    if (m.anim || m.clip) { const A = m.animDa ? await modello(m.animDa) : M, c = A.animazioni.find(a => a.name === (m.anim || m.clip)); if (!c) throw new Error('animazione mancante: ' + m.anim + ' tra ' + A.animazioni.map(a => a.name).join(',')); const mx = new THREE.AnimationMixer(radice); mx.clipAction(c).play(); mx.setTime((m.t ?? 0) * (m.frazione ? c.duration : 1)); }
    if (m.scala) radice.scale.setScalar(m.scala);
    radice.updateMatrixWorld(true); box.setFromObject(radice); const d = box.getSize(new THREE.Vector3()); info.push({ pacco: m.pacco, nodo: m.nodo, misure: d.toArray().map(v => +v.toFixed(2)), min: box.min.toArray().map(v => +v.toFixed(2)) });
    if (m.pos) radice.position.fromArray(m.pos); else { const passo = o.passo || Math.max(d.x, d.z) * 1.25; radice.position.set(x - (box.min.x + box.max.x) / 2 + d.x / 2, 0, -Math.floor(i / N) * (o.passoZ || passo)); x += o.passo || d.x + (o.aria ?? .4); if ((i + 1) % N === 0) x = 0; }
    if (m.rot) radice.rotation.y = m.rot * Math.PI / 180;
  }
  s.updateMatrixWorld(true); const tot = new THREE.Box3(); s.children.forEach(c => { if (c.type === 'Group' || c.isObject3D && !c.isLight && !(c.isMesh && c.geometry.type.match(/Sphere|Circle/)) && c.visible && c !== cielo.volta && c.type !== 'HemisphereLight') tot.expandByObject(c); });
  const c = tot.getCenter(new THREE.Vector3()), d = tot.getSize(new THREE.Vector3()), cam = new THREE.PerspectiveCamera(o.fov || 35, W / H, .05, 3000);
  if (o.da) { cam.position.fromArray(o.da); cam.lookAt(...(o.a || c.toArray())); }
  else { const rag = Math.max(d.x / (W / H), d.y, d.z * .5) / 2 / Math.tan((o.fov || 35) * Math.PI / 360) * 1.25 + d.z / 2, az = (o.azimut ?? 25) * Math.PI / 180, el = (o.elevazione ?? 12) * Math.PI / 180; cam.position.set(c.x + Math.sin(az) * Math.cos(el) * rag, Math.max(.15, c.y + Math.sin(el) * rag), c.z + Math.cos(az) * Math.cos(el) * rag); cam.lookAt(c); }
  cielo.segui(c); cielo.imposta(o.ora ?? 17.6); await new Promise(f => setTimeout(f, 60)); r.info.autoReset = false; r.render(s, cam); r.info.reset(); r.render(s, cam);
  return { info, chiamate: r.info.render.calls, triangoli: r.info.render.triangles, errori: progresso.errori };
};
window.pronto = true;
