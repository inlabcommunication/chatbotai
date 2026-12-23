// Dove finiscono i salvataggi. Oggi: solo su questo dispositivo (localStorage).
// L'account online (es. Supabase) non è ancora attivo: quando lo sarà, si sostituisce questo file.
const CHIAVE = 'palagianello', OPZIONI = 'palagianello-opzioni';
const leggi = (k) => { try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch { return null; } };
const scriviChiave = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch { return false; } };

export const carica = () => leggi(CHIAVE);
export const scrivi = (stato) => scriviChiave(CHIAVE, { ...stato, ultimo: Date.now() });
export const cancella = () => { try { localStorage.removeItem(CHIAVE); } catch {} };
export const opzioni = () => leggi(OPZIONI) || { qualita: 'alta' };
export const scriviOpzioni = (o) => scriviChiave(OPZIONI, o);
