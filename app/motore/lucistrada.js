// La notte a poco prezzo: una cartina di 256x256 punti attorno al giocatore dice quanta luce di lampioni e fari arriva a terra.
// Tutti i materiali illuminati la leggono (una sola lettura per punto): cosi si accendono centinaia di lampioni anche sul telefono.
import * as THREE from 'three';
const N = 256, LATO = 210, PX = LATO / N, Y0 = 60, YS = 200, q8 = v => v < 0 ? 0 : v > 255 ? 255 : v;
const u = { uLuceT: { value: null }, uLuceO: { value: new THREE.Vector4(0, 0, 1 / LATO, 0) } };
/** da chiamare dentro ogni onBeforeCompile scritto a mano (gli altri materiali la ricevono da soli) */
export const applica = s => { s.uniforms.uLuceT = u.uLuceT; s.uniforms.uLuceO = u.uLuceO; };
const K = THREE.ShaderChunk; if (!K.lights_pars_begin.includes('uLuceT')) {
  K.lights_pars_begin = 'uniform sampler2D uLuceT; uniform vec4 uLuceO;\n' + K.lights_pars_begin;
  K.lights_fragment_end += `
#ifndef LUCE_K
#define LUCE_K 1.
#endif
#ifndef FLAT_LUCE
if(uLuceO.w>0.){ vec3 lW=(-vViewPosition)*mat3(viewMatrix)+cameraPosition; vec2 lU=(lW.xz-uLuceO.xy)*uLuceO.z, lE=min(lU,1.-lU); float lB=smoothstep(0.,.07,min(lE.x,lE.y)); if(lB>0.){ vec4 lZ=texture2D(uLuceT,lU); vec3 lN=normal*mat3(viewMatrix); float lH=lW.y-(lZ.g*200.-60.), lA=lW.y-(lZ.a*200.-60.); reflectedLight.indirectDiffuse+=diffuseColor.rgb*uLuceO.w*lB*LUCE_K*(vec3(1.,.7,.4)*(lZ.r*lZ.r*1.05*smoothstep(1.5,-1.4,lH)*(.6+.4*max(lN.y,0.)))+vec3(1.,.94,.82)*(lZ.b*lZ.b*2.6*smoothstep(2.6,.3,lA)*(.55+.45*max(lN.y,0.)))); } }
#endif`;
  THREE.Material.prototype.onBeforeCompile = function (s) { applica(s); };
}
/** G.luciStrada: aggiorna(dt, z) con z = quanto e' notte (0-1) */
export function creaLuciStrada(G) {
  const dati = new Uint8Array(N * N * 4), tex = new THREE.DataTexture(dati, N, N, THREE.RGBAFormat, THREE.UnsignedByteType); tex.minFilter = tex.magFilter = THREE.LinearFilter; tex.generateMipmaps = false; u.uLuceT.value = tex;
  const fermo = new Uint8Array(N * N * 4), L = new Float32Array(N * N), H = new Float32Array(N * N), W = new Float32Array(N * N); let ox = 1e9, oz = 0, t = 0, giro = 0, lampi = [], sporco = false;
  // aloni: il bagliore attorno a lampade e fari
  const MAX = 420, pos = new Float32Array(MAX * 3), col = new Float32Array(MAX * 3), dim = new Float32Array(MAX), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('color', new THREE.BufferAttribute(col, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('dim', new THREE.BufferAttribute(dim, 1).setUsage(THREE.DynamicDrawUsage)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6);
  const uA = { uForza: { value: 0 }, uAlto: { value: 700 } }, aloni = new THREE.Points(g, new THREE.ShaderMaterial({ uniforms: uA, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'attribute float dim; attribute vec3 color; varying vec3 vC; uniform float uAlto; void main(){ vC=color; vec4 p=modelViewMatrix*vec4(position,1.); float d=-p.z; vC*=smoothstep(150.,90.,d)*smoothstep(.6,2.5,d); p.xyz*=1.-min(.35,.35/max(d,1.)); gl_Position=projectionMatrix*p; gl_PointSize=min(dim*uAlto/max(d,.5),uAlto*.7); }', fragmentShader: 'varying vec3 vC; uniform float uForza; void main(){ vec2 q=gl_PointCoord*2.-1.; float r=dot(q,q); if(r>1.) discard; float a=(1.-r); a=a*a*a*.55+.9*exp(-r*42.); gl_FragColor=vec4(vC*a*uForza,1.); }' })); aloni.frustumCulled = false; aloni.renderOrder = 8; aloni.visible = false; G.scena.add(aloni);
  function base() {
    L.fill(0); H.fill(0); W.fill(0); lampi = G.citta.lumi(ox + LATO / 2, oz + LATO / 2, 360, LATO * .72); for (const [x, y, z] of lampi) { const alto = y - G.T.quota(x, z), R = alto > 4 ? 15 : 10, Rh = R * 1.5, i0 = Math.max(0, Math.floor((x - Rh - ox) / PX)), i1 = Math.min(N - 1, Math.ceil((x + Rh - ox) / PX)), j0 = Math.max(0, Math.floor((z - Rh - oz) / PX)), j1 = Math.min(N - 1, Math.ceil((z + Rh - oz) / PX)); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const dx = ox + (i + .5) * PX - x, dz = oz + (j + .5) * PX - z, d2 = dx * dx + dz * dz, kh = 1 - d2 / (Rh * Rh), n = j * N + i; if (kh <= 0) continue; const w = kh * kh * kh; W[n] += w; H[n] += w * y; const k = 1 - d2 / (R * R); if (k > 0) L[n] += k * k * .8; } }
    for (let n = 0; n < N * N; n++) { fermo[n * 4] = q8(Math.sqrt(1 - Math.exp(-L[n])) * 255); fermo[n * 4 + 1] = W[n] > 0 ? q8((H[n] / W[n] + Y0) / YS * 255) : 0; } dati.set(fermo); sporco = true;
  }
  const M = { lampi: () => lampi, aloni,
    aggiorna(dt, z) {
      u.uLuceO.value.w = z > .02 ? z : 0; aloni.visible = z > .02; if (z <= .02) { ox = 1e9; return; } uA.uForza.value = z; uA.uAlto.value = G.renderer.domElement.height * .9 / Math.tan(G.cam.fov * Math.PI / 360) * .5;
      const cx = G.fuoco.x, cz = G.fuoco.z, sx = Math.floor((cx - LATO / 2) / PX) * PX, sz = Math.floor((cz - LATO / 2) / PX) * PX; t -= dt; if (Math.hypot(sx - ox, sz - oz) > 26 || t < 0) { t = 2.2; ox = sx; oz = sz; base(); } u.uLuceO.value.x = ox; u.uLuceO.value.y = oz;
      let n = 0; const met = (x, y, z, r, gg, b, d) => { if (n >= MAX) return; pos[n * 3] = x; pos[n * 3 + 1] = y; pos[n * 3 + 2] = z; col[n * 3] = r; col[n * 3 + 1] = gg; col[n * 3 + 2] = b; dim[n++] = d; }; for (let i = 0; i < Math.min(lampi.length, 200); i++) { const p = lampi[i]; met(p[0], p[1], p[2], .9, .58, .28, 1.5); }
      // fari delle auto: una chiazza chiara davanti, aggiornata a ogni passo pari
      if ((giro ^= 1)) { if (sporco || M.fari) dati.set(fermo); M.fari = 0; for (const v of G.veicoli.tutti) { if (!v.fari || v.dist > 95) continue; M.fari++; const s = Math.sin(v.r), c = Math.cos(v.r), l = v.meta.lunghezza / 2, y = v.pos.y, X = v.pos.x + s * (l + 6.5), Z = v.pos.z + c * (l + 6.5), i0 = Math.max(0, Math.floor((X - 9 - ox) / PX)), i1 = Math.min(N - 1, Math.ceil((X + 9 - ox) / PX)), j0 = Math.max(0, Math.floor((Z - 9 - oz) / PX)), j1 = Math.min(N - 1, Math.ceil((Z + 9 - oz) / PX)); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const dx = ox + (i + .5) * PX - v.pos.x, dz = oz + (j + .5) * PX - v.pos.z, a = dx * s + dz * c - l, b = Math.abs(dx * c - dz * s), larga = 1.1 + a * .26; if (a < -.6 || a > 15 || b > larga) continue; const k = (1 - b * b / (larga * larga)) * (1 - a / 15) * Math.min(1, a + .9), m = (j * N + i) * 4; dati[m + 2] = Math.max(dati[m + 2], q8(Math.sqrt(k) * 235)); dati[m + 3] = q8((y + Y0) / YS * 255); } } tex.needsUpdate = true; sporco = false; }
      for (const v of G.veicoli.tutti) if (v.fari && v.dist < 130 && v.vista) { const F = v.meta.fari || [[.6, .7, v.meta.lunghezza / 2], [-.6, .7, v.meta.lunghezza / 2]], S = v.meta.stop || v.meta.posteriori, s = Math.sin(v.r), c = Math.cos(v.r), m = (p, r, gg, b, d) => met(v.pos.x + c * p[0] + s * (p[2] + .06 * Math.sign(p[2])), v.pos.y + p[1], v.pos.z - s * p[0] + c * (p[2] + .06 * Math.sign(p[2])), r, gg, b, d); const vx = G.cam.position.x - v.pos.x, vz = G.cam.position.z - v.pos.z, av = vx * s + vz * c; if (av > 0) for (const p of F) m(p, 1, .93, .78, 1.15); else for (const p of S || F.map(p => [p[0], p[1] + .1, -v.meta.lunghezza / 2])) m(p, .85, .05, .03, .5); }
      g.setDrawRange(0, n); g.attributes.position.needsUpdate = g.attributes.color.needsUpdate = g.attributes.dim.needsUpdate = true;
    } }; return M;
}
