# Materiali ripetibili 1024 px (_c _n _a) in risorse/materiali + indice.json + crediti.
# Uso: <python con numpy e PIL> -I verde_materiali.py [nome ...]
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw

G = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../..') + '/'; SRC = '/opt/lavoro/verde/mat/'; OUT = G + 'risorse/materiali/'; N = 1024
os.makedirs(OUT, exist_ok=True)

def lin(a): return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
def lum(a): return a[..., 0] * .2126 + a[..., 1] * .7152 + a[..., 2] * .0722
def leggi(i, k, grigio=False, giri=1):
    """mappa del grezzo portata a 1024 (giri>1: ripetuta giri x giri volte)"""
    for e in ('jpg', 'png'):
        p = f'{SRC}{i}/{k}.{e}'
        if os.path.exists(p): break
    else: return None
    im = Image.open(p)
    if im.mode.startswith('I'): im = Image.fromarray((np.asarray(im) / 257).astype(np.uint8))
    im = im.convert('L' if grigio else 'RGB').resize((N // giri, N // giri), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    return np.tile(a, (giri, giri) if grigio else (giri, giri, 1))

def rumore(seme, scala, ripido=2.0):
    """rumore periodico 0 medio, deviazione 1; scala = grandezza delle macchie in punti"""
    r = np.random.default_rng(seme); f = np.fft.fft2(r.standard_normal((N, N)))
    k = np.hypot(*np.meshgrid(np.fft.fftfreq(N), np.fft.fftfreq(N))); k0 = 1 / scala
    filtro = 1 / (1 + (k / k0) ** 2) ** (ripido / 2 + .5); filtro[0, 0] = 0
    a = np.real(np.fft.ifft2(f * filtro)); return (a / a.std()).astype(np.float32)

def sfoca(a, s):
    k = np.meshgrid(np.fft.fftfreq(N), np.fft.fftfreq(N)); g = np.exp(-2 * (np.pi * s) ** 2 * (k[0] ** 2 + k[1] ** 2))
    if a.ndim == 3: return np.stack([sfoca(a[..., i], s) for i in range(a.shape[2])], 2)
    return np.real(np.fft.ifft2(np.fft.fft2(a) * g)).astype(np.float32)

def tono(c, meta, sat=1.0, tinta=(1, 1, 1), piatto=0.0, contr=1.0):
    """colore sRGB -> albedo lineare con luminanza media = meta; piatto toglie le macchie grandi (ripetizione)"""
    a = lin(c); L = lum(a)[..., None]
    if piatto: B = sfoca(L[..., 0], 70)[..., None]; a = a * (1 + piatto * (L.mean() / np.maximum(B, 1e-4) - 1))
    L = lum(a)[..., None]; a = L + (a - L) * sat
    if contr != 1: a = a * (np.maximum(lum(a)[..., None], 1e-4) / L.mean()) ** (contr - 1)
    a = a * np.array(tinta, np.float32)
    return np.clip(a * (meta / lum(a).mean()), 0, 1)

def normale_da(h, lato, forza=1.0):
    """h in metri -> normale OpenGL (xyz)"""
    px = lato / N; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px); dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * px)
    n = np.stack([-dx * forza, dy * forza, np.ones_like(h)], 2); return n / np.linalg.norm(n, axis=2, keepdims=True)
def nsrc(i, forza=1.0, giri=1):
    n = leggi(i, 'n', giri=giri) * 2 - 1; n[..., :2] *= forza; return n / np.linalg.norm(n, axis=2, keepdims=True)
def somma(a, b):
    n = np.stack([a[..., 0] + b[..., 0], a[..., 1] + b[..., 1], a[..., 2] * b[..., 2]], 2); return n / np.linalg.norm(n, axis=2, keepdims=True)

