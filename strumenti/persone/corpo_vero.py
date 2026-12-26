# Trama del corpo di una persona vera: pelle del tono del viso, vestiti ritinti, tatuaggi presi dall'immagine, orologio e bracciali. python -I corpo_vero.py conf.json (parte "corpo"); coordinate della trama 0..1 dal basso
import sys, json, numpy as np, cv2
from PIL import Image
J = json.load(open(sys.argv[1])); C = J['corpo']; t = np.asarray(Image.open(C['trama']).convert('RGB'), 'f4') / 255; H, W = t.shape[:2]; lum = lambda v: v @ np.array((.3, .59, .11), 'f4'); vv, uu = np.mgrid[0:H, 0:W]; uu = (uu + .5) / W; vv = 1 - (vv + .5) / H; l = lum(t); cro = t / np.maximum(t.sum(-1, keepdims=True), .02)
zona = lambda R: np.any([(uu > a) & (uu < c) & (vv > b) & (vv < d) for a, b, c, d in R], 0); pel = zona(C['pelle_zone']) & (l > .4) & (cro[..., 0] > .36); m = np.median(t[pel], 0); mira = np.array(J.get('opzioni', {}).get('pelle', [.80, .585, .46]), 'f4')
sfuma = lambda k, s=2: cv2.GaussianBlur(k.astype('f4'), (0, 0), s)[..., None]; k = sfuma(cv2.morphologyEx((zona(C['pelle_zone']) & (l > .33) & (cro[..., 0] > .36)).astype('u1'), cv2.MORPH_OPEN, np.ones((5, 5)))); fin = t * (1 - k) + t / m * mira * k; print('pelle', m)
for z in C['stoffe']: # {zone, colore, togli_pelle}
    q = zona(z['zone']) & (~(pel) if z.get('togli_pelle', 1) else True); md = np.median(l[q & (l > .02)]); c = np.array(z['colore'], 'f4') * np.clip((l / md) ** z.get('contrasto', .7), .45, 1.9)[..., None]; q = sfuma(cv2.morphologyEx(q.astype('u1'), cv2.MORPH_CLOSE, np.ones((5, 5)))) * (1 - k * (1 if z.get('togli_pelle', 1) else 0)); fin = fin * (1 - q) + c * q
for z in C.get('tatuaggi', []): # {immagine, ritaglio [x0,y0,x1,y1] in pixel, uv [u0,v0,u1,v1], forza}
    i = np.asarray(Image.open(z['immagine']).convert('RGB'), 'f4') / 255; x0, y0, x1, y1 = z['ritaglio']
    if z.get('bordi'): b_ = np.array(z['bordi'], 'f4'); yy = np.linspace(y0, y1 - 1, (y1 - y0) * 3, dtype='f4')[:, None]; xl, xr = (np.interp(yy, b_[:, 0], b_[:, k]) for k in (1, 2)); i = cv2.remap(i, (xl + (xr - xl) * np.linspace(0, 1, (x1 - x0) * 3)[None]).astype('f4'), np.repeat(yy, (x1 - x0) * 3, 1), cv2.INTER_CUBIC) # il braccio si raddrizza: ogni riga da un bordo all'altro
    else: i = i[y0:y1, x0:x1]
    a, b, c, d = z['uv']; w, h = int((c - a) * W), int((d - b) * H); q = lum(i); s = i.shape[1]; largo = cv2.GaussianBlur(cv2.dilate(q, np.ones((max(3, int(s * .22)),) * 2)), (0, 0), s * .16); ink = np.clip(q / np.maximum(largo * .92, .05), .16, 1); ink = 1 - (1 - ink) * z.get('forza', 1.0); ink = cv2.resize(ink, (w, h), interpolation=cv2.INTER_CUBIC)
    x = np.linspace(0, 1, w)[None]; y = np.linspace(0, 1, h)[:, None]; bo = np.clip(np.minimum(x, 1 - x) / .10, 0, 1) * np.clip(np.minimum(y, 1 - y) / .06, 0, 1); ink = (1 - (1 - ink) * bo)[..., None]; X, Y = int(a * W), int((1 - d) * H); r = fin[Y:Y + h, X:X + w]; fin[Y:Y + h, X:X + w] = r * ink + np.array([.16, .17, .19], 'f4') * (1 - ink) * .55
for z in C.get('fasce', []): # {uv, colore, perline, quadrante [u,v,ru,rv]}
    a, b, c, d = z['uv']; q = (uu > a) & (uu < c) & (vv > b) & (vv < d); r = np.clip(1 - np.abs((vv - (b + d) / 2) / ((d - b) / 2)) ** 3, .3, 1); g = np.where(np.sin((uu - a) * W * .55) > -.5, 1, .35) if z.get('perline') else .85 + .15 * np.sin(vv * H * 1.4); fin[q] = (np.array(z['colore'], 'f4') * (r * g)[..., None])[q]
    if z.get('quadrante'): u, v, ru, rv = z['quadrante']; e = np.maximum(np.abs(uu - u) / ru, np.abs(vv - v) / rv); fin[e < 1] = (.62, .62, .63); fin[e < .84] = (.03, .03, .035)
Image.fromarray((np.clip(fin, 0, 1) * 255).astype('u1')).save(J['uscita'] + '_corpo.png')
