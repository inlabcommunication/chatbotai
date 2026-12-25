# Adatta il viso alle foto: resa del viso base -> punti -> triangoli, poi trova i comandi che riportano i punti sulle foto.
# python viso_adatta.py dati.npz pelle.png uscita.json foto1.json foto2.json:sole ...   (:sole = porta occhiali da sole; i json li fa misura.py: 478 punti)
import sys, json, numpy as np
from PIL import Image
from scipy.optimize import least_squares, lsq_linear
import mediapipe as mp
D = np.load(sys.argv[1]); V, F, UV, nomi, T = D['V'].astype(float), D['F'], D['UV'], [str(x) for x in D['nomi']], D['T'].astype(float); tex = np.asarray(Image.open(sys.argv[2]).convert('RGB'), float) / 255
fronte = V[F].mean(1); cima = V[np.unique(F)][:, 2].max(); tst = fronte[:, 2] > cima - .33; F, UV = F[tst], UV[tst]; cz = cima - .125; cy = V[np.unique(F)][:, 1].mean()
def resa(V, W=700, dist=1.1, f=2.6):
    X = V - [0, cy - dist, cz]; X = np.c_[X[:, 0], X[:, 2], X[:, 1]]; p = np.c_[W / 2 + X[:, 0] / X[:, 2] * f * W, W / 2 - X[:, 1] / X[:, 2] * f * W]; Z = np.full((W, W), 1e9); I = np.full((W, W), -1); B = np.zeros((W, W, 3))
    for k, t in enumerate(F):
        a, b, c = p[t]; d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if d >= -1e-9: continue
        x0, y0 = np.floor(p[t].min(0)).astype(int); x1, y1 = np.ceil(p[t].max(0)).astype(int) + 1; x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W), min(y1, W)
        if x1 <= x0 or y1 <= y0: continue
        xx, yy = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); w1 = ((xx - a[0]) * (c[1] - a[1]) - (yy - a[1]) * (c[0] - a[0])) / d; w2 = ((b[0] - a[0]) * (yy - a[1]) - (b[1] - a[1]) * (xx - a[0])) / d; w0 = 1 - w1 - w2; z = w0 * X[t[0], 2] + w1 * X[t[1], 2] + w2 * X[t[2], 2]; q = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6) & (z < Z[y0:y1, x0:x1])
        Z[y0:y1, x0:x1][q] = z[q]; I[y0:y1, x0:x1][q] = k; B[y0:y1, x0:x1][q] = np.stack([w0, w1, w2], -1)[q]
    im = np.full((W, W, 3), .55); s = I >= 0; k = I[s]; uv = np.einsum('ni,nic->nc', B[s], UV[k]); H, L, _ = tex.shape; c = tex[((1 - uv[:, 1] % 1) * (H - 1)).astype(int), (uv[:, 0] % 1 * (L - 1)).astype(int)]
    n = np.cross(V[F[k, 1]] - V[F[k, 0]], V[F[k, 2]] - V[F[k, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; im[s] = c * (.55 + .5 * np.clip(n @ np.array([.3, -.8, .5]), 0, 1))[:, None]; return (im.clip(0, 1) * 255).astype('u1'), I, B
FM = mp.solutions.face_mesh.FaceMesh(static_image_mode=True, max_num_faces=1, refine_landmarks=True, min_detection_confidence=.2)
def aggancia(V):
    im, I, B = resa(V); Image.fromarray(im).save(sys.argv[3] + '.base.png'); r = FM.process(im).multi_face_landmarks
    if not r: raise SystemExit('viso base non trovato')
    p = np.array([(q.x * im.shape[1], q.y * im.shape[0]) for q in r[0].landmark])[:468]; ys, xs = np.nonzero(I >= 0); from scipy.spatial import cKDTree; d, j = cKDTree(np.c_[xs, ys]).query(p); t = I[ys[j], xs[j]]; return F[t], B[ys[j], xs[j]], d
OVALE = {10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109}
OCCHI = {33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246,362,382,381,380,374,373,390,249,263,466,388,387,386,385,384,398}
LAB = {61,146,91,181,84,17,314,405,321,375,291,409,270,269,267,0,37,39,40,185,78,95,88,178,87,14,317,402,318,324,308,415,310,311,312,13,82,81,80,191}
foto = [{**json.load(open(f.removesuffix(':sole'))), 'sole': f.endswith(':sole')} for f in sys.argv[4:] if '.json' in f]; Y = [np.array(f['p'])[:468, :2] for f in foto]; scala = [np.linalg.norm(np.ptp(y, 0)) for y in Y]; PESO = np.ones((len(Y), 468))
for i in range(468): PESO[:, i] *= .45 if i in OVALE else 1.6 if i in OCCHI or i in LAB else .8
for k, f in enumerate(foto): PESO[k, [i for i in range(468) if i in OCCHI]] *= .06 if f['sole'] else 1   # occhiali da sole
# comandi: coppie destra-sinistra insieme; le espressioni valgono solo per la singola foto
K, E = {}, {}
for n, d in zip(nomi, T):
    g, q = n.split('/', 1)
    if g == 'expression': E[q] = d if any(s in q for s in ('mouth', 'lip', 'eye', 'brow', 'cheek')) and q.split('.')[0] else None; continue
    if any(s in q for s in ('trans-in', 'trans-out', 'angle-in', 'angle-out', 'measure', 'ear-', 'neck-scale', 'neck-trans', 'neck-back', 'nubian', 'head-age', 'head-trans', 'septum', 'compress')) and not q.startswith(('l-eye-trans', 'r-eye-trans')): continue
    s = q[2:] if q[:2] in ('l-', 'r-') else q; K[s] = K.get(s, 0) + d
E = {k: v for k, v in E.items() if v is not None}; kn, en = list(K), list(E); KD, ED = np.array([K[k] for k in kn]), np.array([E[k] for k in en]); print(len(kn), 'comandi', len(en), 'espressioni', en[:60])
if '--punti' in sys.argv: # solo i punti del viso com'e' alla fine, coi ritocchi scritti a mano nell'elenco: python viso_adatta.py dati.npz pelle.png viso.json --punti nome
    import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../blender')); from persone_elenco import ELENCO
    J = json.load(open(sys.argv[3])); vi = {**J['viso'], **ELENCO[sys.argv[5]]['viso']}; VF = V + sum(float(vi.get(k, 0)) * K[k] for k in kn); q3 = sys.argv[3]; sys.argv[3] = '/tmp/viso_punti'; tr, ba, _ = aggancia(VF); J['punti'] = np.einsum('ni,nic->nc', ba, VF[tr]).round(5).tolist(); json.dump(J, open(q3, 'w')); print('punti rifatti'); sys.exit()
w = np.zeros(len(kn)); e = np.zeros((len(Y), len(en))); cam = None
from scipy.spatial.transform import Rotation as Ro
def proietta(c, X): X = (X - [0, cy, cz]) @ Ro.from_rotvec(c[:3]).as_matrix().T; z = np.exp(c[6]) + X[:, 1]; s = c[3] * np.exp(c[6]); return np.c_[c[4] + s * X[:, 0] / z, c[5] - s * X[:, 2] / z]
def punti(tr, ba, A): return np.einsum('ni,nic->nc', ba, A[tr])
for giro in range(5):
    tr, ba, _ = aggancia(V + np.tensordot(w, KD, 1)); P0 = punti(tr, ba, V); PK = np.array([punti(tr, ba, d) for d in KD]); PE = np.array([punti(tr, ba, d) for d in ED])
    for passo in range(6):
        righe, dest = [], []; cam = cam or [None] * len(Y); N = len(kn) + len(Y) * len(en)
        for i, y in enumerate(Y):
            X = P0 + np.tensordot(w, PK, 1) + np.tensordot(e[i], PE, 1); pe = PESO[i] / scala[i] * 300; c0 = cam[i] if cam[i] is not None else np.r_[0, 0, 0, scala[i] / .23, y.mean(0), 0.]
            r = least_squares(lambda c: np.r_[((proietta(c, X) - y) * pe[:, None]).ravel(), (c[6] - .1) * 20], c0, loss='soft_l1', f_scale=4.); cam[i] = r.x; J0 = proietta(r.x, X); h = 1e-4
            G = np.stack([(proietta(r.x, X + h * np.eye(3)[a]) - J0) / h for a in range(3)], -1) * pe[:, None, None]; ro = 1 / np.sqrt(1 + (np.linalg.norm((J0 - y) * pe[:, None], axis=1) / 4) ** 2) ** .5; G *= ro[:, None, None]
            JK = np.einsum('nac,knc->nak', G, PK).reshape(-1, len(kn)); JE = np.einsum('nac,knc->nak', G, PE).reshape(-1, len(en)); A = np.zeros((JK.shape[0], N)); A[:, :len(kn)] = JK; A[:, len(kn) + i * len(en):len(kn) + (i + 1) * len(en)] = JE; righe.append(A); dest.append(((y - J0) * (pe * ro)[:, None]).ravel() + JK @ w + JE @ e[i])
        lam = np.r_[np.full(len(kn), 9.), np.full(N - len(kn), 5.)]; s = lsq_linear(np.r_[np.vstack(righe), np.diag(lam)], np.r_[np.concatenate(dest), np.zeros(N)], (0, 1)).x; w = s[:len(kn)]; e = s[len(kn):].reshape(len(Y), -1)
    err = [float(np.median(np.linalg.norm(proietta(cam[i], P0 + np.tensordot(w, PK, 1) + np.tensordot(e[i], PE, 1)) - Y[i], axis=1)) / scala[i] * 100) for i in range(len(Y))]; e0 = [float(np.median(np.linalg.norm(Y[i], axis=1)) * 0) for i in range(len(Y))]; print('giro', giro, 'scarto % del viso', np.round(err, 2))
VF = V + np.tensordot(w, KD, 1); tr, ba, _ = aggancia(VF); Image.open(sys.argv[3] + '.base.png').save(sys.argv[3] + '.fine.png'); L = punti(tr, ba, VF)
json.dump({'viso': {k: round(float(x), 3) for k, x in zip(kn, w) if x > .02}, 'punti': L.round(5).tolist()}, open(sys.argv[3], 'w')); print({k: round(float(x), 2) for k, x in zip(kn, w) if x > .1})
