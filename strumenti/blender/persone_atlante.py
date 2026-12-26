# Atlante unico di una persona: sistema le isole UV, copia le texture dei pezzi, aggiunge ombre, pieghe della stoffa e grana della pelle.
# Lo chiama persone_blender.py. Uso: persone_atlante.py base   (legge base.npz e base.txt, scrive base_c/_n/_a.png e base_uv.npy)
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
Image.MAX_IMAGE_PIXELS = None
base = sys.argv[1]; J = json.load(open(base + '.txt')); Z = np.load(base + '.npz'); C = J['conf']; P = J['parti']; O = {k: np.array(v) for k, v in J['ossa'].items()}; CO = {k: np.array(v) for k, v in J['code'].items()}
co, fv, uv, parte, nor, ao, cuoio = (Z[k] for k in ('co', 'fv', 'uv', 'parte', 'nor', 'ao', 'cuoio')); LATO = C.get('lato', 1024); rng = np.random.default_rng(abs(hash(C.get('seme', 7))) % 2**31 if not isinstance(C.get('seme', 7), int) else C.get('seme', 7))
uv = uv.astype('f8').copy(); pz = parte // 2; area = np.linalg.norm(np.cross(co[fv[:, 1]] - co[fv[:, 0]], co[fv[:, 2]] - co[fv[:, 0]]), axis=1) / 2
DENS = {'pelle': 1.0, 'occhi': 3.2, 'sopracciglia': 2.6, 'ciglia': 1.6, 'capelli': 1.25, 'scarpe': 1.15, 'occhiali': 1.0, 'cappello': .9}
# dopo la decimazione i vertici vicini in uv vanno riuniti, se no si vedono fessure
pi = fv.reshape(-1); ord_ = np.argsort(pi, kind='stable'); U_ = uv.reshape(-1, 2); tagli = np.nonzero(np.diff(pi[ord_]))[0] + 1
for g in np.split(ord_, tagli):
    a = U_[g]
    if (np.ptp(a, axis=0) < 1e-9).all(): continue
    fatto = np.zeros(len(g), bool)
    for i in range(len(g)):
        if fatto[i]: continue
        s = ~fatto & (np.abs(a - a[i]).max(1) < (.02 if P[pz[g[0] // 3]]['tipo'] == 'pelle' else .004)); U_[g[s]] = a[s].mean(0); fatto |= s
uv = U_.reshape(-1, 3, 2)
R = []  # rettangoli {parte, u0,v0,u1,v1 (uv di origine), k (pixel per unita uv), facce}
for k, p in enumerate(P):
    F = np.nonzero(pz == k)[0]
    if not len(F): continue
    U = uv[F]; U -= np.floor(U.mean(1).min(0) * 0 + np.floor(U.mean(1)))[:, None, :]; uv[F] = U
    if not p.get('dif'): R.append(dict(p=k, F=F, b=(0, 0, 1, 1), piatto=True, A=area[F].sum())); continue
    key = np.concatenate([np.repeat(fv[F].reshape(-1), 1)[:, None], np.round(U.reshape(-1, 2) * 8192)], 1).astype('i8'); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1, 3)
    n = inv.max() + 1; g = coo_matrix((np.ones(len(F) * 2), (np.r_[inv[:, 0], inv[:, 1]], np.r_[inv[:, 1], inv[:, 2]])), (n, n)); _, lab = connected_components(g, False); lf = lab[inv[:, 0]]
    I = [];
    for l in np.unique(lf): s = F[lf == l]; q = uv[s].reshape(-1, 2); I.append([*q.min(0), *q.max(0), s])
    if p['tipo'] in ('capelli', 'ciglia', 'sopracciglia'): I = [[min(i[0] for i in I), min(i[1] for i in I), max(i[2] for i in I), max(i[3] for i in I), F]]
    if p['tipo'] == 'capelli': b_ = I[0]; mu, mv = (b_[2] - b_[0]) * .05, (b_[3] - b_[1]) * .05; I = [[b_[0] - mu, b_[1] - mv, b_[2] + mu, b_[3] + mv, F]] # margine: da lontano i colori dei vicini colavano sulle ciocche
    if len(I) > 400: I = [[*uv[F].reshape(-1, 2).min(0), *uv[F].reshape(-1, 2).max(0), F]]
    cambia = True
    if p['tipo'] == 'pelle': cambia = False
    while cambia:
        cambia = False; I.sort(key=lambda i: -(i[2] - i[0]) * (i[3] - i[1])); J2 = []
        for i in I:
            for j in J2:
                w = min(i[2], j[2]) - max(i[0], j[0]); h = min(i[3], j[3]) - max(i[1], j[1])
                if w > 0 and h > 0 and w * h > .25 * (i[2] - i[0]) * (i[3] - i[1]) or (len(I) > 30 and (max(i[2], j[2]) - min(i[0], j[0])) * (max(i[3], j[3]) - min(i[1], j[1])) < 1.12 * ((i[2] - i[0]) * (i[3] - i[1]) + (j[2] - j[0]) * (j[3] - j[1]))): j[0], j[1], j[2], j[3] = min(i[0], j[0]), min(i[1], j[1]), max(i[2], j[2]), max(i[3], j[3]); j[4] = np.r_[j[4], i[4]]; cambia = True; break
            else: J2.append(i)
        I = J2
    for i in I:
        s = i[4]; u = uv[s]; e1, e2 = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; au = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2; d = DENS.get(p['tipo'], .62) * p.get('densita', 1); z = co[fv[s]].mean((0, 1))
        if p['tipo'] == 'pelle': d = C.get('dens_viso', 2.0) if z[2] > O['neck_01'][2] else (1.15 if abs(z[0]) > abs(O['hand_l'][0]) * .85 else .6)
        kk = np.sqrt(area[s].sum() / max(au.sum(), 1e-9)); kk = min(kk, 3 * np.sqrt(max(area[s].max(), 1e-9) / max(au.max(), 1e-9)) + kk * .5)
        X = co[fv[s]].reshape(-1, 3); kk = min(kk, 1.6 * np.linalg.norm(np.ptp(X, axis=0)) / max(i[2] - i[0], i[3] - i[1], 1e-6))
        R.append(dict(p=k, F=s, b=tuple(i[:4]), k=kk * d, piatto=False))
G = 3
def misure(s):
    o = []
    for r in R:
        if r['piatto']: o.append((max(10, int(np.sqrt(r['A']) * s * .45)), max(10, int(np.sqrt(r['A']) * s * .45)))) if r['A'] > .02 else o.append((12, 12))
        else: b = r['b']; o.append((max(5, int((b[2] - b[0]) * r['k'] * s)) + 2 * G, max(5, int((b[3] - b[1]) * r['k'] * s)) + 2 * G))
    return o
def impacca(m):
    sky = [(0, 0, LATO)]; pos = [None] * len(m)
    for i in sorted(range(len(m)), key=lambda i: (-m[i][1], -m[i][0])):
        w, h = m[i]; best = None
        for a in range(len(sky)):
            x = sky[a][0]
            if x + w > LATO: break
            y = 0; q = a
            while q < len(sky) and sky[q][0] < x + w: y = max(y, sky[q][1]); q += 1
            if y + h <= LATO and (best is None or y < best[1]): best = (x, y)
        if best is None: return None
        x, y = best; pos[i] = best; n = []
        for sx, sy, sw in sky:
            if sx + sw <= x or sx >= x + w: n.append((sx, sy, sw)); continue
            if sx < x: n.append((sx, sy, x - sx))
            if sx + sw > x + w: n.append((x + w, sy, sx + sw - x - w))
        n.append((x, y + h, w)); sky = sorted(n)
    return pos
lo, hi = 50, 9000
for _ in range(18):
    s = (lo + hi) / 2
    if impacca(misure(s)): lo = s
    else: hi = s
mis = misure(lo); pos = impacca(mis)
# ---------- copia delle texture
col = np.zeros((LATO, LATO, 4), 'f4'); col[..., 3] = 1; nrm = np.zeros((LATO, LATO, 2), 'f4'); ruv = np.full((LATO, LATO), .85, 'f4'); idp = np.full((LATO, LATO), -1); nuv = np.zeros((len(fv), 3, 2)); cache = {}
def tex(f, modo):
    if f not in cache: cache.clear(); cache[f] = Image.open(f).convert(modo)
    return cache[f]
def lum(a): return a[..., 0] * .3 + a[..., 1] * .59 + a[..., 2] * .11
RUV = {'pelle': .58, 'occhi': .06, 'capelli': .78, 'sopracciglia': .7, 'ciglia': .7, 'scarpe': .6, 'occhiali': .25}
V1_ = rng.random((24, 24, 24)).astype('f4')
def rumore(v, q): return nd.map_coordinates(v, q.T, order=1, mode='grid-wrap')
def vol(): v = rng.random((24, 24, 24)).astype('f4'); return v
for r, (w, h), (x, y) in zip(R, mis, pos):
    p = P[r['p']]; tipo = p['tipo']; b = r['b']; F = r['F']; b = (b[0], b[1], max(b[2], b[0] + 1e-4), max(b[3], b[1] + 1e-4)); iw, ih = w - 2 * G, h - 2 * G; su, sv = (b[2] - b[0]) / iw, (b[3] - b[1]) / ih
    nuv[F, :, 0] = (x + G + (uv[F, :, 0] - b[0]) / su) / LATO; nuv[F, :, 1] = 1 - (y + G + (b[3] - uv[F, :, 1]) / sv) / LATO
    S = np.s_[y:y + h, x:x + w]; idp[S] = r['p']; ruv[S] = p.get('ruvido', RUV.get(tipo, .88))
    if r['piatto']: col[S][..., :3] = np.array(p.get('colore', (.5, .5, .5)), 'f4') ** (1 / 2.2); continue
    t = tex(p['dif'], 'RGBA'); W, H = t.size; box = ((b[0] - G * su) * W, (1 - b[3] - G * sv) * H, (b[2] + G * su) * W, (1 - b[1] + G * sv) * H)
    def ritaglia(t):
        W, H = t.size; bx = [(b[0] - G * su) * W, (1 - b[3] - G * sv) * H, (b[2] + G * su) * W, (1 - b[1] + G * sv) * H]
        x0, y0, x1, y1 = int(np.floor(bx[0])) - 1, int(np.floor(bx[1])) - 1, int(np.ceil(bx[2])) + 1, int(np.ceil(bx[3])) + 1
        if x0 < 0 or y0 < 0 or x1 > W or y1 > H: a = np.asarray(t)[np.ix_(np.arange(y0, y1) % H, np.arange(x0, x1) % W)]; t = Image.fromarray(a); bx = [bx[0] - x0, bx[1] - y0, bx[2] - x0, bx[3] - y0]
        return np.asarray(t.resize((w, h), Image.LANCZOS if (bx[2] - bx[0]) / w > .8 else Image.BICUBIC, box=tuple(bx)), 'f4') / 255
    a = ritaglia(t).copy(); col[S] = a; r['S'] = S
    if p.get('nor'): cache.clear(); n = ritaglia(tex(p['nor'], 'RGB')) * 2 - 1; nz = np.clip(n[..., 2], .25, 1); nrm[S] = np.stack([n[..., 0] / nz, n[..., 1] / nz], -1) * p.get('forza_n', 1)
# ---------- mappa delle posizioni
pm = np.zeros((LATO, LATO, 3), 'f4'); am = np.ones((LATO, LATO), 'f4'); cm = np.zeros((LATO, LATO), 'f4'); alto = np.zeros((LATO, LATO), 'i1'); cop = np.zeros((LATO, LATO), bool)
px = np.stack([nuv[..., 0] * LATO, (1 - nuv[..., 1]) * LATO], -1)
for f in range(len(fv)):
    a, b_, c = px[f]; x0, y0 = np.floor(px[f].min(0)).astype(int) ; x1, y1 = np.ceil(px[f].max(0)).astype(int); x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, LATO), min(y1, LATO)
    if x1 <= x0 or y1 <= y0: continue
    d = (b_[0] - a[0]) * (c[1] - a[1]) - (b_[1] - a[1]) * (c[0] - a[0])
    if abs(d) < 1e-6: continue
    X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); w1 = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / d; w2 = ((b_[0] - a[0]) * (Y - a[1]) - (b_[1] - a[1]) * (X - a[0])) / d; w0 = 1 - w1 - w2; q = (w0 > -.02) & (w1 > -.02) & (w2 > -.02)
    if not q.any(): continue
    ys, xs = np.nonzero(q); W = np.stack([w0[q], w1[q], w2[q]], 1); i = fv[f]; pm[ys + y0, xs + x0] = W @ co[i]; am[ys + y0, xs + x0] = W @ ao[i]; cm[ys + y0, xs + x0] = W @ cuoio[i]; alto[ys + y0, xs + x0] = 1 - parte[f] % 2; cop[ys + y0, xs + x0] = True
ix = nd.distance_transform_edt(~cop, return_distances=False, return_indices=True); pieno = (ix[0], ix[1]); 
stessa = idp[pieno] == idp; pm = pm[pieno]; am = nd.gaussian_filter(np.where(stessa, am[pieno], 1), 1); cm = np.where(stessa, cm[pieno], 0); alto = alto[pieno]
# ---------- colori
def lin(c): return np.array(c, 'f4') ** (1 / 2.2)
# sul petto della camicia da uomo le ombre delle tasche sembravano quelle di un seno: li' si schiarisce
for k, p in enumerate(P):
    if p.get('id') != 'elvs_male_shirt_untucked_bd1': continue
    ls = lambda q: (lambda s: s * s * (3 - 2 * s))(np.clip(q, 0, 1)); w = (idp == k) * (pm[..., 1] < O['spine_02'][1]) * ls((pm[..., 2] - O['spine_01'][2] - .03) / .05) * ls((O['neck_01'][2] - .02 - pm[..., 2]) / .05) * ls((.22 - np.abs(pm[..., 0])) / .05); am = am * (1 - w) + w * np.maximum(am, .95)
COLC = C.get('colore_capelli', (.05, .035, .025)); TINGE = C.get('tinge_capelli', True)
for k, p in enumerate(P):
    q = idp == k; t = p['tipo']; v = q & cop
    if not v.any(): continue
    a = col[q]; L = lum(a)
    if t in ('capelli', 'sopracciglia'):
        al = col[v][:, 3]; me_ = (lum(col[v]) * al).sum() / max(al.sum(), 1); g = np.clip(.55 + (L / max(me_, .02) - 1) * p.get('contrasto', .6 if t == 'capelli' else .1), .12, 1)
        if TINGE: col[q, :3] = (g * 1.25).clip(0, 1)[:, None]
        else: col[q, :3] = ((g / .55)[:, None] * lin(COLC)).clip(0, 1)
        if t == 'sopracciglia': col[q, 3] = (a[:, 3] * C.get('folte', 1.25)).clip(0, 1)
        else: col[q, 3] = ((a[:, 3] * 1.2 - .4) * 2.6 + .4).clip(0, 1)
        continue
    if t == 'ciglia': col[q, :3] = .04; col[q, 3] = (a[:, 3] * C.get('forza_ciglia', 1.0)).clip(0, 1); continue
    col[q, 3] = 1
    if t == 'occhi': l_ = L[:, None]; col[q, :3] = ((l_ + (a[:, :3] - l_) * C.get('sat_occhi', .6)) * [.86, .84, .82]).clip(0, 1); continue
    if t == 'pelle':
        col[q, :3] = (a[:, :3] * np.array(p.get('molt', (.95, .90, .84)))).clip(0, 1); m_ = col[v][:, :3].mean(0); sat = p.get('sat', .84); L2 = lum(col[q])[:, None]; col[q, :3] = (L2 + (col[q, :3] - L2) * sat).clip(0, 1)
        c = cm[q][:, None] * .82; col[q, :3] = col[q, :3] * (1 - c) + c * col[q, :3] * (np.array([.42, .36, .32]) if TINGE else (lin(COLC) * 1.25).clip(0, 1)); continue
    if not p.get('dif'): continue
    c = p.get('colore'); rif = np.median(lum(col[v]))
    zone = [(q & (alto == s), c[1 - s] if c and isinstance(c[0], (list, tuple)) else c, p.get('tinta') and (p['tinta'] != 'solo_maglia' or s)) for s in (1, 0)] if t == 'completo' else [(q, c, p.get('tinta'))]
    for z_, cc, ti in zone:
        if not z_.any(): continue
        a = col[z_]; L = lum(a)[:, None]; vz = z_ & cop; rif = max(np.median(lum(col[vz])) if vz.any() else .5, .03)
        if ti: g = ((L / rif - 1) * p.get('dettaglio', .8) * min(1, .35 + rif) + 1) * .84; col[z_, :3] = g.clip(0, 1)
        elif cc and p.get('soglia'):  # cambia solo le parti colorate
            mx, mn = a[:, :3].max(1), a[:, :3].min(1); s = np.clip(((mx - mn) / np.maximum(mx, .05) - p['soglia']) * 6, 0, 1)[:, None] if p['soglia'] > 0 else np.maximum(np.clip((-p['soglia'] - L) * 6, 0, 1), np.clip((((mx - mn) / np.maximum(mx, .05)) - .35) * 6, 0, 1)[:, None]); sm = s[:, 0] > .5; r_ = max(np.median(L[sm]) if sm.any() else rif, .03); col[z_, :3] = (a[:, :3] * (1 - s) + s * np.clip(1 + (L / r_ - 1) * .35, .8, 1.4) * lin(cc)).clip(0, 1)
            if p.get('sotto'): s = np.clip(((np.minimum(a[:, 0], a[:, 2]) - a[:, 1]) / np.maximum(mx, .05) - p['soglia']) * 9, 0, 1)[:, None]; col[z_, :3] = np.clip(1 + (L / r_ - 1) * .35, .8, 1.4) * lin(cc); b_ = col[z_, :3]; k_ = np.clip(1 + (L / r_ - 1) * .1, .85, 1.1); col[z_, :3] = b_ * s + (1 - s) * lin(p['sotto']) * k_  # quello che sta sotto la giacca
        elif cc: col[z_, :3] = ((1 + (L / rif - 1) * p.get('dettaglio', .7)) * lin(cc)).clip(0, 1)
from scipy.spatial import cKDTree
def massa_piena(b_, massa, ov, od, U, lato):
    sg = b_['sotto']; return np.maximum(*[massa([U[152] + [-7 * np.sign(U[g_[0]][0]), -20 * sg]] + [lato(i, 7, -(20 * sg if k < 4 else 14 * sg if k < 7 else 0)) for k, i in enumerate(o_)] + [lato(g_[0], -10)] + [lato(g_[1], -9), lato(g_[2], -9)] + [lato(i) for i in g_[3:]] + [U[164] - [7 * np.sign(U[g_[0]][0]), 0]], b_.get('sfuma', 5.)) for o_, g_ in ((ov, (127, 137, 177, 215, 212, 57, 186, 92, 165, 167)), (od, (356, 366, 401, 435, 432, 287, 410, 322, 391, 393)))])
def dipinti(t):
    A, B = Z[t + '_co'], Z[t + '_uv']; n = 16; g = np.array([(i / n, j / n) for i in range(n + 1) for j in range(n + 1 - i)]); W = np.c_[1 - g.sum(1), g]; return cKDTree(np.einsum('wk,tkc->wtc', W, A).reshape(-1, 3)), np.einsum('wk,tkc->wtc', W, B).reshape(-1, 2), np.asarray(Image.open(str(Z[t + '_tex'])).convert('RGBA'), 'f4') / 255
for k, p in enumerate(P):
    if p['tipo'] != 'pelle': continue
    q = np.nonzero(((idp == k) & cop).ravel())[0]; X = pm.reshape(-1, 3)[q]; c = col.reshape(-1, 4); f = np.linalg.norm(X - O['head'], axis=1) < .25; q, X = q[f], X[f]
    if 'sopracciglia_co' in Z:
        if C.get('spesse'): # sopracciglia folte: si allargano di qualche millimetro intorno ai peli della libreria
            T, U, I = dipinti('sopracciglia'); al = nd.map_coordinates(I[..., 3], [((1 - U[:, 1]) * I.shape[0]) % I.shape[0], (U[:, 0] * I.shape[1]) % I.shape[1]], order=1, mode='nearest'); d = np.minimum(cKDTree(T.data[al > .45]).query(X, distance_upper_bound=.02)[0], .02); m = (np.exp(-(d / C['spesse']) ** 2) * (.55 + .6 * rumore(V1_, X * [5200, 1200, 3600] / 3))).clip(0, .9)[:, None]; c[q, :3] = c[q, :3] * (1 - m) + m * lin(C.get('colore_sopracciglia', (.045, .03, .022)))
        T, U, I = dipinti('sopracciglia'); d, i = T.query(X, distance_upper_bound=.006); s = np.isfinite(d); u = U[i[s]]; al = nd.map_coordinates(I[..., 3], [((1 - u[:, 1]) * I.shape[0]) % I.shape[0], (u[:, 0] * I.shape[1]) % I.shape[1]], order=1, mode='nearest'); al = (al * C.get('folte', 1.15)).clip(0, .92)[:, None]; cs = lin(C.get('colore_sopracciglia', (.045, .03, .022))); c[q[s], :3] = c[q[s], :3] * (1 - al) + cs * al
    if 'ciglia_co' in Z: T, U, I = dipinti('ciglia'); d, i = T.query(X, distance_upper_bound=.006); c[q, :3] *= (1 - C.get('kajal', .55) * np.exp(-(np.minimum(d, 1) / .0016) ** 2))[:, None]
    if C.get('labbra') and C.get('punti'): # rossetto: colore sulle labbra
        Lp = np.array(C['punti']); LB = [61, 40, 39, 37, 0, 267, 269, 270, 291, 321, 405, 314, 17, 84, 181, 91, 78, 80, 81, 82, 13, 312, 311, 310, 308, 318, 402, 317, 14, 87, 178, 88]; OV = Lp[LB[:16]][:, [0, 2]]; Xp = X[:, [0, 2]]; din = np.zeros(len(X), bool)
        for i in range(16): (x1, z1), (x2, z2) = OV[i], OV[(i + 1) % 16]; f_ = ((z1 > Xp[:, 1]) != (z2 > Xp[:, 1])); din[f_] ^= Xp[f_, 0] < (x2 - x1) * (Xp[f_, 1] - z1) / (z2 - z1 + 1e-12) + x1
        ds = np.min([np.linalg.norm(Xp - (OV[i] + (OV[(i + 1) % 16] - OV[i]) * k_), axis=1) for i in range(16) for k_ in (0, .33, .66)], 0); m = (np.where(din, .5 + ds / .0016, .5 - ds / .0016).clip(0, 1) * (X[:, 1] < Lp[61, 1] + .012))[:, None] * C['labbra'][3]; lu = lum(c[q])[:, None] if c.ndim == 2 else None; b_ = c[q, :3]; g_ = b_.mean(1, keepdims=True); c[q, :3] = b_ * (1 - m) + m * lin(C['labbra'][:3]) * (g_ / max(float(np.median(g_[din])) if din.any() else .3, .05)).clip(.6, 1.4)
    if C.get('rossore') and C.get('punti'): # guance, naso e fronte piu' colorite
        Lp = np.array(C['punti']); m = sum(k_ * np.exp(-(np.linalg.norm(X - Lp[i], axis=1) / r_) ** 2) for i, k_, r_ in ((50, 1, .024), (280, 1, .024), (4, .8, .013), (151, .45, .035))).clip(0, 1)[:, None] * C['rossore']; c[q, :3] = (c[q, :3] * (1 - m * np.array([.02, .17, .16]))).clip(0, 1)
    if C.get('punti') and C.get('barba'):  # barba disegnata sui punti misurati del viso, srotolato intorno alla testa
        b_ = C['barba']; Lp = np.array(C['punti']); cy = O['head'][1]; ro = lambda X: np.stack([np.arctan2(X[:, 0], cy - X[:, 1]) * 90, X[:, 2] * 1000], -1); U, Q = ro(Lp), ro(X)
        def massa(pol, s=2.2): # dentro 1, fuori 0, bordo morbido di s mm
            pol = np.array(pol); A, B = pol, np.roll(pol, -1, 0); d = np.full(len(Q), 1e9)
            for a_, c_ in zip(A, B): v = c_ - a_; u = np.clip(((Q - a_) @ v) / max(v @ v, 1e-9), 0, 1); d = np.minimum(d, np.linalg.norm(Q - a_ - u[:, None] * v, axis=1))
            dentro = np.zeros(len(Q), bool)
            for a_, c_ in zip(A, B): dentro ^= ((a_[1] > Q[:, 1]) != (c_[1] > Q[:, 1])) & (Q[:, 0] < (c_[0] - a_[0]) * (Q[:, 1] - a_[1]) / (c_[1] - a_[1] if c_[1] != a_[1] else 1e-9) + a_[0])
            return 1 / (1 + np.exp(np.clip(-np.where(dentro, d, -d) / s * 2, -50, 50)))
        def lato(i, dx=0, dz=0): return U[i] + [dx * np.sign(U[i][0]), dz]
        ov = [152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234]; od = [152, 377, 400, 378, 379, 365, 397, 288, 361, 323, 454]; tot = np.zeros(len(Q))
        for o_, gu in ((ov, (127, 137, 177, 215, 212, 57, 186, 92, 165, 167)), (od, (356, 366, 401, 435, 432, 287, 410, 322, 391, 393))):
            tot = np.maximum(tot, massa([U[152] + [-7 * np.sign(U[gu[0]][0]), -20]] + [lato(i, 9, -(20 if k < 4 else 14 if k < 7 else 0)) for k, i in enumerate(o_)] + [lato(gu[0], 6, 18), lato(gu[0], -11, 18), lato(gu[1], -2 - 9 * b_.get('guance', 0)), lato(gu[2], -6 - 8 * b_.get('guance', 0))] + [lato(i) for i in gu[3:]] + [U[164] - [7 * np.sign(U[gu[0]][0]), 0]], b_.get('sfuma', 2.2)))
        if b_.get('linea'): # barba a linea: solo lungo la mascella, baffi, pizzetto; guance e mento quasi liberi
            L = b_['linea']; piena = tot; tot = massa_piena(b_, massa, ov, od, U, lato) if b_.get('sotto') else tot; tot = tot * b_.get('velo', .22)
            for o_, bf in ((ov, (57, 186, 92, 165, 167, 164, 0, 37, 39, 40, 61)), (od, (287, 410, 322, 391, 393, 164, 0, 267, 269, 270, 291))):
                s_ = np.sign(U[bf[0]][0]); sg = b_.get('sotto', 1.); fuori = [U[152] + [-7 * s_, -20 * sg]] + [lato(i, 9, -(20 * sg if k < 4 else 14 * sg if k < 7 else 0)) for k, i in enumerate(o_)]
                dentro_ = [lato(o_[10], -9 * L), lato(o_[9], -10 * L), lato(o_[8], -11 * L), lato(o_[7], -12 * L), lato(o_[6], -13 * L, 6 * L), lato(o_[5], -9 * L, 12 * L), lato(o_[4], -5 * L, 14 * L), lato(o_[3], 0, 15 * L), lato(o_[2], 0, 16 * L), U[152] + [-7 * s_, 17 * L]]
                tot = np.maximum(tot, massa(fuori + dentro_, 4.5)); tot = np.maximum(tot, massa([U[i] for i in bf], 2.)); a_, c_ = U[bf[0]] + [2 * s_, 0], U[o_[3]] + [0, 12]; v = c_ - a_; u = np.clip(((Q - a_) @ v) / (v @ v), 0, 1); tot = np.maximum(tot, b_.get('angolo', .55) * np.exp(-(np.linalg.norm(Q - a_ - u[:, None] * v, axis=1) / b_.get('largo_angolo', 5.)) ** 2))
        labbra = massa([U[i] for i in (61, 40, 39, 37, 0, 267, 269, 270, 291, 321, 405, 314, 17, 84, 181, 91)], 1.2); sotto = massa([U[i] for i in (43, 91, 181, 84, 17, 314, 405, 321, 273, 422, 262, 428, 199, 208, 32, 202)], 3.); mosca = np.exp(-(((Q - U[18]) / [5, 6]) ** 2).sum(1)); naso = massa([U[i] for i in (98, 97, 2, 326, 327, 278, 1, 48)], 1.5)
        guancia = np.clip((np.abs(Q[:, 0]) - 20) / 30, 0, 1); alto_ = np.clip((Q[:, 1] - U[61][1]) / 40, 0, 1); den = tot * (1 - labbra) * (1 - naso) * (1 - sotto * b_.get('chiaro', .72)) * (1 - .4 * guancia * alto_); den = np.maximum(den, mosca * .6 * (1 - labbra)); peli = rumore(V1_, X * [2600, 2600, 520] / 3) * .6 + rumore(V1_, X * [5200, 5200, 1000] / 3 + .3) * .4
        m = np.clip(den * (1.25 * b_.get('forza', 1)) - (1 - np.clip((peli - .22) / .5, 0, 1)) * .62, 0, 1) * .93 + den * .16; m = m.clip(0, .95)[:, None]; bg = b_.get('grigio', 0) * np.clip((U[17][1] - Q[:, 1]) / 14, 0, 1)[:, None] * (rumore(V1_, X * [3900, 3900, 700] / 3 + .5)[:, None] > .56); c[q, :3] = c[q, :3] * (1 - m) + m * (lin(b_.get('colore', (.030, .019, .013))) * (1 - bg) + bg * lin((.20, .18, .16)))
    elif C.get('barba'):  # barba corta: mento, mascella, baffi, basette; niente labbra
        b_ = C['barba']; yf = X[X[:, 2] > O['head'][2]][:, 1].min(); r_ = X[:, 1] - yf; z = X[:, 2] - O['head'][2]; sm = lambda a, x, y: np.clip((a - x) / (y - x), 0, 1); su = b_.get('su', -.012) + np.clip(r_ - .055, 0, .06) * 1.1; m = sm(z, su + .008, su - .008) * sm(z - np.clip(.07 - r_, -.05, 0) * .5, -.115, -.095) * sm(r_, .128, .115); a = c[q, :3]; rs = a[:, 0] - (a[:, 1] + a[:, 2]) / 2; ro = max(.11, float(np.median(rs[(z > .02) & (z < .08) & (r_ < .06)])) + .035) if b_.get('vera') else .11; lab = sm(rs, ro + .06, ro); gr = rumore(V1_, X * [2600, 2600, 700] / 3); m = m * lab * (.55 + .75 * gr) * b_.get('forza', .7); m = m.clip(0, .93)[:, None]; bg = b_.get('grigio', 0) * sm(z, -.045, -.085)[:, None] * (rumore(V1_, X * [1900, 1900, 500] / 3 + .5)[:, None] > .5); c[q, :3] = a * (1 - m) + m * (lin(b_.get('colore', (.045, .028, .018))) * (1 - bg) + bg * lin((.22, .20, .18)))
# attaccatura dei capelli sfumata sulla pelle: senza, il bordo delle ciocche e' un taglio a seghetto
if C.get('attaccatura'):
    kc = [k for k, p in enumerate(P) if p['tipo'] == 'capelli']; F = np.isin(pz, kc); W = rng.dirichlet((1, 1, 1), (F.sum(), 14)); A = np.einsum('fnk,fkc->fnc', W, co[fv[F]]).reshape(-1, 3); B = np.einsum('fnk,fkc->fnc', W, nuv[F]).reshape(-1, 2)
    al = col[np.clip(((1 - B[:, 1]) * LATO).astype(int), 0, LATO - 1), np.clip((B[:, 0] * LATO).astype(int), 0, LATO - 1), 3]; T = cKDTree(A[al > .6])
    for k, p in enumerate(P):
        if p['tipo'] != 'pelle': continue
        q = np.nonzero(((idp == k) & cop).ravel())[0]; X = pm.reshape(-1, 3)[q]; s = (np.linalg.norm(X - O['head'], axis=1) < .25) & (X[:, 2] > O['head'][2] + .02); q, X = q[s], X[s]; d = np.minimum(T.query(X, k=12)[0][:, -1], .05); m = np.exp(-(np.maximum(d - .003, 0) / .0075) ** 1.3) * (.45 + .75 * rumore(V1_, X * [2400, 900, 900] / 3)); m = (m * C['attaccatura']).clip(0, .94)[:, None]; c = col.reshape(-1, 4); c[q, :3] = c[q, :3] * (1 - m) + m * lin(COLC) * .9
# ---------- pittura per posizione (bande, bottoni...)
def disegno(n):
    """disegni nostri, fatti a linee: 1 = inchiostro"""
    from PIL import ImageDraw, ImageFont
    W, H = 400, 600; im = Image.new('L', (W, H), 0); D = ImageDraw.Draw(im); ln = lambda P_, s=9: D.line([tuple(q) for q in P_], fill=255, width=s, joint='curve')
    arco = lambda cx, cy, rx, ry, a0, a1, s=9: ln([(cx + rx * np.cos(a), cy + ry * np.sin(a)) for a in np.linspace(np.radians(a0), np.radians(a1), 24)], s)
    if n == 'mixo':
        im = Image.new('L', (600, 300), 0); D = ImageDraw.Draw(im); L_ = lambda P_, s: D.line(P_, fill=255, width=s, joint='curve')
        L_([(30, 205), (30, 120), (75, 180), (120, 120), (120, 205)], 10); L_([(165, 120), (165, 205)], 10); L_([(215, 105), (375, 280)], 20); L_([(400, 15), (215, 285)], 20); D.ellipse((425, 120, 515, 205), outline=255, width=10); L_([(445, 80), (475, 103)], 10)
    elif n == 'donna': # profilo di donna col fiore, capelli e fiamme
        ln([(120, 60), (95, 120), (80, 160), (62, 195), (82, 205), (76, 225), (86, 238), (80, 255), (105, 280), (150, 285), (165, 330)]); arco(108, 158, 20, 9, 180, 360, 8); arco(230, 150, 34, 34, 0, 360)
        for k_ in range(7): a = k_ * 2 * np.pi / 7; arco(230 + 72 * np.cos(a), 150 + 72 * np.sin(a), 36, 36, np.degrees(a) - 115, np.degrees(a) + 115)
        for k_ in range(5): arco(200 + k_ * 9, 250 + k_ * 22, 95 - k_ * 6, 90, 300, 440, 11)
        ln([(150, 40), (175, 5), (190, 60)]); ln([(260, 45), (300, 0), (300, 80)])
        for x, h_ in ((60, 420), (115, 360), (170, 430), (225, 370), (280, 420), (330, 380)): ln([(x, 590), (x - 28, 520), (x + 4, 460), (x, h_)], 11); ln([(x, h_), (x + 32, 480), (x + 20, 540), (x + 44, 590)], 11)
        im = Image.fromarray(np.maximum(np.asarray(im), (nd.gaussian_filter(np.asarray(im, 'f4'), 14) * .9).clip(0, 110).astype('u1')))
    elif n == 'inlab': im = Image.open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'disegni/inlab.png')).convert('L')
    elif n == 'rosa': # rosa ricamata: petali
        im = Image.new('L', (400, 400), 0); D = ImageDraw.Draw(im)
        for k_ in range(7): a = k_ * 2 * np.pi / 7; x, y = 200 + 62 * np.cos(a), 150 + 58 * np.sin(a); D.ellipse((x - 58, y - 54, x + 58, y + 54), fill=255)
        for q_, s_ in ((78, 12), (48, 11), (22, 9)): D.arc((200 - q_, 150 - q_ * .9, 200 + q_, 150 + q_ * .9), 20 + q_, 330 + q_, fill=70, width=s_)
    elif n == 'foglie':
        im = Image.new('L', (400, 400), 0); D = ImageDraw.Draw(im); D.line([(200, 250), (205, 385)], fill=255, width=13)
        for x, y in ((90, 285), (310, 285), (125, 345), (285, 350)): D.polygon([(203, 300), ((x + 203) / 2, y - 45), (x, y), ((x + 203) / 2, y + 25)], fill=255)
    elif n == 'volute': # ali e volute sfumate
        for k_ in range(6): arco(190, 130 + k_ * 30, 150 - k_ * 14, 100, 195 + k_ * 6, 330, 13)
        for k_ in range(4): arco(210, 400 + k_ * 26, 120 - k_ * 20, 110, 20, 210 - k_ * 14, 12)
        ln([(90, 180), (150, 300), (130, 420), (220, 560)], 14); im = Image.fromarray(np.maximum(np.asarray(im), (nd.gaussian_filter(np.asarray(im, 'f4'), 18) * 1.2).clip(0, 135).astype('u1')))
    return np.asarray(im, 'f4') / 255
