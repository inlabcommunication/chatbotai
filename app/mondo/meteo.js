// La pioggia: un giorno di gioco ogni sette, leggera, qualche ora. Gocce, schizzi, strada bagnata, cielo coperto. Due disegni soli, e solo mentre piove.
import * as THREE from 'three';
import { comuni } from './materiale.js';
const cl = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, caso = n => { const s = Math.sin(n * 127.1 + 31.7) * 43758.5453; return s - Math.floor(s); };
const PRIMA_ORA = 3600; // secondi di gioco vero senza pioggia
const VG = `attribute vec4 seme; uniform float uT; uniform vec3 uCam; varying float vA; varying vec2 vQ;
void main(){ vec3 B=vec3(30.,17.,30.); vec3 caduta=normalize(vec3(.09,-1.,.05)); float v=8.5+seme.w*2.5; vec3 p=seme.xyz*B+caduta*v*uT; p=mod(p-uCam,B)-B*.5+uCam;
 vec3 vista=p-uCam; float d=length(vista); vec3 lato=normalize(cross(caduta,vista)); float l=.45+.3*seme.w; p+=caduta*position.y*l+lato*position.x*(.006+.0016*d);
 vA=smoothstep(.9,2.6,d)*(1.-smoothstep(10.,15.,d)); vQ=position.xy; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`;
