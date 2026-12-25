// "E' uscita una versione nuova: Aggiorna". Chi tiene il gioco salvato sulla schermata del telefono puo' restare per giorni con la pagina vecchia aperta: qui si guarda versione.json (lo scrive build.mjs) quando si torna sul gioco e ogni tanto mentre si gioca.
// Aggiornando la partita non si perde: si riparte da dove si era (gioco/ripresa.js).
import { segnaAggiorna } from '../gioco/ripresa.js'; import { Diario } from '../motore/diario.js';
const OGNI = 10 * 60e3, MINIMO = 45e3, DOPO = 30 * 60e3, FATTA = 'palagianello-aggiornato';
export function creaAggiorna(G) {
  const mia = globalThis.__VERSIONE; if (!mia || !/^http/.test(location.protocol)) return null; let ultima = performance.now(), zitto = 0, cartello = null, corre = false, giro;
  const memoria = () => { try { return JSON.parse(sessionStorage.getItem(FATTA) || 'null'); } catch { return null; } };
  /** scarica di nuovo la pagina (salta la copia del telefono) e riparte. Se la rete non c'e' si resta dove si e' */
  async function aggiorna(v) {
    if (corre) return; corre = true; const b = cartello?.querySelector('.si'); if (b) b.textContent = 'Aggiorno…';
    try { const r = await fetch(location.pathname, { cache: 'reload', signal: AbortSignal.timeout?.(15000) }); if (!r.ok) throw new Error('risposta ' + r.status); await r.text(); } catch (e) { corre = false; if (b) b.textContent = 'Riprova'; const t = cartello?.querySelector('span'); if (t) t.textContent = 'Non riesco a scaricarla. Controlla la connessione.'; Diario.scrivi('versione', 'aggiornamento non riuscito: ' + e.message); return; }
    try { sessionStorage.setItem(FATTA, JSON.stringify({ v, quando: Date.now() })); } catch { }
    if (G.stato && G.menu?.ora !== 'inizio' && G.ripresa) { G.ripresa.ora(); G.ripresa.caduta = segnaAggiorna(); } Diario.scrivi('versione', `aggiorno da ${mia} a ${v}`); Diario.subito(); location.reload();
  }
  function mostra(v) {
    if (cartello || performance.now() < zitto) return; const m = memoria(); if (m?.v === v && Date.now() - m.quando < 5 * 60e3) return; // appena aggiornato e la rete da' ancora la pagina vecchia: non si insiste
    const c = cartello = document.createElement('div'); c.id = 'aggiorna'; c.setAttribute('role', 'alert'); c.style.cssText = 'position:fixed;left:50%;top:calc(10px + env(safe-area-inset-top,0px));transform:translateX(-50%);z-index:66;box-sizing:border-box;width:max-content;max-width:calc(100vw - 24px);display:flex;align-items:center;gap:12px;padding:10px 12px 10px 16px;border-radius:12px;background:rgba(11,13,16,.94);border:1px solid #ffc53d;color:#fff;font:600 16px/1.25 "Barlow C",system-ui,sans-serif;pointer-events:auto;box-shadow:0 6px 24px #000a';
    const t = document.createElement('span'); t.textContent = 'È uscita una versione nuova del gioco'; const tasto = (k, testo, css, f) => { const b = document.createElement('button'); b.className = k; b.textContent = testo; b.style.cssText = 'all:unset;box-sizing:border-box;cursor:pointer;min-height:44px;padding:0 16px;display:flex;align-items:center;border-radius:8px;white-space:nowrap;' + css; b.onclick = e => { e.stopPropagation(); f(); }; return b; };
    c.append(t, tasto('si', 'Aggiorna', 'background:#ffc53d;color:#17130a', () => aggiorna(v)), tasto('no', 'Dopo', 'color:#fffc', () => { if (corre) return; c.remove(); cartello = null; zitto = performance.now() + DOPO; })); for (const e of ['touchstart', 'pointerdown', 'mousedown']) c.addEventListener(e, x => x.stopPropagation(), { passive: true }); document.body.append(c);
  }
  /** chiede al sito che versione c'e' adesso; senza rete, zitto */
  async function guarda() { ultima = performance.now(); try { const r = await fetch('versione.json', { cache: 'no-store' }); if (!r.ok) return; const { v } = await r.json(); if (v && v !== mia) mostra(v); } catch { } }
  const torna = () => { if (document.hidden) return; if (performance.now() - ultima > MINIMO) guarda(); }; document.addEventListener('visibilitychange', torna); addEventListener('pageshow', torna); giro = setInterval(() => { if (!document.hidden) guarda(); }, OGNI); setTimeout(guarda, 20000);
  return G.aggiornamento = { guarda, togli() { clearInterval(giro); document.removeEventListener('visibilitychange', torna); removeEventListener('pageshow', torna); cartello?.remove(); cartello = null; } };
}
