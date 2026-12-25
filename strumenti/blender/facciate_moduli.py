# Modella i moduli delle facciate e scrive /opt/lavoro/facciate/facciate.glb + meta.json
#   strumenti/blender.sh strumenti/blender/facciate_moduli.py [solo nomi...]
# Ogni modulo e' una funzione in fondo al file, chiamata due volte: f=1 da vicino, f=0 versione _medio.
# Origine: centro in basso del foro, sul piano del muro; +z fuori, -z dentro. Metri.
import sys, math, json, struct, random, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
CASA = '/opt/lavoro/facciate/'; SOLO = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
# ---- colori (lineari) che i vertici moltiplicano sulle immagini
NERO = (.075, .078, .08); GHISA = (.10, .11, .105); ZINCO = (.62, .64, .66); ALLU = (.95, .96, .98); OTTONE = (1., .62, .22); BIANCO = (1, 1, .97); INTON = (.98, .94, .85); LEGNO = (1, 1, 1); LEGNO_B = (.95, .93, .88); PIET = (1, 1, 1); BUIO = (.03, .03, .03); RAME = (.42, .255, .185); MARMO = (1.12, 1.18, 1.3)
# ---- regioni delle immagini (punti: x, y, larghezza, altezza) e metri coperti in larghezza
REG = {'neutro': (0, 0, 256, 256, .7), 'legno': (256, 0, 256, 512, .45), 'cotto': (0, 256, 256, 256, .6), 'tela': (512, 0, 256, 256, .8), 'griglia': (768, 0, 256, 256, .5), 'solare': (512, 256, 256, 256, 1), 'contatore': (768, 256, 256, 256, .3), 'geranio': (0, 512, 256, 256, .5), 'cascata': (256, 512, 256, 288, .5), 'palma': (512, 512, 256, 320, .9), 'cespo': (768, 512, 256, 320, .9)}
VET = {'chiuse': (0, 0, 384, 512), 'aperte': (384, 0, 384, 512), 'mezze': (768, 0, 256, 512), 'bottega': (0, 512, 640, 512), 'bottega_porta': (640, 512, 256, 512), 'lume': (896, 512, 128, 128), 'scuro': (896, 640, 128, 384), 'moda': (0, 1024, 640, 512), 'atrio': (640, 1024, 384, 512), 'moderna': (0, 1536, 640, 512), 'bar': (640, 1536, 384, 512)}
ALTO = 2048  # altezza dell'immagine dei vetri
MATS = ['persiane', 'pietra', 'ferro', 'vetro', 'misto', 'scritta']
class Mod:
    def __init__(m, nome, f): m.nome = nome; m.f = f; m.fac = []; m.T = Matrix.Identity(4); m.r = random.Random(nome); m.info = {}
    # ---- base: aggiunge facce con normali lisce entro "liscio" gradi
    def agg(m, mat, V, F, uv, col=(1, 1, 1), liscio=50, ao=True, N=None):
        """uv: elenco di uv per faccia-angolo oppure funzione(p, n, idx)->(u,v)"""
        V = [m.T @ Vector(p) for p in V]; fn = []; ok = []
        for f in F:
            n = Vector((0, 0, 0)); a = V[f[0]]
            for i in range(1, len(f) - 1): n += (V[f[i]] - a).cross(V[f[i + 1]] - a)
            if n.length > 1e-9: fn.append(n); ok.append(f)
        per = {}
        for k, f in enumerate(ok):
            for i in f: per.setdefault(tuple(round(c, 5) for c in V[i]), []).append(k)
        cl = math.cos(math.radians(liscio)); j = 0
        for k, f in enumerate(ok):
            nu = fn[k].normalized(); ang = []
            for q, i in enumerate(f):
                if N: n = (m.T.to_3x3() @ Vector(N[i])).normalized()
                else:
                    n = Vector((0, 0, 0))
                    for w in per[tuple(round(c, 5) for c in V[i])]:
                        if fn[w].normalized().dot(nu) > cl: n += fn[w]
                    n.normalize()
                ang.append((V[i], n, uv[f[q]] if isinstance(uv, list) else uv(i, nu, V[i]), col[i] if isinstance(col, list) else col))
            for i in range(1, len(f) - 1): m.fac.append((mat, (ang[0], ang[i], ang[i + 1]), ao))
    # ---- coordinate immagine: "vena" = direzione lungo cui corre la vena del legno
    def uv(m, mat, V, reg=None, vena='y'):
        P = [Vector(p) for p in V]; mn = [min(p[a] for p in P) for a in range(3)]; mx = [max(p[a] for p in P) for a in range(3)]; dx, dy = m.r.random(), m.r.random(); Rinv = m.T.to_3x3().inverted(); d = [mx[a] - mn[a] for a in range(3)]; am = 'xyz'.index(vena)
        def piano(n):
            n = Rinv @ n; a = max(range(3), key=lambda i: abs(n[i])); return [i for i in range(3) if i != a]
        def fun(i, n, p):
            ax = piano(n); b = am if am in ax else ax[1]; a = ax[0] if ax[1] == b else ax[1]; q = P[i]; s = (q[a] - mn[a]); t = (q[b] - mn[b])
            if mat == 'persiane':
                if reg == 'stecche': return (.51 + .23 * min(1, s / max(d[a], 1e-6)), -t / 1.6)
                if reg == 'tela': return (.76 + .23 * s / max(d[a], .7), dy - t / 1.6)
                if reg == 'liscio': k = min(1, .075 / max(d[a] / 1.6, 1e-6)); return (.235 + dx * max(0, .075 - d[a] / 1.6) + s / 1.6 * k, dy - t / 1.6)  # alluminio verniciato: striscia senza scrostature
                k = min(1, .46 / max(d[a] / 1.6, 1e-6)); return (.015 + (dx * (.46 - d[a] / 1.6 * k) if d[a] / 1.6 < .46 else 0) + s / 1.6 * k, dy - t / 1.6)
            if mat == 'pietra': return (dx + s / 1.4, dy - t / 1.4)
            if mat == 'ferro': return (dx + s / .5, dy - t / .5)
            x, y, w, h, mt = REG[reg or 'neutro']; e = 4; w -= 2 * e; h -= 2 * e; pm = w / mt; ka = min(pm, w / max(d[a], 1e-6)); kb = min(pm, h / max(d[b], 1e-6)); return ((x + e + dx * (w - d[a] * ka) + s * ka) / 1024, (y + e + h - dy * (h - d[b] * kb) - t * kb) / 1024)
        return fun
    def tono(m, col, v=.05): k = 1 + m.r.uniform(-v, v); return tuple(c * k for c in col)
    # ---- pezzi
    def box(m, x0, x1, y0, y1, z0, z1, mat='pietra', col=(1, 1, 1), b=0, via='z-', reg=None, vena='y', liscio=50):
        """scatola smussata; via = facce da non fare, es. 'z- y-'"""
        if not m.f: b = 0
        via = via.split(); L = [(x0, x1), (y0, y1), (z0, z1)]; ass = 'xyz'; no = {(ass.index(q[0]), 0 if q[1] == '-' else 1) for q in via}; V = []; ix = {}
        for c in [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]:
            for a in range(3):
                p = []
                for q in range(3):
                    s = b if q != a and (q, c[q]) not in no and (a, c[a]) not in no else 0; p.append(L[q][c[q]] + (s if c[q] == 0 else -s))
                ix[(c, a)] = len(V); V.append(p)
        F = []; cen = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
        def fa(idx):
            P = [Vector(V[i]) for i in idx]; n = sum(((P[i] - P[0]).cross(P[(i + 1) % len(P)] - P[0]) for i in range(1, len(P))), Vector((0, 0, 0)))
            if n.length > 1e-10: F.append(tuple(idx) if n.dot(sum(P, Vector((0, 0, 0))) / len(P) - cen) > 0 else tuple(reversed(idx)))
        for a in range(3):
            o = [q for q in range(3) if q != a]
            for s in (0, 1):
                if (a, s) in no: continue
                cs = []
                for u, w in ((0, 0), (1, 0), (1, 1), (0, 1)): c = [0, 0, 0]; c[a] = s; c[o[0]] = u; c[o[1]] = w; cs.append(ix[(tuple(c), a)])
                fa(cs)
        if b:
            for a in range(3):  # spigoli lungo l'asse a
                o = [q for q in range(3) if q != a]
                for u in (0, 1):
                    for w in (0, 1):
                        if (o[0], u) in no or (o[1], w) in no: continue
                        c0 = [0, 0, 0]; c0[o[0]] = u; c0[o[1]] = w; c1 = list(c0); c1[a] = 1; c0, c1 = tuple(c0), tuple(c1); fa([ix[(c0, o[0])], ix[(c1, o[0])], ix[(c1, o[1])], ix[(c0, o[1])]])
            for c in [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]:
                if not any((q, c[q]) in no for q in range(3)): fa([ix[(c, 0)], ix[(c, 1)], ix[(c, 2)]])
        m.agg(mat, V, F, m.uv(mat, V, reg, vena), col, liscio)
    def quad(m, P, mat='pietra', col=(1, 1, 1), reg=None, vena='y', uv=None, ao=True, N=None):
        m.agg(mat, P, [tuple(range(len(P)))], uv or m.uv(mat, P, reg, vena), col, 50, ao, N)
    def piano(m, x0, x1, y0, y1, z, mat='pietra', col=(1, 1, 1), reg=None, vena='y'): m.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, col, reg, vena)
    def vetro(m, x0, x1, y0, y1, z, reg, u=(0, 1), v=(0, 1), stile=1):
        """lastra di vetro: u,v = parte del quadro (v dal basso). Normali appena storte: riflessi vivi"""
        X, Y, W, H = VET[reg]; U = lambda s, t: ((X + 3 + s * (W - 6)) / 1024, (Y + 3 + (1 - t) * (H - 6)) / ALTO); k = lambda: m.r.uniform(-.012, .012); a, b = k(), k()
        m.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], 'vetro', (1, 1, 1), uv=[U(u[0], v[0]), U(u[1], v[0]), U(u[1], v[1]), U(u[0], v[1])], N=[(a - .008, b - .006, 1), (a + .008, b - .006, 1), (a + .008, b + .006, 1), (a - .008, b + .006, 1)])
    def giro(m, path, prof, mat='pietra', col=(1, 1, 1), chiuso=False, piano='xy', reg=None, unito=False, liscio=50, y=0, onda=0):
        """profilo (fuori, avanti) passato lungo un percorso con gli angoli a 45 gradi. piano 'xy': cornici attorno a un foro (percorso: su a sinistra, giu a destra), 'xz': modanature orizzontali e solette (percorso visto dall'alto, profilo dal basso in su)"""
        n = len(path); P = [Vector(p) for p in path]; seg = n if chiuso else n - 1; NN = []
        for i in range(n):
            d = []
            if chiuso or i > 0: d.append((P[i] - P[i - 1]).normalized())
            if chiuso or i < n - 1: d.append((P[(i + 1) % n] - P[i]).normalized())
            q = [Vector((-e.y, e.x)) for e in d]; w = sum(q, Vector((0, 0))); w.normalize(); NN.append(w / max(.3, w.dot(q[0])))
        def pt(i, j): o, z = prof[j]; a = P[i] + NN[i] * o; return (a.x, a.y, z) if piano == 'xy' else (a.x, y + z, a.y)
        lp = [0]
        for j in range(1, len(prof)): lp.append(lp[-1] + math.hypot(prof[j][0] - prof[j - 1][0], prof[j][1] - prof[j - 1][1]))
        ls = [0]
        for i in range(seg): ls.append(ls[-1] + (P[(i + 1) % n] - P[i]).length)
        J = len(prof); V = []; F = []; UV = []; off = [(m.r.random(), m.r.random()) for _ in range(seg)]
        cc = []; tn = [m.tono((1, 1, 1), .045 if mat == 'pietra' else .02) for _ in range(seg)]
        for i in range(seg):
            base = len(V); a = off[0 if unito else i]; l0 = ls[i] if unito else 0; l1 = l0 + ls[i + 1] - ls[i]
            for e, l in ((i, l0), ((i + 1) % n, l1)):
                for j in range(J):
                    V.append(pt(e, j)); s = lp[j]; W = lp[-1]; o = prof[j][0]; ll = l + (0 if unito else (-o if l == l0 else o))
                    if mat == 'persiane' and reg == 'liscio': k = min(1, .075 / max(W / 1.6, 1e-6)); UV.append((.235 + a[0] * max(0, .075 - W / 1.6) + s / 1.6 * k, a[1] - ll / 1.6))
                    elif mat == 'persiane': k = min(1, .46 / max(W / 1.6, 1e-6)); UV.append((.015 + a[0] * max(0, .46 - W / 1.6) + s / 1.6 * k, a[1] - ll / 1.6))
                    elif mat == 'pietra': UV.append((a[0] + s / 1.4, a[1] - ll / 1.4))
                    elif mat == 'ferro': UV.append((a[0] + s / .5, a[1] - ll / .5))
                    else:
                        x, yy, w, h, mt = REG[reg or 'neutro']; w -= 8; h -= 8; pm = w / mt; tot = ls[-1] if unito else l1; kb = min(pm, h / (tot + .3))
                        if onda and mat == 'misto': q = ll % (2 * onda); q = min(q, 2 * onda - q); UV.append(((x + 4 + a[0] * max(0, w - W * pm) + s * min(pm, w / W)) / 1024, (yy + 4 + h - q * h / onda) / 1024))
                        else: ka = min(pm, w / W); UV.append(((x + 4 + a[0] * (w - W * ka) + s * ka) / 1024, (yy + 4 + h - min(h, max(0, (ll + .1) * kb))) / 1024))
                    cc.append(tuple(c * t for c, t in zip(col, tn[0 if unito else i])))
            F += [(base + j, base + J + j, base + J + j + 1, base + j + 1) for j in range(J - 1)]
        m.agg(mat, V, F, UV, cc, liscio)
    def lastra(m, path, o, y, mat='pietra', col=(1, 1, 1), su=True, reg=None):
        """tappo orizzontale di un giro 'xz' aperto (o = sporgenza)"""
        P = [Vector(p) for p in path]; Q = []
        for i in range(len(P)):
            d = [(P[i] - P[i - 1]).normalized()] if i else []; d += [(P[i + 1] - P[i]).normalized()] if i < len(P) - 1 else []; q = [Vector((-e.y, e.x)) for e in d]; w = sum(q, Vector((0, 0))).normalized(); a = P[i] + w / max(.3, w.dot(q[0])) * o; Q.append((a.x, y, a.y))
        Q = Q if su else Q[::-1]; n = (Vector(Q[1]) - Vector(Q[0])).cross(Vector(Q[2]) - Vector(Q[0]))
        if (n.y > 0) != su: Q = Q[::-1]
        m.quad(Q, mat, col, reg, 'z')
    def tubo(m, P, r, lati=4, mat='ferro', col=NERO, chiuso=False, liscio=130, reg=None, tappi=False, giro_=None, schiaccia=1, med=None):
        """barra o tubo lungo i punti P; med = numero di lati nella versione media (0 = sparisce)"""
        if not m.f:
            if med == 0: return
            lati = med or 3; 
            if len(P) > 3 and not chiuso: P = [P[0], P[len(P) // 2], P[-1]] if len(P) < 9 else P[::3] + ([P[-1]] if (len(P) - 1) % 3 else [])
        P = [Vector(p) for p in P]; n = len(P); V = []; F = []; UV = []; t0 = ((P[1] - P[0]).normalized()); u = t0.cross(Vector((0, 0, 1)) if abs(t0.z) < .8 else Vector((1, 0, 0))).normalized(); l = 0; ou, ov = m.r.random(), m.r.random(); g0 = math.pi / lati if giro_ is None else giro_; R = r if isinstance(r, (list, tuple)) else [r] * n
        S = n + 1 if chiuso else n
        for k in range(S):
            i = k % n; a = P[i - 1] if (i or chiuso) else P[0]; b = P[(i + 1) % n] if (i < n - 1 or chiuso) else P[i]; t = (b - a).normalized(); u = (u - t * u.dot(t)).normalized(); w = t.cross(u); l += (P[i] - P[i - 1]).length if k else 0
            for j in range(lati + 1): a = g0 + 2 * math.pi * j / lati; V.append(tuple(P[i] + (u * math.cos(a) * schiaccia + w * math.sin(a)) * R[i])); UV.append((ou + j / lati * .15, ov + l / .5))
        L = lati + 1; F = [(k * L + j, k * L + j + 1, (k + 1) * L + j + 1, (k + 1) * L + j) for k in range(S - 1) for j in range(lati)]
        if tappi and m.f: F += [tuple(range(lati))[::-1], tuple((S - 1) * L + j for j in range(lati))]
        m.agg(mat, V, F, UV if mat == 'ferro' else m.uv(mat, V, reg), col, liscio)
    def tornio(m, prof, c, lati=12, mat='pietra', col=(1, 1, 1), reg=None, liscio=45, sch=(1, 1), da=0, fino=1):
        """solido di rotazione; profilo (raggio, altezza) dal basso in su"""
        if not m.f: lati = max(5, lati // 2); prof = prof if len(prof) < 5 else [prof[0]] + (prof[2:-1:2] if len(prof) < 9 else prof[2:-1:3]) + [prof[-1]]
        V = []; UV = []; ll = 0; pr = m.r.random(); q = 1024
        for j, (r, y) in enumerate(prof):
            ll += math.hypot(r - prof[j - 1][0], y - prof[j - 1][1]) if j else 0
            for i in range(lati + 1):
                a = (da + i / lati * fino) * 2 * math.pi; V.append((c[0] + r * math.sin(a) * sch[0], c[1] + y, c[2] + r * math.cos(a) * sch[1])); g = i / lati * max(p[0] for p in prof) * 6.28
                if mat == 'misto': x, yy, w, h, mt = REG[reg or 'neutro']; tot = sum(math.hypot(prof[k][0] - prof[k - 1][0], prof[k][1] - prof[k - 1][1]) for k in range(1, len(prof))); g = i / lati * 2; g = 2 - g if g > 1 else g; UV.append(((x + 4 + g * (w - 8)) / 1024, (yy + 4 + (h - 8) * (1 - ll / max(tot, mt))) / 1024))
                elif mat == 'vetro': x, yy, w, h = VET[reg]; UV.append(((x + 6 + (w - 12) * (i / lati)) / 1024, (yy + 6 + (h - 12) * (1 - j / (len(prof) - 1))) / ALTO))
                else: s = {'pietra': 1.4, 'ferro': .5, 'persiane': 1.6}[mat]; UV.append((pr + g / s, pr - ll / s) if mat != 'persiane' else (.02 + .4 * i / lati, pr - ll / s))
        L = lati + 1; m.agg(mat, V, [(j * L + i, j * L + i + 1, (j + 1) * L + i + 1, (j + 1) * L + i) for j in range(len(prof) - 1) for i in range(lati)], UV, col, liscio)
    def estrudi(m, poli, x0, x1, mat='pietra', col=(1, 1, 1), reg=None, liscio=40, tappi=True):
        """profilo laterale (z, y) tirato lungo x: mensole, gradini, spalle"""
        A = sum(poli[i - 1][0] * poli[i][1] - poli[i][0] * poli[i - 1][1] for i in range(len(poli))); poli = poli if A > 0 else poli[::-1]; n = len(poli); V = [(x0, y, z) for z, y in poli] + [(x1, y, z) for z, y in poli]
        F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; F = [f[::-1] for f in F]
        a = Vector(V[F[0][0]]); m.agg(mat, V, F, m.uv(mat, V, reg), col, liscio)
        if tappi:
            t = tessellate_polygon([[Vector((z, y, 0)) for z, y in poli]]); G = []
            for q in t:
                p = [Vector(V[i]) for i in q]; s = (p[1] - p[0]).cross(p[2] - p[0]).x; q = tuple(q); G.append(q if s < 0 else q[::-1]); G.append(tuple(i + n for i in (q if s > 0 else q[::-1])))
            m.agg(mat, V, G, m.uv(mat, V, reg), col, liscio)
    def carta(m, x, y, z, w, h, reg, rot=0, incl=0, col=(1, 1, 1), giu=False, doppia=False):
        """foglia di fogliame (immagine con ritaglio): base in basso al centro, o attaccata in alto se giu"""
        X, Y, W, H, _ = REG[reg]; T = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, 'Y') @ Matrix.Rotation(math.radians(incl), 4, 'X'); y0, y1 = (-h, 0) if giu else (0, h); P = [T @ Vector(p) for p in ((-w / 2, y0, 0), (w / 2, y0, 0), (w / 2, y1, 0), (-w / 2, y1, 0))]; U = [((X + 2 + a * (W - 4)) / 1024, (Y + 2 + b * (H - 4)) / 1024) for a, b in ((0, 1), (1, 1), (1, 0), (0, 0))]
        nn = [(T.to_3x3() @ Vector((s * .5, .55 if not giu else .25, 1))) for s in (-1, 1, 1, -1)]; bc = [tuple(c * k for c in col) for k in ((.55, .55, 1, 1) if not giu else (1, 1, .8, .8))]
        m.agg('misto', P, [(0, 1, 2, 3)], U, bc, 50, False, nn)
        if doppia: m.agg('misto', P, [(3, 2, 1, 0)], U, bc, 50, False, nn)
    def scritta(m, x0, x1, y0, y1, z): m.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], 'scritta', (1, 1, 1), uv=[(0, 1), (1, 1), (1, 0), (0, 0)])
