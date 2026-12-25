// Schermata iniziale: nuova partita, continua, ospite, impostazioni, crediti.
import { carica, cancella, opzioni, scriviOpzioni } from './salvataggio.js';

const $ = (id) => document.getElementById(id);

export function schermata({ crea, continua, ospite, qualita }) {
  const mostra = (id) => { for (const p of document.querySelectorAll('.pannello')) p.hidden = p.id !== id; };
  let confermaCancella = false;

  function apri() {
    const s = carica();
    $('continua').disabled = !s;
    $('riassunto').textContent = s ? `${s.nome || 'Partita salvata'} · capitolo ${Math.min((s.missione || 0) + 1, 10)}/10 · ${s.soldi} € · ${(s.auto || []).length} auto a casa` : 'Nessuna partita salvata su questo dispositivo';
    confermaCancella = false;
    $('cancella').textContent = 'Cancella la partita salvata';
    mostra('p-inizio'); $('schermata').hidden = false; document.body.classList.add('in-menu');
  }
  const chiudi = () => { $('schermata').hidden = true; document.body.classList.remove('in-menu'); document.activeElement?.blur(); };

  $('crea').onclick = () => { chiudi(); crea(); };
  $('continua').onclick = () => { chiudi(); continua(); };
  $('ospite').onclick = () => { chiudi(); ospite(); };
  $('impostazioni').onclick = () => mostra('p-opzioni');
  $('crediti').onclick = () => mostra('p-crediti');
  for (const b of document.querySelectorAll('.indietro')) b.onclick = apri;

  $('cancella').onclick = () => {
    if (!confermaCancella) { confermaCancella = true; $('cancella').textContent = 'Tocca ancora per confermare'; return; }
    cancella(); apri();
  };
  const scelta = $('qualita'); scelta.value = opzioni().qualita;
  scelta.onchange = () => { scriviOpzioni({ qualita: scelta.value }); qualita(scelta.value); };
  qualita(scelta.value);
  return { apri };
}