PESI = {}
def scrivi(nome, col, nor, ao=1.0, ru=.85, me=0.0, q=(70, 68)):
    if col is not None:
        Image.fromarray((srgb(col) * 255 + .5).astype(np.uint8)).save(f'{OUT}{nome}_c.webp', quality=q[0] - 6, method=6)
    im = Image.fromarray(np.clip(nor * 127.5 + 128, 0, 255).astype(np.uint8))
    if nome in ('erba', 'erba_secca', 'ghiaia', 'campo_arato', 'terra_rossa', 'terra', 'marciapiede', 'cotto', 'padel_blu', 'cemento', 'legno'): im = im.resize((512, 512), Image.LANCZOS)   # grana fitta: la normale basta a 512
    im.save(f'{OUT}{nome}_n.webp', quality=q[1] - 8, method=6)
    if col is not None:
        m = np.stack([np.broadcast_to(np.float32(v), (N, N)) for v in (ao, ru, me)], 2)
        Image.fromarray((np.clip(m, 0, 1) * 255 + .5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).save(f'{OUT}{nome}_a.webp', quality=60, method=6)

def semplice(nome, i, meta, ru=None, sat=1, tinta=(1, 1, 1), fn=1.0, piatto=.6, contr=1.0, giri=1, q=(70, 68), rumor=0):
    c = tono(leggi(i, 'c', giri=giri), meta, sat, tinta, piatto, contr)
    if rumor: c = c * (1 + rumor * rumore(5, 260)[..., None])
    r = leggi(i, 'r', True, giri); r = r if ru is None else np.clip(ru + (r - r.mean()) * .6, 0, 1)
    a = leggi(i, 'a', True, giri); a = 1.0 if a is None else a
    scrivi(nome, c, nsrc(i, fn, giri), a, r, q=q)

# ---------- pezzi a corsi (basole, tufo, marmette) ----------
def corsi(lato, altezze, lmin, lmax, seme, storto, raggio, allinea=None):
    """ritorna id del pezzo, distanza dal bordo in metri (periodici)"""
    r = np.random.default_rng(seme); px = lato / N
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) * px
    u = xx + storto * (rumore(seme + 1, 90) * .7 + rumore(seme + 2, 22) * .25); v = yy + storto * (rumore(seme + 3, 90) * .7 + rumore(seme + 4, 22) * .25)
    h = np.array(altezze, np.float32); h *= lato / h.sum(); bordi = np.concatenate([[0], np.cumsum(h)]); v = np.mod(v, lato); u = np.mod(u, lato)
    ident = np.zeros((N, N), np.int32); du = np.zeros((N, N), np.float32); dv = du.copy(); base = 0
    for k in range(len(h)):
        m = (v >= bordi[k]) & (v < bordi[k + 1] + (1e9 if k == len(h) - 1 else 0))
        l = []
        while sum(l) < lato - lmin * .6: l.append(r.uniform(lmin, lmax))
        l = np.array(l) * lato / sum(l); e = np.concatenate([[0], np.cumsum(l)]); sf = r.uniform(0, lato) if allinea is None else (k % 2) * allinea
        w = np.mod(u[m] + sf, lato); j = np.clip(np.searchsorted(e, w, 'right') - 1, 0, len(l) - 1)
        ident[m] = base + j; du[m] = np.minimum(w - e[j], e[j + 1] - w); dv[m] = np.minimum(v[m] - bordi[k], bordi[k + 1] - v[m]); base += len(l)
    # angoli arrotondati
    a = np.maximum(raggio - du, 0); b = np.maximum(raggio - dv, 0); d = np.minimum(du, dv)
    ang = raggio - np.hypot(a, b); d = np.where((a > 0) & (b > 0), ang, d)
    return ident, d

def pietre(ident, i, seme, giri=1):
    """ogni pezzo prende un ritaglio a caso della pietra grezza, con il suo tono"""
    r = np.random.default_rng(seme); c = leggi(i, 'c', giri=giri); n = leggi(i, 'n', giri=giri) * 2 - 1; K = ident.max() + 1
    ox = r.integers(0, N, K); oy = r.integers(0, N, K); yy, xx = np.mgrid[0:N, 0:N]
    y = (yy + oy[ident]) % N; x = (xx + ox[ident]) % N
    return c[y, x], n[y, x], r