def timbra(d, X):
    """dove cade il disegno d sui punti X: opacita' 0-1. 'petto' = proiettato da davanti; 'osso' = avvolto intorno al braccio"""
    I = disegno(d['cosa']); h_, w_ = I.shape
    if 'x' in d: u = (X[:, 0] - d['x']) / d['largo'] + .5; z0 = O['spine_03'][2] + d.get('dz', 0); v = (z0 - X[:, 2]) / (d['largo'] * h_ / w_) + .5; ok = X[:, 1] < O['spine_01'][1]
    else:
        A, B = O[d['osso'][0]], O[d['osso'][1]]; ax = B - A; L_ = np.linalg.norm(ax); ax = ax / L_; s_ = np.sign(A[0]); f_ = np.array([s_ * d.get('fuori', .6), -1., 0]); f_ -= ax * (f_ @ ax); f_ /= np.linalg.norm(f_); g_ = np.cross(ax, f_) * s_; Y = X - A; t_ = Y @ ax; R_ = Y - t_[:, None] * ax; ang = np.arctan2(R_ @ g_, R_ @ f_); r_ = np.linalg.norm(R_, axis=1)
        u = ang * .045 * s_ * d.get('verso', 1) / d['largo'] + .5; v = (t_ / L_ - d['da']) / (d['a'] - d['da']); ok = (r_ < .11) & (np.sign(X[:, 0]) == s_)
    ok &= (u > 0) & (u < 1) & (v > 0) & (v < 1); o = np.zeros(len(X), 'f4'); o[ok] = nd.map_coordinates(I, [v[ok] * (h_ - 1), u[ok] * (w_ - 1)], order=1); return o