# ================= pezzi composti
ret = lambda x0, x1, y0, y1: [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
def su(W, H, y0=0): return [(-W / 2, y0), (-W / 2, H), (W / 2, H), (W / 2, y0)]
def cornice(m, W, H, L=.13, sp=.035, fondo=.17, tipo='liscia', y0=0, mat='pietra', col=PIET, reg=None):
    if not m.f: pr = [(0, -fondo), (0, sp), (L, sp), (L, 0)]
    elif tipo == 'liscia': pr = [(0, -fondo), (0, sp - .012), (.012, sp), (L - .012, sp), (L, sp - .012), (L, 0)]
    else: pr = [(0, -fondo), (0, sp - .012), (.012, sp), (L * .55, sp), (L * .62, sp + .018), (L - .012, sp + .022), (L, sp + .01), (L, 0)]
    m.giro(su(W, H, y0), pr, mat, col, reg=reg)
def davanzale(m, W, larg=.17, sporge=.10, alto=.055, col=PIET, fondo=.15, dente=True):
    X = W / 2 + larg; m.box(-X, X, -alto, .004, 0, sporge, 'pietra', col, .012, 'z-', vena='x'); m.piano_o(-W / 2, W / 2, .004, -fondo, 0)
    if m.f and dente: m.box(-X + .04, X - .04, -alto - .035, -alto, 0, .045, 'pietra', col, .01, 'z- y+', vena='x')
def piano_o(m, x0, x1, y, z0, z1, mat='pietra', col=PIET, reg=None): m.quad([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], mat, col, reg, 'x')
Mod.piano_o = piano_o
def cappello(m, W, y, sporge=.13, alto=.11, col=PIET):
    """cornicetta modanata sopra il foro"""
    X = W / 2; p = [(-X, 0), (-X, .035), (X, .035), (X, 0)]; pr = [(0, 0), (.012, .012), (.02, .04), (.05, .062), (sporge - .035, .072), (sporge - .035, alto - .008), (sporge - .043, alto)] if m.f else [(0, 0), (sporge - .035, .065), (sporge - .035, alto)]
    m.giro(p, pr, 'pietra', col, piano='xz', y=y); m.lastra(p, pr[-1][0], y + alto, 'pietra', col)
def anta_vetro(m, x0, x1, y0, y1, z, quadro, u, mat, col, reg, trav=(), pann=0, st=.055, v=(0, 1), sm=.008):
    """anta di finestra: telaio smussato, vetri, traverse, specchiatura in basso (pann = altezza)"""
    yv = y0 + pann; X0, X1, Y0, Y1 = x0 + st, x1 - st, yv + st, y1 - st
    pr = [(0, z - .012), (0, z + .02), (sm, z + .028), (st - .006, z + .028), (st, z + .02), (st, z - .01)] if m.f else [(0, z + .024), (st, z + .024)]
    m.giro(ret(X0, X1, Y0, Y1), pr, mat, col, True, reg=reg); m.vetro(X0, X1, Y0, Y1, z - .01, quadro, u, v)
    for t in trav:
        y = Y0 + (Y1 - Y0) * t; m.box(X0, X1, y - .014, y + .014, z - .01, z + .018, mat, col, .005, 'z- x- x+', reg, 'x') if m.f else m.piano(X0, X1, y - .014, y + .014, z + .012, mat, col, reg, 'x')
    if pann: specchio(m, x0 + st, x1 - st, y0 + st * 1.4, yv, z + .028, mat, col, reg, st, y0, x0, x1)
def specchio(m, x0, x1, y0, y1, z, mat, col, reg, st, yb, xa, xb):
    """riquadro bugnato con montanti e traversa bassa attorno"""
    m.piano(xa, x0, yb, y1, z, mat, col, reg); m.piano(x1, xb, yb, y1, z, mat, col, reg); m.piano(x0, x1, yb, y0, z, mat, col, reg, 'x'); bugna(m, x0, x1, y0, y1, z, mat, col, reg)
def bugna(m, x0, x1, y0, y1, z, mat, col, reg=None, k=1.):
    if not m.f: m.piano(x0, x1, y0, y1, z - .012 * k, mat, tuple(c * .82 for c in col), reg); return
    b = min(.075 * k, (x1 - x0) * .3, (y1 - y0) * .3); m.piano(x0 + b, x1 - b, y0 + b, y1 - b, z - .002, mat, col, reg)
    m.giro(ret(x0 + b, x1 - b, y0 + b, y1 - b), [(0, z - .002), (b * .62, z - .017 * k), (b * .72, z - .019 * k), (b, z + .003)], mat, col, True, reg=reg, liscio=25)
def anta_piena(m, x0, x1, y0, y1, z, righe, mat, col, reg=None, st=.09, tr=.09):
    """battente di legno a specchiature; righe = frazioni di altezza dei riquadri (dal basso)"""
    m.piano(x0, x0 + st, y0, y1, z, mat, col, reg); m.piano(x1 - st, x1, y0, y1, z, mat, col, reg); tot = (y1 - y0) - tr * (len(righe) + 1); y = y0
    for i, r in enumerate(righe + [0]):
        m.piano(x0 + st, x1 - st, y, y + tr, z, mat, m.tono(col, .03), reg, 'x'); y += tr
        if r: h = tot * r / sum(righe); bugna(m, x0 + st, x1 - st, y, y + h, z, mat, col, reg, 1.15); y += h
def telaio(m, W, H, z, mat, col, reg, sp=.045, soglia=True):
    a = sp if soglia else 0; m.giro(ret(-W / 2 + sp, W / 2 - sp, a, H - sp) if soglia else su(W - 2 * sp, H - sp), [(0, z - .01), (0, z + .022), (sp + .004, z + .022)] if m.f else [(0, z + .022), (sp + .004, z + .022)], mat, col, soglia, reg=reg)
def maniglia(m, x, y, z, col=OTTONE):
    if m.f: m.box(x - .011, x + .011, y - .05, y + .05, z, z + .008, 'ferro', col, 0, 'z-'); m.tubo([(x, y, z + .005), (x, y, z + .04), (x + .012, y - .01, z + .047), (x + .012, y - .10, z + .047)], .0075, 4, col=col, tappi=True)
def pomello(m, x, y, z, r=.035, col=OTTONE):
    if m.f:
        T = m.T.copy(); m.T = T @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, 'X'); m.tornio([(r * 1.2, 0), (r * 1.15, .006), (r * .4, .012), (r * .4, .03), (r * .85, .037), (r, .055), (r * .75, .074), (0, .08)], (0, 0, 0), 9, 'ferro', col, liscio=60); m.T = T
def infisso(m, W, H, z=-.15, ante=2, quadro='chiuse', trav=(), pann=0, colore='bruno', st=.052):
    mat, reg, col = ('misto', 'legno', LEGNO) if colore == 'bruno' else ('persiane', 'liscio', (1, 1, 1)) if colore == 'tinta' else ('misto', 'neutro', LEGNO_B if colore == 'bianco' else (.55, .56, .57)); sp = .045; telaio(m, W, H, z - .03, mat, col, reg, sp, soglia=not pann)
    a = W / 2 - sp + .008; y0 = sp - .008 if not pann else .012; y1 = H - sp + .008
    for i in range(ante):
        x0 = -a + 2 * a * i / ante + (.0015 if i else 0); x1 = -a + 2 * a * (i + 1) / ante - (.0015 if i < ante - 1 else 0); anta_vetro(m, x0, x1, y0, y1, z, quadro, (i / ante, (i + 1) / ante), mat, col, reg, trav, pann, st)
    if ante == 2 and m.f: m.box(-.02, .02, y0 + .004, y1 - .004, z + .027, z + .037, mat, col, .005, 'z- y- y+', reg); maniglia(m, .0, (y0 + y1) * .5 - .1, z + .037)
    m.quad([(-W / 2, 0, z - .032), (W / 2, 0, z - .032), (W / 2, H, z - .032), (-W / 2, H, z - .032)], 'misto', BUIO) if m.f else None
def anta_persiana(m, w, h, dritta=True, passo=.05, col=(1, 1, 1), alt=None, med=.42):
    """persiana: cerniera in x=0, larga verso +x, faccia esterna a +z, dietro a z=0"""
    st = .058; t = .034; rl = .075; alt = alt or (.46 if h > 1.8 else None); zone = [(rl, h * alt - rl / 2), (h * alt + rl / 2, h - rl)] if alt else [(rl, h - rl)]
    if not m.f:
        m.piano(0, w, 0, h, t * .7, 'persiane', col); [m.piano(st, w - st, a, b, t * .7 + .002, 'persiane', col, 'stecche') for a, b in zone]; m.quad([(0, 0, 0), (0, 0, t * .7), (0, h, t * .7), (0, h, 0)], 'persiane', col); m.quad([(w, 0, t * .7), (w, 0, 0), (w, h, 0), (w, h, t * .7)], 'persiane', col); return
    m.box(0, st, 0, h, 0, t, 'persiane', col, .004, 'z- y- y+'); m.box(w - st, w, 0, h, 0, t, 'persiane', col, .004, 'z- y- y+')
    rr = [(0, rl), (h - rl, h)] + ([(h * alt - rl / 2, h * alt + rl / 2)] if alt else [])
    for a, b in rr: m.piano(st, w - st, a, b, t - .002, 'persiane', col, None, 'x')
    m.piano_o(0, w, h, 0, t, 'persiane', col); m.piano(st, w - st, rl, h - rl, .002, 'persiane', (.16, .16, .16))
    V = []; F = []; UV = []; cc = []
    for a, b in zone:
        n = round((b - a) / passo); p = (b - a) / n
        for i in range(n):
            y = a + i * p; s = -1 if not dritta else 1; k = len(V); q = [(y + p * 1.12, .006), (y + .012, t - .005), (y + .002, t - .009)] if dritta else [(y - .1 * p, .006), (y + p * .86, t - .005), (y + p * .74, t - .011)]
            for (yy, z) in q: V += [(st, yy, z), (w - st, yy, z)]
            u = m.r.random() * .1; v = m.r.random(); tn = 1 + m.r.uniform(-.06, .05); UV += [(.02 + u, v), (.02 + u, v + w / 1.6), (.05 + u, v), (.05 + u, v + w / 1.6), (.058 + u, v), (.058 + u, v + w / 1.6)]; bas = (.34, .34, 1.02, 1.02, .8, .8) if dritta else (.62, .62, 1.0, 1.0, .6, .6); cc += [tuple(c * z * tn for c in col) for z in bas]
            F += [(k, k + 2, k + 3, k + 1)[::1], (k + 2, k + 4, k + 5, k + 3)] if dritta else [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4)][:1]
    m.agg('persiane', V, F, UV, cc, 30, False)
    for y in ((.2, h - .2) if h < 1.8 else (.25, h * .5, h - .25)): m.tubo([(-.004, y - .045, t * .5), (-.004, y + .045, t * .5)], .009, 5, col=NERO); m.box(0, .07, y - .012, y + .012, t, t + .004, 'ferro', NERO, 0, 'z-')
def persiane(m, W, H, modo, z=.04, y0=.0, ang=(175, 172)):
    w = W / 2 - .004; T = m.T.copy()
    for s in (-1, 1):
        if modo == 'chiuse': m.T = T @ Matrix.Translation((s * W / 2 + (.003 if s < 0 else -W / 2 + .001), y0 + .012, -.045)); anta_persiana(m, w - .002, H - .02); m.T = T
        else:  # aperte: girano attorno al cardine e si appoggiano al muro; si vede la faccia interna
            a = ang[0 if s < 0 else 1]; m.T = T @ Matrix.Translation((s * (W / 2 + .004), y0 + .012, z + .012)) @ Matrix.Rotation(math.radians((180 - a) if s < 0 else (a - 180)), 4, 'Y') @ (Matrix.Identity(4) if s > 0 else Matrix.Translation((-w, 0, 0))); anta_persiana(m, w, H - .02, False); m.T = T
    if modo == 'chiuse':
        if m.f: m.box(-.02, .02, .02, H - .012, -.013, -.004, 'persiane', (1, 1, 1), .004, 'z- y- y+'); m.tubo([(0, H * .45, -.004), (0, H * .45, .012), (0, H * .45 - .06, .014)], .006, 4)
    elif m.f:  # fermapersiane
        for s in (-1, 1): x = s * (W * .5 + w * .82); m.box(x - .006, x + .006, y0 - .02, y0 + .008, 0, z + .09, 'ferro', NERO, 0, 'z-'); m.box(x - .012, x + .012, y0 - .008, y0 + .055, z + .085, z + .094, 'ferro', NERO, .003, '')
def esse(m, c, r, verso=1, asse='x', sp=.0065, n=7, med=0):
    """ricciolo a S di ferro battuto, alto circa 2r"""
    P = []; N = n
    for i in range(N): t = i / (N - 1) * 2 - 1; g = abs(t); a = 4.2 * t; k = r * (1 - .55 * g ** 2.2); P.append((c[0] + verso * k * math.sin(a) * .55 * (1 - .25 * g), c[1] + r * t * 1.0 * (1 - .42 * g ** 3) + .0, c[2]) if asse == 'x' else (c[0], c[1] + r * t * (1 - .42 * g ** 3), c[2] + verso * k * math.sin(a) * .55 * (1 - .25 * g)))
    m.tubo(P, sp, 3, med=med)
def ringhiera(m, X, D, alto=.95, pancia=.10, ricci=True, passo=.125, lati=3, y=.0, inset=.055, seg=6):
    """ringhiera su tre lati, panciuta in basso"""
    x = X - inset; d = D - inset; path = [(-x, .0), (-x, d), (x, d), (x, .0)]; b0 = .07; b1 = alto - (.17 if ricci else .03); r = .0085
    m.giro(path, [(-.022, alto - .012), (.022, alto - .012), (.024, alto), (.014, alto + .012), (-.014, alto + .012), (-.024, alto), (-.022, alto - .012)] if m.f else [(.022, alto - .012), (.022, alto + .012), (-.022, alto + .012)], 'ferro', NERO, piano='xz', y=y, unito=True)
    for q in ([b0] + ([b1] if ricci else [])): m.giro(path, [(-.011, q - .006), (.011, q - .006), (.011, q + .006), (-.011, q + .006), (-.011, q - .006)][0 if m.f else 1:5 if m.f else 3], 'ferro', NERO, piano='xz', y=y, unito=True)
    def curva(t): return pancia * (math.sin(math.pi * min(1, t / .78)) ** 1.35 * (1 - .35 * t)) if t < .78 else 0
    T = [0, .15, .32, .54, .78, 1] if seg > 5 else [0, .18, .40, .72, 1]
    if not m.f: T = [0, .3, .7, 1]; passo *= 1.5
    if pancia == 0: T = [0, 1]
    def barra(px, pz, nx, nz, k=1, s=1): m.tubo([(px + nx * curva(t) * k, y + b0 + (b1 - b0) * t, pz + nz * curva(t) * k) for t in T], r * s, lati if m.f else 3, med=2 if k == 1 else 3, giro_=0)
    n = round(2 * x / passo)
    for i in range(1, n): barra(-x + 2 * x * i / n, d, 0, 1)
    k = round(d / passo)
    for s in (-1, 1):
        for i in range(1, k): barra(s * x, d * i / k, s, 0)
        barra(s * x, d, s * .75, .75, 1.0, 1.25)
        for a in ((s * x, d), (s * x, .012)): m.box(a[0] - .011, a[0] + .011, y - .0, y + alto - .01, a[1] - .011, a[1] + .011, 'ferro', NERO, 0, 'y- y+') if (m.f or a[1] > .1) else None
        if m.f: m.tornio([(.012, 0), (.028, .028), (0, .06)], (s * x, y + alto + .01, d), 6, 'ferro', NERO, liscio=80)
    if ricci and m.f:
        n = round(2 * x / (.34 if X < 1.5 else .46)); h = (alto - .012 - b1) / 2
        for i in range(n): esse(m, (-x + 2 * x * (i + .5) / n, y + b1 + h, d), h * 1.05, 1 if i % 2 else -1)
        for s in (-1, 1): [esse(m, (s * x, y + b1 + h, d * (i + .5) / 2), h * 1.05, 1, 'z') for i in range(2)]
def mensola(m, x, yt, prof, alto, larg=.15):
    """mensola di pietra a doppia curva"""
    F = [(1, 0), (1, .17), (.985, .27), (.93, .37), (.82, .45), (.66, .50), (.53, .55), (.455, .62), (.45, .70), (.455, .80), (.41, .90), (.30, .98), (.18, 1)] if m.f else [(1, 0), (1, .22), (.66, .50), (.45, .66), (.40, .92), (.18, 1)]
    P = [(0, yt)] + [(prof * a, yt - alto * b) for a, b in F] + [(0, yt - alto)]; m.estrudi(P, x - larg / 2, x + larg / 2, 'pietra', m.tono(PIET))
    if m.f: m.box(x - larg / 2 - .015, x + larg / 2 + .015, yt - .045, yt, 0, prof + .02, 'pietra', m.tono(PIET), 0, 'z- y+')
def soletta(m, X, D, n, top=-.02):
    p = [(-X, 0), (-X, D), (X, D), (X, 0)]; pr = [(-.05, -.13), (-.035, -.105), (-.02, -.10), (-.012, -.07), (0, -.058), (.006, -.03), (0, -.004), (-.008, 0)] if m.f else [(-.04, -.13), (-.01, -.06), (0, 0)]
    m.giro(p, pr, 'pietra', PIET, piano='xz', y=top, liscio=35); m.lastra(p, pr[-1][0], top, 'pietra', PIET); m.lastra(p, pr[0][0], top - .13, 'pietra', (.85, .84, .82), False)
    for i in range(n): mensola(m, -X + .2 + (2 * X - .4) * i / (n - 1), top - .13, D * .72, .36)
