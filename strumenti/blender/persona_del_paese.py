# Aggiunte per le persone vere del paese (usato da persone_vere.py): viso e corporatura, grembiule, occhiali. Misure in metri; x = sinistra della persona, y = dietro, z = alto.
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def punti(o): M = np.array(o.matrix_world); v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); return v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3], M
def normali(V, F):
    _, s = np.unique(np.round(V, 5), axis=0, return_inverse=True); n = np.zeros((s.max() + 1, 3)); f = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); [np.add.at(n, s[F[:, k]], f) for k in range(3)]; n = n[s]; return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12)
def triangoli(me): me.calc_loop_triangles(); return np.array([t.vertices[:] for t in me.loop_triangles])
def forma(o, VR):
    V, M = punti(o); F = triangoli(o.data); N = normali(V, F); S = np.zeros(len(V)); A = np.abs(V[:, 0]); D = np.zeros_like(V)
    if VR.get('punti'): D = np.load(VR['punti'])['V'] - V
    for x, y, z, rx, ry, rz, mm in VR.get('gonfia', []): S += mm / 1000 * np.exp(-((A - x) / rx) ** 2 - ((V[:, 1] - y) / ry) ** 2 - ((V[:, 2] - z) / rz) ** 2) # rigonfiamenti a campana, uguali sui due lati
    V2 = V + D + N * S[:, None]; I = np.linalg.inv(M); o.data.vertices.foreach_set('co', (V2 @ I[:3, :3].T + I[:3, 3]).ravel()); o.data.update()