for k, p in enumerate(P):
    for d in p.get('dipingi', []):
        q = idp == k; X = pm[q]
        if d['fai'] == 'timbro': m_ = (timbra(d, X) * d.get('forza', .75))[:, None]; col[q, :3] = col[q, :3] * (1 - m_) + m_ * lin(d.get('colore', (.02, .025, .03))); continue
        if d['fai'] == 'banda':  # riga lungo il fianco dei pantaloni
            z = X[:, 2]; hip, kn, an = O['thigh_l'], O['calf_l'], O['foot_l']; cy = np.interp(z, [an[2], kn[2], hip[2]], [an[1], kn[1], hip[1]]); cx = np.interp(z, [an[2], kn[2], hip[2]], [an[0], kn[0], hip[0]]); s = (np.abs(X[:, 1] - cy) < d['largo'] / 2) & (np.abs(X[:, 0]) > cx) & (np.abs(X[:, 0]) < cx + .15) & (z < hip[2] + .12) & (alto[q] == 0)
        elif d['fai'] == 'girocollo': s = (np.abs(X[:, 0]) < .19) & (X[:, 2] < O['neck_01'][2] + d.get('su', .02) + (X[:, 1] - O['neck_01'][1]) * .55)
        elif d['fai'] == 'fascia': s = (X[:, 2] > d['z0']) & (X[:, 2] < d['z1'])
        elif d['fai'] == 'attorno':  # banda che gira attorno a un pezzo del corpo: osso di partenza e d'arrivo, da..a lungo l'osso, entro 'largo' dal suo asse
            A_ = np.array(O[d['osso'][0]]); B_ = np.array(O[d['osso'][1]]); D_ = B_ - A_; t_ = ((X - A_) @ D_) / (D_ @ D_); s = (t_ > d['da']) & (t_ < d['a']) & (np.linalg.norm(X - A_ - t_[:, None] * D_, axis=1) < d.get('largo', .11))
        elif d['fai'] == 'bottoni': zz = X[:, 2] / d['passo']; s = np.zeros(len(X), bool); [np.logical_or(s, (np.hypot(X[:, 0] - x, ((zz - np.floor(zz)) - .5) * d['passo']) < .0085) & (X[:, 1] < O['spine_01'][1]) & (X[:, 2] > O['pelvis'][2]) & (X[:, 2] < O['spine_03'][2] + .1), out=s) for x in d['x']]
        elif d['fai'] == 'riga': s = (np.abs(X[:, 0] - d.get('x', 0)) < d['largo'] / 2) & (X[:, 1] < O['spine_01'][1]) & (X[:, 2] > d.get('z0', 0))
        i = np.nonzero(q.ravel())[0][s]; c = col.reshape(-1, 4); lu = lum(c[i])[:, None]; c[i, :3] = lin(d['colore']) * (.75 + .25 * np.clip(lu / max(np.median(lu), .02), 0, 2)) if len(i) else c[i, :3]; ruv.reshape(-1)[i] = d.get('ruvido', .6)
