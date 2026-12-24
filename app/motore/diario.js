// Il diario dei guasti: gli ultimi errori restano nel browser, cosi' si possono leggere anche dopo uno schermo nero o un ricaricamento.
// Niente dati personali: nessun nome, nessun indirizzo, niente partita. Non parte mai niente verso internet: si scarica solo a mano dalla diagnosi.
const CHIAVE = 'palagianello-diario', MASSIMO = 60, nato = performance.now();
const pulito = t => String(t ?? '').replace(/(https?|file|blob|data):[^\s)'"]+/g, m => (m.match(/[\w.-]+\.(js|json|webp|mp3|woff2)(:\d+)*/) || ['(indirizzo)'])[0]).replace(/[\w.+-]+@[\w-]+\.[\w.]+/g, '(posta)').slice(0, 400);
let righe = []; try { const l = JSON.parse(localStorage.getItem(CHIAVE) || '[]'); if (Array.isArray(l)) righe = l.slice(-MASSIMO); } catch { }
let tSalva = 0; const salva = () => { if (tSalva) return; tSalva = setTimeout(() => { tSalva = 0; subito(); }, 400); }, subito = () => { try { localStorage.setItem(CHIAVE, JSON.stringify(righe)); } catch { } };
export const tempi = []; // [parte, inizio ms, durata ms] dell'avvio
export const Diario = {
  get righe() { return righe; }, get ultimo() { return righe.at(-1) || null; }, subito,
  /** tipo: errore, grafica, velo, posizione, telecamera, effetti, avvio. Lo stesso guasto di fila si conta, non si ripete */
  scrivi(tipo, testo, altro) { const t = pulito(testo), u = righe.at(-1); if (u && u.tipo === tipo && u.testo === t) { u.volte = (u.volte || 1) + 1; u.quando = new Date().toISOString(); } else { righe.push({ quando: new Date().toISOString(), dopo: Math.round((performance.now() - nato) / 1000), tipo, testo: t, ...(altro ? { altro } : {}) }); if (righe.length > MASSIMO) righe.splice(0, righe.length - MASSIMO); } salva(); },
  svuota() { righe = []; subito(); },
  /** quanto dura una parte dell'avvio */ async tempo(nome, f) { const t = performance.now(); try { return await f(); } finally { tempi.push([nome, Math.round(t), Math.round(performance.now() - t)]); } }
};
addEventListener('error', e => { if (e.message) Diario.scrivi('errore', e.message + (e.filename ? ` (${e.filename}:${e.lineno}:${e.colno})` : '')); });
addEventListener('unhandledrejection', e => { const n = e.reason?.name; if (n === 'Annullata') return; Diario.scrivi('errore', 'promessa: ' + (e.reason?.message || e.reason)); });
globalThis.TEMPI = () => tempi.map(([parte, da, ms]) => ({ parte, da, ms }));