const FG = `uniform vec3 uCol; uniform float uK; varying float vA; varying vec2 vQ; void main(){ float a=vA*uK*(1.-abs(vQ.x*2.))*smoothstep(-.5,-.1,vQ.y)*smoothstep(.5,.1,vQ.y); gl_FragColor=vec4(uCol,a); 
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`;
const VS = `attribute vec4 posto; uniform float uT; varying vec2 vQ; varying float vE; void main(){ vE=(uT-posto.w)/.34; float g=vE<0.||vE>1.?0.:.03+.1*sqrt(vE); vQ=position.xy*2.; gl_Position=projectionMatrix*viewMatrix*vec4(posto.xyz+vec3(position.x,0.,position.y)*g*2.,1.); }`;
const FS = `uniform vec3 uCol; uniform float uK; varying vec2 vQ; varying float vE; void main(){ float r=length(vQ); float a=smoothstep(.55,.85,r)*smoothstep(1.,.86,r)*(1.-vE)*uK; if(a<.01) discard; gl_FragColor=vec4(uCol,a); 
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`;
/** scroscio leggero, fatto qui */ const SCROSCIO = [3.1, (t, r, i, S) => { S.a = (S.a || 0) * .55 + r * .45; S.b = (S.b || 0) * .96 + r * .04; const g = Math.abs(r) > .9985 ? r * .5 : 0; S.g = (S.g || 0) * .9 + g; return (r - S.a) * .16 + S.a * .1 + S.b * .3 + S.g * .5; }];
export async function creaMeteo(G) {
  const n = { bassa: 700, media: 1500, alta: 2600 }[G.q.nome] || 1500, NS = G.q.nome === 'bassa' ? 40 : 80, u = { uT: { value: 0 }, uCam: { value: new THREE.Vector3() }, uCol: { value: new THREE.Color('#c8d2da') }, uK: { value: 0 } }, quad = () => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-.5, -.5, 0, .5, -.5, 0, .5, .5, 0, -.5, .5, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; };
  const g1 = quad(), s = new Float32Array(n * 4); for (let i = 0; i < n * 4; i++) s[i] = caso(i + 1); g1.setAttribute('seme', new THREE.InstancedBufferAttribute(s, 4)); g1.instanceCount = n; const g2 = quad(), po = new Float32Array(NS * 4).fill(-9), aP = new THREE.InstancedBufferAttribute(po, 4); aP.setUsage(THREE.DynamicDrawUsage); g2.setAttribute('posto', aP); g2.instanceCount = NS;
  const mat = (vertexShader, fragmentShader) => new THREE.ShaderMaterial({ vertexShader, fragmentShader, uniforms: u, transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false }), gocce = new THREE.Mesh(g1, mat(VG, FG)), schizzi = new THREE.Mesh(g2, mat(VS, FS)); for (const m of [gocce, schizzi]) { m.frustumCulled = false; m.visible = false; m.renderOrder = 20; m.name = 'pioggia'; G.scena.add(m); }
  if (G.suono) G.suono.cicliMiei.pioggia = SCROSCIO; let scroscio = null, meta = 0, forzata = null, tGuarda = 0, coperto = 1, riparo = 1, prossimo = 0; const NUV = G.nuvole ?? .42, st = G.stato, v = new THREE.Vector3(), a = {};
  const W = { pioggia: 0, bagnato: 0, get piove() { return W.pioggia > .15; },
    /** giorno di pioggia: uno in ogni gruppo di sette, sempre gli stessi */ giorno: g => { const b = Math.floor((g - 1) / 7); return (g - 1) % 7 === Math.floor(caso(b + 5) * 7); }, /** [da, a] ore di quel giorno */ ore: g => { const d = 8 + caso(g * 3.3) * 9; return [d, d + 2.5 + caso(g * 7.7) * 2.5]; },
    /** per le prove e la regia: 0..1, oppure null per tornare al calendario; subito = senza aspettare */ metti(k, subito) { forzata = k; if (subito && k !== null) { meta = W.pioggia = W.bagnato = k; applica(true); } } };
  const lecito = () => (st.giocati || 0) > PRIMA_ORA && !((G.missioni?.capitolo ?? 1) === 0);
  /** sotto il viadotto non piove */
  function tetto() { const F = G.citta.ponti?.ferrovia, c = G.cam.position; if (F) { let m = 1e9, k = 0; for (let i = 0; i < F.p.length; i += 1) { const d = (F.p[i][0] - c.x) ** 2 + (F.p[i][1] - c.z) ** 2; if (d < m) { m = d; k = F.s[i]; } } if (m < 400) { F.punto(k, a); k += (c.x - a.x) * a.dx + (c.z - a.z) * a.dz; F.punto(k, a); if (a.ponte && Math.hypot(a.x - c.x, a.z - c.z) < 4.8 && c.y < a.y - 1) return 0; } } return 1; }
  function applica(forte) { const k = cl(W.pioggia * 1.35); if (forte || Math.abs(k - (G.cielo.coperto || 0)) > .004) { G.cielo.coperto = k; G.nuvole = NUV + (1.02 - NUV) * k; if (forte) G.cielo.imposta(st.ora % 24, G.nuvole); } comuni.uBagnato.value = W.bagnato; }
  W.aggiorna = dt => {
    st.giocati = (st.giocati || 0) + (G.tempo.reale || dt); if ((tGuarda -= dt) < 0) { tGuarda = 1; if (forzata !== null) meta = forzata; else { const [d, f] = W.ore(st.giorno), o = st.ora; meta = W.giorno(st.giorno) && o > d && o < f && lecito() ? .55 + .45 * caso(st.giorno * 1.9) : 0; } if (W.pioggia > .02 || meta) riparo = tetto(); }
    if (!meta && W.pioggia < .001 && W.bagnato < .001) { if (scroscio) { scroscio.ferma(.5); scroscio = null; } if (gocce.visible || comuni.uBagnato.value || G.cielo.coperto) { W.pioggia = W.bagnato = 0; gocce.visible = schizzi.visible = false; G.cielo.coperto = 0; G.nuvole = NUV; comuni.uBagnato.value = 0; } return; }
    W.pioggia += cl(meta - W.pioggia, -dt / 28, dt / 28); W.bagnato += cl((W.pioggia > .1 ? Math.min(1, .35 + W.pioggia) : 0) - W.bagnato, -dt / 110, dt / 40); applica();
    const dentro = !!G.interni?.dentro, cade = cl((W.pioggia - .15) / .5); coperto += ((dentro ? 0 : riparo) - coperto) * Math.min(1, dt * 4); u.uT.value = (u.uT.value + dt) % 3600; u.uCam.value.copy(G.cam.position); u.uK.value = cade * coperto * .8; const l = .16 + .84 * (1 - G.cielo.notte); u.uCol.value.setRGB(.62 * l, .68 * l, .74 * l); gocce.visible = u.uK.value > .01; g1.instanceCount = Math.round(n * (.45 + .55 * cade) * (G.leggero ? .6 : 1)); schizzi.visible = gocce.visible && riparo > 0;
    if (schizzi.visible) { G.cam.getWorldDirection(v); const p = G.fuoco, t = u.uT.value; let k = Math.min(8, Math.ceil(NS / .4 * dt)); while (k--) { const i = prossimo = (prossimo + 1) % NS, r = 1.5 + 13 * Math.sqrt(Math.random()), h = Math.atan2(v.x, v.z) + (Math.random() - .5) * 2.4, x = G.cam.position.x + Math.sin(h) * r, z = G.cam.position.z + Math.cos(h) * r; po[i * 4] = x; po[i * 4 + 1] = (G.T.altezza?.(x, z, p.y + .5) ?? G.T.quota(x, z)) + .025; po[i * 4 + 2] = z; po[i * 4 + 3] = t; } aP.needsUpdate = true; }
    scroscio ||= G.suono?.ciclo?.('pioggia', { vol: 0, tieni: true }); scroscio?.volume(cade * (dentro ? .1 : coperto > .5 ? .42 : .25));
  };
  W.togli = () => { scroscio?.ferma(.1); for (const m of [gocce, schizzi]) { m.removeFromParent(); m.geometry.dispose(); m.material.dispose(); } G.cielo.coperto = 0; G.nuvole = NUV; comuni.uBagnato.value = 0; }; return W;
}