# ---------- pieghe della stoffa e grana della pelle, come rilievo
h = np.zeros((LATO, LATO), 'f4'); V1, V2, V3 = vol(), vol(), vol()
def rumore(v, q): return nd.map_coordinates(v, q.T, order=1, mode='grid-wrap')
def liscio(v, q): return .5 * rumore(v, q) + .5 * rumore(v, q + .37)
V1, V2, V3 = (nd.zoom(np.pad(x, 2, mode='wrap'), 3, order=3)[6:78, 6:78, 6:78] for x in (V1, V2, V3))
OS = [('upperarm_l', 'lowerarm_l'), ('lowerarm_l', 'hand_l'), ('thigh_l', 'calf_l'), ('calf_l', 'foot_l'), ('pelvis', 'spine_03')]
for k, p in enumerate(P):
    f = p.get('pieghe', {'maglia': .8, 'pantaloni': .8, 'completo': .35, 'abito': .55}.get(p['tipo'], 0)); q = idp == k
    if not f or not q.any(): continue
    X = pm[q].astype('f8').copy(); lato_ = np.sign(X[:, 0]); X[:, 0] = np.abs(X[:, 0]); best = np.full(len(X), 9.); T = np.zeros(len(X)); AX = np.zeros((len(X), 3)); lungo = np.zeros(len(X)); quale = np.zeros(len(X), int)
    for j, (a, b_) in enumerate(OS):
        A, B = O[a] * [1, 1, 1], O[b_] * [1, 1, 1]; d = B - A; Ln = np.linalg.norm(d); d = d / Ln; t = (X - A) @ d; D = np.linalg.norm(X - A - np.clip(t, 0, Ln)[:, None] * d, axis=1) - (.09 if j == 4 else 0); s = D < best; best[s] = D[s]; AX[s] = d; T[s] = t[s]; lungo[s] = Ln; quale[s] = j
    along = np.einsum('ij,ij->i', X, AX); tr = X - along[:, None] * AX; seg = np.where(lato_ < 0, 7.7, 0)
    # pieghe ad anello vicino a gomiti, ginocchia, polsi e caviglie; ampie sul busto
    vicino = np.where((quale == 0) | (quale == 2), np.exp(-((T - lungo) / .07) ** 2), 0) + np.where((quale == 1) | (quale == 3), np.exp(-(T / .07) ** 2) + .9 * np.exp(-((T - lungo) / .06) ** 2), 0); amp = .28 + .9 * np.clip(vicino, 0, 1); amp = np.where(quale == 4, .42 + .5 * np.exp(-((X[:, 2] - O['spine_01'][2]) / .06) ** 2), amp); amp = np.where((quale == 2) & (T < .1), .8, amp)
    Q = tr * 3 * 11 + (along[:, None] * AX) * 3 * 34 + seg[:, None]; Q2 = Q + 9 * (rumore(V2, Q * .35) - .5)[:, None]; n1 = 1 - np.abs(2 * liscio(V1, Q2) - 1); n2 = liscio(V3, X * 3 * 9 + seg[:, None]); H = (n1 ** 2 * .75 + n2 * .6) * amp * .0042 * f; h[q] = H