def vaso(m, x, y, z, r=.11, h=.19, reg='geranio', lato=.46, fioritura=2, giu=True, col=(1, 1, 1)):
    m.tornio([(r * .68, 0), (r * .92, h * .78), (r * 1.08, h * .8), (r * 1.1, h), (r * .95, h), (r * .9, h * .86), (0, h * .86)], (x, y, z), 12, 'misto', col, 'cotto', 40); rr = m.r.uniform(0, 60)
    for i in range(fioritura if m.f else 1): m.carta(x, y + h * .72, z + (.03 if i == 0 else 0), lato, lato, reg, (0 if i == 0 else 90 * i / max(1, fioritura - 1) + rr - 30) if m.f else 0, 0, doppia=i > 0)
def cassetta(m, x, y, z, w=.55, giu=True):
    """cassetta di gerani appesa fuori dalla ringhiera"""
    m.box(x - w / 2, x + w / 2, y, y + .15, z - .075, z + .075, 'misto', (1, 1, 1), .012, '', 'cotto', 'x')
    if m.f:
        m.carta(x - .08, y + .06, z + .035, w * .95, .46, 'geranio', 6, 14); m.carta(x + .1, y + .07, z - .03, w, .48, 'geranio', -10, -4); m.carta(x, y + .08, z, .46, .44, 'geranio', 80, 0, doppia=True)
        if giu: m.carta(x - .02, y + .17, z + .10, w * 1.02, .62, 'cascata', 4, 5, giu=True); m.carta(x + .12, y + .16, z + .085, w * .8, .44, 'cascata', -12, 2, giu=True)
    else: m.carta(x, y + .06, z + .03, w * 1.05, .46, 'geranio'); (m.carta(x, y + .17, z + .10, w, .6, 'cascata', giu=True) if giu else None)
def grata(m, W, H, y0, passo, z=.02, pancia=0, oriz=(), ricci=False):
    n = round(W / passo)
    def q(t): return pancia * max(0, math.sin(math.pi * min(1, t / .55))) ** 1.3 if t < .55 else 0
    T = [0, .1, .2, .3, .42, .55, 1] if pancia else [0, 1]
    for i in range(n + 1): x = -W / 2 + W * i / n; m.tubo([(x, y0 + H * t, z + q(t)) for t in T], .008, 4 if not pancia else 3, med=2 if pancia else 3, giro_=None if not pancia else 0)
    for t in oriz: m.box(-W / 2 - .03, W / 2 + .03, y0 + H * t - .008, y0 + H * t + .008, z + q(t) - .006, z + q(t) + .006, 'ferro', NERO, 0, '' if m.f else 'z- y- x- x+')
    for s in (-1, 1): [m.box(s * (W / 2 + .03) - .012, s * (W / 2 + .03) + .012, y0 + H * t - .012, y0 + H * t + .012, 0, z + .008, 'ferro', NERO, 0, 'z-') for t in oriz] if m.f else None
    if ricci and m.f:
        for i in range(n): esse(m, (-W / 2 + W * (i + .5) / n, y0 + H * .71, z), .13, 1 if i % 2 else -1, n=10)
def soglia(m, W, D=.16, sp=.05, y=.0, col=PIET, fondo=.2): m.box(-W / 2 - .1, W / 2 + .1, y - .045, y + .006, 0, sp, 'pietra', col, .008, 'z- y-', vena='x'); m.piano_o(-W / 2, W / 2, y + .006, -fondo, 0, 'pietra', col)
def lanterna(m, c, k=1.):
    """lanterna a quattro vetri"""
    x, y, z = c; T = m.T.copy(); m.T = T @ Matrix.Translation(c); a, b, h = .065 * k, .115 * k, .30 * k; rq = 1.4142
    m.tornio([(a * rq, 0), (b * rq, h)], (0, 0, 0), 4, 'vetro', (1, 1, 1), 'lume', 20, da=.125) if m.f else m.tornio([(a * rq, 0), (b * rq, h)], (0, 0, 0), 8, 'vetro', (1, 1, 1), 'lume', 20)
    if m.f:
        for i in range(4): g = math.pi / 4 + i * math.pi / 2; m.tubo([(a * rq * 1.03 * math.sin(g), 0, a * rq * 1.03 * math.cos(g)), (b * rq * 1.03 * math.sin(g), h, b * rq * 1.03 * math.cos(g))], .008 * k, 3)
    m.tornio([(0, -.05 * k), (.02 * k, -.035 * k), (.03 * k, -.02 * k), (a * 1.5, -.012 * k), (a * 1.55, .008 * k)], (0, 0, 0), 8, 'ferro', NERO, da=.0625); m.tornio([(b * 1.62, h - .012 * k), (b * 1.7, h + .008 * k), (b * 1.15, h + .06 * k), (b * .75, h + .085 * k), (b * .62, h + .12 * k), (b * .3, h + .14 * k), (.012 * k, h + .16 * k), (.018 * k, h + .185 * k), (0, h + .215 * k)], (0, 0, 0), 8, 'ferro', NERO, da=.0625, liscio=35); m.T = T
# ================= i moduli
D = {}
def modulo(foro=None, tingi=None, dove='muro', **k):
    def dec(fn): D[fn.__name__] = (fn, dict(foro=foro, tingi=tingi, dove=dove, **k)); return fn
    return dec
def finestra_base(m, quadro='chiuse', capp=True, tipo='gola', colore='bruno'):
    cornice(m, 1, 1.4, tipo=tipo); davanzale(m, 1.0); infisso(m, 1.0, 1.4, quadro=quadro, trav=(.66,), colore=colore)
    if capp: cappello(m, 1.0 + .30, 1.4 + .13)
@modulo((1, 1.4, 1.0))
def finestra(m): finestra_base(m, 'chiuse')
@modulo((1, 1.4, 1.0), 'persiane')
def finestra_persiane_aperte(m): finestra_base(m, 'aperte', tipo='liscia', colore='bianco'); persiane(m, 1, 1.4, 'aperte')
@modulo((1, 1.4, 1.0), 'persiane')
def finestra_persiane_chiuse(m): cornice(m, 1, 1.4, tipo='gola', fondo=.06); davanzale(m, 1.0, fondo=.06); cappello(m, 1.3, 1.53); persiane(m, 1, 1.4, 'chiuse')
@modulo((1, 1.4, 1.0), 'persiane')
def finestra_tapparella(m):
    m.giro(su(1, 1.4), [(0, -.2), (0, .006), (.012, .012), (.06, .012), (.07, 0)] if m.f else [(0, -.2), (0, .01), (.07, .01)], 'misto', INTON, reg='neutro'); davanzale(m, 1.0, .05, .06, .03, MARMO, .2, False); infisso(m, 1, 1.4, z=-.17, quadro='aperte', colore='bianco'); tapparella(m, 1, .72, 1.4)
def tapparella(m, W, y0, y1, z=-.085, mat='persiane', p=.045, col=(1, 1, 1)):
    if not m.f: m.piano(-W / 2, W / 2, y0, y1, z + .008, mat, col, 'stecche' if mat == 'persiane' else None); m.piano(-W / 2, W / 2, y0 - .04, y0, z + .012, mat, col, None, 'x'); return
    n = round((y1 - y0) / p); p = (y1 - y0) / n; V = []; UV = []; cc = []; F = []
    for i in range(n):
        k = len(V); y = y0 + i * p
        for a, b, c in ((y + .003, 0, .35), (y + p * .22, .009, .95), (y + p * .78, .009, 1.03), (y + p, 0, .45)): V += [(-W / 2, a, z + b), (W / 2, a, z + b)]; cc += [tuple(q * c for q in col)] * 2; UV += [(.02 + (a - y0) * .1 + .02, .1), (.02 + (a - y0) * .1 + .02, .1 + W / 1.6)] if mat == 'persiane' else [(0, a), (W * 2, a)]
        F += [(k + j * 2, k + j * 2 + 1, k + j * 2 + 3, k + j * 2 + 2) for j in range(3)]
    m.agg(mat, V, F, UV, cc, 50, True); m.box(-W / 2, W / 2, y0 - .05, y0 + .004, z - .006, z + .014, mat, col, .004, 'x- x+', None, 'x')
    for s in (-1, 1): m.box(s * (W / 2 - .014) - .014, s * (W / 2 - .014) + .014, 0, y1, z - .015, z + .025, 'ferro', ALLU, 0, 'z- y- y+')
@modulo((.6, .6, 1.6))
def finestrino(m): cornice(m, .6, .6, .10, .03, .16); davanzale(m, .6, .12, .07, .05); infisso(m, .6, .6, z=-.14, ante=1, quadro='mezze', colore='bruno', st=.045); grata(m, .5, .6, 0, .125, .0 - .03, 0, (.33, .67))
@modulo((1, 1.4, 1.0))
def finestra_inferriata(m): cornice(m, 1, 1.4, tipo='liscia'); davanzale(m, 1.0); infisso(m, 1, 1.4, quadro='chiuse', trav=(.66,)); grata(m, 1.02, 1.30, .05, .128, .05, .16, (0, .55, .87, 1), True)
def porta_base(m, quadro, colore='bruno', tipo='gola'): cornice(m, 1.1, 2.3, .14, tipo=tipo); soglia(m, 1.1); infisso(m, 1.1, 2.3, quadro=quadro, trav=(.5,), pann=.55, colore=colore, st=.06); cappello(m, 1.42, 2.44)
@modulo((1.1, 2.3, 0))
def portafinestra(m): porta_base(m, 'chiuse')
@modulo((1.1, 2.3, 0), 'persiane')
def portafinestra_persiane(m): porta_base(m, 'aperte', 'bianco', 'liscia'); persiane(m, 1.1, 2.3, 'aperte', ang=(158, 171))
@modulo((1.1, 2.3, 0), 'persiane')
def portafinestra_persiane_chiuse(m): cornice(m, 1.1, 2.3, .14, tipo='gola', fondo=.06); soglia(m, 1.1, fondo=.06); cappello(m, 1.42, 2.44); persiane(m, 1.1, 2.3, 'chiuse')
def balc(m, X, n, ricci=True, passo=.142): soletta(m, X, .9, n); ringhiera(m, X, .9, y=-.02, ricci=ricci, passo=passo, seg=6 if X < 1.5 else 5)
@modulo(None, dove='balcone')
def balcone_ferro(m): balc(m, 1.1, 3)
@modulo(None, dove='balcone')
def balcone_ferro_lungo(m): balc(m, 1.9, 4, passo=.17)
@modulo(None, dove='balcone')
def balcone_fiori(m):
    balc(m, 1.1, 3, False, .15); [cassetta(m, x, .60, .995) for x in ((-.62, .12, .72) if m.f else (-.45, .45))]; vaso(m, -.86, -.02, .22, .13, .24, 'cespo', .6, 2); vaso(m, .88, -.02, .2, .11, .2, 'geranio', .46, 2) if m.f else None
@modulo(None, dove='balcone')
def balcone_muratura(m):
    X = 1.35; d = 1.0; p = [(-X, 0), (-X, d), (X, d), (X, 0)]; I = INTON
    m.giro(p, [(-.03, -.16), (0, -.15), (0, .80)] if m.f else [(0, -.16), (0, .80)], 'misto', I, piano='xz', reg='neutro'); m.lastra(p, -.03 if m.f else 0, -.16, 'misto', (.8, .78, .72), False); q = [(-X + .11, 0), (-X + .11, d - .11), (X - .11, d - .11), (X - .11, 0)]; m.lastra(q, 0, -.01, 'misto', (.62, .3, .2), True, 'neutro')
    m.giro([a for a in reversed(q)], [(0, -.01), (0, .80)], 'misto', I, piano='xz', reg='neutro')
    m.giro(p, [(-.14, .80), (.03, .80), (.03, .832), (.024, .84), (-.134, .84), (-.14, .832), (-.14, .80)] if m.f else [(.03, .80), (.03, .84), (-.14, .84)], 'pietra', MARMO, piano='xz', liscio=30)
    if m.f:
        for i in range(3): x = -.86 + i * .86; bugna(m, x - .36, x + .36, .08, .62, d + .012, 'misto', I, 'neutro', .8); m.giro(ret(x - .36, x + .36, .08, .62), [(0, d + .014), (.03, d + .016), (.035, d + .001)], 'misto', I, True, reg='neutro')
        m.tubo([(x, -.10, d + .02) for x in (0, .0)][:1] + [(0, -.10, d + .10)], .018, 6, col=ZINCO, tappi=True)
    m.tubo([(-X + .055, .97, 0), (-X + .055, .97, d - .055), (X - .055, .97, d - .055), (X - .055, .97, 0)], .02, 6, col=ZINCO)
    for x, z in [(s * (X - .055), z) for s in (-1, 1) for z in (.45, d - .055)] + [(-.43, d - .055), (.43, d - .055)]: m.tubo([(x, .84, z), (x, .97, z)], .012, 4, col=ZINCO, med=0)
