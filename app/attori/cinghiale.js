// Il cinghiale: pelle continua (risorse/animali/cinghiale.json, fatta da strumenti/mondo/cinghiale.py) con le setole a strati, zanne, e le zampe del cane (cane.js), che appoggiano davvero.
import * as THREE from 'three'; import { pacco } from '../motore/caricatore.js'; import { applica } from '../motore/lucistrada.js'; import { Cane, geometria, RUMORE } from './cane.js';
let forma = null; const STRATI = 7, cl = (v, a, b) => Math.min(b, Math.max(a, v)), giro = a => Math.atan2(Math.sin(a), Math.cos(a)), OCCHIO = new THREE.Vector3();
export async function preparaCinghiali() { if (forma) return forma; const d = await pacco('animali/cinghiale'); OCCHIO.fromArray(d.occhio); return forma = { ossa: d.ossa, occhio: d.occhio, vicino: geometria(d.livelli[0]), lontano: geometria(d.livelli[1]), pelo: geometria(d.livelli[1], STRATI) }; }
const mat = {};
function setole(strati) {
  const k = strati ? 'p' : 'c'; if (mat[k]) return mat[k]; const m = mat[k] = new THREE.MeshStandardMaterial({ roughness: .9, metalness: 0 });
  m.onBeforeCompile = s => { applica(s); s.uniforms.uO = { value: OCCHIO };
    /* setole lunghe sulla schiena e sulla gobba, corte sul muso e sulle zampe, niente sul grifo */
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 tinta;attribute float strato;varying vec4 vT;varying vec3 vB;varying float vS;').replace('#include <begin_vertex>', `#include <begin_vertex>
 vT=tinta;vB=position;vS=strato;float cr=smoothstep(.40,.54,position.y)*(1.-smoothstep(.28,.42,position.z))*(1.-smoothstep(.03,.10,abs(position.x)));float lu=mix(.004,.016,smoothstep(.20,.34,position.y)*(1.-smoothstep(.36,.47,position.z)))+.030*cr;lu*=1.-tinta.z;lu+=.02*step(position.y,.33)*step(position.z,-.33);
 ${strati ? '' : 'transformed-=objectNormal*lu*.25;'}transformed+=(objectNormal*(1.-.35*cr)+vec3(0.,.35*cr-.18,-.75)*strato)*lu*strato;`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vT;varying vec3 vB;varying float vS;uniform vec3 uO;\n' + RUMORE).replace('#include <color_fragment>', `
 vec3 P=vB;float grifo=vT.z;vec3 nr=vec3(abs(P.x)-.0135,(P.y-.360)*.8,0.);float narice=(1.-smoothstep(.0065,.0095,length(nr)))*step(.640,P.z);float oc=1.-smoothstep(.0105,.016,length((vec3(abs(P.x),P.yz)-uO)*vec3(1.,1.15,.9)));
 float ciuffi=cN(P*vec3(80.,80.,26.)),fili=cN(P*vec3(460.,460.,80.)),pelo=cN(P*vec3(520.,520.,300.));
 ${strati ? 'if(grifo>.4||oc>.3||pelo<.22+vS*.60)discard;' : ''}
 vec3 dorso=vec3(.050,.040,.032),fianco=vec3(.135,.105,.078),grig=vec3(.30,.255,.20),scuro=vec3(.020,.017,.015);
 vec3 c=mix(dorso,fianco,smoothstep(.50,.30,P.y+(ciuffi-.5)*.10));c=mix(c,grig,.55*smoothstep(.55,.80,ciuffi+(fili-.5)*.35));c=mix(c,fianco*1.35,vT.x*.6);
 float guancia=smoothstep(.36,.44,P.z)*(1.-smoothstep(.50,.58,P.z))*smoothstep(.30,.36,P.y)*(1.-smoothstep(.42,.46,P.y));c=mix(c,grig*1.05,guancia*.55);
 c=mix(c,scuro,max(vT.w*.9,vT.y*.55));c*=.62+.5*ciuffi+.35*(fili-.5);c*=${strati ? '.75+.75*vS' : '.62'};
 c=mix(c,vec3(.155,.098,.085)*(.75+.5*cN(P*140.)),grifo);c=mix(c,vec3(.010,.008,.008),max(narice,oc));diffuseColor.rgb=c;`).replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor=mix(roughnessFactor,.42,vT.z);').replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n normal=normalize(normal+(vec3(cN(vB*vec3(240.,240.,60.)),cN(vB*vec3(240.,240.,60.)+7.),.5)-.5)*.6*(1.-vT.z*.7));'); };
  m.customProgramCacheKey = () => 'cinghiale' + k; if (strati) m.side = THREE.DoubleSide; return m;
}
/* le zanne: due piccoli archi d'avorio che escono dalla mandibola */
const AV = new THREE.MeshStandardMaterial({ color: '#d9cfb4', roughness: .35 }), zanna = (() => { const c = new THREE.QuadraticBezierCurve3(new THREE.Vector3(0, 0, 0), new THREE.Vector3(.020, .010, .010), new THREE.Vector3(.017, .046, -.006)), g = new THREE.TubeGeometry(c, 10, .0062, 7), p = g.attributes.position, a = new THREE.Vector3(), b = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { const t = Math.floor(i / 8) / 10; c.getPoint(t, b); a.fromBufferAttribute(p, i).sub(b).multiplyScalar(1 - t * .88).add(b); p.setXYZ(i, a.x, a.y, a.z); } g.computeVertexNormals(); return g; })();
export class Cinghiale extends Cane {
  /** taglia 1 = 48 cm alla spalla: un adulto sta fra 1.35 e 1.7. giovane = senza zanne */
  constructor(o = {}) {
    super({ taglia: 1.5, ...o, forma, materiale: setole(0), setole: setole(STRATI), collare: false, occhi: .72 }); this.g.name = 'cinghiale'; if (!o.giovane) { const t = this.riposo.testa; for (const x of [1, -1]) { const z = new THREE.Mesh(zanna, AV); z.position.set(x * .026, .352 - t[1], .545 - t[2]); z.scale.set(x * 1.15, 1.15, 1.15); this.o.testa.add(z); } }
    this.vuole.scoda = 0; this.cade = 0;
  }
  posa(dt, v = this.v) { super.posa(dt, v); const c = this.cade; if (c > 0) { const k = 1 - (1 - c) ** 3, l = this.latoCade || 1; this.dentro.rotation.z = k * 1.42 * l; this.dentro.position.set(-l * .30 * k * this.taglia, .125 * k * this.taglia, 0); this.o.testa.rotation.x += .3 * k; for (const s of ['s', 'd']) { this.o['spalla_' + s].rotation.x += .35 * k; this.o['anca_' + s].rotation.x -= .3 * k; } } }
  via() { this.g.removeFromParent(); this.vicino.skeleton.dispose(); }
}
export { cl, giro };