hs = nd.gaussian_filter(h, 1.0)
gy, gx = np.gradient(hs); dx = np.linalg.norm(np.gradient(pm, axis=1), axis=2); dy = np.linalg.norm(np.gradient(pm, axis=0), axis=2); bordo = nd.maximum_filter(idp, 3) != nd.minimum_filter(idp, 3)
sal = (dx > .02) | (dy > .02) | bordo; mx = np.where(sal, 1, np.clip(nd.median_filter(dx, 5), 2e-4, None)); my = np.where(sal, 1, np.clip(nd.median_filter(dy, 5), 2e-4, None)); fx, fy = np.clip(-gx / mx, -.9, .9), np.clip(gy / my, -.9, .9)
nrm[..., 0] += fx; nrm[..., 1] += fy
cav = hs - nd.gaussian_filter(hs, 9); col[..., :3] *= (1 + np.clip(cav / .0016, -1, 1) * .16)[..., None]
pe = np.zeros((LATO, LATO), bool)
for k, p in enumerate(P):
    if p['tipo'] == 'pelle': pe |= idp == k
if pe.any(): L = nd.gaussian_filter(lum(col), .6); d = (L - nd.gaussian_filter(L, 4)) * pe; gy, gx = np.gradient(d); gr = C.get('grana', 3.2) * LATO / 1024; nrm[..., 0] += np.clip(-gx * gr, -.3, .3) * pe; nrm[..., 1] += np.clip(gy * gr, -.3, .3) * pe
forza = C.get('ombre', .75); om = 1 - forza * (1 - np.clip(am, 0, 1) ** 1.1); capm = np.zeros_like(om)
for k, p in enumerate(P):
    if p['tipo'] in ('capelli', 'ciglia', 'sopracciglia'): om[idp == k] = 1 - .45 * (1 - np.clip(am[idp == k], 0, 1))