def trama_aggiunte(VR, w, h): # colonna sinistra (0..8%): sotto montatura lucida, sopra nastro del grembiule; il resto e' il grembiule
    c = np.ones((h, w, 4), 'f4'); s = np.full((h, w, 1), .12, 'f4'); y, x = np.mgrid[0:h, 0:w]; u, v = (x + .5) / w, (y + .5) / h; r = np.random.default_rng(5)
    def rumore(k): q = r.normal(0, 1, (h // k + 2, w // k + 2)); Y, X = y / k, x / k; a, b = Y.astype(int), X.astype(int); f, g = Y - a, X - b; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g); return (q[a, b] * (1 - g) + q[a, b + 1] * g) * (1 - f) + (q[a + 1, b] * (1 - g) + q[a + 1, b + 1] * g) * f
    G = VR.get('grembiule') or {}; tela = np.array(G.get('colore', [.15, .145, .145]), 'f4'); k = 1 + .05 * rumore(40) + .045 * rumore(9) + .05 * r.normal(0, 1, (h, w)) + .05 * (((x + y) % 4) < 2); c[..., :3] = tela * k[..., None]
    U = (u - .08) / .92; bordo = np.minimum(np.minimum(U, 1 - U) * .92, np.minimum(v, 1 - v) * 1.4); cuc = (np.abs(bordo - .018) < .0022) & (((x + y) // 5) % 3 > 0); c[cuc & (U > 0), :3] = tela * 2.4
    if G.get('tasca'): # [u0,v0,u1,v1], colore
        a, b, d, e = G['tasca']; q = (U > a) & (U < d) & (v > b + .02 * (1 - np.abs((U - (a + d) / 2) / ((d - a) / 2)))) & (v < e); cu = np.array(G.get('tasca_colore', [.50, .36, .25]), 'f4') * (1 + .10 * rumore(26) + .05 * rumore(5) + .02 * r.normal(0, 1, (h, w)))[..., None]; m = np.minimum(np.minimum(U - a, d - U) * .92, np.minimum(v - b, e - v) * 1.4); cu *= np.where(m < .005, .6, 1)[..., None]; cu = np.where(((np.abs(m - .013) < .002) & (((x + y) // 5) % 3 > 0))[..., None], (.80, .70, .55), cu); c[q, :3] = cu[q]; s[q] = .22
    n = (u < .07); mo = VR.get('occhiali') or {}; c[n & (v > .5), :3] = np.array(G.get('nastro', [.12, .115, .115])) ; c[n & (v <= .5), :3] = np.array(mo.get('colore', [.045, .045, .05])); s[n & (v <= .5)] = .5; return c, s
def aggiungi(o, arm, VR, cella, W, H):
    V, _ = punti(o); F = triangoli(o.data); N = normali(V, F); gruppi = [g.name for g in o.vertex_groups]; G = {n: i for i, n in enumerate(gruppi)}; P = np.zeros((len(V), len(gruppi)), 'f4'); cx, cy, cw, ch = cella
    for v in o.data.vertices:
        for g in v.groups: P[v.index, g.group] = g.weight
    vs, fs, uvs, ps = [], [], [], []
    def nastro(p, n, l, uv0, peso, chiuso=False): # striscia larga l lungo i punti p, appoggiata sulla normale n
        p, n = np.array(p), np.array(n); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; b = np.cross(t, n); b /= np.linalg.norm(b, axis=1)[:, None]; k0 = len(vs)
        for i in range(len(p)):
            for s in (-1, 1): vs.append(p[i] + b[i] * l / 2 * s); uvs.append((uv0[0] + .02 * s, uv0[1] + .3 * i / len(p))); ps.append(peso[i])
        for i in range(len(p) - 1): a = k0 + 2 * i; fs.extend([(a, a + 1, a + 3, a + 2), (a + 2, a + 3, a + 1, a)])
    vicini = lambda q, k=14: (lambda d, j: (P[j] * (1 / (d[j] + .012) ** 2)[:, None]).sum(0) / (1 / (d[j] + .012) ** 2).sum())(*(lambda d: (d, np.argpartition(d, k)[:k]))(np.linalg.norm(V - q, axis=1)))
    if VR.get('grembiule'):
        g = VR['grembiule']; brac = np.array([any(s in n for s in ('Arm', 'Hand', 'Finger', 'Forearm', 'Clavicle')) for n in gruppi]); corpo = P[:, brac].sum(1) < .35; fc = F[corpo[F].all(1)]; B = np.concatenate([V[corpo]] + [V[fc] .transpose(1, 0, 2)[a] * w + V[fc].transpose(1, 0, 2)[b] * (1 - w) for a, b in ((0, 1), (1, 2), (2, 0)) for w in (.25, .5, .75)]); su, giu, vita = g.get('alto', 1.335), g.get('basso', .52), g.get('vita', 1.10); nr, nc = 26, 25; zz = np.linspace(su, giu, nr); ang = np.radians(np.linspace(-180, 180, 145)); R = np.zeros((nr, 145))
        def inviluppo(z): # guscio convesso della fetta di corpo a quella quota
            q = B[np.abs(B[:, 2] - z) < .035][:, :2]; q = q[np.lexsort((q[:, 1], q[:, 0]))]; m = lambda L: [h for h in __import__('functools').reduce(lambda h, p: ([h.pop() for _ in iter(lambda: len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0, False)], h.append(p), h)[2], L, [])]; return np.array(m(list(q))[:-1] + m(list(q[::-1]))[:-1])
        for i, z in enumerate(zz):
            q = inviluppo(z); e = np.roll(q, -1, 0) - q
            for j, a in enumerate(ang): d = np.array([np.sin(a), -np.cos(a)]); de = d[0] * e[:, 1] - d[1] * e[:, 0]; de = np.where(np.abs(de) < 1e-9, 1e-9, de); t = (q[:, 0] * e[:, 1] - q[:, 1] * e[:, 0]) / de; s = (q[:, 0] * d[1] - q[:, 1] * d[0]) / de; ok = (t > 0) & (s >= -.001) & (s <= 1.001); R[i, j] = t[ok].max() if ok.any() else .12
        RP = R.copy(); anca = np.argmin(np.abs(zz - .88)); R[anca:] = np.maximum(R[anca:], R[anca] * np.linspace(1, .93, nr - anca)[:, None]) # la gonna cade dritta dai fianchi
        for _ in range(3): R[1:-1] = R[1:-1] * .5 + (R[:-2] + R[2:]) * .25; R[:, 1:-1] = R[:, 1:-1] * .5 + (R[:, :-2] + R[:, 2:]) * .25
        R = np.maximum(R, RP) + g.get('stacco', .009); lp, lv = g.get('petto', .125), np.radians(g.get('giro', 98)); k0 = len(vs); prof = lambda i, a: np.interp(a, ang, R[i])
        for i, z in enumerate(zz):
            t = np.clip((su - z) / (su - vita), 0, 1); x = lp + .05 * t ** 2.2; am = next((a for a in np.linspace(.1, 1.6, 200) if prof(i, a) * np.sin(a) >= x), 1.6); f = np.clip((t - .72) / .28, 0, 1); f = f * f * (3 - 2 * f); am = am * (1 - f) + lv * f
            for j in range(nc):
                s = j / (nc - 1) * 2 - 1; a = s * am; r = prof(i, a) + .014 * np.clip((.95 - z) / .2, 0, 1) + (.006 * np.sin(s * 9 + 1) * np.clip((.9 - z) / .3, 0, 1)); q = np.array([np.sin(a) * r, -np.cos(a) * r, z]); vs.append(q); uvs.append((.08 + .92 * (s + 1) / 2, 1 - i / (nr - 1)))
                w = vicini(q, 24) * ~brac; w = w / max(w.sum(), 1e-6); u = np.clip((.93 - z) / .22, 0, 1); c_ = np.clip(.5 + q[0] / .22, 0, 1); w2 = np.zeros(len(gruppi)); w2[G['Bip01 L Thigh']] = c_ * .84; w2[G['Bip01 R Thigh']] = (1 - c_) * .84; w2[G['Bip01 Pelvis']] = .16; ps.append(w * (1 - u) + w2 * u)
        for i in range(nr - 1):
            for j in range(nc - 1): a = k0 + i * nc + j; f = (a, a + nc, a + nc + 1, a + 1); fs.extend([f, f[::-1]])
        alb = BVHTree.FromPolygons([Vector(v) for v in V], [tuple(f) for f in F])
        def posa(q, s=.0095): p_, n_, *_ = alb.find_nearest(Vector(q)); return np.array(p_) + np.array(n_) * s, np.array(n_)
        angolo = lambda s: np.array(vs[k0 + (nc - 1 if s > 0 else 0)])
        giro = [angolo(1) + [-.014, .0, -.012]] + [posa((x, y, z)) for x, y, z in g.get('bretella', [[.112, -.10, 1.39], [.112, -.05, 1.45], [.105, 0, 1.485], [.085, .04, 1.505], [.045, .075, 1.515]])]; p1 = [giro[0]] + [q[0] for q in giro[1:]]; n1 = [np.array([.2, -.95, .1])] + [q[1] for q in giro[1:]]; c0, cn = posa((0, .085, 1.518))
        p_ = p1 + [c0] + [q * [-1, 1, 1] for q in p1[::-1]]; n_ = n1 + [cn] + [q * [-1, 1, 1] for q in n1[::-1]]; nastro(p_, n_, .024, (.035, .6), [vicini(q) for q in p_])
        iv = int(np.argmin(np.abs(zz - (vita - .035)))); aa = np.linspace(lv - .1, 2 * np.pi - lv + .1, 22); q = [np.array([np.sin(a) * r, -np.cos(a) * r, zz[iv]]) for a in aa for r in [np.interp((a + np.pi) % (2 * np.pi) - np.pi, ang, R[iv]) - .002]]; nastro(q, [np.array([np.sin(a), -np.cos(a), 0]) for a in aa], .026, (.035, .6), [vicini(k) for k in q])
    if VR.get('occhiali'):
        g = VR['occhiali']; L = np.load(VR['punti'])['P']; ce = [L[[33, 133]].mean(0), L[[362, 263]].mean(0)]; ox = (np.abs(ce[0][0]) + np.abs(ce[1][0])) / 2 + g.get('largo_centro', .002); oz = (ce[0][2] + ce[1][2]) / 2 + g.get('su', -.003); y0 = min(L[[168, 6, 105, 334, 66, 296]][:, 1]) - g.get('avanti', .004); a, b, e = g.get('mezza', [.027, .0205, 4.2]); sp = g.get('spessore', [.0055, .0032]); pr = .0042; testa = np.zeros(len(gruppi)); testa[G['Bip01 Head']] = 1; nn = 28; curva = lambda x: y0 + 2.2 * np.maximum(0, np.abs(x) - .012) ** 2
        def pezzo(q, f): k = len(vs); vs.extend(q); uvs.extend([(.02 + .03 * (i % 2), .1 + .3 * i / len(q)) for i in range(len(q))]); ps.extend([testa] * len(q)); fs.extend([tuple(k + i for i in t) for t in f])
        def scatola(c0, c1, l, h): # asta fra due punti, larga l e alta h
            c0, c1 = np.array(c0), np.array(c1); t = c1 - c0; t /= np.linalg.norm(t); s = np.cross(t, [0, 0, 1]); s /= np.linalg.norm(s); u = np.cross(s, t); q = [c + s * i * l / 2 + u * j * h / 2 for c in (c0, c1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; pezzo(q, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)])
        for s in (1, -1):
            q = []
            for i in range(nn):
                t = 2 * np.pi * i / nn; cs, sn = np.cos(t), np.sin(t); X, Z = np.sign(cs) * abs(cs) ** (2 / e) * a, np.sign(sn) * abs(sn) ** (2 / e) * b; X += .0018 * sn * np.sign(cs) * abs(cs); g_ = sp[1] + (sp[0] - sp[1]) * np.clip(sn * 1.5 + .3, 0, 1); n = np.array([cs / a, sn / b]); n /= np.linalg.norm(n)
                for k, d in ((0, 0), (1, 0), (1, 1), (0, 1)): x = s * (ox + X + n[0] * g_ * k); q.append([x, curva(x) + d * pr - .001, oz + Z + n[1] * g_ * k])
            f = [((i * 4 + k), (i * 4 + (k + 1) % 4), ((i + 1) % nn * 4 + (k + 1) % 4), ((i + 1) % nn * 4 + k)) for i in range(nn) for k in range(4)]; pezzo(q, f if s > 0 else [t[::-1] for t in f]); xo = s * (ox + a + sp[0] * .6); zo = oz + b * g.get('asta_alta', .55); ear = np.array(g['orecchio']) * [s, 1, 1]
            scatola([xo - s * .003, curva(xo) + .001, zo], [xo + s * .004, curva(xo) + .012, zo], .0075, .0085); scatola([xo + s * .0025, curva(xo) + .010, zo], ear, .0032, .0075); scatola(ear, ear + [-s * .003, .022, -.022], .0032, .006)
        scatola([-(ox - a) , y0, oz + b * .42], [ox - a, y0, oz + b * .42], .0042, .0055)
    me = bpy.data.meshes.new('aggiunte'); me.from_pydata([list(v) for v in vs], [], fs); n = bpy.data.objects.new('aggiunte', me); bpy.context.scene.collection.objects.link(n); u = me.uv_layers.new(name=o.data.uv_layers.active.name).data
    for l in me.loops: a, b = uvs[l.vertex_index]; u[l.index].uv = ((cx + a * cw) / W, (cy + (b * .998 + .001) * ch) / H)
    for q in gruppi: n.vertex_groups.new(name=q)
    for i, w in enumerate(ps):
        w = np.asarray(w); j = np.argsort(w)[-4:]; t = w[j].sum()
        for k in j:
            if w[k] > .01: n.vertex_groups[int(k)].add([i], float(w[k] / t), 'REPLACE')
    me.materials.append(o.data.materials[0]); me.attributes.new('capello', 'INT', 'FACE')
    # punti gia' in metri: stesso posto del corpo
    n.matrix_world.identity(); I = np.linalg.inv(np.array(o.matrix_world)); from mathutils import Matrix; me.transform(Matrix(I.tolist())); bpy.context.view_layer.update(); n.parent = o.parent; n.matrix_world = o.matrix_world.copy()
    for f in me.polygons: f.use_smooth = True
    bpy.ops.object.select_all(action='DESELECT'); n.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); print('aggiunte', len(vs), 'punti', len(fs), 'facce')
