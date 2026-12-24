// La porta d'ingresso del gioco vero: schermata di caricamento, qualita' adatta al dispositivo, moduli, menu e giro dei fotogrammi.
import { BASE, progresso } from './motore/caricatore.js'; import { qualitaConsigliata, QUALITA, telefono } from './motore/renderer.js'; import { creaMondo } from './nucleo.js'; import { accendi } from './moduli.js'; import { opzioni } from './gioco/salvataggio.js'; import { annotaCaduta, cadute, ripresa, sorveglia } from './gioco/ripresa.js'; import { preparaDiagnosi, accendiDiagnosi } from './diagnosi.js';
const $ = s => document.querySelector(s), attesa = ms => new Promise(r => setTimeout(r, ms)), P = globalThis.__PACCHI, car = $('#carica'), barra = $('#carica .b i'), dove = $('#carica .q'), quanto = $('#carica .n'), testo = $('#carica .c');
BASE.url = new URL('risorse/', document.baseURI).href; if (P) QUALITA.alta.texture = 512; // il file unico non contiene le immagini grandi
// ---- schermata di caricamento: foto del paese che scorrono piano, consigli, barra che va solo avanti
const FOTO = ['interfaccia/carica-1.webp', 'interfaccia/carica-2.webp', 'interfaccia/carica-3.webp', 'interfaccia/carica-4.webp'], CONSIGLI = [
  'La partita si salva solo dormendo nella tua stanza alla Masseria Sacramento.', 'Vicino al MiXò è parcheggiata una Milwaukee Custom. È lì apposta: sali e parti.',
  'La Stoccarda Turbo e il Toro Furioso passano di rado. Se ne vedi una, non perderla di vista.', 'La Maggiolina rossa senza tetto è perfetta per andare alla gravina al tramonto.',
  'Pugni, furti e incidenti si vedono: più combini guai, più Carabinieri ti cercano. Sparisci dalla loro vista e si calmano.', 'Con R in auto cambi stazione radio. Con C cambi inquadratura.',
  'I negozi del paese sono quelli veri, al loro indirizzo: entra e mettiti alla prova.', 'Piante, muretti, pali e case sono solidi. Ai settanta all’ora fanno male.', 'Tieni d’occhio fame ed energia: un caffè aiuta, una cena aiuta di più.'];