col[..., :3] = np.clip(col[..., :3] * om[..., None], 0, 1)
# riempie i bordi intorno alle isole
fuori = idp < 0; i2 = nd.distance_transform_edt(fuori, return_distances=False, return_indices=True); al = col[..., 3].copy(); al[fuori] = 1; col = col[i2[0], i2[1]]; col[..., 3] = al
# sotto le ciocche trasparenti mette il colore vicino, niente aloni
tra = col[..., 3] < .15; i3 = nd.distance_transform_edt(tra, return_distances=False, return_indices=True); rgb = col[i3[0], i3[1], :3]; col[..., :3] = np.where(tra[..., None], rgb, col[..., :3])
Image.fromarray((col * 255 + .5).astype('u1'), 'RGBA').save(base + '_c.png')
n = np.dstack([nrm[..., 0], nrm[..., 1], np.ones((LATO, LATO), 'f4')]); n[fuori] = (0, 0, 1); n /= np.linalg.norm(n, axis=2, keepdims=True); NL = C.get('lato_n', LATO // 2); Image.fromarray(((n * .5 + .5) * 255 + .5).astype('u1')).resize((NL, NL), Image.BOX).save(base + '_n.png')
Image.fromarray((np.dstack([np.ones_like(ruv), ruv, np.zeros_like(ruv)]) * 255).astype('u1')).resize((256, 256), Image.BOX).save(base + '_a.png')
np.save(base + '_uv.npy', nuv); print('atlante', LATO, 'rettangoli', len(R), 'px/m', int(lo * .62), 'viso', int(lo * C.get('dens_viso', 2.0)), 'pieno', round(cop.mean(), 2))
