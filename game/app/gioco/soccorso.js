// Dopo un k.o. del protagonista: buio, cure (si pagano, ma mai piu' di quanto hai), e ci si rialza nel posto noto piu' vicino.
// Durante la storia ci si rialza sul posto: e' la missione a riportare al punto di controllo.
import { buio } from './aiuti.js'; import { posto } from './luoghi.js';
const LUOGHI = ['arrivo', 'comune', 'stazione', 'castello', 'chiesa', 'masseria', 'distributore', 'padel'];
export function creaSoccorso(G) {
  const P = G.giocatore; let t = -1, occupato = false;
  async function cura() {
    occupato = true; const luce = await buio(G, .6);
    try {
      if (G.interni?.dentro) await G.interni.esci({ svelto: true }); if (P.auto) P.scendi(true); P.rialza();
      if (!G.missioni?.attiva) {
        let q = null, m = 1e9; for (const n of LUOGHI) { let p = null; try { p = posto(G, n); } catch { } if (!p) continue; const d = Math.hypot(p.x - P.pos.x, p.z - P.pos.z); if (d > 18 && d < m) { m = d; q = p; } }
        if (q) { const r = (q.r ?? 0) + (q.porta ? Math.PI : 0); P.metti(q.x, q.z, r); G.camera?.dietro?.(r); await G.citta.prepara?.(q.x, q.z); }
        const soldi = G.stato.soldi || 0, conto = G.stato.ospite ? 0 : Math.floor(Math.min(100, soldi * .08)); if (conto) G.paga?.(-conto, 'Cure mediche'); G.vita?.passa?.(1.5); G.forze?.azzera?.();
        G.bus.di('notifica', { titolo: 'Di nuovo in piedi', testo: conto ? `Ti hanno medicato. Cure: ${conto} €.` : 'Ti hanno medicato. Stavolta niente da pagare.', icona: 'cuore', tempo: 6 });
      }
    } catch (e) { console.error('soccorso', e); if (P.ko) P.rialza(); }
    await luce(); occupato = false; G.bus.di('curato', {});
  }
  const via = G.bus.su('ko', () => { if (!occupato) t = 3.3; });
  return { aggiorna(dt) { if (t < 0) return; if ((t -= dt) <= 0) { t = -1; if (P.ko) cura(); } }, togli: via };
}
