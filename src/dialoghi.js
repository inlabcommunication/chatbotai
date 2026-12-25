// Scene di dialogo: un riquadro in basso, si va avanti con un tocco.
const $ = (id) => document.getElementById(id);

export const APERTURA = (nome) => [
  `Ehi, ciao! Tu devi essere quello appena arrivato in paese. Piacere, sono Nico!`,
  `Mi occupo di comunicazione e aiuto le attività del paese a gestire i loro social. Quindi, chi meglio di me può farti conoscere un po' di gente?`,
  `${nome}, giusto? Mi hanno detto che cerchi lavoro. Vai da Antonio al Mixò: è il punto giallo sulla mappa. Digli che ti mando io.`,
];

let righe = [], n = 0, allaFine = null, ultima = true;
function mostra() {
  $('battuta').textContent = righe[n];
  $('avanti').textContent = n < righe.length - 1 || !ultima ? 'Avanti ▸' : 'Andiamo! ▸';
}
function chiudi() {
  $('dialogo').hidden = true; document.body.classList.remove('in-dialogo');
  const f = allaFine; allaFine = null; f?.();
}
export function avanti() {
  if ($('dialogo').hidden) return;
  if (++n < righe.length) mostra(); else chiudi();
}
export function parla(chi, battute, fine, chiusura = true) {
  righe = battute; n = 0; allaFine = fine; ultima = chiusura;
  $('chi').textContent = chi; $('dialogo').hidden = false; document.body.classList.add('in-dialogo'); mostra();
}
$('avanti').onclick = avanti;
$('salta-dialogo').onclick = chiudi;
