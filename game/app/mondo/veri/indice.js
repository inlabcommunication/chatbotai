// Com'e' fatto davvero il paese: schede ricavate guardando le foto dell'utente (mai copiandone i pixel). Una zona per file; il formato e' spiegato in PROGETTO.md, "Schede del paese vero".
// Ogni file esporta { case: {numeroCasa: scheda}, suoli: [], oggetti: [], alberi: [], via: { oggetti: [], alberi: [] } }
import A from './zona-a.js'; import B from './zona-b.js'; import C from './zona-c.js'; import D from './zona-d.js'; import E from './zona-e.js'; import F from './zona-f.js'; import G from './zona-g.js'; import H from './zona-h.js'; import I from './zona-i.js'; import L from './zona-l.js';
const ZONE = { A, B, C, D, E, F, G, H, I, L };
export const VERI = new Map(), SUOLI = [], OGGETTI = [], ALBERI = [], VIA = { oggetti: [], alberi: [] };
for (const [z, Z] of Object.entries(ZONE)) { for (const k in Z.case || {}) VERI.set(+k, { zona: z, ...VERI.get(+k), ...Z.case[k] }); SUOLI.push(...(Z.suoli || [])); OGGETTI.push(...(Z.oggetti || [])); ALBERI.push(...(Z.alberi || [])); VIA.oggetti.push(...(Z.via?.oggetti || [])); VIA.alberi.push(...(Z.via?.alberi || [])); }
/** misure vere al posto di quelle della carta: si cambiano appena lette, cosi valgono per muri, urti e telecamera */
export function misura(u) { const V = VERI.get(u.id); if (!V) return u; for (const k of ['piani', 'pt', 'pi', 'par', 'stile', 'tetto', 'princ']) if (V[k] !== undefined) u[k] = V[k]; u.vera = V; return u; }
