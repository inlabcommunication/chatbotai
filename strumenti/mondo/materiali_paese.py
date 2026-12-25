# Materiali del paese aggiunti guardando le foto vere: lastre masselli mattoncini cubetti conci mattoni piastre.
# Uso: <python con numpy e PIL> -I fai.py [nome ...]   grezzi in /opt/lavoro/materiali2/g (CC0), funzioni di strumenti/blender/verde_materiali.py
import sys, json, glob
import os as _os; V = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../blender/verde_materiali.py'); t = open(V).read(); exec(compile(t[:t.index("USATI = '")], V, 'exec'))
Q = '/opt/lavoro/materiali2/g/'; SUFF = {'c': ('Color', 'diff'), 'n': ('NormalGL', 'nor_gl'), 'r': ('Roughness', 'arm'), 'a': ('AmbientOcclusion', 'arm')}
vecchio = leggi
def leggi(i, k, grigio=False, giri=1):
    if not os.path.isdir(Q + i): return vecchio(i, k, grigio, giri)
    f = (glob.glob(f'{Q}{i}/*_{SUFF[k][0]}.jpg') + glob.glob(f'{Q}{i}/{SUFF[k][1]}.jpg'))[0]; im = Image.open(f)
    if im.size[0] != im.size[1]: im = im.crop((0, 0, im.size[1], im.size[1]))
    if f.endswith('arm.jpg'): im = im.convert('RGB').split()[1 if k == 'r' else 0]
    a = np.asarray(im.convert('L' if grigio else 'RGB').resize((N // giri, N // giri), Image.LANCZOS), np.float32) / 255
    return np.tile(a, (giri, giri) if grigio else (giri, giri, 1))
def riga(x): return x[..., None]
def verso(c, tinta, q):
    """porta la tinta di ogni punto verso una tinta sola (q 0..1) tenendo la sua luce"""
    L = riga(lum(c)); T = np.array(tinta, np.float32); T = T / lum(T[None, None])[0, 0]; return c * (1 - q) + L * T * q
def livella(c, meta): return np.clip(c * (meta / lum(c).mean()), 0, .92)
def macchie(seme, scala, soglia, forza, dolce=.6): return riga(1 - forza * np.clip((rumore(seme, scala, 1.3) - soglia) / dolce, 0, 1))
def ruvido(i, media): r = leggi(i, 'r', True); return np.clip(media + (r - r.mean()) * .6, 0, 1)

def pietra(nome, lato, corsi_, lmin, lmax, fonte, giri, meta, tinta, sat, seme, fuga, mfuga, rilievo, storto, raggio, variaz, grana, cupola, contr, nero, ru, q=(78, 72), allinea=None, tono_=.018):
    """lastre o conci disposti da noi, con la pietra vera di un grezzo libero dentro"""
    ident, d = corsi(lato, corsi_, lmin, lmax, seme, storto, raggio, allinea); K = ident.max() + 1; r = np.random.default_rng(seme + 9)
    c = leggi(fonte, 'c', giri=giri); n = leggi(fonte, 'n', giri=giri) * 2 - 1; ox = r.integers(0, N, K); oy = r.integers(0, N, K); yy, xx = np.mgrid[0:N, 0:N]
    y = (yy + oy[ident]) % N; x = (xx + ox[ident]) % N; c = c[y, x]; n = n[y, x]
    d = d + rumore(seme + 5, 12, 1.4) * fuga * .3 - np.clip(rumore(seme + 12, 34, 1.5) - 1.3, 0, 1.5) * fuga * 1.1       # bordi scheggiati
    m = np.clip((d - fuga / 2) / (fuga * .6), 0, 1); c = tono(c, meta, sat, tinta, .4, contr)
    f = (1 + variaz * r.standard_normal(K).clip(-1.7, 1.5))[ident]; caldo = (r.standard_normal(K).clip(-1.5, 1.5) * tono_)[ident]; c = c * riga(f) * np.stack([1 + caldo, np.ones_like(caldo), 1 - caldo * 1.6], 2)
    c *= riga(1 + .05 * rumore(seme + 6, 130)); c *= macchie(seme + 7, 55, .5, nero, 2.2) * macchie(seme + 17, 5, 1.0, nero * .8, 1.6) * riga(.8 + .2 * np.clip((d - fuga / 2) / .028, 0, 1))
    cf = lin(np.array(mfuga, np.float32) / 255) * riga(1 + .2 * rumore(seme + 8, 4, .5)); col = livella(cf * (1 - riga(m)) + c * riga(m), meta)
    bis = 1 - (1 - np.clip((d - fuga / 2) / (rilievo * 2.2), 0, 1)) ** 2; inc = r.standard_normal((K, 2)) * .0016
    h = rilievo * bis + cupola * np.clip(d / .12, 0, 1) + rumore(seme + 10, 60) * .0016 * m + (inc[ident, 0] * np.sin(2 * np.pi * xx / N) + inc[ident, 1] * np.sin(2 * np.pi * yy / N)) * m
    nd = n.copy(); nd[..., :2] *= grana * riga(m); nor = somma(normale_da(sfoca(h.astype(np.float32), 1.1), lato), nd)
    scrivi(nome, col, nor, np.clip(.5 + .5 * np.clip((d - fuga * .2) / (rilievo * 2), 0, 1), 0, 1), np.clip(ru + .07 * rumore(seme + 11, 30) + (1 - m) * .2, 0, 1), q=q)

def masselli():
    i = 'concrete_pavers_02'; c = tono(leggi(i, 'c'), .33, .5, (1.0, 1, .985), .35, 1.45); a = leggi(i, 'a', True)
    c *= riga(1 + .05 * rumore(31, 24)) * macchie(32, 26, .7, .22) * macchie(33, 70, .8, .14); scrivi('masselli', livella(c * riga(.55 + .45 * a), .30), nsrc(i, 1.25), a, ruvido(i, .86), q=(76, 72))
def mattoncini():
    i = 'PavingStones092'; c = tono(leggi(i, 'c'), .225, 1, piatto=.5); L = lum(c); rosso = np.clip((c[..., 0] / np.maximum(c[..., 2], 1e-3) - .95) / .5, 0, 1)
    c = verso(c, (.41, .205, .155), .75) * riga(1 + .12 * (1 - rosso)); chiaro = np.clip((L / sfoca(L, 26) - 1.35) / .5, 0, 1); c = c * riga(1 - .35 * chiaro)
    c *= macchie(42, 60, .7, .16); scrivi('mattoncini', livella(c, .215), nsrc(i, 1.0), leggi(i, 'a', True), ruvido(i, .84), q=(76, 70))
def cubetti():
    i = 'PavingStones046'; c = tono(leggi(i, 'c'), .27, .35, (1.075, 1, .86), .55, 1.5); s = rumore(51, 46, 1.2)
    c = verso(c, (.325, .27, .20), .8) * np.stack([1 + .03 * s, np.ones_like(s), 1 - .05 * s], 2) * macchie(52, 80, .8, .15); scrivi('cubetti', livella(c, .30), nsrc(i, 1.25), leggi(i, 'a', True), ruvido(i, .74), q=(78, 72))
def conci(): pietra('conci', 2.2, [.31, .35, .29, .34, .27, .36, .28], .40, .82, 'sandstone_blocks_04', 1, .55, (1.03, 1, .90), .42, 621, .010, (152, 138, 116), .005, .004, .014, .10, 1.0, .003, .9, .30, .84, q=(78, 74), tono_=.03)
def mattoni():
    i = 'Bricks101'; c = tono(leggi(i, 'c'), .175, .78, (1, .97, 1.0), .5, 1.0); c = c * riga(1 + .05 * rumore(72, 90)) * macchie(73, 60, .8, .14)
    scrivi('mattoni', livella(c, .17), nsrc(i, 1.1), leggi(i, 'a', True), ruvido(i, .85), q=(76, 72))
def piastre():
    i = 'stone_tile_wall'; c = tono(leggi(i, 'c'), .56, .6, (1.13, 1, .78), .5, 1.35); y = np.zeros((N, N), np.float32); r = np.random.default_rng(81)
    f = np.fft.fft2(r.standard_normal((N, N))); u, v = np.meshgrid(np.fft.fftfreq(N), np.fft.fftfreq(N)); f *= np.exp(-(u * 150) ** 2 - (v * 5) ** 2) - np.exp(-(u * 150) ** 2 - (v * 60) ** 2); vene = np.real(np.fft.ifft2(f)); vene /= vene.std()   # venature del travertino
    c *= riga(1 + .035 * vene) * riga(1 - .22 * np.clip(vene - 1.9, 0, 1)) * macchie(82, 70, .9, .1); scrivi('piastre', livella(c, .56), nsrc(i, 1.2), leggi(i, 'a', True), ruvido(i, .62), q=(76, 70))

FAI = {'lastre': (3.2, lambda: pietra('lastre', 3.2, [.4] * 8, .58, .92, 'worn_rock_natural_01', 2, .38, (1.03, 1, .925), .32, 311, .007, (92, 84, 72), .004, .003, .012, .15, .9, .0025, .95, .42, .78)),
 'masselli': (2, masselli), 'mattoncini': (2, mattoncini), 'cubetti': (1.7, cubetti), 'conci': (2.2, conci), 'mattoni': (1.8, mattoni), 'piastre': (2.6, piastre)}
quali = sys.argv[1:] or list(FAI)
for n in quali: FAI[n][1](); print(n, end=' ', flush=True)
I = json.load(open(OUT + 'indice.json'))
for n, (l, _) in FAI.items(): I[n] = {'lato': l}
json.dump(I, open(OUT + 'indice.json', 'w'), indent=1)
P = G + 'crediti/materiali.json'; C = [x for x in json.load(open(P)) if x['nome'] != 'sandstone_blocks_08']; ha = {x['nome'] for x in C}
for i in 'concrete_pavers_02 PavingStones092 PavingStones046 Bricks101 stone_tile_wall'.split():
    if i not in ha: C.insert(len(C) - 1, {'nome': i, 'autore': 'ambientCG' if i[0].isupper() else 'Poly Haven', 'licenza': 'CC0', 'url': ('https://ambientcg.com/a/' if i[0].isupper() else 'https://polyhaven.com/a/') + i, 'modifiche': 'tono, tinta e macchie rifatti; ridotto a 1024', 'file': 'risorse/materiali/'})
C[-1]['nome'] = 'cementine, intonaco, cordolo, padel, acqua, disposizione di basole, tufo, lastre e conci'
json.dump(C, open(P, 'w'), indent=1, ensure_ascii=False)