def lastre(nome, lato, altezze, lmin, lmax, i, meta, fuga, mfuga, rilievo, storto, raggio, tinta, seme, variaz=.16, grana=1.0, ru=.75, sat=.8, cupola=.006, allinea=None, q=(72, 66), usura=0):
    ident, d = corsi(lato, altezze, lmin, lmax, seme, storto, raggio, allinea)
    c, n, r = pietre(ident, i, seme + 9, 1); K = ident.max() + 1
    d = d + rumore(seme + 5, 14, 1.4) * fuga * .22
    m = np.clip((d - fuga / 2) / (fuga * .6), 0, 1)                                   # 0 nella fuga, 1 sulla pietra
    c = tono(c, meta, sat, tinta, .0, .62)
    fatt = (1 + variaz * r.standard_normal(K).clip(-1.8, 1.8))[ident]; caldo = (r.standard_normal(K) * .035)[ident]
    c = c * fatt[..., None] * np.stack([1 + caldo, np.ones_like(caldo), 1 - caldo * 1.6], 2)
    c *= (1 + .07 * rumore(seme + 6, 120))[..., None]
    if usura: c *= (1 - usura * np.clip(rumore(seme + 7, 45, 1.2) - .4, 0, 2))[..., None]
    c *= (.82 + .18 * np.clip((d - fuga / 2) / .03, 0, 1))[..., None]                  # sporco sui bordi
    cf = np.array(mfuga, np.float32); cf = lin(cf / 255) * (1 + .18 * rumore(seme + 8, 4, .5))[..., None]
    col = cf * (1 - m[..., None]) + c * m[..., None]
    bis = np.clip((d - fuga / 2) / (rilievo * 2.2), 0, 1); bis = 1 - (1 - bis) ** 2
    incl = r.standard_normal((K, 2)) * .0022; yy, xx = np.mgrid[0:N, 0:N] / N
    h = (rilievo * bis + cupola * np.clip(d / .12, 0, 1) + rumore(seme + 10, 60) * .0022 * m + (incl[ident, 0] * np.sin(2 * np.pi * xx) + incl[ident, 1] * np.sin(2 * np.pi * yy)) * m).astype(np.float32)
    nor = normale_da(sfoca(h, 1.2), lato)
    nd = n.copy(); nd[..., :2] *= grana * m[..., None]; nor = somma(nor, nd)
    ao = np.clip(.55 + .45 * np.clip((d - fuga * .2) / (rilievo * 2), 0, 1), 0, 1)
    rug = np.clip(ru + .08 * rumore(seme + 11, 30) + (1 - m) * .2, 0, 1)
    scrivi(nome, col, nor, ao, rug, q=q)

def fai_asfalto():
    base = tono(leggi('Asphalt031', 'c'), .145, .5, (1, .99, .97), .8, .8) * (1 + .07 * rumore(2, 200))[..., None]
    n = nsrc('Asphalt031', .9); scrivi('asfalto', base, n, 1.0, np.clip(.9 + .04 * rumore(3, 90), 0, 1), q=(64, 62))
    # toppe rettangolari di asfalto nuovo, crepe sigillate
    c = tono(leggi('Asphalt031', 'c'), .14, .5, (1, .99, .97), .8, .85); nn = n.copy(); r = np.random.default_rng(11)
    cr = tono(leggi('asphalt_02', 'c'), .145, .4, piatto=.8); k = lum(cr) / np.maximum(sfoca(lum(cr), 6), 1e-4)
    crepa = np.clip((.82 - k) / .25, 0, 1); c *= (1 - .65 * crepa)[..., None]; nn = somma(nn, nsrc('asphalt_02', .7))
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); ux = xx + rumore(12, 40) * 5; uy = yy + rumore(13, 40) * 5; h = np.zeros((N, N), np.float32); ru = np.full((N, N), .9, np.float32)
    for x0, y0, w, hh, t in [(80, 130, 330, 230, .55), (560, 560, 260, 380, .72), (640, 90, 150, 120, 1.35), (170, 700, 200, 140, .65)]:
        dd = np.minimum(np.minimum(ux - x0, x0 + w - ux), np.minimum(uy - y0, y0 + hh - uy)); m = np.clip(dd / 3 + .5, 0, 1)
        c = c * (1 - m[..., None]) + tono(np.roll(leggi('Asphalt031', 'c'), (x0, y0), (0, 1)), .145 * t, .4, piatto=.8) * m[..., None]
        bordo = np.clip(1 - np.abs(dd) / 4, 0, 1); c *= (1 - .55 * bordo)[..., None]; h += m * .004; ru -= m * .05
    filo = rumore(14, 330, 2.4); gy, gx = np.gradient(filo); dist = np.abs(filo) / np.maximum(np.hypot(gx, gy), 1e-4)
    sig = np.clip(1.6 - dist / 3, 0, 1) * np.clip(rumore(15, 200) + .2, 0, 1); c = c * (1 - sig[..., None]) + .035 * sig[..., None]; ru -= .35 * sig
    scrivi('asfalto_rattoppato', c, somma(nn, normale_da(sfoca(h, 2), 4)), 1.0, ru, q=(64, 62))