@modulo((1.4, 2.7, 0), 'porta', luce=[0, 2.95, .25])
def portone_arco(m):
    W = 1.4; R = W / 2; I = 2.0; n = 16 if m.f else 6; arco = [(-R, 0), (-R, I)] + [(-R * math.cos(math.pi * i / n), I + R * math.sin(math.pi * i / n)) for i in range(1, n)] + [(R, I), (R, 0)]; sp = .05; L = .2; X = R + L; Y = 2.7 + .16
    m.giro(arco, [(0, -.2), (0, sp + .012), (.012, sp + .026), (.07, sp + .026), (.082, sp + .012), (.12, sp + .006), (.13, sp)] if m.f else [(0, -.2), (0, sp + .02), (.12, sp + .02)], 'pietra', PIET, unito=True, liscio=35)
    # spalle e timpano: fra l'arco e il rettangolo esterno (copre gli angoli del foro rettangolare)
    o = .13 if m.f else .12; V = []; F = []
    for (x, y) in arco[1:-1]:
        d = Vector((x, y - I)); d = d.normalized() if y > I + 1e-6 else Vector((-1 if x < 0 else 1, 0)); a = (d.x * (R + o), I + d.y * (R + o)); t = min((X / abs(d.x)) if abs(d.x) > 1e-6 else 99, ((Y - I) / d.y) if d.y > 1e-6 else 99); V += [(a[0], a[1], sp), (d.x * t, I + d.y * t, sp)]
    F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(V) // 2 - 1)]; m.agg('pietra', V, F, m.uv('pietra', V), PIET); c = I + (Y - I)
    for s in (-1, 1): m.quad([(s * X, I + (Y - I) * 0, sp), (s * X, Y, sp), (s * 0, Y, sp)], 'pietra') if 0 else None
    # angoli in alto: il raggio tocca prima un lato poi l'altro, chiudo il triangolo mancante
    for i in range(len(V) // 2 - 1):
        a, b = V[2 * i + 1], V[2 * i + 3]
        if abs(a[0] - b[0]) > 1e-4 and abs(a[1] - b[1]) > 1e-4: m.quad([a, b, (X if a[0] + b[0] > 0 else -X, Y, sp)][::-1], 'pietra')
    for s in (-1, 1):
        x0, x1 = sorted((s * (R + o), s * X)); m.piano(x0, x1, 0, I, sp, 'pietra'); 
        x0, x1 = sorted((s * (R - .0), s * (X + .02))); m.box(x0, x1, 0, .28, 0, sp + .045, 'pietra', m.tono(PIET), .012, 'z- y-'); m.box(x0 - (.012 if s > 0 else 0), x1 + (.012 if s < 0 else 0), I - .06, I + .03, 0, sp + .05, 'pietra', m.tono(PIET), .012, 'z-')
        m.quad([(s * X, 0, sp if s > 0 else 0), (s * X, 0, 0 if s > 0 else sp), (s * X, Y, 0 if s > 0 else sp), (s * X, Y, sp if s > 0 else 0)], 'pietra')
    cappello(m, 2 * X, Y - .005, .19, .15)
    if m.f: m.estrudi([(0, 2.62), (sp + .055, 2.62), (sp + .085, 2.72), (sp + .085, 2.88), (0, 2.88)], -.085, .085, 'pietra', m.tono(PIET))  # chiave d'arco
    soglia(m, W, fondo=.2, sp=.09); z = -.15; col = (1, 1, 1); H = 1.98
    for s in (-1, 1): x0, x1 = sorted((s * .004, s * (R - .002))); anta_piena(m, x0, x1, .01, H, z, [.8, .55, 1.15], 'persiane', col, None, .085, .085)
    m.box(-.03, .03, .012, H - .002, z, z + .018, 'persiane', col, .006, 'z- y- y+') if m.f else None; m.box(-R, R, H, H + .09, z - .02, z + .035, 'persiane', col, .012, 'z- x- x+', None, 'x')
    V = [(0, H + .09, z)] + [(-(R) * math.cos(math.pi * i / n), H + .02 + (R) * math.sin(math.pi * i / n), z) for i in range(n + 1)]; V = [(x, max(y, H + .08), q) for x, y, q in V]; X0, Y0, QW, QH = VET['scuro']; m.agg('vetro', V, [(0, i + 1, i) for i in range(1, n + 1)], [((X0 + 10 + (x / R * .5 + .5) * (QW - 20)) / 1024, (Y0 + 10 + (1 - (y - H) / R) * (QH - 20)) / ALTO) for x, y, _ in V])
    for i in range(1, 6): a = math.pi * i / 6; m.tubo([(.13 * math.cos(a), H + .08 + .13 * math.sin(a), z + .02), (.69 * math.cos(a), H + .03 + .68 * math.sin(a), z + .02)], .008, 4, med=0)
    for r in (.13, .42): m.tubo([(-r * math.cos(math.pi * i / 10), H + .08 + r * math.sin(math.pi * i / 10), z + .02) for i in range(11)], .009, 4, med=0)
    for s in (-1, 1): pomello(m, s * .1, 1.08, z)
    if m.f: m.box(.13, .24, 1.2, 1.235, z, z + .006, 'ferro', OTTONE, .002, 'z-')
@modulo((1.1, 2.3, 0), 'porta')
def portone_legno(m):
    cornice(m, 1.1, 2.3, .16, tipo='gola', sp=.045); soglia(m, 1.1, sp=.09); cappello(m, 1.46, 2.46, .16, .13); z = -.13
    for s in (-1, 1): x0, x1 = sorted((s * .003, s * .55)); anta_piena(m, x0, x1, .008, 2.3, z, [.7, .35, 1.3], 'persiane', (1, 1, 1), None, .08, .085)
    if m.f: m.box(-.026, .026, .01, 2.298, z, z + .016, 'persiane', (1, 1, 1), .006, 'z- y- y+'); m.box(-.42, -.2, 1.02, 1.055, z, z + .007, 'ferro', OTTONE, .002, 'z-')
    for s in (-1, 1): pomello(m, s * .095, 1.05, z)
@modulo((.9, 2.1, 0), 'porta')
def portoncino_verde(m):
    cornice(m, .9, 2.1, .13, tipo='liscia'); soglia(m, .9, sp=.08); z = -.12; n = 6; w = .9 / n
    if m.f:
        for i in range(n): x = -.45 + i * w; m.box(x + .001, x + w - .001, .01, 1.52, z - .02, z, 'persiane', m.tono((1, 1, 1), .05), .006, 'z- y- y+'); m.box(x + .001, x + w - .001, 1.92, 2.1, z - .02, z, 'persiane', m.tono((1, 1, 1), .05), .006, 'z- y- y+') 
        for y in (.18, .82, 1.44): m.box(-.45, .45, y, y + .10, z, z + .018, 'persiane', (1, 1, 1), .005, 'z- x- x+', None, 'x')
        for y in (.23, .87, 1.49): [m.tornio([(.013, 0), (.009, .006), (0, .009)], (0, 0, 0), 5, 'ferro', NERO) if 0 else m.box(x - .009, x + .009, y - .009, y + .009, z + .018, z + .024, 'ferro', NERO, .003, 'z-') for x in (-.3, 0, .3)]
        for s in (-1, 1): m.box(s * .345 - .105, s * .345 + .105, 1.52, 1.92, z - .02, z, 'persiane', (1, 1, 1), .005, 'z-')
        for x in (-.12, 0, .12): m.tubo([(x, 1.52, z), (x, 1.92, z)], .007, 4)
        m.tubo([(-.24, 1.72, z), (.24, 1.72, z)], .007, 4)
        for y in (.3, 1.75): m.box(.2, .45, y, y + .035, z + .001, z + .008, 'ferro', NERO, .002, 'z-')
    else: m.piano(-.45, .45, 0, 2.1, z, 'persiane'); [m.piano(-.45, .45, y, y + .10, z + .012, 'persiane', (.9, .9, .9), None, 'x') for y in (.18, .82, 1.44)]
    m.vetro(-.24, .24, 1.52, 1.92, z - (.015 if m.f else -.013), 'mezze', (.1, .9), (.4, .75)); maniglia(m, -.38, 1.06, z, NERO)
@modulo((1.0, 2.2, 0))
def porta_vetro(m): cornice(m, 1, 2.2, .12); soglia(m, 1, sp=.07); infisso(m, 1, 2.2, z=-.13, ante=1, quadro='mezze', trav=(.55,), pann=.45, colore='bianco', st=.075); maniglia(m, -.42, 1.02, -.10)
@modulo((2.6, 2.4, 0), 'porta')
def garage(m):
    W, H = 2.6, 2.4; m.giro(su(W, H), [(0, -.2), (0, .012), (.015, .025), (.13, .025), (.145, 0)] if m.f else [(0, -.2), (0, .025), (.145, .025)], 'pietra', PIET); z = -.12; n = 5; h = H / n
    m.piano_o(-W / 2, W / 2, .004, -.2, .02, 'pietra', (.7, .7, .7))
    for i in range(n):
        y = i * h; x = W / 2
        if m.f:
            m.giro(ret(-x + .05, x - .05, y + .05, y + h - .05), [(0, z), (.012, z), (.02, z - .012), (.03, z)] , 'persiane', (1, 1, 1), True, liscio=20); m.piano(-x + .05, x - .05, y + .05, y + h - .05, z, 'persiane', (1, 1, 1), None, 'x')
            m.giro(ret(-x + .02, x - .02, y + .02, y + h - .02), [(0, z), (.02, z), (.022, z - .014)], 'persiane', (1, 1, 1), True, liscio=20)
        else: m.piano(-x, x, y + .02, y + h - .004, z, 'persiane', (1, 1, 1), None, 'x'); m.piano(-x, x, y - .004, y + .02, z - .004, 'persiane', (.3, .3, .3), None, 'x')
    if m.f:
        for i in range(4): x = -.75 + i * .5; m.box(x - .14, x + .14, 3 * h + .15, 3 * h + .33, z, z + .012, 'persiane', (.9, .9, .9), .004, 'z-'); [m.piano(x - .115, x + .115, 3 * h + .175 + j * .04, 3 * h + .19 + j * .04, z + .0135, 'misto', BUIO) for j in range(4)]
        m.box(-.09, .09, 1.02, 1.09, z, z + .02, 'ferro', ZINCO, .004, 'z-'); m.tubo([(-.06, 1.055, z + .02), (-.06, 1.055, z + .05), (.06, 1.055, z + .05), (.06, 1.055, z + .02)], .009, 4, col=ZINCO)
def vetrina_base(m, W, H, porta=False):
    col = LEGNO; reg = 'legno'; z = -.13; Z = .02; yi = 2.12
    m.giro(su(W, H), [(0, -.24), (0, .012), (.012, .025), (.09, .025), (.10, .013), (.10, 0)] if m.f else [(0, -.24), (0, .025), (.10, .025)], 'pietra', PIET); soglia(m, W, sp=.05, fondo=.24)
    if not porta: m.box(-W / 2, W / 2, 0, .42, -.2, -.05, 'pietra', PIET, .012, 'z- y- x- x+'); m.box(-W / 2, W / 2, .42, .46, -.2, -.03, 'pietra', MARMO, .008, 'z- x- x+'); y0 = .46
    else: y0 = 0
    # fascia dell'insegna in legno sopra il vetro
    m.box(-W / 2, W / 2, yi, H, z, z + .09, 'misto', col, .012, 'z- x- x+ y+', reg, 'x')
    if m.f: m.giro(ret(-W / 2 + .1, W / 2 - .1, yi + .11, H - .10), [(0, z + .091), (.012, z + .105), (.03, z + .105), (.036, z + .091)], 'misto', col, True, reg=reg)
    m.scritta(-W / 2 + .1, W / 2 - .1, yi + .11, H - .10, z + .094)
    if porta: infisso_p(m, W, yi, z)
    else:
        n = 2
        for i in range(n): x0 = -W / 2 + W * i / n; anta_vetro(m, x0, x0 + W / n, y0, yi, z, 'bottega', (i / n, (i + 1) / n), 'misto', col, reg, (), 0, .06, (.22, .98), .012)
def infisso_p(m, W, H, z): telaio(m, W, H, z - .02, 'misto', LEGNO, 'legno', .06, False); anta_vetro(m, -W / 2 + .055, W / 2 - .055, .01, H - .055, z, 'bottega_porta', (0, 1), 'misto', LEGNO, 'legno', (), .32, .08, (.12, .98), .01); (m.tubo([(-.42, .85, z + .03), (-.42, .85, z + .075), (-.42, 1.35, z + .075), (-.42, 1.35, z + .03)], .013, 6, col=OTTONE) if m.f else None); m.piano(-.05, .15, 1.35, 1.48, z - .006, 'misto', (.9, .85, .7))
@modulo((2.8, 2.6, 0), scritta=[2.6, .27])
def vetrina(m): vetrina_base(m, 2.8, 2.6)
@modulo((1.2, 2.6, 0), scritta=[1.0, .27])
def vetrina_porta(m): vetrina_base(m, 1.2, 2.6, True)
@modulo((2.8, 2.6, 0), 'porta')
def saracinesca(m):
    m.giro(su(2.8, 2.6), [(0, -.2), (0, .012), (.012, .022), (.10, .022), (.11, 0)] if m.f else [(0, -.2), (0, .022), (.11, .022)], 'pietra', PIET); m.piano_o(-1.4, 1.4, .004, -.2, .02, 'pietra', (.7, .7, .7)); tapparella(m, 2.8, .07, 2.36, -.10, 'persiane', .075); m.box(-1.4, 1.4, 2.32, 2.6, -.11, -.045, 'persiane', (.95, .95, .95), .01, 'z- x- x+ y+', None, 'x')
    if m.f: [m.box(x - .05, x + .05, .02, .10, -.09, -.055, 'ferro', ZINCO, .006, 'z-') for x in (-1, 0, 1)]; m.tubo([(-.06, .16, -.09), (-.06, .16, -.05), (.06, .16, -.05), (.06, .16, -.09)], .008, 4, col=ZINCO)
@modulo(None, 'persiane', quota=2.75)
def tenda(m):
    W, S = 3.0, 1.2; n = 16 if m.f else 4; k = 5 if m.f else 2; h = .55; V = []; UV = []; F = []; cc = []
    for j in range(k + 1):
        t = j / k
        for i in range(n + 1): u = i / n; V.append((-W / 2 + W * u, -h * t - .035 * math.sin(math.pi * t) * (1 + .5 * math.cos(u * 6.283 * 4)), .06 + (S - .06) * t)); UV.append((.765 + .225 * u, t * .8)); cc.append((1, 1, 1))
    L = n + 1; F = [(j * L + i, (j + 1) * L + i, (j + 1) * L + i + 1, j * L + i + 1) for j in range(k) for i in range(n)]; m.agg('persiane', V, F, UV, cc, 60); m.agg('persiane', V, [f[::-1] for f in F], UV, [(.62, .6, .55)] * len(V), 60)
    o = len(V); V = []; UV = []; g = 8 if m.f else 1; N = n * (2 if m.f else 1)
    for i in range(N + 1): u = i / N; x = -W / 2 + W * u; q = .012 * math.sin(u * 60); y = -h; b = .17 + (.045 * abs(math.sin(u * math.pi * 12)) if m.f else .03); V += [(x, y, S), (x, y - b, S + q + .01)]; UV += [(.765 + .225 * u, .8), (.765 + .225 * u, .92)]
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(N)]; m.agg('persiane', V, F, UV, (.96, .96, .96), 60); m.agg('persiane', V, [f[::-1] for f in F], UV, (.62, .6, .55), 60)
    m.box(-W / 2, W / 2, -.05, .055, 0, .10, 'ferro', LEGNO_B, .01, 'z-', None, 'x'); m.tubo([(-W / 2, -h, S), (W / 2, -h, S)], .02, 6, col=LEGNO_B)
    for s in (-1, 1): m.tubo([(s * (W / 2 - .15), -.05, .06), (s * (W / 2 - .12), -.42, S * .52), (s * (W / 2 - .15), -h - .01, S - .02)], .014, 4, col=LEGNO_B)
@modulo(None, scritta=[2.84, .44], quota=2.75, luce=[0, .75, .45])
def insegna(m):
    W, H = 3.0, .6; m.box(-W / 2, W / 2, 0, H, 0, .06, 'misto', LEGNO, .008, 'z-', 'legno', 'x'); m.giro(ret(-W / 2 + .08, W / 2 - .08, .08, H - .08), [(0, .062), (.01, .078), (.05, .082), (.07, .074), (.078, .06)] if m.f else [(0, .062), (.03, .08), (.075, .06)], 'misto', LEGNO, True, reg='legno'); m.scritta(-W / 2 + .08, W / 2 - .08, .08, H - .08, .064)
    for x in (-1, 0, 1):
        m.tubo([(x, H - .02, .02), (x, H + .16, .10), (x, H + .20, .28), (x, H + .13, .40)], .009, 4, med=0)
        if m.f: m.tornio([(.085, 0), (.06, .045), (.025, .07), (.02, .1)], (x, H + .04, .42), 9, 'ferro', NERO); m.tornio([(0, 0), (.06, .02)], (x, H + .04, .42), 8, 'vetro', (1, 1, 1), 'lume') 
@modulo(None, scritta=[.62, .62], quota=2.6)
def insegna_bandiera(m):
    z0 = .42; r = .34; n = 20 if m.f else 10; T = m.T.copy(); m.tubo([(0, .42, 0), (0, .42, z0 + r + .05)], .013, 4); m.box(-.035, .035, .25, .55, 0, .012, 'ferro', NERO, .004, 'z-'); y = 0
    if m.f:
        m.tubo([(0, .28, .01), (0, .30, .16), (0, .36, .30), (0, .41, .36)], .009, 4); esse(m, (0, .345, .12), .07, 1, 'z'); [m.tubo([(0, .42, z0 + d), (0, .33, z0 + d)], .005, 3) for d in (-.15, .15)]
    for s in (-1, 1):
        m.T = T @ Matrix.Translation((0, 0, z0)) @ Matrix.Rotation(s * math.pi / 2, 4, 'Y'); P = [(r * .91 * math.cos(2 * math.pi * i / n), r * .91 * math.sin(2 * math.pi * i / n), .016) for i in range(n)]; m.agg('scritta', P, [tuple(range(n))], [(p[0] / r / 1.82 + .5, .5 - p[1] / r / 1.82) for p in P]); m.giro([(r * .91 * math.cos(-2 * math.pi * i / n), r * .91 * math.sin(-2 * math.pi * i / n)) for i in range(n)], [(0, .016), (.008, .026), (.028, .026), (.036, 0)] if m.f else [(0, .02), (.034, .0)], 'ferro', NERO, True, unito=True)
    m.T = T
@modulo(None, dove='bordo', passo=1)
def cornicione(m):
    pr = [(0, 0), (.03, .02), (.05, .07), (.05, .10), (.09, .13), (.16, .17), (.17, .25), (.33, .27), (.35, .29), (.35, .36), (.30, .40), (0, .41)] if m.f else [(0, 0), (.05, .10), (.16, .17), (.17, .25), (.35, .28), (.35, .37), (0, .41)]
    m.giro([(-.5, 0), (.5, 0)], pr, 'pietra', PIET, piano='xz', liscio=35)
    if m.f: [m.box(-.5 + i * .125 + .03, -.5 + i * .125 + .095, .175, .252, .15, .27, 'pietra', m.tono(PIET), 0, 'z- y+') for i in range(8)]
@modulo(None, dove='bordo', passo=1)
def zoccolo_pietra(m):
    m.r.seed(5)
    for x0, x1 in (((-.5, -.02), (-.02, .5)) if m.f else ((-.5, .5),)): m.box(x0 + .0015, x1 - .0015, 0, .62, 0, .045, 'pietra', m.tono((.93, .92, .9), .07), .008, 'z- y-')
    m.giro([(-.5, 0), (.5, 0)], [(.045, .62), (.062, .625), (.066, .65), (.05, .672), (0, .69)] if m.f else [(.06, .62), (.05, .672), (0, .69)], 'pietra', PIET, piano='xz')
@modulo(None, dove='spigolo', passo=1)
def cantonale(m):
    for i in range(4):
        y = i * .25; a, b = (.42, .24) if i % 2 else (.24, .42); c = m.tono(PIET, .07); s = .03; m.box(-a, s, y + .004, y + .246, -b, s, 'pietra', c, .012 if m.f else 0, 'x- z-' + ('' if m.f else ' y- y+'))
        if m.f: m.quad([(-a, y + .004, 0), (-a, y + .004, s), (-a, y + .246, s), (-a, y + .246, 0)], 'pietra', c); m.quad([(s, y + .004, -b), (0, y + .004, -b), (0, y + .246, -b), (s, y + .246, -b)], 'pietra', c)
@modulo(None, dove='bordo', passo=1)
def marcapiano(m): m.giro([(-.5, 0), (.5, 0)], [(0, 0), (.02, .008), (.035, .04), (.035, .10), (.06, .125), (.085, .13), (.09, .16), (.075, .18), (0, .19)] if m.f else [(0, 0), (.085, .13), (0, .19)], 'pietra', PIET, piano='xz', liscio=35)
@modulo(None, dove='bordo', passo=1)
def pluviale(m):
    m.tubo([(0, 0, .085), (0, 1, .085)], .046, 10, col=RAME, med=5, liscio=80); m.tornio([(.046, .0), (.054, .004), (.054, .05), (.047, .055)], (0, .9, .085), 10, 'ferro', RAME)
    if m.f: m.box(-.012, .012, .44, .47, 0, .045, 'ferro', NERO, 0, 'z-'); m.tornio([(.047, 0), (.053, .002), (.053, .028), (.047, .03)], (0, .44, .085), 10, 'ferro', NERO)
@modulo(None, dove='tetto')
def comignolo(m):
    m.box(-.24, .24, -.3, .95, -.19, .19, 'misto', INTON, .015, 'y-', 'neutro'); p = [(-.24, -.19), (-.24, .19), (.24, .19), (.24, -.19)]; m.box(-.30, .30, .95, 1.01, -.25, .25, 'pietra', PIET, .012, '')
    for s in (-1, 1):
        for t in (-1, 1): m.box(s * .2 - .045, s * .2 + .045, 1.01, 1.2, t * .15 - .045, t * .15 + .045, 'misto', INTON, 0, 'y- y+', 'neutro')
    m.box(-.18, .18, 1.01, 1.19, -.13, .13, 'misto', (.05, .045, .04), 0, 'y- y+')
    for s in (-1, 1):  # due falde di coppi
        n = 5 if m.f else 2; w = .64 / n; T = m.T.copy(); m.T = T @ Matrix.Translation((0, 1.36, 0)) @ Matrix.Rotation(math.radians(0 if s > 0 else 180), 4, 'Y') @ Matrix.Rotation(math.radians(28), 4, 'X')
        if m.f:
            for i in range(n): x = -.32 + w * (i + .5); V = []; g = 5; [V.extend([(x + math.cos(math.pi - math.pi * j / g) * w * .52, math.sin(math.pi * j / g) * w * .42, 0), (x + math.cos(math.pi - math.pi * j / g) * w * .46, math.sin(math.pi * j / g) * w * .36 - .0, .34)]) for j in range(g + 1)]; m.agg('misto', V, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(g)], m.uv('misto', V, 'cotto', 'z'), m.tono((1, 1, 1), .16), 60)
        m.box(-.32, .32, -.03, .0 if m.f else .03, 0, .33, 'misto', (.9, .9, .9), 0, 'z-', 'cotto', 'z'); m.T = T
    m.tubo([(-.34, 1.38, 0), (.34, 1.38, 0)], .05, 8, 'misto', (1, .95, .9), reg='cotto', tappi=True, liscio=60)
@modulo(None, dove='tetto')
def antenna(m):
    m.tubo([(0, 0, 0), (0, 2.4, 0)], .018, 6, col=ZINCO); m.tubo([(-.62, 2.2, 0), (.62, 2.2, 0)], .011, 4, col=ALLU); m.box(-.03, .03, 0, .02, -.03, .03, 'ferro', ZINCO)
    for i in range(12): x = -.6 + i * .1; l = .30 - i * .011; m.tubo([(x, 2.2, -l), (x, 2.2, l)], .005, 3, col=ALLU, med=2 if i % 3 == 0 else 0)
    if m.f: m.tubo([(0, 1.75, -.01), (.3, 1.75, 0)], .009, 4, col=ALLU); [m.tubo([(.3 + .05 * k, 1.55, .0), (.3 + .05 * k, 1.95, 0)], .005, 3, col=ALLU) for k in range(2)]; m.tubo([(.02, 2.15, 0), (.05, 1.6, .02), (.022, 1.1, .015), (.03, .5, .02), (.02, 0, .02)], .005, 3)
@modulo(None, dove='tetto')
def parabola(m):
    T = m.T.copy(); m.tubo([(0, 0, 0), (0, .62, 0)], .022, 7, col=ZINCO); m.box(-.09, .09, 0, .012, -.09, .09, 'ferro', ZINCO, 0, 'y-'); m.T = T @ Matrix.Translation((0, .72, .09)) @ Matrix.Rotation(math.radians(62), 4, 'X'); r = .40; pr = [(0, 0), (.13, .012), (.27, .045), (.385, .095), (.40, .10)]
    m.tornio([(a, b) for a, b in pr][::-1], (0, 0, 0), 20, 'misto', (.93, .92, .9), 'neutro', 60); m.tornio([(a, b - .008) for a, b in pr], (0, 0, 0), 20, 'misto', (.7, .7, .69), 'neutro', 60)
    m.tubo([(0, .05, .36), (0, .22, .30), (0, .40, .04)], .011, 4, col=ZINCO); m.tubo([(0, .40, .06), (0, .34, -.02)], .032, 7, col=LEGNO_B, tappi=True); m.box(-.05, .05, -.06, .0, -.06, .06, 'ferro', ZINCO, .008, ''); m.T = T
