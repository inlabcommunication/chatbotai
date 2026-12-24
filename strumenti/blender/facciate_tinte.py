# Compone le immagini dei materiali delle facciate (colore, normale, ruvidita) dai file in /opt/lavoro/facciate.  python3 facciate_tinte.py
import numpy as np, os
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
L = '/opt/lavoro/facciate/'; T = L + 'tex/'; os.makedirs(T, exist_ok=True); rng = np.random.default_rng(4)
def apri(p, w, h=None, rgb=True): return np.asarray(Image.open(p).convert('RGB' if rgb else 'RGBA').resize((w, h or w), Image.LANCZOS)).astype(float) / 255
def fonte(n, c, w, h=None): return apri(f'{L}fonti/{n}/{c}.jpg', w, h)
lin = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, None) ** (1 / 2.4) - .055)
def salva(n, a): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('uint8')).save(T + n + '.png')
lum = lambda a: (a * [.3, .59, .11]).sum(-1)
def macchie(h, w, s, seme=0):  # rumore morbido ripetibile, media 0
    a = nd.gaussian_filter(np.random.default_rng(seme).normal(size=(h, w)), s, mode='wrap'); return a / a.std()
def normale(alt, k):  # altezza in punti -> normale OpenGL
    gx = (np.roll(alt, -1, 1) - np.roll(alt, 1, 1)) * .5 * k; gy = (np.roll(alt, -1, 0) - np.roll(alt, 1, 0)) * .5 * k; n = np.dstack([-gx, gy, np.ones_like(alt)]); return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5