def fai_cordolo():
    c = tono(leggi('Concrete034', 'c'), .40, .6, (1.02, 1, .95), .5)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); d = np.abs(np.mod(xx + rumore(21, 30) * 2 + 256, 512) - 256) / N   # giunto ogni metro (lato 2)
    m = np.clip((d * 2 - .004) / .004, 0, 1); c *= (.45 + .55 * m)[..., None] * (1 + .1 * rumore(22, 140))[..., None]
    h = .012 * np.clip(d * 2 / .02, 0, 1)
    scrivi('cordolo', c, somma(normale_da(h.astype(np.float32), 2), nsrc('Concrete034', .8)), .6 + .4 * m, .8)

def fai_intonaco():
    g = lum(lin(leggi('Plaster001', 'c'))); g = g / sfoca(g, 40)
    c = np.repeat((.75 * (1 + .25 * (g - 1) + .028 * rumore(31, 180) + .012 * rumore(32, 9, .8)))[..., None], 3, 2) * np.array((1.004, 1, .99))
    h = (rumore(33, 5, .8) * .00045 + rumore(34, 30, 1.6) * .0011).astype(np.float32)
    scrivi('intonaco', c, somma(normale_da(h, 2), nsrc('Plaster001', .5)), 1.0, .92, q=(74, 60))

def fai_scrostato():
    c = leggi('white_rough_plaster', 'c', giri=1); c = tono(c, .66, 0.0, (1.01, 1, .98), .5, .34)
    scrivi('intonaco_scrostato', c, nsrc('white_rough_plaster', .7), 1.0, .93, q=(70, 62))