let fatto = 0, giroF, giroC;
(function vestiCarica() {
  const fs = $('#carica .fs'), l = FOTO.map(f => { const d = document.createElement('div'); d.className = 'f'; fs.append(d); return { d, f }; }); let n = Math.floor(Math.random() * l.length), c = Math.floor(Math.random() * CONSIGLI.length);
  const mostra = () => { const q = l[n % l.length], i = new Image(); i.onload = () => { q.d.style.backgroundImage = `url(${i.src})`; for (const x of l) x.d.classList.toggle('si', x === q); }; i.src = P?.[q.f] ? 'data:image/webp;base64,' + P[q.f] : BASE.url + q.f; n++; }, dillo = () => { testo.style.opacity = 0; setTimeout(() => { testo.textContent = CONSIGLI[c++ % CONSIGLI.length]; testo.style.opacity = 1; }, 350); };
  mostra(); giroF = setInterval(mostra, 7500); testo.textContent = CONSIGLI[c++ % CONSIGLI.length]; giroC = setInterval(dillo, 6500);
})();
const porta = (v, t) => { fatto = Math.max(fatto, Math.min(1, v)); barra.style.transform = `scaleX(${fatto})`; quanto.textContent = Math.round(fatto * 100) + '%'; if (t) dove.textContent = t; };
const male = (t, cosa = 'Riprova') => { car.className = 'male'; car.style.display = ''; const e = $('#carica .e'); e.textContent = t; const b = document.createElement('button'); b.textContent = cosa; b.onclick = () => location.reload(); e.append(document.createElement('br'), b); b.focus(); };
/** quanto pesa ogni parte dell'attesa sulla barra */
const PEZZI = { 'Scarico il paese': [.02, .34], 'Costruisco il paese': [.34, .5], 'Preparo la zona': [.5, .82] };
progresso.ascolta.push(p => { if (fatto < .34) porta(.02 + .32 * p.fatti / Math.max(p.chiesti, 34)); });
export async function avvia() {
  const tela = $('#tela'), o = opzioni(), giu = cadute(), leggero = giu.n > 0 && (telefono() || giu.serie > 1); let q = QUALITA[o.qualita] ? o.qualita : qualitaConsigliata(); /* se la grafica e' gia' caduta si riparte piu' leggeri */ if (giu.n > 0 && q === 'alta') q = 'media'; if (giu.n > 1 && leggero) q = 'bassa'; const rip = ripresa(); if (rip?.caduta) dove.textContent = 'Riprendo da dove eri'; if (!tela.getContext || !document.createElement('canvas').getContext('webgl2')) return male('Questo browser non riesce a disegnare il gioco in 3D. Aggiornalo, oppure apri il gioco con Chrome, Edge, Firefox o Safari recente.');
  let G; const di = (t, k) => { const z = PEZZI[t]; if (z) porta(z[0] + (z[1] - z[0]) * (k ?? 0), t); };
  let fermo = false; preparaDiagnosi(tela);
  // la grafica puo' cadere (memoria del telefono, gioco lasciato in secondo piano): si ricarica da soli e si riprende da dove si era, un gradino piu' leggeri
  tela.addEventListener('webglcontextlost', e => {
    e.preventDefault(); if (fermo) return; fermo = true; clearInterval(giroF); clearInterval(giroC); if (G?.ripresa) G.ripresa.caduta = true; const c = annotaCaduta(), aMano = 'La grafica si è fermata. Tocca Riprendi: la partita riparte da dove eri.'; if (c.serie > 3) return male('Questo dispositivo fa fatica a tenere aperto il gioco. Chiudi le altre app e riprova: la partita riparte da dove eri.', 'Riprendi');
    car.className = ''; car.style.display = ''; car.classList.remove('via'); dove.textContent = 'La grafica si è fermata: riprendo da dove eri'; barra.style.transform = 'scaleX(0)'; quanto.textContent = ''; const via = () => { location.reload(); setTimeout(() => male(aMano, 'Riprendi'), 6000); }; if (document.hidden) document.addEventListener('visibilitychange', () => setTimeout(via, 300), { once: true }); else setTimeout(via, 900);
  });
  try { G = await creaMondo({ tela, ui: $('#ui'), q, leggero, avviso: di }); await accendi(G, null, (n, k) => porta(.82 + .16 * k, 'Sveglio il paese')); } catch (e) { console.error('avvio', e); if (fermo) return; return male(navigator.onLine === false ? 'Sembra che tu sia senza connessione. Controlla la rete e riprova.' : 'Qualcosa non si è caricato bene.'); }
  sorveglia(G); try { accendiDiagnosi(G); } catch (e) { console.error('diagnosi', e); }
  G.menu?.mostra?.('inizio'); let prima = performance.now(), quadri = 0;
  const giro = t => { if (fermo) return; requestAnimationFrame(giro); if (!G.tocca(t, prima)) return; const ms = t - prima; prima = t; if (document.hidden || ms <= 0) return; G.passo(Math.min(ms / 1000, .1)); G.disegna(); if (++quadri > 30) G.misura(ms); };
  // il primo disegno prepara gli effetti grafici: resta nascosto dietro la schermata di caricamento
  G.passo(1 / 60); try { await G.renderer.compileAsync?.(G.scena, G.cam); } catch { } G.disegna(); porta(1, 'Pronto'); await attesa(60); requestAnimationFrame(t => { prima = t; giro(t); }); await attesa(250); car.classList.add('via'); clearInterval(giroF); clearInterval(giroC); setTimeout(() => { if (!car.classList.contains('male')) car.style.display = 'none'; }, 1000); globalThis.GIOCO_PRONTO = true; if (rip?.caduta) G.menu?.riprendi?.(rip); return G;
}
avvia();
