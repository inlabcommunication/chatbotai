// Chi manda avanti la storia: un capitolo alla volta, gioco libero sempre possibile, punti di controllo, telefonate, premi. La trama sta in capitoli.js.
import { CAPITOLI } from './capitoli.js'; import { Annullata, Fallita, Regia } from './regia.js'; import { creaSegnali } from './segnali.js'; import { leggi } from './salvataggio.js'; import { parla, scegli, testo, buio } from './aiuti.js'; import { inviti } from './inviti.js'; import { posto, puntoLibero, strada } from './luoghi.js';
export async function creaMissioni(G) {
  const s = () => G.stato, I = inviti(G), resti = []; let S = null, attesa = null, corre = 0, tResti = 0, inChiamata = false;
  const M = { G, CAPITOLI, segnali: creaSegnali(G), prova: null, attori: new Set(), passo: 0, titolo: '', obiettivo: '', fallita: false, attiva: false };
  Object.defineProperties(M, { capitolo: { get: () => S?.cap ?? s().missione ?? 0 }, regia: { get: () => S }, capitoli: { get: () => CAPITOLI.map((c, i) => ({ titolo: c.titolo, sotto: c.sotto, premio: c.premio, fatto: i < (s().missione || 0), attivo: S?.cap === i, aperto: i <= (s().missione || 0) })) } });
  M.occupato = () => !!(S && S.critico > 0) || inChiamata; M.vuoleAzione = () => !!I.ora;
  /** l'auto che la storia sta chiedendo, se e' a portata: fra due auto vicine si sale su quella giusta */
  M.autoVoluta = (p, R = 4.2) => { const v = S?.voluta; return v && !v.morta && v !== G.giocatore.auto && Math.hypot(v.pos.x - p.x, v.pos.z - p.z) < R ? v : null; };
  /** 'Antonio Bazzano' -> 'Antonio' se la storia lo tiene in strada adesso (allora dentro il locale non c'e') */
  M.fuori = n => { const a = S && [...S.attori.values()].find(a => a.nome === String(n).split(' ')[0]); return a ? a.nome : null; };
  M.scopo = (t, meta) => { M.obiettivo = t || ''; M.meta = meta || null; G.bus.di('obiettivo', t ? { testo: t, titolo: M.titolo, meta: meta ? { x: meta.x, z: meta.z, nome: meta.nome } : null } : { testo: null, meta: null }); };
  // ---------- telefono
  M.messaggio = (da, t) => { t = testo(G, t); if (G.telefono?.messaggio) G.telefono.messaggio({ da, testo: t }); else if (G.vita?.messaggio) { G.vita.messaggio(da, t); G.bus.di('notifica', { titolo: da, testo: t, icona: 'messaggio', tempo: 6 }); } };
  M.chiamata = async (da, righe) => { righe = righe.map(r => testo(G, r)); if (M.prova) { righe.forEach(r => M.prova.detto?.(r, da)); return; } inChiamata = true; try { const battute = righe.map(r => ({ chi: da, nome: da, testo: r })); if (G.telefono?.chiamata) await G.telefono.chiamata({ da, battute }); else { const P = G.giocatore, st = P.stato === 'piedi' && !P.v; if (st) P.persona.fai('telefona', { fade: .3, su: true, ciclo: true }); await parla(G, righe.map(r => ({ chi: null, nome: `${da} (telefono)`, testo: r })), { scena: false }); if (st) P.persona.smetti(.3, true); } } catch (e) { console.warn('chiamata', e.message); } finally { inChiamata = false; } };
  // ---------- colpi e presa: le persone della storia con cui si puo fare a botte
  const g = G.gente ||= {}, vB = g.bersaglio, vC = g.colpo, cerca = (P, R) => { let m = R, b = null; for (const a of M.attori) { if (!a.ostile || a.ko || a.auto) continue; const dx = a.pos.x - P.pos.x, dz = a.pos.z - P.pos.z, d = Math.hypot(dx, dz), an = Math.abs(Math.atan2(Math.sin(Math.atan2(dx, dz) - P.r), Math.cos(Math.atan2(dx, dz) - P.r))); const k = d + an * .35; if (d < R && (an < 1.6 || d < .8) && k < m + .6) { m = k; b = a; } } return b; };
  g.bersaglio = (P, R) => (P === G.giocatore && cerca(P, R || 2.6)) || vB?.(P, R) || null; g.colpo = (P, R = 1.15, o = {}) => { const b = P === G.giocatore && cerca(P, R + .35); if (b) { b.colpisci(o.danno || 12, P, o.forte); return b; } return vC?.(P, R, o) || null; };
  /** chi ha finito la sua parte se ne va a piedi e sparisce quando nessuno guarda */
  M.congeda = a => { if (a.morto) return; if (a.auto) { const v = a.auto; if (v === G.giocatore.auto) a.scendiSubito(); else if (a.come !== 'guida' && G.vede(v.pos.x, v.pos.z)) a.scendi(); } a.ostile = false; resti.push({ a, t: 0 }); }; M.lascia = v => { if (v.morta) return; v.missione = false; v.sirena = false; resti.push({ v, t: 0 }); };
  function sgombra(tutto) { const P = G.fuoco; for (let i = resti.length - 1; i >= 0; i--) { const { a, v } = resti[i], p = (a || v).pos, d = Math.hypot(p.x - P.x, p.z - P.z); if (v && (v.mia || v.morta)) { resti.splice(i, 1); continue; } if (v && (v === G.giocatore.auto || v.occupante)) continue; if (tutto || d > 130 || (a && d > 14 && !G.vede(p.x, p.z)) || (v && d > 60 && !G.vede(p.x, p.z))) { if (a) { M.attori.delete(a); a.via(); } else v.via(); resti.splice(i, 1); } } }
  /** l'auto della storia diventa del giocatore */
  M.regala = (R, id, v) => { R.auto_.delete(id); v.mia = true; v.prima = true; v.missione = false; v.toccata = true; G.bus.di('autoTua', { v }); };
  /** percorso della gara: dal distributore verso la campagna della Masseria, lungo il giusto */
  M.pista = () => { const a = posto(G, 'distributore'), b = posto(G, 'masseria'), p = G.rete.percorso(a, b, false) || []; let l = 0; const f = [[a.x, a.z]]; for (let i = 1; i < p.length; i++) { l += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); if (l > 2200) { f.push(p[i]); break; } } const z = f[1] || p.at(-1) || [b.x, b.z]; return [strada(G, 'distributore', 1.4), { x: z[0], z: z[1] }]; };
  // ---------- capitoli
  /** aspetta, col tempo del gioco, che ci sia calma (niente botte, attivita, k.o.) */
  const calma = t => new Promise(ok => { attesa = { t, ok }; }), libero = () => { const P = G.giocatore; return !P.ko && !P.bloccato && (P.stato === 'piedi' || P.stato === 'auto') && !P.guardia && !(G.forze?.livello > 0) && !G.attivita?.incorso && !G.interni?.dentro && !G.telefono?.aperto; };
  const premio = async (n, C, primo) => { const p = primo ? C.premio : Math.round(C.premio / 3); G.paga(p, C.titolo); G.vita?.xp?.(primo ? 100 : 25, C.titolo); G.bus.di('missione', { fase: 'riuscita', nome: C.titolo, premio: p }); G.suono?.suona?.('missione'); };
  async function gioca(n, tappa, giro) {
    const C = CAPITOLI[n], storia = n === (s().missione || 0), R = S = new Regia(M, n); M.titolo = C.titolo; M.attiva = true; let falliti = 0;
    try {
      G.bus.di('missione', { fase: 'inizio', nome: C.titolo, sotto: tappa ? 'Si riprende da dove eri' : C.sotto, capitolo: n + 1 });
      for (let i = tappa; i < C.tappe.length; i++) {
        M.passo = i; M.cadute = 0; if (storia) s().tappa = i; const P = G.giocatore, da = M.controllo = { x: G.fuoco.x, z: G.fuoco.z, r: P.r }; G.bus.di('missione', { fase: 'passo', passo: i });
        for (let fatto = false; !fatto;) try { await C.tappe[i](R); fatto = true; falliti = 0; } catch (e) {
          if (!(e instanceof Fallita)) throw e; M.cadute = ++falliti; M.scopo(null); R.critico = 1; G.bus.di('missione', { fase: 'fallita', nome: C.titolo, perche: e.message }); M.ultimaCaduta = e.message; M.fallita = true; R.pulisci(); await R.pausa(3.2); let t = 0; await R.finche(dt => { t += dt; if (P.ko && t > 10) P.rialza(); return !P.ko && (!P.bloccato || t > 10); }, { risolvi: () => P.rialza() });
          const k = await scegli(G, `${C.titolo}: ${e.message.toLowerCase()}.`, ['Riprova da qui', ...(falliti > 1 ? ['Salta questo pezzo'] : []), 'Lascia stare per ora']); M.fallita = false; if (R.chiusa || giro !== corre) return; if (k === (falliti > 1 ? 2 : 1)) { M.abbandona(); return; } if (falliti > 1 && k === 1) { R.pulisci(); fatto = true; falliti = 0; continue; }
          const luce = await buio(G, .4); if (P.auto) P.scendi(true); await R.finche(() => P.stato === 'piedi' || P.stato === 'posa'); R.sgombra(); R.pulisci(); const v = G.veicoli.respingi({ x: da.x, z: da.z }, .5, P.pos.y) ? 2.2 : 0; P.metti(da.x + v, da.z, da.r); P.salute = Math.max(P.salute, 60); G.forze?.azzera?.(); G.camera?.dietro?.(da.r); await luce();
        }
        R.pulisci();
      }
      M.scopo(null); R.chiudi(); S = null; M.attiva = false; await premio(n, C, storia); if (storia) { s().missione = n + 1; s().tappa = 0; G.bus.di('capitolo', { fatto: n }); if (n + 1 >= CAPITOLI.length) G.bus.di('notifica', { titolo: 'Fine della storia', testo: 'Il paese è tuo: lavoretti, gare e serate non finiscono mai.', icona: 'stella', tempo: 9 }); else prossimo(45); }
    } catch (e) { if (!(e instanceof Annullata)) { console.error('storia', C.titolo, M.passo, e); (M.guasti ||= []).push(`${n + 1}.${M.passo + 1}: ${e.message}`); } R.chiudi(); if (S === R) { S = null; M.attiva = false; M.scopo(null); if (!(e instanceof Annullata)) prossimo(60); } }
  }
  /** la prossima telefonata arriva fra un po', quando c'e' calma */
  async function prossimo(t = 40) { const n = s().missione || 0, C = CAPITOLI[n], giro = ++corre; if (!C) return; if (M.prova) t = .1; await calma(t); if (giro !== corre || S) return; const tappa = Math.min(s().tappa || 0, C.tappe.length - 1); if (!tappa) await telefona(n); if (giro !== corre || S) return; gioca(n, tappa, giro); }
  const telefona = async n => { const C = CAPITOLI[n]; if (!C.chiama) return; const R = new Regia(M, n), [da, f] = C.chiama, chi = da === 'amico' ? R.amico : da, righe = f(R); await M.chiamata(chi, righe); M.messaggio(chi, righe.at(-1)); };
  /** comincia subito il capitolo n (quello in corso, o uno gia fatto da rigiocare) */
  M.avvia = async (n = s().missione || 0) => { if (n > (s().missione || 0) || !CAPITOLI[n]) return false; if (S?.cap === n) return true; M.ferma(); const giro = ++corre, tappa = n === s().missione ? Math.min(s().tappa || 0, CAPITOLI[n].tappe.length - 1) : 0; if (!tappa) await telefona(n); if (giro === corre) gioca(n, tappa, giro); return true; };
  M.ferma = () => { corre++; attesa = null; if (S) { const R = S; S = null; R.chiudi(); } M.attiva = false; M.scopo(null); };
  /** lascia la missione: resta il gioco libero; si riprende dal telefono, dal menu o dalla prossima telefonata */
  M.abbandona = () => { M.ferma(); G.bus.di('missione', { fase: 'lasciata' }); G.bus.di('notifica', { titolo: 'Gioco libero', testo: 'Quando vuoi riprendere la storia, usa il telefono o il menu. Fra qualche minuto ti richiamano.', icona: 'telefono', tempo: 6 }); prossimo(300); };
  /** il giocatore telefona a qualcuno: se la storia ha qualcosa da dire torna {battute}, e dopo la telefonata si comincia */
  M.chiama = chi => { const n = s().missione || 0, C = CAPITOLI[n]; if (S) { if (chi === S.amico && M.obiettivo) return { battute: [{ chi, nome: chi, testo: `Ricordati: ${M.obiettivo[0].toLowerCase()}${M.obiettivo.slice(1)}. Ci sentiamo dopo!` }] }; return null; } if (!C || chi !== (s().ospite ? 'Vito' : 'Nico')) return null; const giro = ++corre, tappa = Math.min(s().tappa || 0, C.tappe.length - 1), righe = tappa || !C.chiama ? ['Eccoti! Riprendiamo da dove eravamo rimasti?'] : C.chiama[1](new Regia(M, n)); calma(2 + righe.reduce((a, r) => a + Math.max(1.8, r.length * .058), 0)).then(() => { if (giro === corre && !S) gioca(n, tappa, giro); }); return { battute: righe.map(r => ({ chi, nome: chi, testo: testo(G, r) })) }; };
  /** ricomincia dal punto di controllo */
  M.riprova = () => { if (!S) return M.avvia(); S.fallisci('Si riprova'); return true; };
  // ---------- inizio partita
  M.inizia = ({ modo } = {}) => { M.ferma(); const X = s(); X.ospite = modo === 'ospite'; if (modo === 'nuova' || modo === 'ospite') { X.missione = 0; X.tappa = 0; X.amica = null; X.memoria = {}; } else if (X.missione === undefined) Object.assign(X, leggi() || {}); X.missione ||= 0; X.tappa ||= 0; X.memoria ||= {}; X.look ||= {}; const giro = ++corre; if (!X.missione && !X.tappa) calma(M.prova ? .1 : 1).then(() => giro === corre && gioca(0, 0, giro)); else prossimo(X.tappa ? 4 : 25); };
  const su = [G.bus.su('inizia', d => M.inizia(d || {})), G.bus.su('ko', () => S && S.fallisci('Sei finit{o|a} a terra'.replace('{o|a}', testo(G, '{o|a}')))), G.bus.su('arrestato', () => S && S.fallisci('Ti hanno arrestat' + testo(G, '{o|a}')))];
  /** se salendo o scendendo da un'auto l'animazione viene interrotta, il giocatore resterebbe bloccato: dopo 9 secondi torna in piedi li accanto */
  let tFermo = 0; const sblocca = dt => { const P = G.giocatore; if (!/^(entra2?|ruba|esce)$/.test(P.stato)) { tFermo = 0; return; } if ((tFermo += dt) < 9) return; tFermo = 0; console.warn('sbloccato', P.stato, P.persona.azione?.nome, P.legato?.v?.danni); (M.sbloccati ||= []).push(P.stato); const v = P.legato?.v; if (v && v.occupante === P) v.occupante = null; P.legato = P.fila = P.scende = null; P.stato = 'piedi'; P.persona.smetti(.1); const q = puntoLibero(G, P.pos.x, P.pos.z) || P.pos; P.metti(q.x, q.z, P.r); };
  M.aggiorna = dt => {
    sblocca(dt);
    if (attesa && libero() && (attesa.t -= dt) <= 0) { const a = attesa; attesa = null; a.ok(); }
    if (S) { for (const a of S.attori.values()) M.attori.add(a); S.aggiorna(dt); } for (const r of resti) if (r.a) { r.t += dt; r.a.aggiorna(dt, false); if (r.t > 6 && r.a.stato === 'fermo' && !r.a.ko && !r.a.auto && !r.a.legato && r.via !== true) { r.via = true; const n = G.rete.nodi[Math.floor(r.t * 977 + resti.length * 31) % G.rete.nodi.length]; if (n && Math.hypot(n.x - r.a.pos.x, n.z - r.a.pos.z) < 900) r.a.vai({ x: n.x, z: n.z }, { passo: 1.5 }); } }
    M.segnali.aggiorna(dt); if ((tResti -= dt) < 0) { tResti = 1; sgombra(); }
  };
  M.via = () => { M.ferma(); sgombra(true); su.forEach(f => f()); M.segnali.via(); g.bersaglio = vB; g.colpo = vC; }; return M;
}