def attenua(n, k): v = n * 2 - 1; v[..., :2] *= k; v /= np.linalg.norm(v, axis=2, keepdims=True); return v * .5 + .5
def orm(r, m=0): return np.dstack([np.ones_like(r), r, np.full_like(r, m)])
# --- persiane: 0-0.5 legno dipinto (vena verticale), 0.5-0.75 stecche viste da lontano, 0.75-1 tela. 1024 punti = 1.6 m
N = 1024; g = np.rot90(lum(fonte('wood_peeling_paint_weathered', 'diff', N))); s = np.clip((g - np.percentile(g, 60)) / (np.percentile(g, 99) - np.percentile(g, 60)), 0, 1) ** 1.3
nl = np.rot90(fonte('wood_peeling_paint_weathered', 'nor_gl', N)); v = nl * 2 - 1; nl = np.dstack([-v[..., 1], v[..., 0], v[..., 2]]) * .5 + .5
raro = np.clip(macchie(N, N, 60, 3) * .5 - .35, 0, 1); fibra = nd.gaussian_filter1d(np.random.default_rng(7).normal(size=(N, N)), 40, axis=0, mode='wrap'); fibra /= fibra.std()
col = .70 * (1 + .035 * macchie(N, N, 40, 1) + .03 * fibra); col = col[..., None] * np.array([1, 1, .985]); col = col * (1 - .55 * (s * raro)[..., None]) + (s * raro)[..., None] * np.array([.30, .24, .17]) * .55
ruv = .50 + .10 * raro + .03 * macchie(N, N, 12, 9); nor = attenua(nl, .55)
y = np.arange(N) % 32 / 32; prof = np.where(y < .74, y / .74, 1 - (y - .74) / .26) ; omb = np.where(y < .74, .30 + .85 * np.clip(y / .3, 0, 1) ** .8, .55 - .5 * (y - .74) / .26); omb = np.clip(omb, .12, 1)
col[:, 512:768] *= omb[:, None, None]; ns = np.tile((prof * 9)[:, None], (1, 256)); nor[:, 512:768] = normale(ns, 1.0)
tr = (np.indices((N, 256)).sum(0) % 4 / 4 - .4) * .03; col[:, 768:] = (.78 * (1 + tr + .03 * macchie(N, 256, 30, 5)))[..., None] * np.array([1, .99, .97]); ruv[:, 768:] = .92; nor[:, 768:] = normale(macchie(N, 256, 9, 6) * 1.2 + tr * 20, .35)
salva('persiane_c', srgb(col)); salva('persiane_n', nor); salva('persiane_a', orm(ruv))
# --- pietra calcarea: 1024 = 1.4 m
a = lum(lin(fonte('grey_plaster_03', 'diff', N))); b = lum(lin(fonte('white_plaster_02', 'diff', N))); a = (a / a.mean()) ** .75 * (b / b.mean()) ** .55; a = np.clip(a / a.mean(), .35, 1.35)
pori = macchie(N, N, 2.2, 21); pori = np.clip((pori - 2.1) * 1.3, 0, 1); caldo = np.clip(macchie(N, N, 70, 22) * .5, -1, 1)[..., None]
col = a[..., None] * np.array([.66, .565, .43]) * (1 + caldo * np.array([.03, 0, -.07])) * (1 - .45 * pori[..., None]); salva('pietra_c', srgb(col))
v1 = attenua(fonte('grey_plaster_03', 'nor_gl', N), .8); v2 = normale(-pori * 3 + macchie(N, N, 1.3, 23) * .22, 1); w = (v1 * 2 - 1); w[..., :2] += (v2 * 2 - 1)[..., :2]; w /= np.linalg.norm(w, axis=2, keepdims=True); salva('pietra_n', w * .5 + .5); salva('pietra_a', orm(np.clip(.86 - .1 * (a - 1), .6, 1)))
# --- ferro neutro (il colore lo danno i vertici): 512 = 0.5 m
N = 512; d = lin(fonte('rusty_metal_02', 'diff', N)); l = lum(d); l /= l.mean(); rug = np.clip(macchie(N, N, 7, 31) * .6 - .75, 0, 1)[..., None]
col = .55 * np.clip(l, .5, 1.8)[..., None] ** .3 * np.ones(3); col = col * (1 - rug) + rug * np.array([.95, .5, .26]); salva('ferro_c', srgb(col)); salva('ferro_n', attenua(fonte('rusty_metal_02', 'nor_gl', N), .45)); salva('ferro_a', orm(np.clip(.46 + .4 * rug[..., 0] + .05 * macchie(N, N, 5, 33), .3, 1)))
# --- vetro: stanze dietro i vetri
V = np.zeros((2048, 1024, 3)); V[:] = lin(np.array([.09, .1, .1])); Q = L + 'quadri/'
def quadro(n, x, y, w, h, k): V[y:y + h, x:x + w] = lin(apri(f'{Q}{n}.png', w, h)) * k
quadro('tende_chiuse', 0, 0, 384, 512, 1.0); quadro('tende_aperte', 384, 0, 384, 512, 1.0); quadro('tende_mezze', 768, 0, 256, 512, 1.0); quadro('bottega', 0, 512, 640, 512, .85); quadro('bottega_porta', 640, 512, 256, 512, .85); quadro('moda', 0, 1024, 640, 512, .9); quadro('atrio', 640, 1024, 384, 512, .75); quadro('moderna', 0, 1536, 640, 512, .8); quadro('bar', 640, 1536, 384, 512, .8)
yy, xx = np.mgrid[0:128, 0:128] / 127.; V[512:640, 896:] = (np.array([.95, .80, .55]) * (.62 + .38 * np.exp(-((xx - .5) ** 2 + (yy - .55) ** 2) * 9))[..., None])   # vetro del lampione
yy = np.linspace(0, 1, 384)[:, None, None]; V[640:1024, 896:] = np.array([.022, .026, .03]) * (1.4 - .8 * yy)   # vetro scuro
salva('vetro_c', srgb(V))
# --- misto
N = 1024; C = np.zeros((N, N, 3)); C[:] = .6; R = np.full((N, N), .85); H = np.tile([.5, .5, 1.], (N, N, 1)); AL = np.ones((N, N))
def metti(x, y, c, n=None, r=.85): h, w = c.shape[:2]; C[y:y + h, x:x + w] = c; R[y:y + h, x:x + w] = r; H[y:y + h, x:x + w] = [.5, .5, 1.] if n is None else n
gp = lum(lin(fonte('white_plaster_02', 'diff', 256))); gp = (gp / gp.mean()) ** .5; gn = fonte('grey_plaster_03', 'nor_gl', 512)[:256, :256]
metti(0, 0, .80 * np.clip(gp, .6, 1.2)[..., None] * np.ones(3), attenua(gn, .5), .8)
wd = lin(fonte('wood_table_worn', 'diff', 512))[:, :256]; wl = lum(wd); metti(256, 0, (np.clip(wl / wl.mean(), .4, 1.7) ** .8)[..., None] * np.array([.17, .078, .036]), attenua(fonte('wood_table_worn', 'nor_gl', 512)[:, :256], .7), .45)
cc = lum(lin(fonte('grey_plaster_03', 'diff', 256))); cc = (cc / cc.mean())[..., None]; bianco = np.clip(macchie(256, 256, 14, 41) * .5 - .35, 0, 1)[..., None] * .5; metti(0, 256, cc * np.array([.43, .175, .095]) * (1 - bianco) + bianco * np.array([.6, .5, .42]), attenua(gn, .5), .88)
ph = nd.gaussian_filter1d(macchie(256, 256, 10, 43), 25, axis=0, mode='wrap'); ph /= ph.std(); metti(512, 0, (.80 * (1 + .05 * ph))[..., None] * np.ones(3), normale(ph * 3.0, .6), .95)
yy, xx = np.mgrid[0:256, 0:256]; rr = np.hypot(xx - 128, yy - 128); filo = ((rr % 9 < 2.6) | (np.abs(((np.degrees(np.arctan2(yy - 128, xx - 128)) + rr * .25) % 45) - 22) < 90 / np.clip(rr, 8, None))) & (rr < 122); g = np.where(rr < 122, np.where(filo, .62, .02 + .05 * (np.sin(np.arctan2(yy - 128, xx - 128) * 5 + rr * .03) > .2)), .72); g[rr < 20] = .7; metti(768, 0, nd.gaussian_filter(g, .6)[..., None] * np.array([1, .99, .95]), normale(nd.gaussian_filter(g, 1) * 3, 1), .5)
cel = np.ones((256, 256, 3)) * np.array([.012, .02, .06]); cel *= (1 + .25 * macchie(256, 256, 3, 45))[..., None].clip(.6, 1.5); cel[(xx % 42 < 2) | (yy % 42 < 2)] = [.35, .37, .4]; cel[(xx % 42 % 14 < 1)] = [.12, .13, .17]; metti(512, 256, cel, None, .12)
im = Image.new('RGB', (256, 256), (214, 212, 204)); dr = ImageDraw.Draw(im); dr.rectangle([24, 30, 232, 120], fill=(38, 42, 44), outline=(120, 120, 118), width=5); dr.rectangle([60, 58, 170, 88], fill=(196, 200, 190)); [dr.rectangle([66 + i * 20, 62, 80 + i * 20, 84], fill=(24, 24, 24)) for i in range(5)]; dr.rectangle([40, 150, 120, 200], fill=(230, 190, 40)); dr.polygon([(80, 155), (100, 193), (60, 193)], outline=(20, 20, 20)); [dr.line([140, 152 + i * 12, 220, 152 + i * 12], fill=(110, 110, 108), width=3) for i in range(5)]; metti(768, 256, lin(np.asarray(im) / 255.), None, .4)
def fiore(n, x, y, w, h):
    a = apri(f'{Q}{n}.png', w, h, False); al = a[..., 3]; c = a[..., :3]; m = al > .5; idx = nd.distance_transform_edt(~m, return_distances=False, return_indices=True); c = c[idx[0], idx[1]]
    metti(x, y, lin(c) * .95, None, .62); AL[y:y + h, x:x + w] = np.clip(al * 1.25, 0, 1)