@modulo(None, dove='tetto')
def serbatoio(m):
    r, L = .46, 1.5; m.T = Matrix.Translation((0, .62, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z') if 0 else Matrix.Translation((L / 2, .64, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z')
    m.tornio([(0, -.04), (r * .5, -.02), (r * .88, .05), (r, .14), (r, .38), (r + .012, .39), (r + .012, .42), (r, .43), (r, L - .43), (r + .012, L - .42), (r + .012, L - .39), (r, L - .38), (r, L - .14), (r * .88, L - .05), (r * .5, L + .02), (0, L + .04)], (0, 0, 0), 20, 'ferro', (.8, .82, .84), liscio=50); m.T = Matrix.Identity(4)
    for x in (-.42, .42): m.estrudi([(-.4, 0), (.4, 0), (.4, .3), (.28, .3), (.15, .2), (-.15, .2), (-.28, .3), (-.4, .3)], x - .05, x + .05, 'misto', (.8, .78, .74))
    m.tornio([(.12, 0), (.12, .05), (.10, .06), (0, .06)], (.25, 1.08, 0), 12, 'ferro', ZINCO); m.tubo([(.6, .4, .3), (.6, .4, .52), (.6, 0, .52)], .016, 5, col=ZINCO, med=0)
@modulo(None, dove='tetto')
def pannelli_solari(m):
    T = m.T.copy(); a = math.radians(-58); m.T = T @ Matrix.Translation((0, .12, .75)) @ Matrix.Rotation(a, 4, 'X')
    for s in (-1, 1):
        x0, x1 = sorted((s * .015, s * 1.015)); X, Y, W, H, _ = REG['solare']; m.quad([(x0 + .02, .02, .041), (x1 - .02, .02, .041), (x1 - .02, 1.63, .041), (x0 + .02, 1.63, .041)], 'misto', uv=[((X + 3 + u * 250) / 1024, (Y + 3 + v * 250) / 1024) for u, v in ((0, 1), (1, 1), (1, 0), (0, 0))]); m.giro(ret(x0 + .02, x1 - .02, .02, 1.63), [(0, .04), (0, .045), (.02, .045), (.02, 0)], 'ferro', ALLU, True) if m.f else None; m.quad([(x1, 0, 0), (x0, 0, 0), (x0, 1.65, 0), (x1, 1.65, 0)], 'misto', (.7, .7, .7))
    m.T = T
    for x in (-.75, .75): m.tubo([(x, 0, .8), (x, 0, -.68), (x, .98, -.62)], .02, 4, col=ALLU); m.tubo([(x, .10, .75), (x, .98, -.62)], .018, 4, col=ALLU, med=0)
@modulo(None, quota=2.4)
def condizionatore(m):
    W, H, P = .8, .56, .29; z0 = .12; m.box(-W / 2, W / 2, .04, .04 + H, z0, z0 + P, 'misto', (.95, .94, .9), .02, '', 'neutro'); X, Y, w, h, _ = REG['griglia']; cx = -.11; r = .24; m.quad([(cx - r, .32 - r, z0 + P + .003), (cx + r, .32 - r, z0 + P + .003), (cx + r, .32 + r, z0 + P + .003), (cx - r, .32 + r, z0 + P + .003)], 'misto', uv=[((X + 2 + a * 252) / 1024, (Y + 2 + b * 252) / 1024) for a, b in ((0, 1), (1, 1), (1, 0), (0, 0))])
    if m.f:
        m.giro([(cx - r * 1.0 * math.cos(2 * math.pi * i / 16), .32 + r * 1.0 * math.sin(2 * math.pi * i / 16)) for i in range(16)], [(-.012, z0 + P + .004), (-.008, z0 + P + .016), (.004, z0 + P + .016), (.012, z0 + P)], 'misto', (.95, .94, .9), True, unito=True); m.box(.17, .37, .1, .5, z0 + P, z0 + P + .008, 'misto', (.9, .89, .86), .004, 'z-'); m.piano(.2, .34, .42, .46, z0 + P + .009, 'misto', (.25, .3, .4))
        m.tubo([(W / 2 - .02, .16, z0 + .1), (W / 2 + .05, .14, z0 + .08), (W / 2 + .06, .3, .035), (W / 2 + .06, .75, .03)], .016, 5, col=LEGNO_B); m.tubo([(W / 2 - .06, .05, z0 + .1), (W / 2 - .04, -.15, .03), (W / 2 - .04, -.5, .025)], .009, 4, col=(.6, .6, .6))
    for s in (-1, 1): m.box(s * .28 - .015, s * .28 + .015, .01, .04, 0, z0 + P - .02, 'ferro', LEGNO_B); m.box(s * .28 - .015, s * .28 + .015, -.26, .01, 0, .025, 'ferro', LEGNO_B); m.tubo([(s * .28, -.24, .02), (s * .28, .015, z0 + P - .06)], .011, 4, col=LEGNO_B, med=0)
@modulo(None, quota=.6)
def contatore(m):
    m.box(-.2, .2, 0, .52, 0, .035, 'ferro', (.72, .74, .74), .008, 'z-'); X, Y, w, h, _ = REG['contatore']; m.box(-.17, .17, .03, .49, .035, .048, 'misto', (.92, .92, .9), .006, 'z-'); m.quad([(-.13, .2, .0495), (.13, .2, .0495), (.13, .46, .0495), (-.13, .46, .0495)], 'misto', uv=[((X + 3 + a * 250) / 1024, (Y + 3 + b * 250) / 1024) for a, b in ((0, 1), (1, 1), (1, 0), (0, 0))])
    if m.f: m.tornio([(.014, 0), (.014, .01), (0, .012)], (0, 0, 0), 6, 'ferro', NERO) if 0 else m.box(.12, .15, .1, .13, .048, .056, 'ferro', NERO, .003, 'z-'); [m.box(-.17, -.155, y, y + .06, .04, .056, 'ferro', ZINCO, .003, 'z-') for y in (.08, .38)]
    m.tubo([(-.08, 0, .025), (-.08, -.6, .025)], .014, 6, col=ZINCO); m.tubo([(.06, .52, .025), (.06, .8, .025)], .014, 6, col=ZINCO)
@modulo(None, luce=[0, -.18, .62], quota=3.2)
def lampione_muro(m):
    m.box(-.05, .05, -.2, .22, 0, .015, 'ferro', NERO, .006, 'z-'); m.tubo([(0, -.12, .01), (0, .02, .10), (0, .13, .24), (0, .19, .42), (0, .175, .56), (0, .12, .62)], .013, 5); m.tubo([(0, .16, .01), (0, .17, .4)], .010, 4, med=0); m.tubo([(0, .13, .62), (0, .02, .62)], .008, 4)
    if m.f: esse(m, (0, .085, .10), .062, 1, 'z', .007, 13); esse(m, (0, .11, .27), .045, -1, 'z', .006, 11)
    lanterna(m, (0, -.37, .62), 1.15)
@modulo(None, quota=2.6)
def panni_stesi(m):
    W = 2.2
    for s in (-1, 1): m.tubo([(s * W / 2, 0, 0), (s * W / 2, .02, .55)], .013, 5, col=ZINCO); m.tubo([(s * W / 2, -.2, .01), (s * W / 2, .015, .42)], .008, 4, col=ZINCO, med=0); m.box(s * W / 2 - .02, s * W / 2 + .02, -.23, .04, 0, .008, 'ferro', ZINCO, 0, 'z-')
    pend = lambda x: .02 - .04 * (1 - (2 * x / W) ** 2)
    for z in (.5, .3): m.tubo([(-W / 2 + W * i / 6, pend(-W / 2 + W * i / 6), z) for i in range(7)], .003, 3, col=ALLU, med=2)
    def telo(x0, x1, h, col, z, forma=None):
        n = 9 if m.f else 2; k = 6 if m.f else 1; V = []; UV = []; X, Y, w, hh, _ = REG['tela']; f = m.r.random() * 6
        for j in range(k + 1):
            t = j / k
            for i in range(n + 1): u = i / n; c = (u - .5) * (forma(t) if forma else 1); V.append(((x0 + x1) / 2 + c * (x1 - x0) + .01 * math.sin(t * 3 + f), pend((x0 + x1) / 2 + c * (x1 - x0)) - h * t, z + .028 * t * math.sin(u * 14 + f) + .05 * t * math.sin(u * 3 + f) + .02 * t)); UV.append(((X + 4 + u * 248) / 1024, (Y + 4 + t * 248) / 1024))
        F = [(j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1) for j in range(k) for i in range(n)]; m.agg('misto', V, F, UV, col, 80); m.agg('misto', V, [q[::-1] for q in F], UV, tuple(c * .8 for c in col), 80)
    telo(-1.0, -.2, .95, (1.05, 1.05, 1.02), .5); telo(-.12, .32, .62, (.10, .20, .42), .5, lambda t: 1.45 if t < .28 else 1.0); telo(.42, .74, .5, (.75, .16, .12), .5); telo(.78, 1.05, .42, (.9, .8, .45), .5); telo(-.7, .1, .7, (.55, .68, .75), .3); telo(.3, .95, .8, (.95, .93, .88), .3)
@modulo(None, dove='terra')
def vaso_grande(m):
    m.tornio([(.17, 0), (.20, .03), (.255, .30), (.262, .36), (.29, .37), (.30, .40), (.295, .43), (.262, .43), (.25, .39), (0, .385)], (0, 0, 0), 20, 'misto', (1, 1, 1), 'cotto', 40)
    if m.f:
        m.tornio([(.262, 0), (.272, .008), (.262, .016)], (0, .27, 0), 20, 'misto', (1.05, 1, .95), 'cotto', 60)
        for i, r in enumerate((10, 70, 130)): m.carta(0, .33, 0, 1.0, 1.2, 'palma' if i != 1 else 'cespo', r, 0, doppia=True)
        for r in (20, 110, 200, 290): m.carta(.09 * math.sin(math.radians(r)), .33, .09 * math.cos(math.radians(r)), .85, .95, 'cespo', r, 24, doppia=True)
    else: [m.carta(0, .33, 0, 1.0, 1.2, 'palma', r, 0, doppia=True) for r in (20, 110)]
@modulo(None, dove='terra')
def scala_esterna(m):
    n = 18; a = 3.2 / n; p = .27; L = 1.05; X = n * p; pi = 1.1; I = INTON  # sale verso +x lungo il muro, poi pianerottolo
    x0 = -(X + pi) / 2; T = m.T.copy(); m.T = T @ Matrix.Translation((x0, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')  # dentro qui: x locale = -z, z locale = x
    P = [(0, 0)]
    for i in range(n if m.f else 6): q = n / (n if m.f else 6); P += [(i * p * q, (i + 1) * a * q), ((i + 1) * p * q, (i + 1) * a * q)] if m.f else [((i + 1) * p * q, (i + 1) * a * q)]
    P += [(X + pi, 3.2), (X + pi, 2.96), (X, 2.96), (.9, 0)] ; m.T = T @ Matrix.Translation((x0, 0, 0))
    def e(poli, z0, z1, mat, col, reg=None, tappi=True):  # profilo nel piano x-y tirato lungo z
        Q = m.T; m.T = Q @ Matrix(((0, 0, 1, 0), (0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1))); m.estrudi(poli, -z1, -z0, mat, col, reg, 25, tappi); m.T = Q
    e(P, 0, L, 'misto', I)
    if m.f:
        for i in range(n): m.box(i * p - .025, (i + 1) * p + .002, (i + 1) * a, (i + 1) * a + .03, .0, L + .025, 'pietra', m.tono(PIET, .07), .008, 'z- y- x+')
    m.box(X - .025, X + pi + .02, 3.2, 3.23, 0, L + .025, 'pietra', PIET, .008, 'z- y-')
    z = L - .04; h = .92; lin = lambda x: min(3.2, 3.2 * x / X) + .03; pts = [(.02, a + h - .02, z), (X, 3.23 + h, z), (X + pi - .03, 3.23 + h, z), (X + pi - .03, 3.23 + h, .03)]
    m.tubo(pts, .02, 6, med=4); m.tubo([(x, y - h + .1, q) for x, y, q in pts], .010, 4, med=0); N = n * 2 if m.f else n // 2
    for i in range(N): x = (i + .5) * X / N; m.tubo([(x, lin(x) + (.10 if m.f else 0) + .04, z), (x, lin(x) + h, z)], .008, 3, med=2)
    for i in range(9 if m.f else 3): x = X + pi * (i + .5) / (9 if m.f else 3); m.tubo([(x, 3.33, z), (x, 3.23 + h, z)], .008, 3, med=2)
    for i in range(8 if m.f else 2): q = .05 + (z - .05) * i / (8 if m.f else 2); m.tubo([(X + pi - .03, 3.33, q), (X + pi - .03, 3.23 + h, q)], .008, 3, med=2)
    for x, y in ((.02, a), (X, 3.23), (X + pi - .03, 3.23)): m.box(x - .015, x + .015, y, y + h, z - .015, z + .015, 'ferro', NERO, 0, 'y- y+')
    m.T = T
@modulo(None, quota=1.7, luce=[0, .62, .12])
def edicola_votiva(m):
    R = .19; I = .42; n = 10 if m.f else 6; W = .30; arco = [(-R, .06), (-R, I)] + [(-R * math.cos(math.pi * i / n), I + R * math.sin(math.pi * i / n)) for i in range(1, n)] + [(R, I), (R, .06)]
    m.giro(arco, [(0, .02), (0, .10), (.012, .115), (.045, .115), (.055, .095), (.065, .085)] if m.f else [(0, .02), (0, .11), (.065, .09)], 'pietra', PIET, unito=True, liscio=35)
    V = [(p[0], p[1], .02) for p in arco]; m.agg('misto', V, [tuple(range(len(V)))[::-1]], m.uv('misto', V, 'neutro'), (.16, .30, .55)); m.piano_o(-R, R, .06, .02, .1)
    V = []; Y = .70
    for (x, y) in arco:
        d = Vector((x, y - I)); d = d.normalized() if y > I + 1e-6 else Vector((-1 if x < 0 else 1, 0)); t = min(W / abs(d.x) if abs(d.x) > 1e-6 else 9, (Y - I) / d.y if d.y > 1e-6 else 9); yy = y if y <= I else I + d.y * t; V += [((x + d.x * .06) if y > I else x + d.x * .06, y + (d.y * .06 if y > I else 0), .085), (d.x * (t if y > I else W), yy, .085)]
    m.agg('pietra', V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(V) // 2 - 1)], m.uv('pietra', V), PIET)
    for i in range(len(V) // 2 - 1):
        a, b = V[2 * i + 1], V[2 * i + 3]
        if abs(a[0] - b[0]) > 1e-4 and abs(a[1] - b[1]) > 1e-4: m.quad([a, b, (W if a[0] + b[0] > 0 else -W, Y, .085)][::-1], 'pietra')
    for s in (-1, 1): m.quad([(s * W, .06, .085 if s > 0 else 0), (s * W, .06, 0 if s > 0 else .085), (s * W, Y, 0 if s > 0 else .085), (s * W, Y, .085 if s > 0 else 0)], 'pietra')
    m.box(-.36, .36, -.02, .06, 0, .20, 'pietra', PIET, .012, 'z-'); [mensola(m, x, -.02, .14, .14, .07) for x in (-.24, .24)]; p = [(-W, 0), (-W, .085), (W, .085), (W, 0)]; pr = [(0, 0), (.02, .02), (.05, .035), (.055, .06), (.05, .065)] if m.f else [(0, 0), (.055, .06)]; m.giro(p, pr, 'pietra', PIET, piano='xz', y=Y); m.estrudi([(0, Y + .065), (.14, Y + .065), (.14, Y + .075), (0, Y + .24)], -.36, .36, 'misto', (1, 1, 1), 'cotto') if 0 else None
    V = [(-.36, Y + .065, 0), (.36, Y + .065, 0), (0, Y + .27, 0), (-.36, Y + .065, .15), (.36, Y + .065, .15), (0, Y + .27, .15)]; m.agg('pietra', V, [(3, 4, 5), (0, 3, 5, 2), (4, 1, 2, 5), (0, 1, 4, 3)], m.uv('pietra', V), PIET, 20)
    # la Madonnina
    m.tornio([(.055, 0), (.062, .02), (.05, .12), (.045, .2), (.052, .25), (.032, .295), (.0, .305)], (0, .085, .062), 14, 'misto', (.95, .93, .88), liscio=70, sch=(1, .62)); m.tornio([(.0, 0), (.02, .008), (.03, .03), (.026, .055), (.0, .07)], (0, .375, .066), 10, 'misto', (.86, .58, .42), liscio=80)
    m.tornio([(.066, 0), (.06, .10), (.06, .20), (.066, .25), (.044, .295), (.039, .33), (.037, .355), (.026, .378), (.0, .388)], (0, .085, .056), 14, 'misto', (.10, .26, .60), liscio=70, sch=(1.05, .80), da=.115, fino=.77)
    if m.f:
        m.tornio([(.010, 0), (.015, .015), (.009, .04), (0, .052)], (0, .275, .100), 7, 'misto', (.86, .58, .42), liscio=80); m.tubo([(.052 * math.sin(i * math.pi / 6), .418 + .052 * math.cos(i * math.pi / 6), .035) for i in range(12)], .003, 3, col=OTTONE, chiuso=True); [vaso(m, x, .06, .15, .032, .05, 'geranio', .17, 2) for x in (-.27, .27)]; m.tornio([(.022, 0), (.024, .05), (.018, .055)], (.12, .06, .13), 8, 'misto', (.8, .06, .04)); m.tornio([(0, 0), (.012, .01), (.0, .035)], (.12, .115, .13), 6, 'vetro', (1, 1, 1), 'lume')
@modulo(None, scritta=[.15, .12], quota=1.9)
def numero_civico(m): m.box(-.095, .095, 0, .16, 0, .014, 'misto', (1.05, 1.05, 1.02), .006, 'z-', 'neutro'); m.giro(ret(-.075, .075, .02, .14), [(0, .0145), (.003, .017), (.006, .0145)], 'misto', (.06, .14, .45), True) if m.f else None; m.scritta(-.075, .075, .02, .14, .0148)
@modulo(None, scritta=[.62, .36], quota=2.6)
def targa_strada(m):
    W, H = .72, .46; m.box(-W / 2, W / 2, 0, H, 0, .025, 'pietra', MARMO, .007, 'z-'); m.scritta(-W / 2 + .05, W / 2 - .05, .05, H - .05, .0262)
    if m.f: m.giro(ret(-W / 2 + .05, W / 2 - .05, .05, H - .05), [(0, .0262), (.004, .030), (.009, .030), (.013, .0255)], 'pietra', (.8, .82, .9), True); [m.box(x - .011, x + .011, y - .011, y + .011, .025, .033, 'ferro', OTTONE, .004, 'z-') for x in (-W / 2 + .025, W / 2 - .025) for y in (.025, H - .025)]
# ================= paese vero: moduli senza cornice (la disegna il gioco), piu' archi, ringhiere a metro e pezzi da appoggiare
TIN = ('persiane', (1, 1, 1), None); ALL = ('persiane', (1, 1, 1), 'liscio')
def arco(W, I, H, n, y0=0, s=0):
    """contorno di un foro ad arco (tondo o ribassato) da sinistra a destra; s = quanto si restringe tenendo lo stesso centro"""
    a = W / 2; f = H - I; R = (a * a + f * f) / (2 * f); cy = H - R; r = R - s; b = a - s; th = math.asin(min(1, b / r)); return [(-b, y0), (-b, cy + r * math.cos(th))] + [(r * math.sin(-th + 2 * th * i / n), cy + r * math.cos(-th + 2 * th * i / n)) for i in range(1, n)] + [(b, cy + r * math.cos(th)), (b, y0)]
def alto_arco(W, I, H, x, s=0): a = W / 2; f = H - I; R = (a * a + f * f) / (2 * f); return H - R + math.sqrt(max(0, (R - s) ** 2 - x * x))
def mezzo(v, W, I, H, n, y0, s, g):
    """contorno di mezza anta sotto un arco (v = -1 sinistra, 1 destra), g = distanza dal centro"""
    a = W / 2; f = H - I; R = (a * a + f * f) / (2 * f); cy = H - R; r = R - s; b = a - s; t0 = math.asin(g / r); t1 = math.asin(min(1, b / r)); A = [(r * math.sin(t0 + (t1 - t0) * i / n), cy + r * math.cos(t0 + (t1 - t0) * i / n)) for i in range(n + 1)]
    P = [(g, y0)] + A + [(b, y0)]; return P if v > 0 else [(-x, y) for x, y in reversed(P)]
def campo(m, P, z, mat='vetro', reg='scuro', u=(0, 1), v=(0, 1), col=(1, 1, 1), box=None):
    """figura piana piena (contorno orario P) con immagine: vetri ad arco, lunette, fondi"""
    xs = [p[0] for p in P]; ys = [p[1] for p in P]; x0, x1, y0, y1 = box or (min(xs), max(xs), min(ys), max(ys)); V = [(x, y, z) for x, y in P]; F = [tuple(t) for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in P]])]; F = [f if (Vector(V[f[1]]) - Vector(V[f[0]])).cross(Vector(V[f[2]]) - Vector(V[f[0]])).z > 0 else f[::-1] for f in F]
    if mat == 'vetro': X, Y, W, H = VET[reg]; UV = [((X + 3 + (u[0] + (u[1] - u[0]) * (x - x0) / (x1 - x0)) * (W - 6)) / 1024, (Y + 3 + (1 - v[0] - (v[1] - v[0]) * (y - y0) / (y1 - y0)) * (H - 6)) / ALTO) for x, y in P]
    elif reg == 'stecche': UV = [(.51 + .23 * (x - x0) / (x1 - x0), -y / 1.6) for x, y in P]
    elif reg == 'tela': UV = [(.76 + .23 * (x - x0) / (x1 - x0), -y / 1.6) for x, y in P]
    else: UV = m.uv(mat, V, reg)
    m.agg(mat, V, F, UV, col, 50, N=[(.006 * (x - (x0 + x1) / 2), .004, 1) for x, y in P] if mat == 'vetro' else None)
def vano(m, W, H, fondo=.2, giu=True, P=None):
    """fianchi e cielo del foro, senza cornice"""
    m.giro(P or su(W, H), [(0, -fondo), (0, .003)], 'misto', INTON, reg='neutro', liscio=35)
    if giu: m.piano_o(-W / 2, W / 2, .004, -fondo, .003, 'pietra', PIET)
def riquadro(m, P, st, z, sp=.028, mat='persiane', col=(1, 1, 1), reg=None, sm=.007):
    """telaio smussato largo st attorno al contorno P"""
    m.giro(P, [(0, z - .012), (0, z + sp - sm), (sm, z + sp), (st - sm, z + sp), (st, z + sp - sm), (st, z - .01)] if m.f else [(0, z + sp - .004), (st, z + sp - .004)], mat, col, True, reg=reg, liscio=30)
def maniglione(m, x, y0, y1, z, col=ZINCO, r=.013, curvo=0):
    P = [(x, y0, z), (x, y0, z + .05), (x, y1, z + .05), (x, y1, z)] if not curvo else [(x, y0, z), (x + curvo * .02, y0 + .01, z + .045), (x + curvo * .055, y0 + (y1 - y0) * .28, z + .055), (x + curvo * .055, y0 + (y1 - y0) * .72, z + .055), (x + curvo * .02, y1 - .01, z + .045), (x, y1, z)]
    m.tubo(P, r, 6, col=col, med=0)
    if m.f: [m.box(x - .017, x + .017, y - .03, y + .03, z - .004, z + .006, 'ferro', col, .003, 'z-') for y in (y0, y1)]
def soglia_marmo(m, W, fondo=.2): m.box(-W / 2 - .02, W / 2 + .02, -.03, .006, -.02, .035, 'pietra', MARMO, .006, 'z- y-', vena='x'); m.piano_o(-W / 2, W / 2, .006, -fondo, -.02, 'pietra', MARMO)
# ---- finestre
@modulo((1, 1.5, .95), 'persiane')
def fin_persiane(m): vano(m, 1, 1.5, .07); persiane(m, 1, 1.5, 'chiuse')
@modulo((1, 1.5, .95), 'persiane')
def fin_persiane_aperte(m): vano(m, 1, 1.5, .2); infisso(m, 1, 1.5, quadro='chiuse', trav=(), colore='bianco'); persiane(m, 1, 1.5, 'aperte')
@modulo((1.2, 1.4, .95), 'persiane')
def fin_vetro(m): vano(m, 1.2, 1.4, .2, False); m.box(-.64, .64, -.03, .004, 0, .05, 'pietra', MARMO, .006, 'z-', vena='x'); m.piano_o(-.6, .6, .004, -.2, 0, 'pietra', MARMO); infisso(m, 1.2, 1.4, z=-.13, quadro='chiuse', colore='tinta', st=.058)
def persiana_arco(m, W, I, H, z=-.05, passo=.055, mezza=.42):
    st = .058; t = .034; g = .003 + st; s = .004 + st; R = lambda x: alto_arco(W, I, H, x, s)
    for v in (-1, 1):
        P = mezzo(v, W, I, H, 7 if m.f else 3, .012 + .075, s, g)
        if not m.f: riquadro(m, P, st, z, .03); campo(m, P, z + .018, 'persiane', 'stecche'); continue
        m.giro(P, [(0, z), (0, z + t - .004), (.004, z + t), (st - .004, z + t), (st, z + t - .004), (st, z)], 'persiane', (1, 1, 1), True, liscio=30); xa, xb = sorted((v * g, v * (W / 2 - s))); m.piano(xa - .003 if v > 0 else xa - st, xb + (st if v > 0 else .003), .012, .09, z + t - .002, 'persiane', (1, 1, 1), None, 'x'); campo(m, P, z + .002, 'persiane', None, col=(.16, .16, .16))
        ym = .087 + (H - .087) * mezza; m.piano(xa, xb, ym - .04, ym + .04, z + t - .003, 'persiane', (1, 1, 1), None, 'x'); V = []; F = []; UV = []; cc = []
        for a, b in ((.087, ym - .04), (ym + .04, H - s)):
            n = round((b - a) / passo); p = (b - a) / n
            for i in range(n):
                y = a + i * p; yy = y + p * .5; q = b2 = W / 2 - s; o = s - .045  # le stecche finiscono dietro il telaio
                if yy > alto_arco(W, I, H, W / 2 - s, s): c0 = alto_arco(W, I, H, 0, o); rr = c0 - (H - (W * W / 4 + (H - I) ** 2) / (2 * (H - I))); cy = c0 - rr; q = min(b2, math.sqrt(max(0, rr * rr - (yy - cy) ** 2)))
                if q < g + .01: continue
                x0, x1 = sorted((v * g, v * q)); k = len(V); tn = 1 + m.r.uniform(-.06, .05); w = m.r.random(); u = w * .1
                for y2, z2, c in ((y + p * 1.1, .006, .34), (y + .012, t - .005, 1.02), (y + .002, t - .009, .8)): V += [(x0, y2, z + z2), (x1, y2, z + z2)]; cc += [(c * tn,) * 3] * 2; UV += [(.02 + u + z2, w), (.02 + u + z2, w + (x1 - x0) / 1.6)]
                F += [(k, k + 2, k + 3, k + 1), (k + 2, k + 4, k + 5, k + 3)]
        m.agg('persiane', V, F, UV, cc, 30, False)
    if m.f: m.box(-.02, .02, .02, H - .02, z + t - .002, z + t + .008, 'persiane', (1, 1, 1), .004, 'z- y- y+'); m.tubo([(.0, .95, z + t), (0, .95, z + t + .02), (0, .87, z + t + .022)], .006, 4)
def ghiera(m, P, pr, med, mat='pietra', col=PIET, reg=None, liscio=35):
    """cornice d'arco; sull'intonaco l'immagine va avanti e indietro ogni .66 m, cosi' non si stira"""
    o = .66 if mat == 'misto' and m.f else 0
    if o:
        Q = [P[0]]; l = 0
        for a, b in zip(P, P[1:]):
            d = math.dist(a, b); k = math.floor(l / o + 1e-6) + 1
            while k * o < l + d - 1e-4: t = (k * o - l) / d; Q.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)); k += 1
            Q.append(b); l += d
        P = Q
    m.giro(P, pr if m.f else med, mat, col, unito=True, reg=reg, liscio=liscio, onda=o)
