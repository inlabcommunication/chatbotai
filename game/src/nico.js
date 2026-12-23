// Il protagonista dal modello nico.glb (con scheletro e animazioni).
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import dati from './modelli/nico.glb';

const ALTEZZA = 1.95;
const UNA_VOLTA = { Jump: 0.74, Punch: 0.35, Interact: 1.4 }; // durata in gioco, secondi

let mixer = null, azioni = {}, attuale = null;

export function vestiNico(omino) {
  new GLTFLoader().parse(dati.slice().buffer, '', ({ scene, animations }) => {
    scene.traverse((o) => {
      if (!o.isMesh) return;
      o.castShadow = true;
      o.frustumCulled = false; // il riquadro delle mesh con scheletro non segue la posa
      o.userData.originale = true; // niente stile cartone: tengo le sue texture
      o.material.userData.outlineParameters = { visible: false };
      if (o.material.name === 'logo') Object.assign(o.material, { alphaTest: 0.42, transparent: false, side: THREE.DoubleSide });
    });
    const box = new THREE.Box3().setFromObject(scene, true);
    const posa = new THREE.Group(); posa.add(scene);
    posa.scale.setScalar(ALTEZZA / (box.max.y - box.min.y));

    mixer = new THREE.AnimationMixer(scene);
    for (const clip of animations) {
      const a = azioni[clip.name] = mixer.clipAction(clip);
      if (UNA_VOLTA[clip.name]) {
        a.setLoop(THREE.LoopOnce); a.clampWhenFinished = true;
        a.timeScale = clip.duration / UNA_VOLTA[clip.name];
      }
    }
    // Il vecchio corpo resta nascosto: se il modello non si carica, si gioca con quello
    for (const o of omino.children) o.visible = false;
    omino.add(posa);
    passa('Idle');
  }, (e) => console.error(e));
}

function passa(nome) {
  const prossima = azioni[nome];
  if (!prossima || prossima === attuale) return;
  prossima.reset().fadeIn(0.15).play();
  attuale?.fadeOut(0.15);
  attuale = prossima;
}

export function animaNico(dt, { velocita, salto, pugno, gesto }) {
  if (!mixer) return;
  passa(salto ? 'Jump' : pugno ? 'Punch' : gesto ? 'Interact' : velocita > 4 ? 'Run' : velocita > 0.1 ? 'Walk' : 'Idle');
  // I passi seguono la velocità, per non far scivolare i piedi
  if (attuale === azioni.Walk) attuale.timeScale = velocita / 1.8;
  if (attuale === azioni.Run) attuale.timeScale = velocita / 5;
  mixer.update(dt);
}
