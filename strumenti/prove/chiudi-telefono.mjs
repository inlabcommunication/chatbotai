// La X del telefono: si vede, non copre niente, si tocca in ogni schermata e rimette in gioco (in piedi, sdraiato, PC). node strumenti/prove/chiudi-telefono.mjs piedi|sdraiato|pc [foto]
import { apri, servi } from '../browser.mjs';
const [, , come = 'piedi', foto] = process.argv, [w, h, tel] = { piedi: [390, 844, true], sdraiato: [844, 390, true], pc: [1366, 768, false] }[come], s = await servi('dist/sito'), b = await apri({ w, h, telefono: tel }), P = b.pagina; P.setDefaultTimeout(80000);
let male = 0; const si = (ok, t, d) => { male += !ok; console.log(ok ? '  ok ' : '  NO ', come, t, JSON.stringify(d ?? '')); };
await P.goto(s.url, { waitUntil: 'commit' }); await P.waitForFunction(() => window.GIOCO_PRONTO); await P.evaluate(() => [...document.querySelectorAll('button')].find(k => /ospite/.test(k.textContent)).click()); await P.waitForFunction(() => !G.menu.ora && !document.querySelector('.caric'));
/** aspetta che il telefono abbia finito di salire: su un computer lento ci mette di piu' */ const fermo = () => P.waitForFunction(() => { const t = document.querySelector('.tel'); return t.classList.contains('su') && !t.getAnimations().length && getComputedStyle(t).transform === 'none'; });
for (const a of [null, 'mappa', 'missioni', 'messaggi', 'opzioni', 'nico']) {
  const aperto = await P.evaluate(a => G.telefono.apri(a), a); await fermo();
  const x = await P.evaluate(() => { const e = document.querySelector('.tel .chiu'), r = e.getBoundingClientRect(), su = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2); const sotto = [...document.querySelectorAll('.tel .tit b,.tel .app button,.tel .grande-ora')].filter(q => { const g = document.createRange(); g.selectNodeContents(q); const k = g.getBoundingClientRect(); return k.right > r.left && k.left < r.right && k.bottom > r.top && k.top < r.bottom; }).map(q => q.textContent); return { x: r.x + r.width / 2, y: r.y + r.height / 2, lato: Math.round(r.width), libera: e.contains(su), dentro: r.right <= innerWidth && r.top >= 0, sotto }; });
  if (foto && (!a || a === 'mappa')) await P.screenshot({ path: `${foto}-${come}-${a || 'inizio'}.jpg`, quality: 85, type: 'jpeg' });
  si(aperto && x.libera && x.dentro && x.lato >= 44 && !x.sotto.length, 'X visibile in ' + (a || 'inizio'), x); if (tel) await P.touchscreen.tap(x.x, x.y); else await P.mouse.click(x.x, x.y); await P.waitForTimeout(200);
  si(await P.evaluate(() => !G.telefono.aperto && !G.interfaccia?.bloccato?.()), 'si torna a giocare');
}
console.log(b.errori.length ? b.errori.join('\n') : 'nessun errore', male ? male + ' COSE NON VANNO' : 'TUTTO BENE'); process.exit(male || b.errori.length ? 1 : 0);