@modulo((1.1, 2.2, .8), 'persiane')
def fin_arco(m):
    n = 16 if m.f else 6; P = arco(1.1, 1.65, 2.2, n); ghiera(m, P, [(0, -.10), (0, .028), (.012, .04), (.125, .04), (.135, .058), (.15, .066), (.195, .066), (.215, .05), (.236, .03), (.236, 0)], [(0, -.10), (0, .04), (.236, .05), (.236, 0)])
    m.box(-.86, .86, -.075, .004, 0, .15, 'pietra', PIET, .012, 'z-', vena='x'); m.piano_o(-.55, .55, .004, -.10, 0); [m.estrudi([(0, -.075), (.12, -.075), (.11, -.12), (.05, -.16), (.03, -.21), (0, -.22)], s * .66 - .05, s * .66 + .05, 'pietra', m.tono(PIET)) for s in (-1, 1)] if m.f else None
    persiana_arco(m, 1.1, 1.65, 2.2)
@modulo((2, 1.4, .95), 'persiane')
def fin_nastro(m):
    H = 1.4; z = -.05; mat, col, reg = ALL; m.quad([(-1, H, .003), (1, H, .003), (1, H, -.1), (-1, H, -.1)][::-1], 'misto', INTON, 'neutro', 'x'); m.box(-1, 1, -.035, .004, 0, .055, 'pietra', MARMO, .006, 'z- x- x+', vena='x'); m.piano_o(-1, 1, .004, -.1, 0, 'pietra', MARMO)
    for y0, y1 in ((.004, .05), (H - .045, H)): m.box(-1, 1, y0, y1, z - .03, z + .012, mat, col, .004, 'z- x- x+', reg, 'x')
    for x0, x1, v in ((-1, -.972, 'z- x- y- y+'), (-.028, .028, 'z- y- y+'), (.972, 1, 'z- x+ y- y+')): m.box(x0, x1, .05, H - .045, z - .03, z + .014, mat, col, .004 if v == 'z- y- y+' else 0, v, reg)
    for i, (a, b) in enumerate(((-.968, -.5), (-.505, -.032), (.032, .505), (.5, .968))): anta_vetro(m, a, b, .054, H - .049, z - (.03 if i % 3 else .012), 'chiuse', (.5 * (i % 2), .5 + .5 * (i % 2)), mat, col, reg, (), 0, .04)
@modulo((1.1, .75, 1.7))
def grata_lunetta(m):
    n = 12 if m.f else 5; W, I, H = 1.1, .57, .75; P = arco(W, I, H, n); ghiera(m, P, [(0, -.2), (0, .03), (.012, .045), (.075, .045), (.085, .06), (.135, .066), (.155, .05), (.16, 0)], [(0, -.2), (0, .045), (.16, .055), (.16, 0)])
    m.box(-.74, .74, -.085, .004, 0, .10, 'pietra', PIET, .012, 'z-', vena='x'); m.piano_o(-.55, .55, .004, -.2, 0); campo(m, arco(W, I, H, n, .0), -.17, 'vetro', 'scuro', v=(.2, .8)); mat, reg = 'misto', 'neutro'; Q = arco(W, I, H, n, .05, .05); m.giro(Q, [(0, -.17), (0, -.14), (.055, -.14)] if m.f else [(0, -.145), (.055, -.145)], mat, LEGNO_B, True, reg=reg)
    if m.f: m.box(-.02, .02, .05, H - .05, -.17, -.138, mat, LEGNO_B, 0, 'z- y- y+', reg)
    k = 9 if m.f else 7
    for i in range(k): x = -.5 + i / (k - 1); m.tubo([(x, 0, -.055), (x, alto_arco(W, I, H, x) - .002, -.055)], .009, 4, med=3)
    for y in ((.13, .52) if m.f else (.3,)): m.box(-.55, .55, y - .006, y + .006, -.068, -.042, 'ferro', NERO, 0, 'x- x+' if m.f else 'x- x+ y- z-')
# ---- porte-finestre
@modulo((1.1, 2.35, 0), 'persiane')
def pf_persiane(m): vano(m, 1.1, 2.35, .07); persiane(m, 1.1, 2.35, 'chiuse')
@modulo((1.1, 2.35, 0), 'persiane')
def pf_persiane_aperte(m): vano(m, 1.1, 2.35, .2); infisso(m, 1.1, 2.35, quadro='chiuse', trav=(), pann=.5, colore='bianco', st=.06); persiane(m, 1.1, 2.35, 'aperte', ang=(166, 173))
@modulo((1.3, 2.35, 0), 'persiane')
def pf_avvolgibile(m): vano(m, 1.3, 2.35, .24); infisso(m, 1.3, 2.35, z=-.19, quadro='aperte', trav=(), pann=.42, colore='bianco', st=.062); tapparella(m, 1.3, .8, 2.35)
@modulo((1.4, 2.35, 0), 'persiane')
def pf_vetro(m): vano(m, 1.4, 2.35, .2); infisso(m, 1.4, 2.35, z=-.13, quadro='chiuse', trav=(.38,), colore='tinta', st=.065)
# ---- porte a terra
@modulo((1.1, 2.4, 0), 'porta')
def porta_vetri(m):
    W, H, T = 1.1, 2.4, 2.02; z = -.12; mat, col, reg = ALL; vano(m, W, H, .2, False); soglia_marmo(m, W); telaio(m, W, H, z - .012, mat, col, reg, .05, False); m.box(-W / 2 + .05, W / 2 - .05, T, T + .055, z - .03, z + .02, mat, col, .005, 'z- x- x+', reg, 'x'); m.vetro(-W / 2 + .05, W / 2 - .05, T + .055, H - .05, z - .01, 'atrio', (0, 1), (.84, 1))
    anta_vetro(m, -W / 2 + .048, W / 2 - .048, .012, T, z, 'atrio', (0, 1), mat, col, reg, (), .1, .078, (.05, .84), .008); m.box(-W / 2 + .12, W / 2 - .12, .98, 1.07, z - .01, z + .024, mat, col, .006, 'z- x- x+', reg, 'x'); maniglia(m, .43, 1.06, z + .028, ZINCO)
    if m.f: m.box(-W / 2 + .1, -W / 2 + .11, .3, .3, z, z, 'ferro') if 0 else [m.tubo([(-W / 2 + .053, y - .05, z + .03), (-W / 2 + .053, y + .05, z + .03)], .011, 5, col=ZINCO) for y in (.25, 1.05, 1.8)]
@modulo((1, 2.35, 0), 'porta')
def porta_pannelli(m):
    W, H, T = 1., 2.35, 2.02; z = -.12; mat, col, reg = TIN; vano(m, W, H, .2, False); soglia_marmo(m, W); telaio(m, W, H, z - .004, mat, col, reg, .045, False); m.box(-W / 2 + .045, W / 2 - .045, T, T + .06, z - .02, z + .034, mat, col, .008, 'z- x- x+', reg, 'x'); m.vetro(-W / 2 + .045, W / 2 - .045, T + .06, H - .045, z - .006, 'atrio', (0, 1), (.84, 1))
    if m.f: [m.box(x - .012, x + .012, T + .06, H - .045, z - .006, z + .012, mat, col, .004, 'z- y- y+', reg) for x in (-.15, .15)]
    for x0, x1 in ((-W / 2 + .047, 0), (0, W / 2 - .047)): anta_piena(m, x0, x1, .012, T, z, [.62, .28, 1.0], mat, col, reg, .072, .10)
    pomello(m, -.365, 1.03, z, .032)
    if m.f: m.box(-.385, -.345, .86, .93, z, z + .008, 'ferro', OTTONE, .003, 'z-'); m.tubo([(0, 1.42, z), (0, 1.42, z + .02), (-.04, 1.40, z + .03), (-.045, 1.33, z + .032), (0, 1.30, z + .034), (.045, 1.33, z + .032), (.04, 1.40, z + .03), (0, 1.42, z + .022)], .007, 5, col=OTTONE)
def imposte(m, W, I, L, mat='pietra', col=PIET, reg=None, sp=.045):
    for s in (-1, 1): x0, x1 = sorted((s * (W / 2 - .02), s * (W / 2 + L + .02))); m.box(x0, x1, I - .075, I + .025, 0, sp + .04, mat, col, .012, 'z-', reg, 'x')
@modulo((1.2, 2.8, 0), 'porta')
def porta_arco_vetri(m):
    W, H, I = 1.2, 2.8, 2.2; z = -.13; n = 16 if m.f else 6; mat, col, reg = TIN; A = ('misto', INTON, 'neutro'); ghiera(m, arco(W, I, H, n), [(0, -.2), (0, .02), (.015, .035), (.13, .035), (.145, .05), (.215, .055), (.24, .04), (.256, 0)], [(0, -.2), (0, .035), (.256, .05), (.256, 0)], *A); imposte(m, W, I, .235, *A); soglia_marmo(m, W); m.box(-W / 2 - .12, W / 2 + .12, -.05, .008, 0, .16, 'pietra', MARMO, .01, 'z- y-', vena='x')
    m.giro(arco(W, I, H, n, 0, .042), [(0, z - .02), (0, z + .012), (.008, z + .02), (.045, z + .02)] if m.f else [(0, z + .02), (.045, z + .02)], mat, col, liscio=30); st = .082; F = H - .042 - st
    for v in (-1, 1):
        P = mezzo(v, W, I, H, 7 if m.f else 3, .26, .044 + st, .003 + st); riquadro(m, P, st, z, .03, mat, col, reg, .010); a, b = sorted((v * .085, v * (W / 2 - .126))); campo(m, P, z - .004, 'vetro', 'atrio', (.5 + a / W, .5 + b / W), (.1, 1), box=(a, b, .26, F)); xa, xb = sorted((v * .003, v * (W / 2 - .044))); m.piano(xa, xb, .012, .181, z + .028, mat, col, reg, 'x')
        if m.f: m.giro(ret(xa + .1, xb - .1, .075, .15), [(0, z + .020), (.012, z + .034), (.018, z + .029)], mat, col, True, reg=reg)
        maniglione(m, v * .043, .98, 1.28, z + .03, OTTONE, .012, v)
    if m.f: m.box(-.022, .022, .02, H - .05, z + .027, z + .04, mat, col, .006, 'z- y- y+', reg); m.box(.03, .056, 1.12, 1.18, z + .03, z + .036, 'ferro', OTTONE, .002, 'z-')
@modulo((2.4, 2.9, 0), 'porta')
def portone_ferro(m):
    W, H = 2.4, 2.9; z = -.1; mat, col, reg = TIN; vano(m, W, H, .18, False); m.piano_o(-W / 2, W / 2, .004, -.18, .003, 'pietra', (.7, .7, .7)); m.giro(su(W - .09, H - .045), [(0, z - .02), (0, z + .02), (.046, z + .02)] if m.f else [(0, z + .02), (.046, z + .02)], mat, col); g = 2.42
    for v in (-1, 1):
        a, b = sorted((v * .004, v * (W / 2 - .048))); q0, q1 = (a + .30, b - .0) if v < 0 else (a, b - .30); q0, q1 = sorted((v * .10, v * .72)); T = H - .048
        # lamiera attorno alla grata, poi profili saldati
        for r in ((a, b, .02, g), (a, q0, g, T), (q1, b, g, T), (q0, q1, T - .06, T)): m.piano(*r, z, mat, m.tono(col, .03), reg)
        xs = [a, (a + b) / 2, b]; ys = [.02, .83, 1.63, g, T]
        for i, x in enumerate(xs): m.box(x - (.022 if i else 0), x + (.022 if i < 2 else 0), .02, T if i != 1 else g, z, z + .022, mat, col, .003, 'z- y- y+', reg)
        for y in ys: m.box(a, b, y - (.022 if y > .1 else 0), y + (.022 if y < T - .01 else 0), z, z + .02, mat, col, .003, 'z- x- x+', reg, 'x')
        m.piano(q0, q1, g, T - .06, z - .05, 'misto', BUIO); k = 6 if m.f else 4
        for i in range(k): x = q0 + (q1 - q0) * (i + .5) / k; m.tubo([(x, g, z), (x, T - .05, z)], .008, 4, mat, col, med=3)
        if m.f:
            for i in (0, 1):
                for j in (0, 1, 2): c = m.tono((.93, .93, .93), .04); m.giro(ret(xs[i] + .05, xs[i + 1] - .05, ys[j] + .05, ys[j + 1] - .05), [(0, z + .005), (.012, z + .0015)], mat, c, True, reg=reg)
            for y in (.35, 1.45, 2.5): x = v * (W / 2 - .045); m.tubo([(x, y - .06, z + .025), (x, y + .06, z + .025)], .014, 6, mat, col, tappi=True)
    if m.f: m.box(-.018, .018, .02, H - .05, z + .02, z + .03, mat, col, .003, 'z- y- y+', reg); m.box(.05, .17, 1.12, 1.2, z + .0, z + .032, 'ferro', GHISA, .004, 'z-'); m.tubo([(.07, 1.16, z + .03), (.07, 1.16, z + .06), (.07, 1.04, z + .065)], .009, 5, col=GHISA); m.box(-.62, -.42, 1.10, 1.115, z + .02, z + .035, 'ferro', GHISA, 0, 'z-')