def fai_cementine():
    S = 256; M = 4; s = S * M
    im = Image.new('RGB', (s, s), (214, 203, 180)); d = ImageDraw.Draw(im); T = (112, 52, 40); V = (73, 92, 78); K = (60, 56, 54)
    h = s // 2
    for cx in (0, s):
        for cy in (0, s):
            d.ellipse([cx - s * .36, cy - s * .36, cx + s * .36, cy + s * .36], fill=V); d.ellipse([cx - s * .27, cy - s * .27, cx + s * .27, cy + s * .27], fill=(214, 203, 180)); d.ellipse([cx - s * .15, cy - s * .15, cx + s * .15, cy + s * .15], fill=T)
    for a in range(8):
        t = a * np.pi / 4; R = s * (.34 if a % 2 == 0 else .22); w = np.pi / 8
        d.polygon([(h, h), (h + np.cos(t - w) * R * .5, h + np.sin(t - w) * R * .5), (h + np.cos(t) * R, h + np.sin(t) * R), (h + np.cos(t + w) * R * .5, h + np.sin(t + w) * R * .5)], fill=T if a % 2 == 0 else K)
    d.ellipse([h - s * .055, h - s * .055, h + s * .055, h + s * .055], fill=(214, 203, 180))
    for p in [(h, 0), (h, s), (0, h), (s, h)]:
        d.polygon([(p[0] - s * .09, p[1]), (p[0], p[1] - s * .09), (p[0] + s * .09, p[1]), (p[0], p[1] + s * .09)], fill=K)
    t = np.asarray(im.resize((S, S), Image.LANCZOS), np.float32) / 255; c = np.tile(t, (4, 4, 1))
    r = np.random.default_rng(3); yy, xx = np.mgrid[0:N, 0:N]; ident = (yy // S) * 4 + xx // S
    c = tono(c, .30, .85) * (1 + .07 * r.standard_normal(16))[ident][..., None] * (1 + .09 * rumore(41, 60, 1.3) + .05 * rumore(42, 4, .5))[..., None]
    dd = np.minimum(np.minimum(xx % S, S - 1 - xx % S), np.minimum(yy % S, S - 1 - yy % S)).astype(np.float32)
    m = np.clip(dd / 2.0, 0, 1); c = c * (.55 + .45 * m)[..., None]
    scrivi('cementine', c, normale_da((np.clip(dd / 4, 0, 1) * .0015 + rumore(43, 50) * .0003).astype(np.float32), .8), .75 + .25 * m, np.clip(.42 + .1 * rumore(44, 80), 0, 1), q=(74, 62))

def fai_padel():
    g = lum(lin(leggi('Grass005', 'c', giri=2))); g = g / g.mean()
    sab = np.clip(rumore(51, 2.5, .3) - 1.3, 0, 1.5)
    c = np.array((.035, .13, .44), np.float32) * (.55 + .45 * g)[..., None] * (1 + .05 * rumore(52, 200))[..., None]
    c = c * (1 - .45 * sab[..., None]) + np.array((.45, .38, .26)) * .45 * sab[..., None]
    scrivi('padel_blu', c, nsrc('Grass005', 1.0, giri=2), 1.0, .88, q=(66, 60))

def fai_ferro():
    ruggine = np.clip((rumore(61, 70, 1.3) + .4 * rumore(62, 8, .6) - 1.45) * 1.6, 0, 1)[..., None]
    nero = np.array((.040, .042, .045), np.float32) * (1 + .15 * rumore(63, 100))[..., None]
    c = nero * (1 - ruggine) + tono(leggi('Rust009', 'c'), .07) * ruggine
    h = (rumore(64, 18, 1.8) * .0005 + rumore(65, 4, .5) * .00012).astype(np.float32)
    scrivi('ferro', c, normale_da(h, 1), 1.0, np.clip(.45 + .4 * ruggine[..., 0] + .07 * rumore(66, 40), 0, 1), np.clip(.7 - .6 * ruggine[..., 0], 0, 1), q=(68, 60))

def fai_lamiera():
    c = tono(leggi('corrugated_iron', 'c'), .38, .5, piatto=.3); m = leggi('corrugated_iron', 'm', True)
    scrivi('lamiera', c, nsrc('corrugated_iron'), leggi('corrugated_iron', 'a', True), leggi('corrugated_iron', 'r', True), m * .85)

def fai_erba():
    c = tono(leggi('Grass004', 'c'), .105, .82, (1.08, 1, .85), .7)
    c *= (1 + .12 * rumore(71, 150) + .06 * rumore(72, 30))[..., None]
    scrivi('erba', c, nsrc('Grass004', 1.2), leggi('Grass004', 'a', True), .95, q=(62, 58))
    g = lum(lin(leggi('Grass004', 'c'))); g = (g / g.mean()) ** 1.05
    paglia = np.array((.40, .29, .12), np.float32) * g[..., None]
    terra = tono(leggi('withered_grass', 'c'), .2, .9, piatto=.6)
    mt = np.clip(rumore(73, 90) * .8 + rumore(74, 20) * .5 - .2, 0, 1)[..., None]
    mv = np.clip(rumore(75, 110) - .9, 0, 1)[..., None]
    c2 = paglia * (1 - mt) + terra * mt; c2 = c2 * (1 - mv * .7) + c * 1.6 * mv * .7
    scrivi('erba_secca', tono(srgb(c2), .23), somma(nsrc('Grass004', 1.0), nsrc('withered_grass', .5)), leggi('Grass004', 'a', True), .95, q=(62, 58))

def fai_secco():
    c = leggi('stone_wall', 'c'); h = leggi('stone_wall', 'd', True)
    m = np.clip((h - np.percentile(h, 14)) / (np.percentile(h, 40) - np.percentile(h, 14) + 1e-4), 0, 1)
    c = tono(c, .34, .7, (1.02, 1, .95), .5, 1.15) * (.18 + .82 * m)[..., None]
    n = somma(normale_da(sfoca(h * .07, 1.5).astype(np.float32), 2), nsrc('stone_wall', .8))
    scrivi('pietra_secco', c, n, .35 + .65 * m, .9, q=(70, 64))

def acqua():
    r = np.random.default_rng(8); yy, xx = np.mgrid[0:N, 0:N] / N; h = np.zeros((N, N))
    for i in range(70):
        f = r.uniform(3, 30); a = r.normal(.6, 1.1); kx = round(f * np.cos(a)); ky = round(f * np.sin(a)); k = max(1.0, np.hypot(kx, ky))
        h += np.sin(2 * np.pi * (kx * xx + ky * yy) + r.uniform(0, 7)) / k ** 1.7
    h = (h / h.std() * .006 + rumore(81, 24, 2) * .0007).astype(np.float32)
    scrivi('acqua', None, normale_da(h, 3), q=(70, 72))

M = {  # nome: (metri per ripetizione, funzione)
 'asfalto': (4, fai_asfalto), 'asfalto_rattoppato': (4, None),
 'basole': (2.4, lambda: lastre('basole', 2.4, [.34, .42, .30, .38, .33, .40], .34, .80, 'rock_boulder_dry', .44, .012, (128, 112, 90), .007, .014, .035, (1.07, 1, .85), 101, .12, .7, .68, .6, .008, usura=.07)),
 'cemento': (2, lambda: semplice('cemento', 'Concrete034', .34, .82, .5, (1.02, 1, .96), piatto=.5, rumor=.06)),
 'marciapiede': (1.8, lambda: semplice('marciapiede', 'concrete_pavement_02', .30, .85, .6, (1.03, 1, .95), piatto=.3)),
 'cordolo': (2, fai_cordolo),
 'intonaco': (2, fai_intonaco),
 'intonaco_scrostato': (2, fai_scrostato),
 'tufo': (2, lambda: lastre('tufo', 2, [.25] * 8, .36, .62, 'sandstone_blocks_04', .56, .007, (186, 166, 128), .006, .004, .012, (1.09, 1, .76), 201, .075, .7, .9, 1.0, .002, q=(74, 66), usura=.09)),
 'pietra_secco': (2, fai_secco),
 'pietra_liscia': (2, lambda: semplice('pietra_liscia', 'worn_rock_natural_01', .55, .7, .45, (1.03, 1, .94), fn=.45, piatto=.7, contr=.6)),
 'coppi': (2.5, lambda: semplice('coppi', 'clay_roof_tiles_02', .17, None, .78, (1, 1, .98), piatto=.4, q=(68, 64))),
 'guaina': (3, lambda: semplice('guaina', 'bitumen', .10, .8, .6, piatto=.3, fn=1.2)),
 'cotto': (2.15, lambda: semplice('cotto', 'patio_tiles', .23, .78, .95, (1.05, .96, .9), piatto=.3)),
 'terra': (2, lambda: semplice('terra', 'dirt_floor', .19, .95, .8, piatto=.7)),
 'terra_rossa': (1.5, lambda: semplice('terra_rossa', 'red_dirt_mud_01', .11, .95, .95, (1.04, .97, .92), piatto=.6)),
 'erba': (2, fai_erba), 'erba_secca': (2, None),
 'ghiaia': (2, lambda: semplice('ghiaia', 'gravel_floor_02', .34, .92, .7, q=(62, 60))),
 'campo_arato': (4, lambda: semplice('campo_arato', 'farm_furrows', .12, .96, .95, (1.08, .97, .9), fn=1.3, piatto=.2, giri=2)),
 'roccia': (2.5, lambda: semplice('roccia', 'rock_boulder_dry', .38, .9, .7, (1.02, 1, .95), fn=1.2, piatto=.5)),
 'legno': (1.8, lambda: semplice('legno', 'weathered_brown_planks', .14, .72, .85, piatto=.3)),
 'ferro': (1, fai_ferro), 'lamiera': (1.12, fai_lamiera),
 'cementine': (.8, fai_cementine),
 'marmo': (2, lambda: semplice('marmo', 'Marble012', .62, .22, .4, (1.02, 1, .96), fn=.3, piatto=.3)),
 'padel_blu': (1, fai_padel),
 'acqua': (3, acqua),
}
USATI = 'Asphalt031 asphalt_02 rock_boulder_dry Concrete034 concrete_pavement_02 Plaster001 white_rough_plaster sandstone_blocks_04 stone_wall worn_rock_natural_01 clay_roof_tiles_02 bitumen patio_tiles dirt_floor red_dirt_mud_01 Grass004 Grass005 withered_grass gravel_floor_02 farm_furrows weathered_brown_planks Rust009 corrugated_iron Marble012'.split()
quali = sys.argv[1:] or list(M)
for n in quali:
    if M[n][1]: M[n][1](); print(n, end=' ', flush=True)
json.dump({n: {'lato': l, **({'mappe': ['n']} if n == 'acqua' else {})} for n, (l, _) in M.items()}, open(OUT + 'indice.json', 'w'), indent=1)
cred = [{'nome': i, 'autore': 'ambientCG' if i[0].isupper() else 'Poly Haven', 'licenza': 'CC0', 'url': ('https://ambientcg.com/a/' if i[0].isupper() else 'https://polyhaven.com/a/') + i,
         'modifiche': 'tono, contrasto e ritagli ricomposti; ridotto a 1024', 'file': 'risorse/materiali/'} for i in USATI]
cred.append({'nome': 'cementine, intonaco, cordolo, padel, acqua, disposizione di basole e tufo', 'autore': 'fatti da noi', 'licenza': 'CC0', 'url': '', 'modifiche': '', 'file': 'strumenti/blender/verde_materiali.py'})
json.dump(cred, open(G + 'crediti/materiali.json', 'w'), indent=1, ensure_ascii=False)
tot = sum(os.path.getsize(OUT + f) for f in os.listdir(OUT)); print('\ntotale', round(tot / 1e6, 2), 'MB')
