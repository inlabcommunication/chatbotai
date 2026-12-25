// Il guardrail: dalla rotonda della statale giu' verso la Masseria Sacramento e lungo le strade li' attorno (visto dal titolare). Segue il bordo vero dell'asfalto e lascia aperti incroci, strade bianche, passaggi pedonali e ingressi delle case.
import { sgombro } from './veri/indice.js';
const ROTONDA = [188, 1851], NATURA = new Set(['natura', 'orto', 'prato', 'campo']), PASSO = 4, VARCO = 168; // ogni VARCO metri c'e' un'apertura: chi finisce dall'altra parte rientra
const vicinoRotonda = (A, R) => [A.p[0], A.p.at(-1)].some(([x, z]) => Math.hypot(x - ROTONDA[0], z - ROTONDA[1]) < R);
/** le strade col guardrail: la statale dal ponte fino oltre il bivio della Masseria, e quelle che partono dalla rotonda */
export const colGuardrail = A => !A.ponte && A.l > 9 && (A.k === 'statale' ? vicinoRotonda(A, 350) : ['principale', 'campagna', 'via'].includes(A.k) && vicinoRotonda(A, 130));
/** mette i pezzi: metti(nome,x,z,r,opzioni) */
export function guardrail(T, rete, metti) {
  const o = {}, bianche = rete.bianche || []; let n = 0; const messi = [], doppio = (x, z, i) => messi.some(q => q[2] !== i && Math.abs(q[0] - x) < 2.6 && Math.abs(q[1] - z) < 2.6);
  const daSegmento = (x, z, p, max) => { for (let i = 1; i < p.length; i++) { const [ax, az] = p[i - 1], dx = p[i][0] - ax, dz = p[i][1] - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1))); if (Math.hypot(ax + dx * t - x, az + dz * t - z) < max) return true; } return false; };
  const buono = (x, z, A) => !sgombro('guardrail', x, z) && Math.hypot(x - ROTONDA[0], z - ROTONDA[1]) > 46 /* non nell'aiuola in mezzo */ && NATURA.has(T.tipo(x, z)) && !rete.archi.some(B => B !== A && Math.abs(B.p[0][0] - x) < B.l + 9 && Math.abs(B.p[0][1] - z) < B.l + 9 && daSegmento(x, z, B.p, B.c / 2 + .45)) && !bianche.some(p => daSegmento(x, z, p, 5)) && !rete.zebre.some(q => Math.hypot((q[0] + q[2]) / 2 - x, (q[1] + q[3]) / 2 - z) < q[5] / 2 + 2);
  for (const A of rete.archi) { if (!colGuardrail(A)) continue; const N = Math.max(2, Math.round(A.l / PASSO));
    for (const l of [1, -1]) {
      // quanto sta fuori l'asfalto vero dal bordo della carta, punto per punto; poi si liscia, cosi' la fila non fa scalini
      const fuori = []; for (let i = 0; i <= N; i++) { rete.lungo(A, A.l * i / N, o); let e = null; for (let m = .55; m < 4.2; m += .3) { const w = A.c / 2 + m, x = o.x - o.dz * w * l, z = o.z + o.dx * w * l; if (NATURA.has(T.tipo(x, z)) && NATURA.has(T.tipo(x + o.dz * .4 * l, z - o.dx * .4 * l))) { e = m; break; } } fuori.push(e); }
      const alto = fuori.map((e, i) => e === null ? null : Math.max(e, fuori[i - 1] ?? 0, fuori[i + 1] ?? 0)), liscio = alto.map((e, i) => { if (e === null) return null; const v = [alto[i - 1], e, alto[i + 1]].filter(q => q != null); return Math.max(e - .25, v.reduce((a, b) => a + b, 0) / v.length); });
      const P = liscio.map((e, i) => { if (e === null) return null; rete.lungo(A, A.l * i / N, o); const w = A.c / 2 + e, x = o.x - o.dz * w * l, z = o.z + o.dx * w * l; return buono(x, z, A) ? [x, T.suolo(x, z), z, o.dz * l, -o.dx * l] : null; });
      let fila = []; const chiudi = () => { if (fila.length > 2) for (const q of fila) { metti('guardrail', ...q); messi.push([q[0], q[1], A.i * l]); n++; } fila = []; }; // le file di uno o due pezzi non si mettono
      for (let i = 1; i <= N; i++) { const a = P[i - 1], b = P[i]; if (!a || !b || A.l > VARCO && (i * PASSO + (l > 0 ? 0 : VARCO / 2)) % VARCO < PASSO * 2) { chiudi(); continue; } const x = (a[0] + b[0]) / 2, z = (a[2] + b[2]) / 2; if (!NATURA.has(T.tipo(x, z)) || doppio(x, z, A.i * l)) { chiudi(); continue; }
        let dx = b[0] - a[0], dz = b[2] - a[2]; const L = Math.hypot(dx, dz); if (L < 2 || L > 6.5) { chiudi(); continue; } let nx = -dz / L, nz = dx / L, dy = b[1] - a[1]; if (nx * a[3] + nz * a[4] < 0) { nx = -nx; nz = -nz; } const r = Math.atan2(nx, nz), verso = dx * Math.cos(r) - dz * Math.sin(r); // la faccia guarda la strada
        fila.push([x, z, r, { y: (a[1] + b[1]) / 2, sx: Math.hypot(L, dy) / 4, pend: Math.atan2(verso < 0 ? -dy : dy, L), vero: 1 }]); }
      chiudi();
    } }
  return n;
}