@modulo((1.9, 3.1, 0), 'porta')
def bottega_arco(m):
    W, H, I = 1.9, 3.1, 2.15; z = -.15; n = 18 if m.f else 8; mat, col, reg = ALL; A = ('misto', INTON, 'neutro'); ghiera(m, arco(W, I, H, n), [(0, -.24), (0, .02), (.015, .035), (.30, .035), (.315, .05), (.375, .05), (.395, .035), (.40, 0)], [(0, -.24), (0, .035), (.40, .045), (.40, 0)], *A); imposte(m, W, I, .38, *A); soglia_marmo(m, W, .24)
    R = W / 2; campo(m, [(R * math.sin(-math.pi / 2 + math.pi * i / n), I + R * math.cos(-math.pi / 2 + math.pi * i / n)) for i in range(n + 1)], z - .02, 'vetro', 'scuro', v=(.1, .7)); zi = z + .03; B = (.95, .95, .93)
    pt = lambda r, a: (r * math.cos(a), I + .03 + r * math.sin(a) * .985, zi); k = 9
    for r, q in ((R - .02, 18), (.24, 8)): m.tubo([pt(r, math.pi * i / q) for i in range(q + 1)], .013, 4, col=B)
    for i in range(k + 1 if m.f else 0, -1, -1) if m.f else range(1, k, 1): a = math.pi * i / (k + 1) if m.f else math.pi * i / k; m.tubo([pt(.24, a), pt(R - (.16 if m.f else .02), a)], .010, 4 if m.f else 3, col=B)
    if m.f:
        for i in range(k + 1): a0 = math.pi * i / (k + 1); da = math.pi / (k + 1); m.tubo([pt(R - .16 + .13 * math.sin(math.pi * j / 4) ** .8, a0 + da * j / 4) for j in range(5)], .009, 3, col=B); m.tubo([pt(.46 + .06 * math.sin(math.pi * j / 3), a0 + da * j / 3) for j in range(4)], .009, 3, col=B)
        m.tubo([pt(.10, math.pi * i / 6) for i in range(7)], .010, 3, col=B)
    m.box(-R, R, I - .20, I + .035, z - .04, z + .055, mat, col, .008, 'z- x- x+', reg, 'x'); T = I - .20; telaio(m, W, T, z - .012, mat, col, reg, .05, False)
    for i in (0, 1): a = -R + .048 + i * (R - .046); anta_vetro(m, a, a + R - .05, .012, T - .046, z, 'moderna', (.12 + .38 * i, .5 + .38 * i), mat, col, reg, (.36,), .14, .07, (.12, .92))
    for v in (-1, 1): maniglione(m, v * .05, .95, 1.25, z + .028)
def vetri_negozio(m, xs, y0, y1, z, quadro, col, reg, st, v=(.08, .98), mat='persiane'):
    """pannelli di vetro affiancati; xs = divisioni; il quadro continua da un vetro all'altro"""
    a, b = xs[0], xs[-1]
    for x0, x1 in zip(xs, xs[1:]): anta_vetro(m, x0 + .001, x1 - .001, y0, y1, z, quadro, ((x0 - a) / (b - a), (x1 - a) / (b - a)), mat, col, reg, (), 0, st, v)
@modulo((3, 2.8, 0), 'porta')
def vetrina_nera(m):
    W, H = 3., 2.8; z = -.09; mat, col, reg = ALL; vano(m, W, H, .18, False); m.box(-W / 2, W / 2, 0, .15, -.18, -.02, 'pietra', MARMO, .006, 'z- y- x- x+', vena='x'); m.giro(ret(-W / 2 + .05, W / 2 - .05, .20, H - .05), [(0, z - .012), (0, z + .03), (.006, z + .038), (.046, z + .038), (.051, z + .03)] if m.f else [(0, z + .036), (.051, z + .036)], mat, col, True, reg=reg)
    for a, b, u in ((-W / 2 + .05, -.004, (0, .5)), (.004, W / 2 - .05, (.5, 1))): m.vetro(a, b, .2, H - .05, z - .008, 'moda', u, (.0, 1))
    m.piano(-.004, .004, .2, H - .05, z - .004, 'misto', BUIO)
@modulo((2.6, 2.7, 0), 'porta')
def vetrina_alluminio(m):
    W, H, T = 2.6, 2.7, 2.15; z = -.1; mat, col, reg = ALL; vano(m, W, H, .2, False); soglia_marmo(m, W); telaio(m, W, H, z - .012, mat, col, reg, .05, False); D = .49; X = W / 2 - .05; m.box(-X, X, T, T + .06, z - .03, z + .026, mat, col, .006, 'z- x- x+', reg, 'x')
    for v in (-1, 1): m.box(v * D - .025, v * D + .025, 0, T, z - .03, z + .026, mat, col, .006, 'z- y- y+', reg)
    U = lambda x: .5 + x / W
    for a, b, p in ((-X, -D - .025, .30), (D + .025, X, .30), (-D + .026, D - .026, .16)): dentro = p < .2; anta_vetro(m, a, b, .012, T, z - (.0 if dentro else .016), 'moderna', (U(a), U(b)), mat, col, reg, (), p, .072 if dentro else .042, (.1, .82))
    for a, b in ((-X, -D), (-D, D), (D, X)): m.vetro(a, b, T + .06, H - .05, z - .02, 'moderna', (U(a), U(b)), (.84, 1))
    if m.f: [m.box(v * D - .02, v * D + .02, T + .06, H - .05, z - .02, z + .02, mat, col, .005, 'z- y- y+', reg) for v in (-1, 1)]
    maniglione(m, D - .065, .9, 1.35, z + .028)
# ---- archi di pietra da appoggiare
@modulo(None)
def arco_pietra(m):
    W, H, I = 1.5, 2.9, 2.15; n = 22 if m.f else 8; ghiera(m, arco(W, I, H, n, .36), [(0, 0), (0, .055), (.012, .07), (.075, .07), (.085, .055), (.10, .055), (.112, .085), (.135, .10), (.185, .10), (.20, .088), (.215, .088), (.228, .125), (.25, .14), (.285, .14), (.30, .125), (.30, 0)], [(0, 0), (0, .07), (.12, .09), (.23, .13), (.30, .13), (.30, 0)], liscio=30)
    for s in (-1, 1):
        x0, x1 = sorted((s * (W / 2 - .012), s * (W / 2 + .325))); m.box(x0, x1, 0, .33, 0, .165, 'pietra', m.tono(PIET), .012, 'z- y-'); m.box(x0 + .006, x1 - .006, .33, .365, 0, .15, 'pietra', m.tono(PIET), .012, 'z- y-')
    # chiave scolpita: cuneo con voluta e palla in cima
    F = [(0, H - .03), (.10, H - .03), (.15, H + .02), (.165, H + .10), (.15, H + .17), (.185, H + .22), (.19, H + .30), (.15, H + .335), (0, H + .335)]; m.estrudi(F if m.f else F[::3] + [F[-1]], -.105, .105, 'pietra', m.tono(PIET))
    if m.f: m.estrudi([(z + (.018 if 0 < i < 7 else 0), y) for i, (z, y) in enumerate(F[1:8])] + [(.0, H + .33), (0, H - .03)], -.05, .05, 'pietra', m.tono(PIET)); m.box(-.14, .14, H + .33, H + .365, 0, .20, 'pietra', m.tono(PIET), .01, 'z-'); m.tornio([(.07, .36), (.055, .385), (.10, .42), (.125, .48), (.11, .54), (.06, .585), (0, .60)], (0, H, .09), 12, 'pietra', PIET, liscio=60, sch=(1, .85))
@modulo(None, 'porta')
def arco_murato(m):
    W, H, I = 1.5, 3.0, 2.72; n = 14 if m.f else 6; Y = 2.2; ghiera(m, arco(W, I, H, n), [(0, 0), (0, .055), (.012, .07), (.09, .07), (.10, .085), (.12, .098), (.175, .098), (.192, .08), (.20, .06), (.20, 0)], [(0, 0), (0, .07), (.10, .08), (.20, .09), (.20, 0)]); m.box(-W / 2, W / 2, Y - .09, Y, 0, .075, 'pietra', m.tono(PIET), .012, 'z- x- x+', vena='x'); m.piano(-W / 2, W / 2, 0, Y - .09, .012, 'persiane', (1, 1, 1), None)
    [m.box(s * (W / 2 + .1) - .115, s * (W / 2 + .1) + .115, 0, .3, 0, .115, 'pietra', m.tono(PIET), .012, 'z- y-') for s in (-1, 1)] if m.f else None
    a = arco(W, I, H, n, Y); campo(m, a, .006, 'vetro', 'scuro', v=(.3, .8)); k = 11 if m.f else 7
    for i in range(k): x = -.66 + 1.32 * i / (k - 1); m.tubo([(x, Y, .035), (x, alto_arco(W, I, H, x) - .002, .035)], .009, 4, med=3)
    m.box(-W / 2, W / 2, Y + .33, Y + .342, .024, .046, 'ferro', NERO, 0, 'x- x+')
# ---- ringhiere in pezzi da un metro esatto: si affiancano senza stacchi (tutte tingibili)
def asta(m, P, r, lati=4, giro_=None, su_=None, k=1):
    """barra: vera da vicino, due facce a spigolo da lontano (k = quanti tratti restano)"""
    if m.f: m.tubo(P, r, lati, 'persiane', (1, 1, 1), giro_=giro_, liscio=130 if lati > 4 else 40); return
    P = [Vector(P[round(i * (len(P) - 1) / k)]) for i in range(k + 1)]; V = []; r *= 1.25
    for i, p in enumerate(P): t = (P[min(i + 1, k)] - P[max(i - 1, 0)]).normalized(); l = Vector((t.y, -t.x, 0)); l = l.normalized() if l.length > .2 else Vector((1, 0, 0)); V += [tuple(p - l * r), tuple(p + Vector((0, 0, r))), tuple(p + l * r)]
    m.agg('persiane', V, [q for i in range(k) for q in ((3 * i, 3 * i + 1, 3 * i + 4, 3 * i + 3), (3 * i + 1, 3 * i + 2, 3 * i + 5, 3 * i + 4))], m.uv('persiane', V), (1, 1, 1), 20)
def corrente(m, y0, y1, z0, z1, b=0): m.box(-.5, .5, y0, y1, z0, z1, 'persiane', (1, 1, 1), 0, 'x- x+' if m.f else ('x- x+ z- y-' if y1 > .9 else 'x- x+ z- y- y+'), None, 'x')
def mancorrente(m, y=.98, z=0, l=.026, r=.014):
    """corrimano a mandorla che continua da un pezzo all'altro"""
    pr = [(z - l * .8, y - r), (z + l * .8, y - r), (z + l, y - r * .5), (z + l * .7, y), (z - l * .7, y), (z - l, y - r * .5)]; n = len(pr) if m.f else 0
    if not m.f: corrente(m, y - r, y, z - l, z + l); return
    V = [(x, b, a) for x in (-.5, .5) for a, b in pr]; m.agg('persiane', V, [(i, (i + 1) % n, n + (i + 1) % n, n + i)[::-1] for i in range(n)], m.uv('persiane', V, None, 'x'), (1, 1, 1), 40)
def ring(fn): return modulo(None, 'persiane', dove='ringhiera', passo=1)(fn)
@ring
def ring_dritta(m):
    mancorrente(m, r=.02); corrente(m, .845, .861, -.012, .012); corrente(m, .075, .093, -.012, .012); n = 9
    for i in range(n): asta(m, [((i + .5) / n - .5, .085, 0), ((i + .5) / n - .5, .965, 0)], .0085)
@ring
def ring_panciuta(m):
    mancorrente(m, l=.028, r=.02); corrente(m, .80, .815, -.011, .011); corrente(m, .055, .071, -.011, .011); n = 7 if m.f else 6; b = lambda t: .125 * (math.sin(math.pi * min(1, t / .74)) ** 1.3 if t < .74 else 0) * (1 - .3 * t)
    for i in range(n): x = (i + .5) / n - .5; asta(m, [(x, .063 + .745 * t, b(t)) for t in ((0, .1, .24, .40, .56, .72, 1) if m.f else (0, .32))] + ([] if m.f else [(x, .965, 0)]), .009, 3, 0, k=2)
    if m.f:
        for i in range(n): x = (i + 1) / n - .5; asta(m, [(x - .035, .815, 0), (x - .005 - 1 / n / 2 + .035, .89, 0), (x - .035, .965, 0)], .006, 3) if 0 else asta(m, [((i + .5) / n - .5, .81, 0), ((i + .5) / n - .5, .965, 0)], .009, 3)
@ring
def ring_raggi(m):
    mancorrente(m, l=.02, r=.02); corrente(m, .86, .872, -.008, .008); corrente(m, .055, .071, -.01, .01); k = 13 if m.f else 9; c = (0, .07)
    for i in range(k):
        a = math.pi * (i + .5) / k; d = (math.cos(a), math.sin(a)); r = min(.5 / abs(d[0]) if abs(d[0]) > 1e-6 else 9, .795 / d[1]); r0 = .13 if m.f else .02; asta(m, [(c[0] + d[0] * r0, c[1] + d[1] * r0, 0), (c[0] + d[0] * r, c[1] + d[1] * r, 0)], .0068, 4 if m.f else 3)
    if m.f: asta(m, [(.13 * math.cos(math.pi * i / 8), .07 + .13 * math.sin(math.pi * i / 8), 0) for i in range(9)], .008, 3); [asta(m, [(s * .5, .07, 0), (s * .5, .965, 0)], .0068, 3) for s in (-1,)]; [asta(m, [(-.5 + (i + .5) / 8, .866, 0), (-.5 + (i + .5) / 8, .965, 0)], .006, 3) for i in range(8)]
@ring
def ring_rombi(m):
    mancorrente(m, l=.025, r=.022); corrente(m, .87, .884, -.01, .01); corrente(m, .06, .076, -.01, .01); y0, y1 = .068, .877; n = 7; g = 1 / n; h = (y1 - y0) / 4; p = g / h
    for s in (-1, 1):
        for i in range(-8, 9):
            # asta che sale di h ogni g; tagliata ai bordi del pezzo
            xa = i * g - .5; q = [(xa + s * p * (y - y0), y) for y in (y0, y1)]; (a, b) = q; t0, t1 = 0., 1.
            for lim, sg in ((-.5, 1), (.5, -1)):
                da, db = (a[0] - lim) * sg, (b[0] - lim) * sg
                if da < 0 and db < 0: t1 = -1
                elif da < 0: t0 = max(t0, da / (da - db))
                elif db < 0: t1 = min(t1, da / (da - db))
            if t1 - t0 < .02: continue
            A = Vector((a[0], a[1], 0)); B = Vector((b[0], b[1], 0)); P0 = A.lerp(B, t0); P1 = A.lerp(B, t1); l = (P1 - P0).normalized(); w = Vector((l.y, -l.x, 0)) * (.0075 if m.f else .009); zz = Vector((0, 0, .004 * s))
            Q = [P0 - w, P0 + w, P1 + w, P1 - w]; m.quad([tuple(v + Vector((0, 0, .006)) + zz) for v in Q], 'persiane')
            if m.f: m.quad([tuple(v - Vector((0, 0, .006)) + zz) for v in Q][::-1], 'persiane'); m.quad([tuple(v) for v in (Q[3] + zz + Vector((0, 0, .006)), Q[2] + zz + Vector((0, 0, .006)), Q[2] + zz - Vector((0, 0, .006)), Q[3] + zz - Vector((0, 0, .006)))][::-1], 'persiane')
    if m.f: [m.box(i * g - .5 - .014, i * g - .5 + .014, y - .014, y + .014, .008, .014, 'persiane', (1, 1, 1), 0, 'z-') for i in range(1, n) for y in (y0 + 2 * h,)]
@ring
def ring_ricci(m):
    mancorrente(m, l=.028, r=.02); corrente(m, .80, .813, -.009, .009); corrente(m, .06, .075, -.009, .009); n = 4
    for i in range(n): x = (i + .5) / n - .5; asta(m, [(x, .067, 0), (x, .965, 0)], .0085)
    if not m.f:
        for i in range(n):
            x = (i + .5) / n - .5; K = [(x - .1, .33), (x, .18), (x + .1, .33), (x, .48)]; J = [(x - .078, .33), (x, .213), (x + .078, .33), (x, .447)]
            for j in range(4): q = (j + 1) % 4; m.quad([(*K[j], .004), (*K[q], .004), (*J[q], .004), (*J[j], .004)], 'persiane')
        return
    # riccioli a cuore appoggiati ai montanti, come i balconi di Corso Gramsci
    for i in range(n):
        x = (i + .5) / n - .5
        for v in (-1, 1): asta(m, [(x + v * a, b, 0) for a, b in ((.008, .19), (.058, .235), (.104, .315), (.108, .405), (.068, .455), (.034, .42), (.052, .375))], .0085, 2, 0)
        asta(m, [(x - .117 * math.cos(math.pi * j / 6), .813 + .118 * math.sin(math.pi * j / 6), 0) for j in range(7)], .008, 2, 0)
@ring
def ring_tubi(m):
    if m.f: m.tubo([(-.5, .955, 0), (.5, .955, 0)], .0245, 8, 'persiane', (1, 1, 1))
    else: corrente(m, .932, .979, -.022, .022)
    for y in (.12, .285, .45, .615, .78): m.tubo([(-.5, y, 0), (.5, y, 0)], .0125, 6, 'persiane', (1, 1, 1)) if m.f else m.piano(-.5, .5, y - .0125, y + .0125, .008, 'persiane', (1, 1, 1), None, 'x')
    m.box(-.02, .02, 0, .94, -.02, .02, 'persiane', (1, 1, 1), 0, 'y- y+' if m.f else 'y- y+ z-')
    if m.f: m.box(-.05, .05, 0, .01, -.04, .04, 'persiane', (1, 1, 1), 0, 'y-')
@ring
def ring_curva(m):
    mancorrente(m, l=.024, r=.022); corrente(m, .055, .071, -.011, .011); n = 8 if m.f else 6; b = lambda y: .13 * math.sin(math.pi * max(0, min(1, (y - .40) / .56)) ** .85) ** 1.15 if y > .40 else 0
    for i in range(n): x = (i + .5) / n - .5; asta(m, [(x, y, b(y)) for y in ((.063, .40, .50, .62, .75, .86, .96) if m.f else (.063, .74, .965))], .0095, 3, 0, k=2)
@ring
def ring_palo(m):
    m.box(-.02, .02, 0, .985, -.02, .02, 'persiane', (1, 1, 1), 0, 'y-')
    if m.f: m.box(-.045, .045, 0, .01, -.04, .04, 'persiane', (1, 1, 1), 0, 'y-'); m.tornio([(.014, .985), (.03, 1.01), (.022, 1.035), (0, 1.045)], (0, 0, 0), 7, 'persiane', liscio=80)
