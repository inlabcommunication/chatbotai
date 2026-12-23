// Lo smartphone: tutte le app. Il gioco gli passa un oggetto "g" con dati e azioni.
import { ABILITA, BISOGNI, GIORNI, EVENTI, AUTO_IN_VENDITA, LIBERE, livello, domande } from './vita.js';
import { CAPITOLI } from './storia.js';

const $ = (id) => document.getElementById(id);
const barra = (v) => `<span class="barretta"><i style="width:${Math.round(v)}%"></i></span>`;
const riga = (sx, dx = '') => `<div class="riga"><span>${sx}</span><span>${dx}</span></div>`;
const sicuro = (t) => String(t).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

export function telefono(g) {
  let azioni = [];
  const tasto = (testo, f, spento = false) => { azioni.push(f); return `<button data-a="${azioni.length - 1}"${spento ? ' disabled' : ''}>${testo}</button>`; };
  const storia = 'Disponibile nella modalità storia.';

  const APP = {
    mappa: ['🗺️', 'Mappa', () => `<canvas id="pianta" width="520" height="520"></canvas><p class="piccolo">Verde casa · giallo Mixò · rosa obiettivo · rosso tu</p>${g.ospite ? '' : tasto('Passaggio a casa (2 €)', () => g.taxi('sacramento'), g.stato.soldi < 2)}`],
    obiettivo: ['🎯', 'Missioni', () => (g.ospite ? storia : CAPITOLI.map((c, i) => riga(`${i + 1}. ${c.titolo}`, i < g.stato.missione ? '✓' : i === g.stato.missione ? 'in corso' : '🔒')).join(''))],
    nico: ['🙋', 'Chiedi a Nico', () => { const c = g.ospite ? null : CAPITOLI[g.stato.missione]; return domande(g.stato, c, c?.tappe[g.tappa], g.ospite).map(([d, r]) => `<details><summary>${d}</summary><p>${r}</p></details>`).join(''); }],
    messaggi: ['💬', 'Messaggi', () => (g.stato.messaggi.length ? g.stato.messaggi.slice().reverse().map((m) => `<div class="msg-t"><b>${sicuro(m.da)}</b><br>${sicuro(m.testo)}</div>`).join('') : 'Nessun messaggio.')],
    contatti: ['👥', 'Contatti', () => { const r = Object.entries(g.stato.relazioni); return r.length ? r.map(([n, v]) => riga(sicuro(n) + (v.numero ? ' 📞' : ''), `${barra(v.punti)} ${v.punti >= 60 ? 'Amico' : v.punti >= 25 ? 'Conoscente' : 'Appena visto'}`)).join('') : 'Avvicinati a qualcuno e premi AZIONE per conoscerlo.'; }],
    io: ['📊', 'Il mio stato', () => (g.ospite ? storia : '<b>Bisogni</b>' + Object.entries(BISOGNI).map(([k, n]) => riga(n, barra(g.stato[k]))).join('') + '<b>Abilità</b>' + Object.entries(ABILITA).map(([k, n]) => riga(n, `livello ${livello(g.stato, k)}/10`)).join(''))],
    foto: ['📷', 'Fotocamera', () => tasto('Scatta una foto qui', () => g.scatta()) + `<p><b>Album del paese (${g.stato.album.length}/${g.soggetti.length})</b></p>` + g.soggetti.map(([id, n]) => riga(n, g.stato.album.includes(id) ? '✓' : '—')).join('')],
    soldi: ['👛', 'Portafoglio', () => (g.ospite ? storia : `<p class="grande">${g.stato.soldi} €</p>` + riga('Oggetti nascosti trovati', `${g.stato.raccolti.length}/15`) + riga('Capitoli finiti', `${g.stato.missione}/10`) + '<p class="piccolo">Denaro finto, solo del gioco.</p>')],
    garage: ['🚗', 'Garage', () => (g.ospite ? storia : riga('Carburante', barra(g.stato.carburante)) + riga('Danni', barra(g.stato.danni))
      + tasto('Porta qui la mia auto (3 €)', () => g.recupera(), g.stato.soldi < 3)
      + tasto('Cambia colore alla mia auto (5 €)', () => g.vernicia(), g.stato.soldi < 5)
      + '<p><b>In vendita</b></p>' + AUTO_IN_VENDITA.map((a, i) => tasto(`${a.nome} · ${a.prezzo} €${g.stato.acquisti.includes(i) ? ' (tua)' : ''}`, () => g.compra(i), g.stato.acquisti.includes(i) || g.stato.soldi < a.prezzo)).join(''))],
    lavori: ['💼', 'Lavori', () => tasto('Consegna a domicilio (a tempo)', () => g.consegna()) + tasto('Sfida in auto: giro del paese', () => g.gara())
      + '<p><b>Attività aperte</b></p>' + (Object.entries(LIBERE).filter(([, a]) => g.ospite || g.stato.missione > a.dopo).map(([, a]) => riga(a.nome)).join('') || 'Finisci il primo capitolo.')],
    record: ['🏆', 'Record', () => { const r = Object.entries(g.stato.record); return '<p class="piccolo">Record di questo dispositivo, non online.</p>' + (r.length ? r.map(([k, v]) => riga(LIBERE[k]?.nome || k, k === 'gara' ? `${v} s` : `${v} vittorie`)).join('') : 'Ancora nessun record.'); }],
    eventi: ['📅', 'Eventi', () => `<p class="piccolo">Eventi inventati per il gioco. Oggi è ${GIORNI[g.stato.giorno % 7]}.</p>` + EVENTI.map((e, i) => riga(`<b>${GIORNI[i]}</b> ${e.nome}`, i === g.stato.giorno % 7 ? 'oggi' : '')).join('')],
  };

  let corrente = null;
  function disegna() {
    azioni = [];
    $('app').innerHTML = corrente ? `<h3>${APP[corrente][1]}</h3>${APP[corrente][2]()}` : `<h3>Ciao, ${sicuro(g.ospite ? 'visitatore' : g.stato.nome || 'amico')}</h3><div class="icone">${Object.entries(APP).map(([k, [i, n]]) => `<button data-app="${k}"><span>${i}</span>${n}</button>`).join('')}</div>`;
    if (corrente === 'mappa') g.pianta($('pianta'));
  }
  function apri() { corrente = null; $('telefono').hidden = false; disegna(); }
  function chiudi() { if ($('telefono').hidden) return; $('telefono').hidden = true; g.chiuso(); }
  $('app').onclick = (e) => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.app) { corrente = b.dataset.app; disegna(); return; }
    const f = azioni[b.dataset.a]; if (!f) return;
    if (f() !== 'resta') chiudi(); else disegna();
  };
  $('tel-home').onclick = () => { corrente = null; disegna(); };
  $('tel-chiudi').onclick = chiudi;
  return { apri, chiudi, aperto: () => !$('telefono').hidden };
}
