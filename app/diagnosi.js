// Diagnosi a schermo: si accende aggiungendo ?diagnosi all'indirizzo. Mostra scheda grafica, qualita', memoria, errori della grafica e cadute,
// cosi' chi gioca puo' mandare uno screenshot quando qualcosa non va (es. edifici neri). Non cambia niente del gioco.
const E = []; let cadute = 0, nere = 0;
export function preparaDiagnosi(tela) {
  if (!/[?&]diagnosi/.test(location.search)) return null;
  addEventListener('error', e => E.push('JS: ' + (e.message || e.error)));
  addEventListener('unhandledrejection', e => E.push('PROMESSA: ' + (e.reason?.message || e.reason)));
  tela.addEventListener('webglcontextlost', () => { cadute++; E.push('GRAFICA CADUTA alle ' + new Date().toLocaleTimeString()); });
  return true;
}
export function accendiDiagnosi(G) {
  if (!/[?&]diagnosi/.test(location.search)) return;
  const r = G.renderer, gl = r.getContext();
  r.debug.checkShaderErrors = true;
  r.debug.onShaderError = (g, prog, vs, fs) => { const l = g.getProgramInfoLog(prog) || g.getShaderInfoLog(fs) || g.getShaderInfoLog(vs) || 'errore sconosciuto'; E.push('SHADER: ' + String(l).slice(0, 160)); };
  let gpu = '?'; try { const x = gl.getExtension('WEBGL_debug_renderer_info'); gpu = String(gl.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : gl.RENDERER)); } catch { }
  const box = document.createElement('pre');
  box.style.cssText = 'position:fixed;left:6px;bottom:6px;z-index:99999;max-width:min(560px,94vw);max-height:46vh;overflow:auto;margin:0;padding:8px 10px;background:rgba(0,0,0,.78);color:#9f9;font:11px/1.35 monospace;white-space:pre-wrap;pointer-events:none;border-radius:6px';
  document.body.append(box);
  let q = 0, t = performance.now(), fps = 0; const conta = () => { q++; requestAnimationFrame(conta); }; requestAnimationFrame(conta);
  // ogni 3 secondi controlla se il centro dello schermo e' tutto nero mentre il gioco gira
  const prova = new Uint8Array(4 * 16 * 16); let misura = false, ultimaLum = -1;
  // la lettura si fa subito dopo il disegno, prima che il browser mostri il quadro (dopo, il buffer e' gia' vuoto)
  const d0 = G.disegna; G.disegna = (...a) => { const v = d0(...a); if (misura) { misura = false; try { if (!gl.isContextLost()) { gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels((gl.drawingBufferWidth >> 1) - 8, (gl.drawingBufferHeight >> 1) - 8, 16, 16, gl.RGBA, gl.UNSIGNED_BYTE, prova); let s = 0; for (let i = 0; i < prova.length; i += 4) s += prova[i] + prova[i + 1] + prova[i + 2]; ultimaLum = Math.round(s / (prova.length / 4) / 3); if (ultimaLum < 3) nere++; } } catch { } } return v; };
  setInterval(() => {
    const n = performance.now(); fps = Math.round(q * 1000 / (n - t)); q = 0; t = n;
    misura = true; const lum = ultimaLum;
    const m = r.info.memory, ora = G.stato?.ora ?? 0, hh = Math.floor(ora), mm = Math.floor((ora - hh) * 60);
    box.textContent = [
      'DIAGNOSI  (fai uno screenshot quando diventa nero)',
      'scheda: ' + gpu, 'qualita: ' + (G.q?.nome || '?') + '  leggero: ' + (G.leggero || 0) + '  ombre ogni: ' + (G.ombreOgni || 1) + '  pixel: ' + (r.getPixelRatio?.() || 1).toFixed(2),
      'fps: ' + fps + '  ora gioco: ' + String(hh).padStart(2, '0') + ':' + String(mm).padStart(2, '0') + '  centro schermo: ' + lum + (nere ? '  (nero ' + nere + ' volte)' : ''),
      'texture: ' + m.textures + '  geometrie: ' + m.geometries + '  programmi: ' + (r.info.programs?.length || 0) + '  disegni: ' + r.info.render.calls,
      'grafica caduta: ' + cadute + '  contesto perso ora: ' + (gl.isContextLost() ? 'SI' : 'no'),
      ...(E.length ? ['ERRORI:', ...E.slice(-8)] : ['errori: nessuno'])
    ].join('\n');
  }, 3000);
}