# ---- pezzi da appoggiare
@modulo(None, appeso=True)
def _mensola(m):
    L = .11; P = [(0, 0), (.70, 0), (.70, -.055), (.675, -.075), (.675, -.12), (.64, -.165), (.57, -.185), (.50, -.18), (.44, -.20), (.385, -.25), (.33, -.315), (.25, -.345), (.18, -.35), (.13, -.38), (.095, -.43), (.04, -.45), (0, -.45)]; m.estrudi(P if m.f else [P[i] for i in (0, 1, 4, 6, 9, 11, 14, 16)], -L + .018, L - .018, 'pietra', m.tono(PIET))
    if m.f:
        m.box(-L, L, -.055, 0, 0, .70, 'pietra', m.tono(PIET), 0, 'z- y+'); C = [(z + .016 if z > .02 else z, y - .012 if 0 < i < 16 else y) for i, (z, y) in enumerate(P)][2:]; m.estrudi([(0, -.06), (.69, -.06)] + C, -.045, .045, 'pietra', m.tono(PIET))
        for s in (-1, 1):  # volute sui fianchi
            for z, y, r in ((.575, -.115, .058), (.095, -.355, .05)): T = m.T.copy(); m.T = T @ Matrix.Translation((s * (L - .018), y, z)) @ Matrix.Rotation(-s * math.pi / 2, 4, 'Z'); m.tornio([(r, 0), (r, .012), (r * .72, .014), (r * .62, .004), (r * .42, .004), (r * .32, .018), (0, .02)], (0, 0, 0), 12, 'pietra', PIET, liscio=30); m.T = T
_mensola.__name__ = 'mensola'; D['mensola'] = D.pop('_mensola')
@modulo(None, 'persiane', dove='libero', appeso=True)
def tenda_balcone(m):
    W, H = 2.4, 1.5; n = 20 if m.f else 12; k = 4 if m.f else 1; z = lambda t: .05 + .30 * t + .045 * math.sin(math.pi * t); B = (.98, .97, .93)
    for i in range(n):
        x0 = -W / 2 + W * i / n; x1 = x0 + W / n; V = []; UV = []; mt = 'persiane' if i % 2 == 0 else 'misto'; X, Y, w, h, _ = REG['tela']
        for j in range(k + 1):
            t = j / k
            for q, x in enumerate((x0, x1)): u = (x + W / 2) / W; o = .008 * math.sin(u * 40) * t; V.append((x, -.03 - (H - .06) * t, z(t) + o)); UV.append((.765 + .225 * u, t * .9) if mt == 'persiane' else ((X + 5 + (w - 10) * u) / 1024, (Y + 5 + (h - 10) * t) / 1024))
        F = [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(k)]; m.agg(mt, V, F, UV, (1, 1, 1) if mt == 'persiane' else B, 60)
        if mt == 'persiane' and m.f: m.agg(mt, V, [f[::-1] for f in F], UV, (.7, .68, .64), 60)
    if m.f: m.tubo([(-W / 2 - .03, -.035, .045), (W / 2 + .03, -.035, .045)], .04, 7, col=BIANCO, tappi=True); m.tubo([(-W / 2 - .02, -H + .03, z(1)), (W / 2 + .02, -H + .03, z(1))], .016, 6, col=BIANCO, tappi=True); [m.tubo([(s * W / 2 * .99, -H + .03, z(1)), (s * W / 2 * .99, -H + .03, 0)], .009, 4, col=BIANCO) for s in (-1, 1)]; [m.box(s * 1.17 - .02, s * 1.17 + .02, -.07, .0, 0, .05, 'ferro', ZINCO, 0, 'z-') for s in (-1, 1)]
    else: m.box(-W / 2 - .03, W / 2 + .03, -.075, 0, 0, .085, 'ferro', BIANCO, 0, 'z- x- x+ y+'); m.box(-W / 2 - .02, W / 2 + .02, -H + .015, -H + .045, z(1) - .015, z(1) + .015, 'ferro', BIANCO, 0, 'z- x- x+ y+')
@modulo(None, 'persiane', quota=2.5)
def pensilina(m):
    W, S = 1.6, .9; n = 8 if m.f else 3; q = lambda t: (.34 + .06 * math.sin(math.pi * t * .5) - .27 * t ** 2.1, .02 + (S - .03) * t); mat, col, reg = ALL; X0, Y0, QW, QH = VET['scuro']
    P = [q(i / n) for i in range(n + 1)]; V = [(x, y, z) for y, z in P for x in (-W / 2, W / 2)]; UV = [((X0 + 10 + (x / W + .5) * (QW - 20)) / 1024, (Y0 + 20 + i / n * 120) / ALTO) for i in range(n + 1) for x in (-W / 2, W / 2)]; F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]; m.agg('vetro', V, F, UV, (1, 1, 1), 60); m.agg('vetro', V, [f[::-1] for f in F], UV, (1, 1, 1), 60)
    for x in ((-W / 2, 0, W / 2) if m.f else (-W / 2, W / 2)): m.tubo([(x, y + .004, z) for y, z in P], .012, 4, mat, col, med=3)
    m.box(-W / 2 - .01, W / 2 + .01, P[-1][0] - .012, P[-1][0] + .014, S - .024, S, mat, col, 0, '' if m.f else 'z- y-', reg, 'x'); m.box(-W / 2 - .01, W / 2 + .01, .325, .365, 0, .03, mat, col, 0, 'z-' if m.f else 'z- y- x- x+', reg, 'x')
    for s in (-1, 1):
        x = s * (W / 2 - .09); m.tubo([(x, -.02, .02), (x, .14, .05), (x, .26, .16), (x, .335, .36), (x, .29, .64), (x, P[-1][0], S - .03)], .011, 4, mat, col, med=3)
        if m.f: m.tubo([(x, .02, .03), (x, .10, .13), (x, .19, .15), (x, .22, .09), (x, .17, .065), (x, .145, .10)], .008, 3, mat, col); m.box(x - .02, x + .02, -.06, .36, 0, .012, mat, col, 0, 'z-', reg)
@modulo(None, quota=3.0, luce=[0, .36, .62])
def croce_farmacia(m):
    c = .115; R = .35; zc = .60; yc = .36; VE = (.03, .95, .28); P = [(c, R), (c, c), (R, c), (R, -c), (c, -c), (c, -R), (-c, -R), (-c, -c), (-R, -c), (-R, c), (-c, c), (-c, R)]; T = m.T.copy(); X, Y, w, h = VET['lume']; t = .055
    m.tubo([(0, yc, 0), (0, yc, zc - R + .02)], .02, 5); m.box(-.05, .05, yc - .12, yc + .12, 0, .015, 'ferro', ALLU, .003, 'z-'); m.tubo([(0, yc - .10, .01), (0, yc, .17)], .010, 4, med=0)
    for s in (-1, 1):
        m.T = T @ Matrix.Translation((0, yc, zc)) @ Matrix.Rotation(s * math.pi / 2, 4, 'Y'); Q = [(x * .93, y * .93) for x, y in P]; campo(m, Q[::1], t - .004, 'vetro', 'lume', col=VE)
        if m.f: q = [(x * .55 if abs(x) > .2 else x * .42, y * .55 if abs(y) > .2 else y * .42) for x, y in P]; campo(m, q, t, 'vetro', 'lume', col=(.75, 1, .8))
        m.giro([(x * .93, y * .93) for x, y in P], [(-.006, t - .006), (0, t + .008), (.018, t + .008), (.022, 0)] if m.f else [(0, t + .004), (.02, 0)], 'ferro', ALLU, True, liscio=25)
    m.T = T
@modulo(None, scritta=[3, .75], quota=2.75, luce=[0, .95, .5])
def insegna_piatta(m):
    W, H = 3., .75; m.box(-W / 2, W / 2, 0, H, 0, .05, 'ferro', ALLU, 0, 'z- z+'); m.scritta(-W / 2, W / 2, 0, H, .05)
    m.giro(ret(-W / 2 + .018, W / 2 - .018, .018, H - .018), [(0, .05), (.003, .060), (.018, .060), (.0205, .05)] if m.f else [(0, .056), (.0195, .056)], 'ferro', ALLU, True, liscio=25)
@modulo(None, 'persiane', dove='libero', passo=1)
def veranda(m):
    H = 2.6; mat, col, reg = ALL; e = 'z- x- x+' if not m.f else 'x- x+'
    for y0, y1, z0, z1 in ((0, .07, -.04, .04), (.36, .42, -.028, .03), (2.24, 2.60, -.05, .05), (1.0, 1.035, -.02, .034)): m.box(-.5, .5, y0, y1, z0, z1, mat, col, 0, e, reg, 'x')
    for s in (-1, 1): x0, x1 = sorted((s * .5, s * .468)); m.box(x0, x1, .07, 2.24, -.035, .035, mat, col, 0, ('x-' if s < 0 else 'x+') + ' y- y+' + ('' if m.f else ' z-'), reg)
    m.piano(-.468, .468, .07, .36, .008, mat, (.97, .97, .97), reg); m.vetro(-.468, .468, .42, 2.24, .0, 'bar', (.05, .95), (.17, 1))
    m.quad([(.468, .07, -.004), (-.468, .07, -.004), (-.468, 2.24, -.004), (.468, 2.24, -.004)], 'vetro', (1, 1, 1), uv=[((VET['scuro'][0] + a) / 1024, (VET['scuro'][1] + b) / ALTO) for a, b in ((8, 370), (118, 370), (118, 40), (8, 40))])
    if m.f:
        m.giro(ret(-.45, .45, .44, .985), [(0, 0), (0, .018), (.018, .018)], mat, col, True, reg=reg); m.giro(ret(-.45, .45, 1.052, 2.222), [(0, 0), (0, .018), (.018, .018)], mat, col, True, reg=reg); m.box(-.5, .5, 2.28, 2.30, .05, .058, mat, (.9, .9, .9), 0, 'z- x- x+', reg, 'x'); m.box(-.5, .5, 2.54, 2.575, .05, .066, mat, col, 0, 'z- x- x+', reg, 'x')
@modulo(None, 'porta', quota=1.05)
def posta(m):
    mat, col, reg = ALL; a, b = -.21, .05; t = .10; m.box(a, b, .04, .36, 0, t, mat, col, .006, 'z-', reg); m.estrudi([(0, .36), (t + .025, .36), (t + .025, .375), (.0, .45)], a - .015, b + .015, mat, col, reg)
    m.box(a + .035, b - .035, .305, .325, t, t + .004, 'misto', BUIO, 0, 'z-'); m.box(a + .025, b - .025, .335, .345, t, t + .014, mat, col, 0, 'z-', reg) if m.f else None
    if m.f: m.giro(ret(a + .03, b - .03, .07, .27), [(0, t), (.004, t + .004), (.01, t + .004), (.014, t)], mat, col, True, reg=reg); m.box(a + .055, b - .055, .19, .24, t, t + .003, 'misto', (.92, .9, .84), 0, 'z-'); m.tornio([(.011, 0), (.011, .006), (0, .008)], (0, 0, 0), 8, 'ferro', OTTONE) if 0 else m.box(a + .12, a + .14, .11, .13, t, t + .006, 'ferro', OTTONE, .003, 'z-')
    m.box(.10, .21, .16, .52, 0, .028, 'ferro', ALLU, .005, 'z-')
    if m.f: m.box(.108, .202, .168, .512, .028, .0295, 'ferro', (.30, .31, .32), 0, 'z-'); [m.box(.125, .185, .43 + i * .013, .435 + i * .013, .029, .031, 'misto', BUIO, 0, 'z-') for i in range(5)]; [(m.box(.120, .168, .20 + i * .05, .228 + i * .05, .029, .0315, 'misto', (.95, .93, .86), 0, 'z-'), m.box(.176, .194, .204 + i * .05, .224 + i * .05, .029, .036, 'ferro', ALLU, .003, 'z-')) for i in range(4)]
# ================= ombre morbide nei vertici e scrittura del GLB
def occlusione(m, k):
    fs = [f for f in m.fac if f[2] or True]; V = []; T = []
    for mat, a, ao in fs:
        if not ao and mat == 'misto': continue
        b = len(V); V += [p[0] for p in a]; T.append((b, b + 1, b + 2))
    foro = k['foro']; dv = k['dove']; w = 6
    def muro(x0, x1, y0, y1): b = len(V); V.extend([Vector((x0, y0, 0)), Vector((x1, y0, 0)), Vector((x1, y1, 0)), Vector((x0, y1, 0))]); T.extend([(b, b + 1, b + 2), (b, b + 2, b + 3)])
    if dv in ('muro', 'balcone', 'bordo'):
        if foro and foro[0]: x = foro[0] / 2; h = foro[1]; muro(-w, -x, -w, w); muro(x, w, -w, w); muro(-x, x, h, w); muro(-x, x, -w, 0)
        else: muro(-w, w, -w, w)
    y0 = 0 if (foro and foro[2] == 0) else (0 if dv in ('terra', 'tetto') else None)
    if y0 is not None: b = len(V); V.extend([Vector((-w, y0, w)), Vector((w, y0, w)), Vector((w, y0, -w if dv in ('terra', 'tetto') else 0)), Vector((-w, y0, -w if dv in ('terra', 'tetto') else 0))]); T.extend([(b, b + 1, b + 2), (b, b + 2, b + 3)])
    bv = BVHTree.FromPolygons(V, T); n = 40; g = math.pi * (3 - 5 ** .5); dirs = [(math.sqrt((i + .5) / n) * math.cos(i * g), math.sqrt((i + .5) / n) * math.sin(i * g), math.sqrt(1 - (i + .5) / n)) for i in range(n)]; memo = {}; D_ = .7; fuori = []
    for mat, a, ao in m.fac:
        q = []
        for p, no, uv, c in a:
            if ao:
                ch = tuple(round(x, 4) for x in p) + tuple(round(x, 2) for x in no); o = memo.get(ch)
                if o is None:
                    x = no.orthogonal().normalized(); y = no.cross(x); cen = (a[0][0] + a[1][0] + a[2][0]) / 3; org = p + (cen - p) * .02 + no * .004; s = 0
                    for d in dirs:
                        r = x * d[0] + y * d[1] + no * d[2]; h = bv.ray_cast(org, r, D_)
                        if h[0] is not None and h[1].dot(r) < 0: s += 1 - (h[3] / D_) ** 1.0 * .85
                    o = memo[ch] = max(.22, 1 - s / n * .92) ** 1.15
                c = tuple(x * o for x in c)
            q.append((p, no, uv, c))
        fuori.append((mat, q))
    return fuori
def scrivi(moduli):
    buf = bytearray(); J = {'asset': {'version': '2.0', 'generator': 'facciate_moduli.py'}, 'scene': 0, 'scenes': [{'nodes': []}], 'nodes': [], 'meshes': [], 'accessors': [], 'bufferViews': [], 'images': [], 'textures': [], 'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497}], 'materials': []}
    def vista(b, tgt=None): 
        while len(buf) % 4: buf.append(0)
        J['bufferViews'].append({'buffer': 0, 'byteOffset': len(buf), 'byteLength': len(b), **({'target': tgt} if tgt else {})}); buf.extend(b); return len(J['bufferViews']) - 1
    def img(n): p = CASA + 'tex/' + n + '.png'; J['images'].append({'name': n, 'mimeType': 'image/png', 'bufferView': vista(open(p, 'rb').read())}); J['textures'].append({'sampler': 0, 'source': len(J['images']) - 1}); return {'index': len(J['textures']) - 1}
    for n in MATS:
        q = {'name': n, 'pbrMetallicRoughness': {'metallicFactor': 0, 'roughnessFactor': 1}}
        if n == 'vetro': q['pbrMetallicRoughness'].update(baseColorTexture=img('vetro_c'), roughnessFactor=.07)
        elif n == 'scritta': q['pbrMetallicRoughness'].update(baseColorFactor=[.75, .72, .64, 1], roughnessFactor=.55)
        else: q['pbrMetallicRoughness'].update(baseColorTexture=img(n + '_c'), metallicRoughnessTexture=img(n + '_a')); q['normalTexture'] = {**img(n + '_n'), 'scale': 1.0}
        if n == 'misto': q['alphaMode'] = 'MASK'; q['alphaCutoff'] = .45
        J['materials'].append(q)
    def acc(a, ct, ty, norm=False, mm=False, tgt=34962): d = {'bufferView': vista(a.tobytes(), tgt), 'componentType': ct, 'count': len(a), 'type': ty}; d.update({'normalized': True} if norm else {}); d.update({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if mm else {}); J['accessors'].append(d); return len(J['accessors']) - 1
    for nome, fs in moduli:
        prim = []
        for i, mt in enumerate(MATS):
            ff = [q for mm, q in fs if mm == mt]
            if not ff: continue
            ind = {}; idx = []; P = []
            for q in ff:
                for p, n, uv, c in q:
                    ch = (round(p.x, 5), round(p.y, 5), round(p.z, 5), round(n.x, 3), round(n.y, 3), round(n.z, 3), round(uv[0], 5), round(uv[1], 5), tuple(round(x, 2) for x in c))
                    if ch not in ind: ind[ch] = len(P); P.append((p, n, uv, c))
                    idx.append(ind[ch])
            at = {'POSITION': acc(np.array([tuple(p[0]) for p in P], 'f4'), 5126, 'VEC3', mm=True), 'NORMAL': acc(np.array([tuple(p[1]) for p in P], 'f4'), 5126, 'VEC3'), 'TEXCOORD_0': acc(np.array([p[2] for p in P], 'f4'), 5126, 'VEC2')}
            if mt not in ('scritta',): at['COLOR_0'] = acc((np.clip(np.array([tuple(p[3]) + (1.,) for p in P]), 0, 1) * 65535).astype('u2'), 5123, 'VEC4', True)
            prim.append({'attributes': at, 'indices': acc(np.array(idx, 'u4'), 5125, 'SCALAR', tgt=34963), 'material': i})
        J['meshes'].append({'name': nome, 'primitives': prim}); J['nodes'].append({'name': nome, 'mesh': len(J['meshes']) - 1}); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
    while len(buf) % 4: buf.append(0)
    J['buffers'] = [{'byteLength': len(buf)}]; js = json.dumps(J).encode(); js += b' ' * (-len(js) % 4); open(CASA + 'facciate.glb', 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(buf), 0x004E4942) + bytes(buf))
fine = []; meta = {}
for nome, (fn, k) in D.items():
    if SOLO and nome not in SOLO: continue
    tri = []
    for f in (1, 0):
        m = Mod(nome, f); fn(m); fs = occlusione(m, k); fine.append((nome if f else nome + '_medio', fs)); tri.append(len(fs))
        if f: P = [p[0] for _, q in fs for p in q]; mn = [min(p[a] for p in P) for a in range(3)]; mx = [max(p[a] for p in P) for a in range(3)]
    q = {'foro': list(k['foro']) if k['foro'] else None, 'spazio': [round(mx[0] - mn[0], 3), round(mx[1] - mn[1], 3), round(mx[2], 3)], 'limiti': [[round(x, 3) for x in mn], [round(x, 3) for x in mx]], 'tingi': k['tingi'], 'dove': k['dove'], 'triangoli': tri}
    for c in ('quota', 'luce', 'scritta', 'passo', 'appeso'): 
        if c in k: q[c] = k[c]
    meta[nome] = q; print(f"{nome:32s} {tri[0]:5d} {tri[1]:4d} {100 * tri[1] / tri[0]:.0f}%  {q['limiti']}")
scrivi(fine); json.dump({'moduli': meta}, open(CASA + 'meta.json', 'w')); print('totale', sum(len(f) for _, f in fine))
