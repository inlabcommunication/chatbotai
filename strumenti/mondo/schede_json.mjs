// Le schede del paese vero (app/mondo/veri/) in JSON, per gli strumenti in Python. Uso: node strumenti/mondo/schede_json.mjs  -> stampa {case, suoli, recinti, oggetti, alberi, via, locali}
import { TOLTE, VERI, NUOVE, SUOLI, RECINTI, OGGETTI, ALBERI, VIA } from '../../app/mondo/veri/indice.js'; import { LOCALI } from '../../app/mondo/locali.js';
process.stdout.write(JSON.stringify({ tolte: [...TOLTE], case: Object.fromEntries(VERI), nuove: NUOVE, suoli: SUOLI, recinti: RECINTI, oggetti: OGGETTI, alberi: ALBERI, via: VIA, locali: LOCALI }));
