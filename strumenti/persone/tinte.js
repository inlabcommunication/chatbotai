// Tinte delle persone: COLOR_0 e' una maschera (R maglia, G pantaloni, B capelli), non un colore. tingi(materiale, {maglia:'#a33', pantaloni:'#223', capelli:'#2a1a10'})
// Zone a (0,0,0) restano com'e' la texture. Un colore mancante lascia il grigio chiaro della stoffa. Per molte persone con lo stesso materiale: un clone per combinazione.
import { Color } from 'three';
export function tingi(m, t = {}) {
  if (!m.vertexColors) return m;
  const u = m.userData.tinte = { uMaglia: { value: new Color(t.maglia || '#fff') }, uPantaloni: { value: new Color(t.pantaloni || '#fff') }, uCapelli: { value: new Color(t.capelli || '#fff') } };
  m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uMaglia,uPantaloni,uCapelli;').replace('#include <color_fragment>', 'vec3 qT=step(.5,vColor.rgb); diffuseColor.rgb*=mix(vec3(1.),uMaglia,qT.r)*mix(vec3(1.),uPantaloni,qT.g)*mix(vec3(1.),uCapelli,qT.b);'); };
  m.customProgramCacheKey = () => 'persona-tinte'; return m;
}
