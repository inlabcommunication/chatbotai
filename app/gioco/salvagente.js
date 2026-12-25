// Il salvagente: a ogni fotogramma controlla che la partita sia in uno stato buono (posizione, telecamera, strati, luce, veli) e, se no, rimette l'ultimo stato buono.
// Non tocca soldi, missioni e veicoli: sposta il protagonista solo se la sua posizione non esiste piu'.
import { Diario } from '../motore/diario.js';
const f = Number.isFinite, buono = v => f(v?.x) && f(v?.y) && f(v?.z);
export function creaSalvagente(G) {
  const S = G.salvagente = { interventi: 0, buio: 0 }, ultimo = { x: G.fuoco.x, y: null, z: G.fuoco.z, r: 0 }, R = G.renderer; let visti = 0, tVelo = 0, tOcchio = 5, neri = 0, pbo = null, attende = null; const P = () => G.giocatore;
  const nota = (tipo, t) => { S.interventi++; Diario.scrivi(tipo, t); };
  /** dopo i passi di gioco, prima della telecamera */
  S.posizione = () => {
    const p = P(), v = p.auto, sotto = (q, y) => !G.interni?.dentro && y < G.T.altezza(q.x, q.z) - 60;
    if (v && (!buono(v.pos) || sotto(v.pos, v.pos.y))) { nota('posizione', 'veicolo in un punto impossibile'); v.telaio?.metti?.(ultimo.x, ultimo.z, ultimo.r); if (!buono(v.pos)) { p.auto = null; v.occupante = null; G.scena.attach(p.persona.g); p.stato = 'piedi'; p.metti(ultimo.x, ultimo.z, ultimo.r); } return; }
    if (!v && (!buono(p.pos) || sotto(p.pos, p.pos.y))) { nota('posizione', 'giocatore in un punto impossibile'); if (p.stato !== 'ko') p.stato = 'piedi'; p.metti(ultimo.x, ultimo.z, f(ultimo.r) ? ultimo.r : 0, ultimo.y ?? undefined); G.camera.dietro(f(ultimo.r) ? ultimo.r : 0); return; }
    if (!f(p.r)) p.r = f(ultimo.r) ? ultimo.r : 0; const q = v ? v.pos : p.pos; if (p.aTerra || v) { ultimo.x = q.x; ultimo.z = q.z; ultimo.y = v ? null : q.y; ultimo.r = v ? v.r ?? p.r : p.r; }
  };
  /** dopo la telecamera: niente numeri rotti, strato giusto fra dentro e fuori */
  S.telecamera = () => {
    const V = G.camera, c = G.cam, q = c.quaternion; if (!buono(c.position) || !f(q.x + q.y + q.z + q.w) || !f(c.fov) || !f(c.aspect) || !(c.aspect > 0) || !f(V.yaw + V.pitch + V.distV + V.L)) { nota('telecamera', 'telecamera con numeri rotti: rimessa dietro al giocatore'); V.scena = null; V.p0 = null; V.lib = 0; V.scossa = 0; V.spalla = 0; V.fov = c.fov = 62; V.distV = V.L = 3; V.stacco.set(0, 0, 0); c.position.set(0, 0, 0); q.identity(); V.ridimensiona(); V.dietro(f(P().r) ? P().r : 0); try { V.aggiorna(.016); } catch { } }
    // le stanze e il paese stanno su due strati diversi: la telecamera disegna quello del posto in cui si trova DAVVERO, non quello del giocatore. Una scena cominciata per strada mentre si passava da una porta restava fuori a disegnare solo le stanze: tutto nero, per sempre
    const I = G.interni; if (I?.nellaZona && !I.occupato) { let qui = I.nellaZona(c.position); if (qui && !I.dentro) { nota('telecamera', 'inquadratura rimasta in una stanza chiusa: torna al giocatore'); V.guida(null); V.dietro(P().r || 0); try { V.aggiorna(.016); } catch { } qui = false; } const m = qui ? 2 : 1; if (c.layers.mask !== m) c.layers.mask = m; }
    if (!(R.toneMappingExposure > .02)) { nota('luce', 'esposizione a zero'); R.toneMappingExposure = G.cielo.esposizione > .02 ? G.cielo.esposizione : 1; }
  };
  /** un velo nero dimenticato da chi non ha finito il lavoro */ S.velo = perche => { nota('velo', perche); const p = P(); if (G.interni && !G.interni.occupato && !G.dormendo && p.bloccato && !G.dialoghi?.aperto && !G.missioni?.attiva) p.bloccato = false; };
  // --- l'occhio: ogni 4 secondi guarda 9 punti dell'immagine finita. La lettura passa da un deposito, cosi' la scheda video non si ferma ad aspettare
  const PUNTI = [[.5, .5], [.2, .2], [.8, .2], [.2, .8], [.8, .8], [.5, .15], [.5, .85], [.12, .5], [.88, .5], [.35, .1], [.65, .1], [.35, .3], [.65, .3]]; let terra = 0;
  S.occhio = dt => {
    /* si guarda solo se in questo fotogramma si e' disegnato davvero: altrimenti lo schermo da leggere e' vuoto e sembrerebbe nero */ const nuovo = G.disegnati !== visti; visti = G.disegnati; if (G.disegnaFoto || !nuovo) return; const gl = R.getContext(); if (gl.isContextLost()) return;
    if (attende && (attende.t -= dt) < 0) { const st = gl.clientWaitSync(attende.s, 0, 0); if (st !== gl.TIMEOUT_EXPIRED) { const b = new Uint8Array(PUNTI.length * 4); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, pbo); gl.getBufferSubData(gl.PIXEL_PACK_BUFFER, 0, b); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); gl.deleteSync(attende.s); attende = null; let m = 0, giu = 0; for (let i = 0; i < b.length; i += 4) { const l = Math.max(b[i], b[i + 1], b[i + 2]); m = Math.max(m, l); if (PUNTI[i / 4][1] < .5) giu = Math.max(giu, l); } S.luce = m; S.luceTerra = giu; if (m <= 2) S.nero(); else { neri = 0; if (giu <= 2 && m > 12 && !G.interni?.dentro) S.terraNera(); else terra = 0; } } else attende.t = .1; }
    if (attende || (tOcchio -= dt) > 0) return; tOcchio = neri || terra ? .7 : 4; const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight; if (!pbo) { pbo = gl.createBuffer(); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, pbo); gl.bufferData(gl.PIXEL_PACK_BUFFER, PUNTI.length * 4, gl.STREAM_READ); } else gl.bindBuffer(gl.PIXEL_PACK_BUFFER, pbo);
    R.setRenderTarget(null); PUNTI.forEach(([x, y], i) => gl.readPixels(w * x | 0, h * y | 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, i * 4)); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); attende = { s: gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0), t: .05 }; gl.flush();
  };
  /** l'immagine e' davvero tutta nera: un rimedio alla volta, dal piu' leggero */
  S.nero = () => { if (++neri < 2) return; S.buio++; if (neri === 2) { nota('nero', 'immagine tutta nera: spengo gli effetti per un po\' e rimetto luci e telecamera'); G.spegniEffetti?.(20); R.setRenderTarget(null); G.cielo.rinasci(); G.interni?.riaccendi?.(); } else if (neri === 4) { nota('nero', 'ancora tutta nera: rimetto la telecamera'); G.camera.guida(null); G.camera.dietro(P().r || 0); } else if (neri === 7) { nota('nero', 'ancora tutta nera: ricostruisco la grafica'); G.bus.di('grafica-nera', {}); } };
  /** terra e case nere sotto un cielo normale: manca la luce d'ambiente oppure i materiali non sono arrivati alla scheda video */
  S.terraNera = () => { if (++terra < 2) return; if (terra === 2) { nota('terra nera', 'cielo normale ma terra e case nere: rifaccio la luce'); G.cielo.rinasci(); } else if (terra === 4) { nota('terra nera', 'ancora nere: rimando i materiali alla scheda video'); G.citta.rifaiMateriali().catch(() => { }); } else if (terra === 7) { nota('terra nera', 'ancora nere: materiali piccoli'); G.citta.rifaiMateriali(true).catch(() => { }); } };
  S.dimentica = () => { pbo = null; attende = null; neri = 0; tOcchio = 4; };
  return S;
}
