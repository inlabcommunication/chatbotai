// Prova: un'auto guidata da sola percorre strade vere del paese; misura blocchi, urti, salti e sprofondi.
import * as THREE from 'three'; import { BASE, progresso } from './motore/caricatore.js'; import { creaMondo } from './nucleo.js'; import { pilota } from './attori/telaio.js';
BASE.url = '/risorse/'; const attesa = ms => new Promise(r => setTimeout(r, ms));
window.guida = async o => {
  const t = document.createElement('canvas'); document.body.append(t); const G = await creaMondo({ tela: t, q: 'bassa', x: o.da[0], z: o.da[1], r: 0, foto: true, opz: { effetti: false }, stato: { ora: 12, giorno: 1 } });
  const v0 = G.rete.vicina(o.da[0], o.da[1], 4), v1 = G.rete.vicina(o.a[0], o.a[1], 12), L = G.rete.percorso({ x: v0.x, z: v0.z }, { x: v1.x, z: v1.z }, true), linea = []; const P = Array.isArray(L) ? L : L.p; let lung = 0;
  for (let i = 1; i < P.length; i++) { const [ax, az] = P[i - 1], [bx, bz] = P[i], l = Math.hypot(bx - ax, bz - az); lung += l; const n = Math.max(1, Math.round(l / 6)), nx = -(bz - az) / (l || 1), nz = (bx - ax) / (l || 1), A = G.rete.vicina((ax + bx) / 2, (az + bz) / 2, 1)?.arco, e = !A ? .5 : A.ow ? 0 : Math.max(0, Math.min(A.so ? .75 : 1.1, A.c / 2 - 2.35)); for (let k = 0; k < n; k++) linea.push([ax + (bx - ax) * k / n + nx * e, az + (bz - az) * k / n + nz * e]); } linea.push(P.at(-1));
  const [a, b] = linea, r = Math.atan2(b[0] - a[0], b[1] - a[1]), v = G.veicoli.crea(o.auto || 'maggiolina', a[0], a[1], r, { mia: true }); G.giocatore.metti(a[0] + 3, a[1], r); for (let i = 0; i < 20; i++) { G.passo(1 / 30); await attesa(0); } G.giocatore.sali(v); for (let i = 0; i < 260 && G.giocatore.stato !== 'auto'; i++) { G.passo(1 / 30); if (i % 10 === 0) await attesa(0); }
  const T = v.telaio, st = {}, urti = []; G.bus.su('urtoAuto', e => { if (e.v === v && e.dv > 1) urti.push([+T.pos.x.toFixed(0), +T.pos.z.toFixed(0), +e.dv.toFixed(1), e.con?.tipo || e.con?.k || typeof e.con]); }); let tempo = 0, fermo = 0, blocchi = [], sotto = 0, sopra = 0, vmax = 0, fine = false, t0 = performance.now(), ms = 0, passi = 0;
  while (tempo < (o.max || 400) && performance.now() - t0 < 85000) {
    let c = 0; const i = st.i || 0; for (let k = 2; k <= 6; k += 2) { const q0 = linea[Math.min(i, linea.length - 1)], q1 = linea[Math.min(i + k, linea.length - 1)], q2 = linea[Math.min(i + 2 * k, linea.length - 1)], a1 = Math.atan2(q1[0] - q0[0], q1[1] - q0[1]), a2 = Math.atan2(q2[0] - q1[0], q2[1] - q1[1]); c = Math.max(c, Math.abs(Math.atan2(Math.sin(a2 - a1), Math.cos(a2 - a1)))); }
    const vv = c > .9 ? 4 : c > .5 ? 6 : c > .25 ? 9 : 15; const m0 = performance.now(); fine = passo(G, T, linea, st, vv); ms += performance.now() - m0; passi++; tempo += 1 / 30; vmax = Math.max(vmax, T.v);
    const h = G.T.altezza(T.pos.x, T.pos.z, T.pos.y + 1); const d = T.pos.y - h; sotto = Math.min(sotto, d); sopra = Math.max(sopra, d); if (d < -2) { blocchi.push(['SPROFONDA', T.pos.x | 0, T.pos.z | 0, +d.toFixed(1)]); break; }
    if (Math.abs(T.v) < .4) { fermo += 1 / 30; if (fermo > 4) { blocchi.push(['fermo', +T.pos.x.toFixed(0), +T.pos.z.toFixed(0), 'quota ' + T.pos.y.toFixed(1), 'punto ' + st.i]); st.i = Math.min(linea.length - 1, (st.i || 0) + 5); const q = linea[st.i], q2 = linea[Math.min(st.i + 1, linea.length - 1)]; T.metti(q[0], q[1], Math.atan2(q2[0] - q[0], q2[1] - q[1])); fermo = 0; if (blocchi.length > 12) break; } } else fermo = 0;
    if (fine) break; if (passi % 12 === 0) await attesa(0);
  }
  return { lung: Math.round(lung), tempo: Math.round(tempo), arrivato: fine, pos: [T.pos.x | 0, T.pos.z | 0], vmax: +vmax.toFixed(1), blocchi, urti: urti.slice(0, 20), nUrti: urti.length, sotto: +sotto.toFixed(2), sopra: +sopra.toFixed(2), ms: +(ms / passi).toFixed(2), errori: progresso.errori };
};
function passo(G, T, linea, st, vv) { let f = false; G.giocatore.autopilota = () => { f = pilota(T, linea, st, vv); }; G.passo(1 / 30); return f; }
window.pronto = true;
