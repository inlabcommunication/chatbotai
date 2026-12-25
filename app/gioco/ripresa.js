// Se la grafica cade (memoria del telefono finita, gioco lasciato in secondo piano) si riparte da dove si era, invece di restare davanti a uno schermo nero.
// L'istantanea NON e' un salvataggio: vale una volta sola e per poco. La partita vera si scrive finita una missione (qui) e dormendo alla Masseria.
import { autoDaSalvare, migra, scriviDaSolo, VERSIONE } from './salvataggio.js';
const CHIAVE = 'palagianello-ripresa', GRAFICA = 'palagianello-grafica', DURA = 30 * 60e3;
const legge = k => { try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch { return null; } }, scrive = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch { return false; } }, toglie = k => { try { localStorage.removeItem(k); } catch { } };
export const scorda = () => toglie(CHIAVE);
/** l'istantanea lasciata da una partita interrotta male, o null. {stato, ospite, x, z, r, caduta, quando} */
export function ripresa() { const d = legge(CHIAVE); if (!d || !d.stato || !(Date.now() - d.quando < DURA) || !isFinite(d.x) || !isFinite(d.z)) return null; const stato = migra(d.stato); return stato ? { ...d, stato: { ...stato, album: d.stato.album || [] } } : null; }
/** quante volte la grafica e' caduta di recente: serve a partire piu' leggeri */
export function cadute() { const g = legge(GRAFICA); return g && Date.now() - g.ultima < 14 * 86400e3 ? g : { n: 0, ultima: 0, serie: 0 }; }
export function annotaCaduta() { const g = cadute(), ora = Date.now(); scrive(GRAFICA, { n: g.n + 1, serie: ora - g.ultima < 150e3 ? (g.serie || 0) + 1 : 1, ultima: ora }); const d = legge(CHIAVE); if (d) { d.caduta = true; d.quando = ora; scrive(CHIAVE, d); } return cadute(); }
/** si ricarica per avere la versione nuova: l'istantanea serve a rientrare dritti in partita. true se c'e' */
export function segnaAggiorna() { const d = legge(CHIAVE); if (!d) return false; d.aggiorna = true; d.quando = Date.now(); return scrive(CHIAVE, d); }
/** tiene pronta l'istantanea mentre si gioca */
export function sorveglia(G) {
  let t = 3, ultima = '', salva = false; const P = G.giocatore, S = {
    /** fotografa adesso; false se non e' il momento (menu, k.o., arresto) */
    ora() {
      const s = G.stato; if (!s || G.menu?.ora || P.ko || G.missioni?.prova || !isFinite(P.pos.x)) return false; const dentro = G.interni?.dentro, q = dentro && G.interni.porte?.[dentro], p = P.auto ? P.auto.pos : q ? { x: q.x + Math.sin(q.r) * 1.2, z: q.z + Math.cos(q.r) * 1.2 } : P.pos; if (dentro && !q) return false; /* chi e' in un negozio ricomincia davanti alla porta */
      const d = { quando: Date.now(), x: +p.x.toFixed(2), z: +p.z.toFixed(2), r: +(P.auto ? P.auto.r : P.r).toFixed(3), inAuto: !!P.auto, ospite: !!s.ospite, stato: { ...s, v: VERSIONE, salute: Math.max(30, Math.round(P.salute)), giubbotto: Math.round(P.giubbotto || 0), auto: autoDaSalvare(G) } }, k = JSON.stringify([d.x, d.z, s.soldi, s.missione, s.tappa]); if (salva) { salva = false; if (scriviDaSolo(G, d)) G.bus.di('notifica', { testo: 'Partita salvata', icona: 'salva', tempo: 3 }); } if (k === ultima) return true; ultima = k; return scrive(CHIAVE, d) || (d.stato.album = [], scrive(CHIAVE, d));
    }, aggiorna(dt) { if ((t -= dt) > 0) return; t = 5; S.ora(); } };
  document.addEventListener('visibilitychange', () => { if (document.hidden) S.ora(); });
  /* se in quel momento non si puo' (k.o., menu aperto) si salva appena si puo' */ G.bus.su('missioneFinita', () => { salva = true; S.ora(); }); G.bus.su('inizia', () => { salva = false; });
  // chi chiude la pagina di proposito non lascia istantanee: si riparte dal salvataggio, con «Continua»
  addEventListener('pagehide', e => { if (!e.persisted && !S.caduta) scorda(); }); G.ripresa = S; G.aggiungi(S); return S;
}
