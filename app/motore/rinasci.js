// La grafica e' caduta e il browser l'ha riaccesa: qui si rimette nella scheda video tutto quello che ci stava, senza ricaricare la pagina. La partita e' ferma e resta com'era.
// three rifa' da solo forme, materiali e immagini che ha ancora in memoria; noi rimettiamo cio' che il gioco aveva liberato per risparmiare, e le immagini nate dentro la scheda video.
import { rimettiImmagini } from './caricatore.js'; import { Diario } from './diario.js';
export function creaRinascita(G) {
  return async (di = () => { }) => {
    const t0 = performance.now(), R = G.renderer; R.info.autoReset = false; R.setRenderTarget(null); G.salvagente.dimentica(); di(.05);
    const n = await rimettiImmagini(); di(.5); await G.citta.rinasci(); di(.7); G.cielo.rinasci(); G.prudenza();
    G.scena.traverse(o => { if (o.isLight && o.shadow?.map) { try { o.shadow.map.dispose(); } catch { } o.shadow.map = null; } }); R.shadowMap.needsUpdate = true;
    try { await Promise.race([R.compileAsync(G.scena, G.cam), new Promise(r => setTimeout(r, 6000))]); } catch { } di(.9); G.interni?.riaccendi?.(); G.bus.di('rinascita', {}); G.passo(1 / 60); G.disegna(); di(1);
    Diario.scrivi('grafica', `grafica riaccesa senza ricaricare in ${Math.round(performance.now() - t0)} ms, ${n} immagini rimesse`);
  };
}
