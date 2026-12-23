// Schermata iniziale: nuova partita, continua, ospite, impostazioni, crediti.
import { carica, cancella, opzioni, scriviOpzioni } from './salvataggio.js';

const $ = (id) => document.getElementById(id);

export function schermata({ nuova, continua, ospite, qualita }) {
  const mostra = (id) => { for (const p of document.querySelectorAll('.pannello')) p.hidden = p.id !== id; };
  let confermaNuova = false, confermaCancella = false;

  function apri() {
    const s = carica();
    $('continua').disabled = !s;
    $('riassunto').textContent = s ? `${s.nome || 'Partita salvata'} · missione ${Math.min((s.missione || 0) + 1, 10)}/10 · ${s.soldi} € · ${(s.auto || []).length} auto a casa` : 'Nessuna partita salvata su questo dispositivo';
    confermaNuova = confermaCancella = false;
    $('inizia').textContent = 'Inizia la storia'; $('cancella').textContent = 'Cancella la partita salvata';
    mostra('p-inizio'); $('schermata').hidden = false; document.body.classList.add('in-menu');
  }
  const chiudi = () => { $('schermata').hidden = true; document.body.classList.remove('in-menu'); document.activeElement?.blur(); };

  $('crea').onclick = () => mostra('p-crea');
  $('continua').onclick = () => { chiudi(); continua(); };
  $('ospite').onclick = () => { chiudi(); ospite(); };
  $('impostazioni').onclick = () => mostra('p-opzioni');
  $('crediti').onclick = () => mostra('p-crediti');
  for (const b of document.querySelectorAll('.indietro')) b.onclick = apri;

  $('inizia').onclick = () => {
    const nome = $('nome').value.trim().slice(0, 16);
    if (!nome) { $('nome').focus(); return; }
    if (carica() && !confermaNuova) { confermaNuova = true; $('inizia').textContent = 'Tocca ancora: cancella la partita salvata'; return; }
    chiudi(); nuova(nome, document.querySelector('input[name=felpa]:checked').value);
  };
  $('cancella').onclick = () => {
    if (!confermaCancella) { confermaCancella = true; $('cancella').textContent = 'Tocca ancora per confermare'; return; }
    cancella(); apri();
  };
  const scelta = $('qualita'); scelta.value = opzioni().qualita;
  scelta.onchange = () => { scriviOpzioni({ qualita: scelta.value }); qualita(scelta.value); };
  qualita(scelta.value);
  return { apri };
}
