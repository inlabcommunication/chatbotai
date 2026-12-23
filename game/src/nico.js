// Il protagonista dal modello nico.glb: senza scheletro, quindi braccia e gambe ruotano a gruppi.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import dati from './modelli/nico.glb';

const SCALA = 0.87;

export function vestiNico(omino, poi) {
  new GLTFLoader().parse(dati.slice().buffer, '', ({ scene }) => {
    // Il modello ha Z in alto e guarda verso +Y: in gioco Y è in alto e si guarda verso +Z
    const posa = new THREE.Group(), dritto = new THREE.Group();
    dritto.rotation.x = -Math.PI / 2; dritto.add(scene);
    posa.rotation.y = Math.PI; posa.scale.setScalar(SCALA); posa.add(dritto);
    posa.updateMatrixWorld(true);
    const pezzi = [];
    posa.traverse((o) => { if (o.isMesh) { if (!o.geometry.attributes.normal) o.geometry.computeVertexNormals(); o.castShadow = true; o.material.userData.originale = true; pezzi.push(o); } });

    const corpo = new THREE.Group();
    const perni = (nomi, y) => ['left', 'right'].map((lato) => {
      const suoi = pezzi.filter((o) => o.name.startsWith(lato) && nomi.some((n) => o.name.includes(n)));
      const centro = new THREE.Box3(); suoi.forEach((o) => centro.expandByObject(o));
      const g = new THREE.Group(); g.position.set(centro.getCenter(new THREE.Vector3()).x * (nomi[0] === 'sleeve' ? 0.75 : 1), y * SCALA, 0);
      corpo.add(g); g.updateMatrixWorld(true); suoi.forEach((o) => g.attach(o)); return g;
    });
    const gambe = perni(['leg', 'sneaker', 'sole'], 1.04);
    const braccia = perni(['sleeve', 'hand'], 1.55);
    corpo.add(posa);

    // I gruppi "sinistra/destra" vanno nell'ordine usato dalla camminata (-x, +x)
    const ordina = (g) => g.sort((a, b) => a.position.x - b.position.x);
    omino.gambe = ordina(gambe); omino.braccia = ordina(braccia);
    omino.remove(omino.corpo); omino.add(corpo); omino.corpo = corpo;
    poi();
  }, (e) => console.error(e));
}