fiore('geranio', 0, 512, 256, 256); fiore('cascata', 256, 512, 256, 288); fiore('palma', 512, 512, 256, 320); fiore('cespo', 768, 512, 256, 320)
salva('misto_c', np.dstack([srgb(C), AL])); salva('misto_n', H); salva('misto_a', orm(R))
# --- patina dei muri (la usa chi fa i muri): R macchie larghe, G colature verticali, B chiazze fini; .5 = neutro
N = 512; fb = lambda s, k: sum(macchie(N, N, s / 2 ** i, k + i) * .55 ** i for i in range(5)); norma = lambda a, f: np.clip(.5 + a / a.std() * f, 0, 1)
r = fb(60, 60); d = nd.gaussian_filter1d(np.random.default_rng(70).normal(size=(N, N)), 70, axis=0, mode='wrap'); d = nd.gaussian_filter1d(d, 1.6, axis=1, mode='wrap'); d /= d.std(); d = d * np.clip(fb(45, 71) * .6 + .6, 0, 2); b = fb(9, 80); b = np.where(b > .9, (b - .9) * 1.2, 0)
Image.fromarray((np.dstack([norma(r, .17), norma(d, .15), np.clip(.5 - b * .4, 0, 1)]) * 255).astype('uint8')).save(os.path.dirname(os.path.abspath(__file__)) + '/../../risorse/kit/patina.webp', quality=80)
s = Image.new('RGB', (2060, 520), '#556'); [s.paste(Image.open(T + n + '.png').convert('RGB').resize((510, 510)), (i * 515, 0)) for i, n in enumerate(['persiane_c', 'pietra_c', 'misto_c', 'vetro_c'])]; s.save(L + 'foto/tinte.jpg')
