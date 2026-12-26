# Genera una persona completa (corpo MakeHuman/MPFB + vestiti) e la esporta con due livelli di dettaglio e un solo materiale.
#   strumenti/blender.sh strumenti/blender/persone_blender.py <nome>      (l'elenco sta in persone_elenco.py; l'atlante lo fa persone_atlante.py)
import tempfile, bpy, bmesh, sys, os, glob, json, math, subprocess, time, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
from persone_elenco import ELENCO
D = '/opt/lavoro/mpfb/dati'; LAV = '/opt/lavoro/persone/lav'; PY = '/tmp/gta/ov/bin/python'
nome = sys.argv[sys.argv.index('--') + 1]; C = ELENCO[nome]; T0 = time.time(); random.seed(nome); PIENE = C.get('ossa', 'ridotte') == 'piene'; TOTC = C.get('triangoli', 6700)
def log(*a): print(f'[{nome} {time.time()-T0:.0f}s]', *a)

# ---------- corpo e vestiti
bpy.ops.wm.read_factory_settings(use_empty=True)
m = TargetService.get_default_macro_info_dict(); M = C['corpo']
m.update(gender=1. if C['sesso'] == 'm' else 0., age=M.get('eta', .5), muscle=M.get('muscoli', .5), weight=M.get('peso', .5), height=M.get('alto', .5), proportions=M.get('prop', .6))
if C['sesso'] == 'f': m.update(cupsize=M.get('seno', .45), firmness=M.get('sodo', .5))
m['race'] = {'asian': M.get('asia', 0.), 'caucasian': 1. - M.get('asia', 0.) - M.get('africa', 0.), 'african': M.get('africa', 0.)}
b = HumanService.create_human(macro_detail_dict=m, feet_on_ground=True, scale=0.1)
if C.get('foto'): Q_ = json.load(open(os.path.join(QUI, '../persone/visi', (nome if C['foto'] is True else C['foto']) + '.json'))); C['viso'] = {**Q_['viso'], **C.get('viso', {})}; C['punti'] = Q_['punti']
for t, w in {**C.get('viso', {})}.items():
    if nome != 'nico' and not C.get('foto') and t[:5] != 'mouth': w = max(-1, min(1, w * 1.7))
    if w < 0:
        for x, y in (('incr', 'decr'), ('up', 'down'), ('forward', 'backward'), ('convex', 'concave'), ('out', 'in')):
            if t.endswith('-' + x): t = t[:-len(x)] + y; w = -w; break
    for q in ([t] if TargetService.target_full_path(t) else ['l-' + t, 'r-' + t]):
        f = TargetService.target_full_path(q)
        if f: TargetService.load_target(b, f, weight=w * (random.uniform(.88, 1.12) if q[:2] in ('l-', 'r-') and not C.get('foto') else 1), name=os.path.basename(f).split('.')[0])
        else: log('BERSAGLIO MANCANTE', q)
HumanService.add_builtin_rig(b, 'game_engine'); rig = b.parent
def mhclo(cat, n): return glob.glob(f'{D}/{cat}/{n}/*.mhclo')[0]
def mhmat(cart, quale=None):
    r = {}; f = sorted(glob.glob(f'{cart}/{quale or "*"}.mhmat')) or sorted(glob.glob(f'{cart}/*.mhmat'))
    if not f: return r
    for l in open(f[0], errors='ignore'):
        p = l.split(None, 1)
        if len(p) == 2 and p[0] in ('diffuseTexture', 'normalmapTexture'):
            x = os.path.join(os.path.dirname(f[0]), p[1].strip())
            if not os.path.exists(x): # maiuscole diverse o percorso di un altro computer
                k = [y for y in glob.glob(cart + '/*') if os.path.basename(y).lower() == os.path.basename(p[1].strip().replace('\\', '/')).lower()]; x = k[0] if k else None
            if x: r[p[0][:3]] = x
    return r
parti = []  # {o, tipo, dif, nor, ...}
def aggiungi(cat, n, tipo, asset, **k):
    prima = set(bpy.data.objects); HumanService.add_mhclo_asset(mhclo(cat, n), b, asset_type=asset, subdiv_levels=0, material_type='NONE')
    o = [x for x in bpy.data.objects if x not in prima and x.type == 'MESH'][0]; t = mhmat(f'{D}/{cat}/{n}', k.pop('mat', None))
    parti.append({'o': o, 'tipo': tipo, 'dif': k.pop('dif', t.get('dif')), 'nor': t.get('nor'), 'id': n, **k}); return o
sk = mhmat(f'{D}/skins/{C["pelle"]}')
parti.append({'o': b, 'tipo': 'pelle', 'dif': sk['dif'], 'nor': None, 'id': C['pelle'], **C.get('pelle_op', {})})
aggiungi('eyes', 'low-poly', 'occhi', 'Eyes', dif=f'{D}/eyes/materials/{C.get("occhi", "brown")}_eye.png')
aggiungi('eyebrows', 'eyebrow%03d' % C.get('sopracciglia', 1), 'sopracciglia', 'Eyebrows')
aggiungi('eyelashes', 'eyelashes%02d' % C.get('ciglia', 1), 'ciglia', 'Eyelashes')
if C.get('capelli'):
    aggiungi('hair', C['capelli'], 'capelli', 'Hair')
    if C.get('contrasto_capelli'): parti[-1]['contrasto'] = C['contrasto_capelli']
for v in C['vesti']: v = dict(v); aggiungi('clothes', v.pop('id'), v.pop('tipo'), 'Clothes', **v)
for p in parti:
    o = p['o']; bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    if o.data.shape_keys: bpy.ops.object.shape_key_remove(all=True, apply_mix=True)
    for md in list(o.modifiers):
        if md.type in ('MASK', 'SUBSURF'): bpy.ops.object.modifier_apply(modifier=md.name)
log('corpo', len(parti))
bpy.context.view_layer.update(); O = {x.name: rig.matrix_world @ x.head_local for x in rig.data.bones}; CODA = {x.name: rig.matrix_world @ x.tail_local for x in rig.data.bones}
def dito(pb, asse, gradi):
    h = pb.head.copy(); pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(gradi), 4, asse) @ Matrix.Translation(-h) @ pb.matrix; bpy.context.view_layer.update()
def posa_mani():
    P = rig.pose.bones
    for s in 'lr':
        largo = (P['pinky_01_' + s].head - P['index_01_' + s].head).normalized(); lungo = (P['middle_02_' + s].head - P['hand_' + s].head).normalized(); palmo = largo.cross(lungo)
        if palmo.x * (1 if s == 'l' else -1) > 0: palmo = -palmo  # il palmo guarda verso il corpo
        asse = lungo.cross(palmo).normalized()  # ruotare intorno a questo porta le dita verso il palmo
        for d, g in (('index', (16, 24, 14)), ('middle', (20, 30, 18)), ('ring', (24, 34, 20)), ('pinky', (26, 34, 20))):
            for i in range(3): dito(P[f'{d}_0{i+1}_{s}'], asse, g[i])
        for i, g in enumerate((6, 10, 14)): dito(P[f'thumb_0{i+1}_{s}'], asse, g)
if not PIENE:
    posa_mani()
    for p in parti:
        o = p['o']; bpy.context.view_layer.objects.active = o
        for md in [x for x in o.modifiers if x.type == 'ARMATURE']: bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode='OBJECT')

# ---------- geometria in coordinate mondo
def in_mondo(o):
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix(); o.data.transform(mw)
    for md in list(o.modifiers): o.modifiers.remove(md)
for p in parti: in_mondo(p['o'])
def bvh(oggetti):
    V, F = [], []
    for o in oggetti: k = len(V); V += [v.co.copy() for v in o.data.vertices]; F += [[k + i for i in f.vertices] for f in o.data.polygons]
    return BVHTree.FromPolygons(V, F)
def di(*tipi): return [p['o'] for p in parti if p['tipo'] in tipi]
GRUPPI = [x.name for x in rig.data.bones]
def pesi_da(dst, src, solo=None):
    """copia i pesi dal punto piu vicino di src"""
    from mathutils.kdtree import KDTree
    kd = KDTree(len(src.data.vertices)); [kd.insert(v.co, v.index) for v in src.data.vertices]; kd.balance(); ng = {g.index: g.name for g in src.vertex_groups}
    for v in dst.data.vertices:
        W = {}
        for _, i, d in kd.find_n(v.co, 4):
            for g in src.data.vertices[i].groups:
                if ng[g.group] in GRUPPI: W[ng[g.group]] = W.get(ng[g.group], 0) + g.weight / (d + .004)
        s = sum(W.values()) or 1
        for n, w in W.items(): (dst.vertex_groups.get(n) or dst.vertex_groups.new(name=n)).add([v.index], w / s, 'REPLACE')
def nuovo(n, V, F, UV=None, pesi=None, **k):
    """parte fatta da noi: colore pieno, pesi = nome osso | oggetto | funzione(co)->{osso:peso}"""
    me = bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in V], [], F); me.update(); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o)
    u = me.uv_layers.new(name='UVMap')
    for l in me.loops: u.data[l.index].uv = UV[l.vertex_index] if UV else (.5, .5)
    if isinstance(pesi, str): o.vertex_groups.new(name=pesi).add(range(len(V)), 1, 'REPLACE')
    elif callable(pesi):
        for i, v in enumerate(V):
            for g, w in pesi(Vector(v)).items(): (o.vertex_groups.get(g) or o.vertex_groups.new(name=g)).add([i], w, 'REPLACE')
    elif pesi: pesi_da(o, pesi)
    parti.append({'o': o, 'tipo': k.pop('tipo', 'altro'), 'dif': None, 'nor': None, 'id': 'nostro', **k}); return o
def griglia(nu, nv, f, chiuso=False):
    V = [f(i / (nu if chiuso else nu - 1), j / (nv - 1)) for j in range(nv) for i in range(nu)]; q = nu if chiuso else nu - 1
    return V, [[j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i] for j in range(nv - 1) for i in range(q)], [(i / nu, j / (nv - 1)) for j in range(nv) for i in range(nu)]
def busto(): return bvh([p['o'] for p in parti if p['tipo'] in ('maglia', 'pantaloni', 'completo', 'pelle', 'abito')])
def profilo(t, z, ang, cx=0, cy=None):
    """distanza dal centro del corpo alla superficie piu esterna, a quota z e angolo ang (0 = davanti)"""
    d = Vector((math.sin(ang), -math.cos(ang), 0)); c = Vector((cx, cy if cy is not None else O['spine_01'].y, z)); L = .3; h = t.ray_cast(c + d * L, -d, L); return (c, d, L - h[3] if h[0] else .12)
def tagliato(o):
    """copia senza maniche e mani: servono solo busto e gambe"""
    bm = bmesh.new(); bm.from_mesh(o.data); zs = O['upperarm_l'].z - .10; bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.calc_center_median().x) > .205 + max(0, .9 - f.calc_center_median().z) * .1 and f.calc_center_median().z < zs + .1], context='FACES'); me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); q = bpy.data.objects.new('t', me); return q
def cintura(z, alto, colore, sporge=.004, spess=.003, inclina=0, **k):
    t = bvh([tagliato(p['o']) for p in parti if p['tipo'] in ('maglia', 'completo')]); N = 40; R = [max(profilo(t, z + s * alto * .5 + inclina * math.cos(2 * math.pi * i / N), 2 * math.pi * i / N)[2] for s in (-1, 0, 1)) for i in range(N)]; R = [max(R[i], (R[i - 1] + R[(i + 1) % N]) / 2) for i in range(N)]
    def f(u, v):
        a = 2 * math.pi * u; i = round(u * N) % N; r = R[i] + sporge + (0 if v in (0, 1) else spess); vv = (0, 0, 1, 1)[round(v * 3)]; r = R[i] + (sporge * .2 if v in (0, 1) else sporge + spess); z0 = z + (vv - .5) * alto + inclina * math.cos(a)
        return (math.sin(a) * r, O['spine_01'].y - math.cos(a) * r, z0)
    V, F, U = griglia(N, 4, f, True); return nuovo('cintura', V, F, U, [p['o'] for p in parti if p['tipo'] in ('maglia', 'completo')][-1], colore=colore, ruvido=k.get('ruvido', .5))
def cappello_a_visiera(colore, banda, visiera=(.012, .012, .014)):
    tb = bvh(di('pelle', 'capelli')); cz = O['head'].z + (CODA['head'].z - O['head'].z) * .62; c = Vector((0, O['head'].y - .012, cz)); N = 36; Rr = []
    for i in range(N):
        a = 2 * math.pi * i / N; d = Vector((math.sin(a), -math.cos(a), 0)); h = tb.ray_cast(c + d * .3, -d, .3); Rr.append((.3 - h[3] if h[0] else .09) + .006)
    Rr = [(Rr[i - 1] + 2 * Rr[i] + Rr[(i + 1) % N]) / 4 for i in range(N)]; su = lambda a: .010 * math.cos(a)
    def banda_f(u, v): a = 2 * math.pi * u; r = Rr[round(u * N) % N]; return (math.sin(a) * r, c.y - math.cos(a) * r, cz + .002 + v * .032 + su(a))
    V, F, U = griglia(N, 3, banda_f, True); nuovo('banda', V, F, U, 'head', tipo='cappello', colore=colore, ruvido=.8)
    for q_, h_ in ((1.02, .030), (1.18, .058)):
        def fil(u, v): a = 2 * math.pi * u; r = Rr[round(u * N) % N] * q_ + .0015; return (math.sin(a) * r, c.y - math.cos(a) * r, cz + h_ + v * .005 + su(a) + (.022 * math.cos(a) * min(1, h_ / .07) + .008 * min(1, h_ / .06) if q_ > 1.1 else 0))
        V, F, U = griglia(N, 2, fil, True); nuovo('filetto', V, F, U, 'head', tipo='cappello', colore=banda, ruvido=.75)
    prof = [(1.0, .032), (1.07, .040), (1.15, .052), (1.17, .060), (1.12, .066), (.93, .070), (.6, .069), (.25, .066), (.01, .065)]
    def cima(u, v):
        a = 2 * math.pi * u; k = min(round(v * (len(prof) - 1)), len(prof) - 1); q, h = prof[k]; r = Rr[round(u * N) % N] * q; alza = (.022 * math.cos(a) + su(a)) * min(1, h / .07) * (q if q < 1 else 1); return (math.sin(a) * r, c.y - math.cos(a) * r, cz + h + alza + .008 * min(1, h / .06))
    V, F, U = griglia(N, len(prof), cima, True); nuovo('calotta', V, F, U, 'head', tipo='cappello', colore=colore, ruvido=.85, pieghe=.25)
    def vis(u, v):
        a = (u - .5) * 2.05; i = (a / (2 * math.pi) * N) % N; r0 = Rr[int(i) % N] * (1 - i % 1) + Rr[(int(i) + 1) % N] * (i % 1); L = .052 * math.cos(a * 1.42) ** .8 if abs(a * 1.42) < 1.57 else 0; r = r0 + L * v
        return (math.sin(a) * r0 + math.sin(a) * L * v * .7, c.y - math.cos(a) * r0 - L * v, cz + .004 + su(a) - .030 * v * v - .010 * v - .012 * abs(math.sin(a)) * v)
    V, F, U = griglia(17, 5, vis); nuovo('visiera', V, [f for f in F], U, 'head', tipo='cappello', colore=visiera, ruvido=.18)
    def cord(u, v): a = (u - .5) * 2.1; i = (a / (2 * math.pi) * N) % N; r = Rr[round(i) % N] + .004; return (math.sin(a) * r, c.y - math.cos(a) * r, cz + .004 + v * .007 + su(a))
    V, F, U = griglia(17, 2, cord); nuovo('soggolo', V, F, U, 'head', tipo='cappello', colore=(.72, .72, .74), ruvido=.35)
def casco(colore=(.45, .012, .010), nastro=(.75, .72, .30)):
    """elmo da vigile del fuoco: calotta, tesa, cresta e nastro rifrangente"""
    tb = bvh(di('pelle', 'capelli')); cz = O['head'].z + (CODA['head'].z - O['head'].z) * .54; N = 40; cy = O['head'].y - .008; Rr = []
    for i in range(N):
        a = 2 * math.pi * i / N; d = Vector((math.sin(a), -math.cos(a), 0)); h = tb.ray_cast(Vector((0, cy, cz)) + d * .3, -d, .3); Rr.append((.3 - h[3] if h[0] else .09) + .016)
    Rr = [(Rr[i - 2] + Rr[i - 1] + 2 * Rr[i] + Rr[(i + 1) % N] + Rr[(i + 2) % N]) / 6 for i in range(N)]; cima = max(v.co.z for q in di('pelle', 'capelli') for v in q.data.vertices) + .034 - cz
    def giro(q, h): return lambda u: (lambda a, r: (math.sin(a) * r, cy - math.cos(a) * r, cz + h + .012 * math.cos(a) * (1 if h < .05 else .3)))(2 * math.pi * u, Rr[round(u * N) % N] * q)
    prof = [(1.10, -.014), (1.11, -.008), (1.03, .002)] + [(1.02 * math.cos(t), .002 + (cima + .004) * math.sin(t)) for t in np.linspace(.08, math.pi / 2 - .01, 9)]
    V, F, U = griglia(N, len(prof), lambda u, v: giro(*prof[round(v * (len(prof) - 1))])(u), True); nuovo('elmo', V, F, U, 'head', tipo='cappello', colore=colore, ruvido=.28)
    V, F, U = griglia(N, 2, lambda u, v: giro(1.032, .012 + v * .020)(u), True); nuovo('nastro', V, F, U, 'head', tipo='cappello', colore=nastro, ruvido=.4)
    def cresta(u, v): t = .25 + u * 2.55; x = (v - .5) * .022; k = 1 - abs(v - .5) * 2; r = Rr[0] if t < math.pi / 2 else Rr[N // 2]; return (x, cy - math.cos(t) * r * 1.02, cz + .002 + (cima + .004) * math.sin(t) + .002 + .011 * k)
    V, F, U = griglia(16, 5, cresta); nuovo('cresta', V, F, U, 'head', tipo='cappello', colore=colore, ruvido=.3)
def cappello_cuoco():
    tb = bvh(di('pelle', 'capelli')); cz = O['head'].z + (CODA['head'].z - O['head'].z) * .66; N = 48; cy = O['head'].y - .01; Rr = []
    for i in range(N):
        a = 2 * math.pi * i / N; d = Vector((math.sin(a), -math.cos(a), 0)); h = tb.ray_cast(Vector((0, cy, cz)) + d * .3, -d, .3); Rr.append((.3 - h[3] if h[0] else .09) + .006)
    prof = [(1, 0), (1, .03), (1.01, .062), (1.10, .075), (1.24, .11), (1.28, .14), (1.18, .165), (.9, .178), (.5, .18), (.01, .176)]
    def f(u, v):
        a = 2 * math.pi * u; k = round(v * (len(prof) - 1)); q, h = prof[k]; onda = 1 + (.035 * math.sin(a * 12) if 3 <= k <= 7 else 0); r = Rr[round(u * N) % N] * q * onda; return (math.sin(a) * r, cy - math.cos(a) * r + (h * .12 if k > 3 else 0), cz + h + .012 * math.cos(a))
    V, F, U = griglia(N, len(prof), f, True); nuovo('toque', V, F, U, 'head', tipo='cappello', colore=(.86, .85, .82), ruvido=.9, pieghe=.4)
def grembiule(colore, alto=None, basso=None, largo=.19, pettorina=True, collo=.035, segue=False):
    """telo davanti che segue il corpo senza entrarci"""
    t = bvh([tagliato(p['o']) for p in parti if p['tipo'] in ('maglia', 'pantaloni', 'completo', 'abito')]); vita = O['spine_01'].z + .02; alto = O['spine_03'].z + .06 if alto is None else alto; basso = O['calf_l'].z + .06 if basso is None else basso; nu, nv = 21, 26; Y = {}; cy = O['spine_01'].y
    for j in range(nv):
        z = basso + (alto - basso) * j / (nv - 1); w = largo if z < vita else largo * (.62 if pettorina else 1) + (largo * .38) * max(0, 1 - (z - vita) / .05)
        while w > .08 and any(t.ray_cast(Vector((s * w, cy - .6, z)), Vector((0, 1, 0)), .62)[0] is None for s in (-1, 1)): w -= .006
        w -= .004
        for i in range(nu):
            x = (i / (nu - 1) * 2 - 1) * w; h = t.ray_cast(Vector((x, cy - .6, z)), Vector((0, 1, 0)), .75); Y[i, j] = [x, (h[0].y if h[0] else cy) - .015, z]
    for j in range(nv - 2, -1, -1): # sotto la pancia il telo cade dritto
        if Y[0, j][2] < O['pelvis'].z:
            for i in range(nu): Y[i, j][1] = min(Y[i, j][1], Y[i, j + 1][1] + .004)
    for _ in range(6): # tende il telo tra le gambe
        for j in range(nv):
            for i in range(1, nu - 1): Y[i, j][1] = min(Y[i, j][1], (Y[i - 1, j][1] + Y[i + 1, j][1]) / 2)
    if segue: # davanti alle cosce il telo sta piu' largo: camminando la gamba non lo buca
        for (i, j), q in Y.items(): q[1] -= .032 * max(0, min(1, (O['pelvis'].z - q[2]) / .12))
    V = [Y[i, j] for j in range(nv) for i in range(nu)]; F = [[j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i] for j in range(nv - 1) for i in range(nu - 1)]
    corpo = [p['o'] for p in parti if p['tipo'] in ('pantaloni', 'completo', 'abito')][-1]
    maglia = [p['o'] for p in parti if p['tipo'] in ('maglia', 'completo', 'abito')][-1]
    def peso(p):
        k = max(0, min(1, (O['pelvis'].z + (.05 if segue else -.02) - p.z) / (.13 if segue else .3))); s = max(0, min(1, .5 + p.x / (.40 if segue else .16))); s = s * s * (3 - 2 * s)
        kk = 1 if segue else .8
        if k > 0: return {'pelvis': 1 - k * kk, 'thigh_l': k * kk * s + 1e-4, 'thigh_r': k * kk * (1 - s) + 1e-4}
        q = max(0, min(1, (p.z - O['spine_01'].z) / (O['spine_03'].z - O['spine_01'].z))); return {'pelvis': max(0, 1 - 3 * q), 'spine_01': max(0, min(3 * q, 2 - 3 * q)), 'spine_02': max(0, 1 - abs(3 * q - 2)), 'spine_03': max(0, 3 * q - 2)}
    nuovo('grembiule', V, F, [(i / nu, j / nv) for j in range(nv) for i in range(nu)], peso, colore=colore, ruvido=.9, pieghe=.8, tipo='grembiule', facce=700)
    N = 40; tb = busto() # laccio in vita e al collo
    def lac(u, v): a = .75 + u * (2 * math.pi - 1.5); c, d, r = profilo(tb, vita, a); q = c + d * (r + .007); return (q.x, q.y, vita + (v - .5) * .022)
    V, F, U = griglia(N, 2, lac); nuovo('laccio', V, F, U, maglia, colore=colore, ruvido=.9)
    if pettorina:
        for s in (-1, 1):
            def br(u, v):
                x = s * (largo * .55 * (1 - u) + .055 * u); z = alto + (O['neck_01'].z + collo - alto) * u; h = tb.ray_cast(Vector((x, cy - .6, z)), Vector((0, 1, 0)), .8); return (x + s * (v - .5) * .02, (h[0].y if h[0] else O['neck_01'].y) - .007, z)
            V, F, U = griglia(8, 2, br); nuovo('bretella', V, F, U, maglia, colore=colore, ruvido=.9)
def tasconi(colore, src):
    """tasche laterali da pantaloni cargo"""
    o = [p['o'] for p in parti if p['id'] == src][0]; t = bvh([o])
    for s, l in ((1, 'l'), (-1, 'r')):
        zc = O['calf_' + l].z + (O['thigh_' + l].z - O['calf_' + l].z) * .36; H, W = .19, .165
        def lato(u, v, gonfio, h0, h1, w):
            y = O['thigh_' + l].y * .5 + O['calf_' + l].y * .5 + (u - .5) * w; z = zc + (h0 + (h1 - h0) * v) * H; h = t.ray_cast(Vector((s * .5, y, z)), Vector((-s, 0, 0)), .5); x = h[0].x if h[0] else s * .15
            e = min(u, 1 - u, v, 1 - v); return (x + s * (gonfio * min(1, e / .14) ** .5 + (-.004 if e == 0 else .002)), y, z)
        for g, h0, h1, w in ((.020, -.5, .42, W), (.027, .22, .52, W * 1.06)):
            V, F, U = griglia(11, 11 if h1 - h0 > .5 else 6, lambda u, v: lato(u, v, g, h0, h1, w)); F = F if s > 0 else [f[::-1] for f in F]; nuovo('tasca', V, F, U, o, colore=colore, ruvido=.85, pieghe=.7, tipo='altro', facce=260 if h1 - h0 > .5 else 120)
        V, F, U = griglia(3, 6, lambda u, v: tuple(Vector(lato(.44 + u * .12, .12 + v * .8, .031, -.25, .42, W)))); nuovo('fibbia', V, F if s > 0 else [f[::-1] for f in F], U, o, colore=(.03, .03, .035), ruvido=.4)
def orologio(l='l', colore=(.02, .02, .022)):
    a, e = O['hand_' + l], O['lowerarm_' + l]; d = (e - a).normalized(); c = a + d * .022; fuori = Vector((1 if l == 'l' else -1, 0, .15)); fuori = (fuori - d * fuori.dot(d)).normalized(); lat = d.cross(fuori); t = bvh(di('pelle', 'maglia', 'completo')); N = 20; R = []
    for i in range(N):
        g = 2 * math.pi * i / N; q = fuori * math.cos(g) + lat * math.sin(g); h = t.ray_cast(c + q * .08, -q, .08); R.append((.08 - h[3] if h[0] else .028) + .0015)
    def f(u, v): i = round(u * N) % N; g = 2 * math.pi * u; vv = (0, 0, 1, 1)[round(v * 3)]; r = R[i] + (0 if v in (0, 1) else .003); q = c + (fuori * math.cos(g) + lat * math.sin(g)) * r + d * (vv - .5) * .02; return tuple(q)
    V, F, U = griglia(N, 4, f, True); nuovo('cinturino', V, F, U, 'lowerarm_' + l, colore=colore, ruvido=.5)
    def cassa(u, v): g = 2 * math.pi * u; k = round(v * 4); r, h = ((.0195, 0), (.0195, .009), (.017, .011), (.0165, .010), (.0001, .010))[k]; q = c + fuori * (R[0] + h) + (lat * math.cos(g) + d * math.sin(g)) * r; return tuple(q)
    V, F, U = griglia(16, 5, cassa, True); nuovo('cassa', V, F, U, 'lowerarm_' + l, colore=(.05, .05, .055), ruvido=.2)
def bandoliera(colore):
    t = busto(); N = 64
    pa, pb = Vector((-.11, O['spine_01'].y, O['clavicle_l'].z + .02)), Vector((.17, O['spine_01'].y, O['pelvis'].z + .06)); d = (pb - pa).normalized(); c = (pa + pb) / 2; n2 = Vector((0, -1, 0)); K = (pb - pa).length / 2 * 1.05; P = []
    for i in range(N):
        a = 2 * math.pi * i / N; q = (d * math.cos(a) * 1.0 + n2 * math.sin(a)); h = t.ray_cast(c + q * .6, -q, .6); P.append(h[0] + q * .006 if h[0] else c + q * .12)
    lat = d.cross(n2).normalized(); f = lambda u, v: tuple(P[round(u * N) % N] + lat * (v - .5) * .045); V, F, U = griglia(N, 2, f, True); nuovo('bandoliera', V, F, U, [p['o'] for p in parti if p['tipo'] in ('maglia', 'completo')][-1], colore=colore, ruvido=.45)
for p in parti: # occhiali su misura: stringe il frontale intorno al centro degli occhi, alza sul naso; le stanghette restano attaccate alle orecchie
    if p['tipo'] == 'occhiali' and (p.get('stringe') or p.get('alza')):
        ve = p['o'].data.vertices; y0 = min(v.co.y for v in ve); zm = sum(v.co.z for v in ve if v.co.y < y0 + .02) / max(1, sum(v.co.y < y0 + .02 for v in ve)); s_ = p.get('stringe', 1)
        for v in ve: k = max(0, min(1, 1 - (v.co.y - y0 - .025) / .07)); f_ = 1 + (s_ - 1) * k; v.co.x *= f_; v.co.z = zm + (v.co.z - zm) * f_ + p.get('alza', 0) * k
for p in parti: # cappuccio abbassato: tondo e morbido, senza punte
    if p.get('cappuccio'):
        bm = bmesh.new(); bm.from_mesh(p['o'].data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); q = [v for v in bm.verts if v.co.z > O['neck_01'].z - .035 and (abs(v.co.x) > .06 or v.co.y > O['neck_01'].y)]
        for _ in range(p['cappuccio']): bmesh.ops.smooth_vert(bm, verts=q, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bm.to_mesh(p['o'].data); bm.free()
for p in parti: # giacca con l'orlo dritto
    if p.get('orlo'):
        zo = O['pelvis'].z + p['orlo']
        for v in p['o'].data.vertices: v.co.z = max(v.co.z, zo + (v.co.z - zo) * .06) if abs(v.co.x) < abs(O['thigh_l'].x) + .16 else v.co.z
# maglie un po' piu larghe in vita: cadono dritte, non aderenti
for p in parti:
    L_ = p.get('largo', .014 if p['tipo'] == 'maglia' and C['sesso'] == 'm' else 0)
    if L_:
        zv, zs, zb = O['spine_01'].z + .04, O['spine_03'].z + .02, O['pelvis'].z - .05; ay = O['spine_01'].y; xm = abs(O['upperarm_l'].x) + .02
        for v in p['o'].data.vertices:
            z = v.co.z
            if abs(v.co.x) > xm + max(0, zs - z) * .25: continue
            k = max(0, 1 - (z - zv) / (zs - zv)) if z > zv else max(.45, 1 - (zv - z) / (zv - zb) * .55); k = k * k * (3 - 2 * k); d = Vector((v.co.x, v.co.y - ay, 0)); d.normalize(); v.co += Vector((d.x * 1.25, d.y, 0)) * L_ * k
PETTO = {}
# la camicia da uomo ha taschini spessi in rilievo che con la luce sembrano un seno: davanti si adagia tutto su una superficie liscia (il rilievo resta al 12%)
for p in parti:
    if p['id'] != 'elvs_male_shirt_untucked_bd1': continue
    me = p['o'].data; cy = O['spine_02'].y; zb, za = O['spine_01'].z + .05, O['neck_01'].z - .035; tela = bvh([p['o']]); lisc = lambda q: (lambda k: k * k * (3 - 2 * k))(max(0., min(1., q)))
    def davanti(t_, x, z): h = t_.ray_cast(Vector((x, cy - .6, z)), Vector((0, 1, 0)), .6); return h[0].y if h[0] else None
    X_, Y_ = [], []
    for a in range(-19, 20):
        for c in range(0, 34):
            x, z = a * .01, zb - .05 + (za - zb + .07) * c / 33; y = davanti(tela, x, z)
            if y is not None and y < cy - .02: X_.append((x, z)); Y_.append(y)
    X_ = np.array(X_); Y_ = np.array(Y_); zc = (za + zb) / 2; base_ = lambda x, z: np.stack([(x / .2) ** i * ((z - zc) / .2) ** j for i in (0, 2) for j in range(3)], -1); w_ = np.ones(len(Y_))  # una gobba sola, come un torace
    for _ in range(12): q_ = np.linalg.lstsq(base_(X_[:, 0], X_[:, 1]) * w_[:, None], Y_ * w_, rcond=None)[0]; r_ = Y_ - base_(X_[:, 0], X_[:, 1]) @ q_; w_ = 1 / (1 + (r_ / .006) ** 2)
    n = 0; piu = 0
    for v in me.vertices:
        c = v.co
        if c.y > cy: continue
        k = lisc((c.z - zb) / .06) * lisc((za - c.z) / .05) * lisc((.185 - abs(c.x)) / .05)
        if k <= 0: continue
        s = float(base_(np.array(c.x), np.array(c.z)) @ q_); y = s + (c.y - s) * .12
        piu = max(piu, abs(y - c.y) * k); c.y += (y - c.y) * k; n += 1
    for v in di('pelle')[0].data.vertices: # il corpo sotto si ritira dietro la stoffa (li' non si vede mai)
        c = v.co
        if c.y > cy: continue
        k = lisc((c.z - zb) / .06) * lisc((za - c.z) / .05) * lisc((.185 - abs(c.x)) / .05)
        if k > 0: c.y += (max(c.y, float(base_(np.array(c.x), np.array(c.z)) @ q_) + .009) - c.y) * k
    PETTO[p['id']] = (base_, q_, zb, za, cy, lisc)
    me.update(); log('petto liscio', n, 'spostato al piu', round(piu, 3), 'scarto', round(float(np.abs(r_).mean()), 4))
# la felpa col cappuccio da uomo gonfiava davanti (petto e pancia di profilo): il davanti si avvicina al corpo e da li' cade dritto, le pieghe restano
for p in parti:
    if p['id'] != 'elvs_hooded_sweat_jacket1' or C['sesso'] != 'm': continue
    me = p['o'].data; cy = O['spine_02'].y; tela = bvh([p['o']]); corpo_ = bvh(di('pelle')); lisc = lambda q: (lambda k: k * k * (3 - 2 * k))(max(0., min(1., q)))
    zb = min(v.co.z for v in me.vertices if abs(v.co.x) < .12); za = O['neck_01'].z - .02; PX = np.arange(-22, 23) * .01; PZ = np.arange(zb - .02, za + .03, .01)
    def davanti(t_, x, z): h = t_.ray_cast(Vector((x, cy - .6, z)), Vector((0, 1, 0)), .6); return h[0].y if h[0] else np.nan
    Yt = np.array([[davanti(tela, x, z) for x in PX] for z in PZ]); Yb = np.array([[davanti(corpo_, x, z) for x in PX] for z in PZ])
    def pieno(A): # i buchi prendono il valore piu' vicino sulla riga, poi sulla colonna
        for B in (A, A.T):
            for r in B:
                ok = np.flatnonzero(~np.isnan(r))
                if len(ok): r[:] = np.interp(np.arange(len(r)), ok, r[ok])
        return A
    def sfuma(A, s): n = int(3 * s); w = np.exp(-(np.arange(-n, n + 1) / s) ** 2 / 2); w /= w.sum(); f = lambda r: np.convolve(np.pad(r, n, 'edge'), w, 'valid'); return np.apply_along_axis(f, 1, np.apply_along_axis(f, 0, A))
    Yt, Yb = pieno(Yt), pieno(Yb); T_ = Yb.copy(); alto = int(np.searchsorted(PZ, O['spine_03'].z + .10))
    for i in range(alto - 1, -1, -1): T_[i] = np.minimum(T_[i], T_[i + 1] + .07 * .01) # la stoffa pende dal punto piu' sporgente, rientrando appena
    spes = np.interp(PZ, [zb, zb + .06, O['spine_02'].z, O['spine_03'].z, za], [.020, .026, .024, .017, .020]); T_ = sfuma(T_ - spes[:, None], 2.2); Ys = sfuma(Yt, 2.2); D = np.clip(T_ - Ys, 0, .09); D = sfuma(D, 1.5); piu = 0
    for i in range(0, len(PZ), 6): log('felpa z', round(float(PZ[i]), 2), 'corpo', round(float(Yb[i, 22]), 3), 'stoffa', round(float(Ys[i, 22]), 3), 'voluta', round(float(T_[i, 22]), 3), 'a lato', round(float(Yb[i, 34]), 3), round(float(Ys[i, 34]), 3), round(float(T_[i, 34]), 3))
    for v in me.vertices:
        c = v.co
        if c.y > cy: continue
        k = lisc((za - c.z) / .07) * lisc((.20 - abs(c.x)) / .07) * lisc((cy - c.y) / .13)  # .13: con meno, due strati vicini si scambierebbero di posto
        if k <= 0: continue
        i = min(max((c.z - PZ[0]) / .01, 0), len(PZ) - 1.001); j = min(max((c.x - PX[0]) / .01, 0), len(PX) - 1.001); a_, b_ = int(i), int(j); u, w = i - a_, j - b_
        d = (D[a_, b_] * (1 - u) + D[a_ + 1, b_] * u) * (1 - w) + (D[a_, b_ + 1] * (1 - u) + D[a_ + 1, b_ + 1] * u) * w; c.y += float(d) * k; piu = max(piu, float(d) * k)
    # le bocche delle tasche si ripiegano su se stesse e resterebbero triangoli neri: li' la stoffa si distende
    bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); S_ = {v for v in bm.verts if v.co.y < cy - .07 and abs(v.co.x) < .165 and zb + .02 < v.co.z < O['spine_03'].z and v.normal.y > -.45}
    for _ in range(2): S_ |= {e.other_vert(v) for v in S_ for e in v.link_edges}
    for _ in range(14): bmesh.ops.smooth_vert(bm, verts=list(S_), factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(me); bm.free(); me.update(); log('felpa accostata al corpo, al piu', round(piu, 3), 'punti distesi', len(S_))
# il cappuccio segue la schiena e il collo, non le braccia
for p in parti:
    if p['id'] != 'elvs_hooded_sweat_jacket1': continue
    o = p['o']; gi = {g.name: g for g in o.vertex_groups}; ng = {g.index: g.name for g in o.vertex_groups}; me_ = gi.get('spine_03') or o.vertex_groups.new(name='spine_03')
    for v in o.data.vertices:
        r_ = math.hypot(v.co.x, v.co.y - O['neck_01'].y); k = max(0, min(1, (v.co.z - O['upperarm_l'].z - .035) / .03)) * max(0, min(1, (.24 - r_) / .05))
        kz = max(0, min(1, (v.co.z - O['upperarm_l'].z - .055) / .035))
        if kz and r_ > .13: q_ = (.13 + (r_ - .13) * (1 - .5 * kz)) / r_; v.co.x *= q_; v.co.y = O['neck_01'].y + (v.co.y - O['neck_01'].y) * q_
        if k <= 0: continue
        via = 0
        for g in [(ng[g.group], g.weight) for g in v.groups]:
            if g[0][:8] in ('upperarm', 'clavicle', 'lowerarm'): via += g[1] * k; gi[g[0]].add([v.index], g[1] * (1 - k), 'REPLACE')
        if via: me_.add([v.index], via, 'ADD')
def toppa(x, z, largo, alto, colore, punta=0, spess=.0035, giro=0, borchie=0, **k):
    """tasca cucita sul grembiule: segue il telo; punta = quanto scende al centro in basso; borchie = quante, in alto"""
    o = [p['o'] for p in parti if p['tipo'] == 'grembiule'][0]; t = bvh([o]); co_, si_ = math.cos(giro), math.sin(giro); cy = O['spine_01'].y
    def su(px, pz, fuori): h = t.ray_cast(Vector((px, cy - .8, pz)), Vector((0, 1, 0)), 1.2); return (px, (h[0].y if h[0] else cy - .15) - fuori, pz)
    def f(u, v):
        dx, dz = (u - .5) * largo, (v - .5) * alto
        if punta: dz -= punta * (1 - abs(2 * u - 1)) * (1 - v)
        return su(x + dx * co_ - dz * si_, z + dx * si_ + dz * co_, .0015 if min(u, 1 - u, v, 1 - v) < 1e-6 else spess)
    V, F, U = griglia(11, 9, f); nuovo('toppa', V, F, U, o, colore=colore, ruvido=.8, pieghe=k.get('pieghe', .5))
    for i in range(borchie):
        c = Vector(f(.08 + .84 * i / max(1, borchie - 1), .93)); V = [c + Vector((0, -.0022, 0))] + [c + Vector((math.cos(q) * .0055, 0, math.sin(q) * .0055)) for q in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
        nuovo('borchia', V, [[0, 1 + j, 1 + (j + 1) % 8] for j in range(8)], None, o, colore=(.50, .33, .10), ruvido=.3)
def anello(x, z, r=.013, colore=(.50, .33, .10)):
    """occhiello d'ottone sul grembiule"""
    o = [p['o'] for p in parti if p['tipo'] == 'grembiule'][0]; h = bvh([o]).ray_cast(Vector((x, O['spine_01'].y - .8, z)), Vector((0, 1, 0)), 1.2); y = (h[0].y if h[0] else O['spine_01'].y - .15) - .006
    def f(u, v): a, b_ = 2 * math.pi * u, 2 * math.pi * v; q = r + .0032 * math.cos(b_); return (x + math.cos(a) * q, y + .0032 * math.sin(b_), z + math.sin(a) * q)
    V, F, U = griglia(16, 6, f, True); nuovo('anello', V, F, U, o, colore=colore, ruvido=.3)
def bottoni_veri(x=.085, stringe=.7, righe=5, colore=(.006, .006, .007), r=.0062):
    """due file di bottoni tondi da giacca da cuoco"""
    m = [p['o'] for p in parti if p['tipo'] == 'maglia'][-1]; t = bvh([m]); z1 = O['neck_01'].z - .045; z0 = O['pelvis'].z + .02
    for k in range(righe):
        q = k / (righe - 1); z = z1 + (z0 - z1) * q
        for s in (-1, 1):
            xx = s * x * (1 - (1 - stringe) * q); h = t.ray_cast(Vector((xx, O['spine_01'].y - .8, z)), Vector((0, 1, 0)), 1.2)
            if not h[0]: continue
            c = h[0] + Vector((0, -.0025, 0)); V, F, U = griglia(8, 5, lambda u, v: tuple(c + Vector((math.sin(math.pi * v) * math.cos(2 * math.pi * u) * r, math.sin(math.pi * v) * math.sin(2 * math.pi * u) * r, math.cos(math.pi * v) * r))), True); nuovo('bottone', V, F, U, m, colore=colore, ruvido=.25, pieghe=0)
def coreana(colore, alto=.046, apre=.20):
    """collo dritto da cuoco, aperto appena davanti"""
    m = [p['o'] for p in parti if p['tipo'] == 'maglia'][-1]; t = bvh(di('pelle')); cy = O['neck_01'].y; zb = O['neck_01'].z + .004; N = 30
    def f(u, v):
        a = apre + u * (2 * math.pi - 2 * apre); d = Vector((math.sin(a), -math.cos(a), 0)); dav = max(0, math.cos(a)); vv = (0, .5, 1, 1, .45)[round(v * 4)]; dentro = (0, 0, 0, 1, 1)[round(v * 4)]; z = zb - .030 * dav + .012 * max(0, -math.cos(a)) + alto * vv; c = Vector((0, cy, z)); h = t.ray_cast(c + d * .16, -d, .16); r_ = min(.16 - h[3] if h[0] else .065, .085); return tuple(c + d * (r_ + .011 - .003 * vv - .003 * dentro))
    V, F, U = griglia(N, 5, f); nuovo('coreana', V, F, U, m, colore=colore, ruvido=.85)
def stampa(disegno, x, z, largo, sfondo, inchiostro=.80):
    """stampa nitida sulla maglia: un velo di stoffa con il disegno, che segue il petto"""
    m = [p['o'] for p in parti if p['tipo'] == 'maglia'][-1]; t = bvh([m]); im = bpy.data.images.load(os.path.join(QUI, 'disegni', disegno + '.png')); im.colorspace_settings.name = 'Non-Color'; w_, h_ = im.size; a = np.empty(w_ * h_ * 4, 'f4'); im.pixels.foreach_get(a); a = a.reshape(h_, w_, 4)[..., :1]; mg = 14; a = np.pad(a, ((mg, mg), (mg, mg), (0, 0))); H_, W_ = a.shape[:2]
    s = np.array(sfondo) ** (1 / 2.2); c = s * (1 - a) + a * inchiostro ** (1 / 2.2); f = tempfile.mktemp('.png'); o = bpy.data.images.new('stampa', W_, H_); o.colorspace_settings.name = 'Non-Color'; o.pixels.foreach_set(np.concatenate([c, np.ones_like(a)], 2).astype('f4').ravel()); o.filepath_raw = f; o.file_format = 'PNG'; o.save(); alto = largo * H_ / W_
    def p_(u, v): xx, zz = x + (u - .5) * largo, z + (v - .5) * alto; h = t.ray_cast(Vector((xx, O['spine_01'].y - .8, zz)), Vector((0, 1, 0)), 1.2); return (xx, (h[0].y if h[0] else O['spine_01'].y - .1) - .0042, zz)
    V, F, _ = griglia(13, 7, p_); Y = np.array([v[1] for v in V]).reshape(7, 13)
    for _ in range(40): # tesa: i cordoncini e le pieghe sotto non la bucano
        Y[:, 1:-1] = np.minimum(Y[:, 1:-1], (Y[:, :-2] + Y[:, 2:]) / 2); Y[1:-1] = np.minimum(Y[1:-1], (Y[:-2] + Y[2:]) / 2)
    V = [(v[0], y, v[2]) for v, y in zip(V, Y.ravel())]; U = [(.002 + .996 * i / 12, .002 + .996 * j / 6) for j in range(7) for i in range(13)]; nuovo('stampa', V, F, U, m, ruvido=.88, pieghe=0); parti[-1]['dif'] = f; parti[-1]['densita'] = 9
def bracciale(l='r', colore=(.62, .62, .62)):
    a, e = O['hand_' + l], O['lowerarm_' + l]; d = (e - a).normalized(); c = a + d * .018; q0 = d.orthogonal().normalized(); q1 = d.cross(q0); t = bvh(di('pelle')); N = 24
    def f(u, v): i = round(u * N) % N; g = 2 * math.pi * i / N; q = q0 * math.cos(g) + q1 * math.sin(g); h = t.ray_cast(c + q * .08, -q, .08); r = (.08 - h[3] if h[0] else .03) + (.0005, .0045, .0045, .0005)[round(v * 3)] + (.0012 if i % 2 else 0); return tuple(c + q * r + d * ((0, .2, .8, 1)[round(v * 3)] - .5) * .009)
    V, F, U = griglia(N, 4, f, True); nuovo('bracciale', V, F, U, 'lowerarm_' + l, colore=colore, ruvido=.25)
def goccia(colore=(.014, .014, .016), alto_=(.004, .004, .004), basso_=(.075, .075, .075), largo=.058, h=.050, panto=False, spess=1., giu=0.):
    """occhiali da sole a goccia: montatura sottile, doppio ponte, lenti sfumate"""
    oc = [p['o'] for p in parti if p['tipo'] == 'occhi'][0]; L_ = [v.co for v in oc.data.vertices if v.co.x > 0]; ex = (min(v.x for v in L_) + max(v.x for v in L_)) / 2; ez = (min(v.z for v in L_) + max(v.z for v in L_)) / 2; ey = min(v.y for v in L_); t = bvh(di('pelle')); cx, cz = max(ex + .002, largo / 2 + .008), ez - .004 - giu
    def sagoma(a): # goccia: piatta sopra verso l'esterno, piena in basso, taglio in dentro verso il naso
        c, s = math.cos(a), math.sin(a)
        if panto: return math.copysign(abs(c) ** (.80 if s > 0 else 1), c) * largo / 2 * (1 - .08 * max(0, -s)), math.copysign(abs(s) ** .92, s) * h / 2 * (.86 if s > 0 else 1.06) # tondi, appena piu' larghi in alto
        x = math.copysign(abs(c) ** .82, c) * largo / 2; z = math.copysign(abs(s) ** .86, s) * h / 2; giu = max(0, -s); return x * (1 - (.20 if c < 0 else .10) * giu) + .002 * giu, z * (.86 if s > 0 else 1.08) + (.0035 * c if s > 0 else 0)
    A_ = [sagoma(2 * math.pi * i / 28) for i in range(28)]; davanti = 9.
    for x, z in A_ + [(x * .5, z * .5) for x, z in A_]:
        q = t.ray_cast(Vector((cx + x, ey - .3, cz + z)), Vector((0, 1, 0)), .5)
        if q[0]: davanti = min(davanti, q[0].y - (cx + x) ** 2 * -1.6)
    y0 = min(davanti - .003, ey - .009); fy = lambda x, z: y0 + 1.6 * x * x - (cz - z) * -.06   # curva sul viso e un po' inclinata
    f = tempfile.mktemp('.png'); im = bpy.data.images.new('lente', 8, 64); px = []
    for j in range(64):
        k = max(0., min(1., (j / 63 - .08) / .48)); k = k * k * (3 - 2 * k); c = [(b_ * (1 - k) + a_ * k) ** (1 / 2.2) for a_, b_ in zip(alto_, basso_)]; px += [*c, 1.] * 8
    im.pixels = px; im.filepath_raw = f; im.file_format = 'PNG'; im.save()
    for s in (1, -1):
        def lente(u, v): x, z = sagoma(2 * math.pi * u); return (s * (cx + x * v), fy(cx + x * v, cz + z * v) - .0012 * (1 - v * v), cz + z * v)
        if panto: pass
        else:
          V, F, _ = griglia(28, 4, lente, True); F = [q if s > 0 else q[::-1] for q in F]; U = [(.5, max(.02, min(.98, (v[2] - cz) / (h * 1.06) + .5))) for v in V]; nuovo('lente', V, F, U, 'head', ruvido=.22, pieghe=0); parti[-1]['dif'] = f; parti[-1]['densita'] = 1.5
        def orlo(u, v): x, z = sagoma(2 * math.pi * u); b_ = 2 * math.pi * v; r = math.hypot(x, z); e = 1 + (.0010 + .0024 * spess * math.cos(b_)) / r; return (s * (cx + x * e), fy(cx + x, cz + z) + .0019 * math.sin(b_) - .0006, cz + z * e)
        V, F, U = griglia(28, 6, orlo, True); nuovo('orlo', V, [q if s < 0 else q[::-1] for q in F], U, 'head', colore=colore, ruvido=.22)
        zs = cz + h * .27; xe = cx + largo / 2 - .001; orec = O['head'].y + .012
        def asta(u, v): # dal cerniera all'orecchio, poi scende
            y = fy(xe, zs) + (orec + .022 - fy(xe, zs)) * u; q = t.ray_cast(Vector((s * .2, y, zs)), Vector((-s, 0, 0)), .2); xx = max(xe + .001, abs(q[0].x) + .002 if q[0] else 0) if u < .75 else xasta; b_ = 2 * math.pi * v; giu = max(0, u - .78) / .22; return (s * (xx + .0011 * math.cos(b_)), y, zs + (.0026 - .001 * u) * math.sin(b_) - .020 * giu * giu)
        q = t.ray_cast(Vector((s * .2, orec - .03, zs)), Vector((-s, 0, 0)), .2); xasta = max(xe, abs(q[0].x) + .002 if q[0] else xe); V, F, U = griglia(4, 12, lambda u, v: asta(v, u), True); nuovo('asta', V, [q_ if s < 0 else q_[::-1] for q_ in F], U, 'head', colore=colore, ruvido=.25)
    for zz, su_, r in (((cz + h * .20, .0035, .0030),) if panto else ((cz + h * .16, .002, .0022), (cz + h * .40, .0015, .0022))): # doppio ponte
        xi = cx - largo * .5 * (.98 if zz < cz + h * .3 else .50)
        def ponte(u, v): x = xi * (2 * u - 1); b_ = 2 * math.pi * v; return (x, fy(x, zz) - .0005 + r * math.sin(b_), zz + su_ * math.sin(math.pi * u) + r * math.cos(b_))
        V, F, U = griglia(6, 9, lambda u, v: ponte(v, u), True); nuovo('ponte', V, F, U, 'head', colore=colore, ruvido=.22)
def panto(colore=(.010, .010, .011), **k):
    """occhiali da vista tondi in acetato nero, con le due borchie d'argento"""
    goccia(colore=colore, panto=True, **{'largo': .050, 'h': .043, 'spess': 1.0, **k}); orli = [p['o'] for p in parti if p.get('nome') == 'orlo' or p['o'].name.startswith('orlo')][-2:]
    for o in orli:
        vs = [o.matrix_world @ v.co for v in o.data.vertices]; s = 1 if vs[0].x > 0 else -1; m = max(abs(v.x) for v in vs); zc = (max(v.z for v in vs) + min(v.z for v in vs)) / 2 + .0125; y = min(v.y for v in vs if abs(v.x) > m - .012)
        q = min(vs, key=lambda v: (abs(v.x) - m + .001) ** 2 + (v.z - zc) ** 2 + (v.y - y) ** 2 * .1); c = Vector((q.x, q.y - .0012, q.z)); V = [c + Vector((0, -.0012, 0))] + [c + Vector((math.cos(a) * .0021, 0, math.sin(a) * .0014)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]]
        nuovo('borchia', V, [[0, 1 + i, 1 + (i + 1) % 6] for i in range(6)], None, 'head', colore=(.55, .55, .56), ruvido=.25, pieghe=0)
def orecchino(l='l', colore=(.012, .012, .013)):
    s = 1 if l == 'l' else -1; vs = [o.matrix_world @ v.co for o in di('pelle') for v in o.data.vertices]; hz = O['head'].z; T_ = [v for v in vs if s * v.x > 0 and hz + .01 < v.z < hz + .13]; m = max(s * v.x for v in T_); E_ = [v for v in T_ if s * v.x > m - .022]; c = min(E_, key=lambda v: v.z) + Vector((s * .002, 0, .004)); r = .0034
    V, F, U = griglia(6, 5, lambda u, v: tuple(c + Vector((math.sin(math.pi * v) * math.cos(2 * math.pi * u) * r, math.sin(math.pi * v) * math.sin(2 * math.pi * u) * r, math.cos(math.pi * v) * r))), True); nuovo('orecchino', V, F, U, 'head', colore=colore, ruvido=.3, pieghe=0)
def chioma(fronte=.72, tempie=.52, ciuffo=.020, lati=.0045, dietro=.008, piega=.35, ciocche=120, semi=3, chiaro=1.35, scuro=.72, basetta=-.24, stretto=.001, stempia=0.):
    """capelli da uomo modellati sulla testa, non presi dalla libreria: attaccatura disegnata, ciuffo pettinato indietro, lati corti.
    fronte, tempie, basetta = altezza dell'attaccatura rispetto agli occhi, in parti della distanza occhi-mento (si misura sulla foto)"""
    rn = np.random.default_rng(semi); t = bvh(di('pelle')); vs = np.array([(o.matrix_world @ v.co)[:] for o in di('pelle') for v in o.data.vertices]); Lp = np.array(C['punti']); ez = Lp[[33, 133, 362, 263], 2].mean(); u_ = ez - Lp[152, 2]
    T_ = vs[(vs[:, 2] > ez - .06)]; T_ = T_[np.hypot(T_[:, 0], T_[:, 1] - O['head'].y) < .16]; al = T_[T_[:, 2] > ez + .055]; cy = (al[:, 1].min() + al[:, 1].max()) / 2; XM = np.abs(al[:, 0]).max(); E_ = T_[np.abs(T_[:, 0]) > np.abs(T_[:, 0]).max() - .012]; ae = math.degrees(math.atan2(np.abs(E_[:, 0]).mean(), cy - E_[:, 1].mean())); za = min(.14, (T_[np.abs(T_[:, 0]) > XM + .006][:, 2].max() - ez) / u_)
    c0 = Vector((0, cy, ez + .035)); log('chioma: orecchio a', round(ae), 'cima', round(za, 2), 'testa larga', round(XM * 2, 3))
    A_ = [0, 14, 27, 38, 48, 57, ae - 31, ae - 27, ae - 20, ae - 13, ae - 9, ae, ae + 10, ae + 17, ae + 24, 150, 180]; H_ = [fronte, fronte + .01, fronte - .01, fronte - .06, tempie, tempie - .17, .20, .02, basetta, basetta + .02, za + .03, za + .07, za + .02, -.05, -.40, -.62, -.66]
    H_ = [h_ + stempia * k_ for h_, k_ in zip(H_, [0, .35, 1, 1.25, .8, .3] + [0] * 14)]
    def alt(a): return ez + u_ * float(np.interp(abs(a), A_, H_))
    def cute(a, e):
        ra, re = math.radians(a), math.radians(e); d = Vector((math.sin(ra) * math.cos(re), -math.cos(ra) * math.cos(re), math.sin(re))); h = t.ray_cast(c0 + d * .3, -d, .3); q = h[0] if h[0] else c0 + d * .1
        if q.z > ez - .01 and abs(q.x) > XM: q = Vector((math.copysign(XM, q.x), q.y, q.z)) # non sale sulle orecchie
        return q, d
    bordo = {}
    def eb(a): # angolo dell'attaccatura a quell'azimut
        k = round(a * 2)
        if k not in bordo:
            z = alt(a); lo, hi = -70., 85.
            for _ in range(16):
                m = (lo + hi) / 2
                if cute(a, m)[0].z < z: lo = m
                else: hi = m
            bordo[k] = (lo + hi) / 2
        return bordo[k]
    ss = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(max(0, min(1, (x - a) / (b - a))))
    def pelo(a, v, su=0.): # punto sulla superficie dei capelli
        a = (a + 180) % 360 - 180; e0 = eb(a); q, d = cute(a, e0 + (90 - e0) * v); sopra = ss(ez + u_ * .42, ez + u_ * .80, q.z); av = max(0, math.cos(math.radians(a))) ** 1.2; fv_ = ss(.35, .95, v); av += (.45 - av) * fv_; base = lati + (dietro - lati) * ss(110, 160, abs(a)); h = base + sopra * (ciuffo * (.55 + .45 * av) - base); h *= .06 + .94 * ss(-.02, .19, v); onda = 1 + .10 * math.sin(a * .21 + 1.3) * sopra
        n = (d + Vector((0, 0, .5 * sopra))).normalized(); w_ = q + n * (h * onda + su) + Vector((0, -.006 * sopra * av * ss(0, .12, v) * (1 - ss(.12, .5, v)), 0)); lim = XM + stretto + su; w_.x = math.copysign(lim + (abs(w_.x) - lim) * .15, w_.x) if abs(w_.x) > lim else w_.x; return w_
    nu, nv = 60, 15; vv = [0, .025, .06, .11, .17, .24, .32, .4, .49, .58, .67, .76, .85, .93, .995]
    V = [tuple(pelo(-180 + 360 * i / nu, vv[j], .0008 + .0016 * min(1, vv[j] / .1))) for j in range(nv) for i in range(nu + 1)]; UV = [(.70 * i / nu, .012 + .976 * vv[j]) for j in range(nv) for i in range(nu + 1)]; F = [[j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i] for j in range(nv - 1) for i in range(nu)]
    for k in range(ciocche): # ciocche sopra: danno volume e una cima non liscia
        fr = k < ciocche * .45; a = rn.uniform(-52, 52) if fr else rn.uniform(-105, 105); v0 = rn.uniform(.03, .11) if fr else rn.uniform(.16, .62); dv = rn.uniform(.24, .36); la = rn.uniform(5, 8) if fr else rn.uniform(5, 9); dr = piega * rn.uniform(10, 34) + rn.normal(0, 5); al_ = rn.uniform(.0012, .0045) * (1.2 if fr else 1); q0 = len(V); c_ = rn.integers(0, 6); n5 = 6
        for j in range(n5):
            s = j / (n5 - 1); v = min(.97, v0 + dv * s); w = la * (1 + 1.4 * v) * (.75 + .25 * math.sin(math.pi * min(1, s * 1.3)))
            for i in (-1, 0, 1): V.append(tuple(pelo(a + dr * s + i * w / 2, v, .0012 + al_ * math.sin(math.pi * min(1, .12 + s * .85)) + (.0009 if i == 0 else 0)))); UV.append((.72 + (c_ + .5 + i * .46) * .28 / 6, .02 + .96 * s))
        F += [[q0 + j * 3 + i, q0 + j * 3 + i + 1, q0 + j * 3 + i + 4, q0 + j * 3 + i + 3] for j in range(n5 - 1) for i in range(2)]
    # disegno dei peli: righe lungo la pettinata, bordo a punte, cima piu' chiara dei lati
    W, H = 2048, 1024; al = lambda m, k: np.stack([np.convolve(np.r_[c[-k:], c, c[:k]], np.hanning(2 * k + 1) / k, 'same')[k:-k] for c in m.T], 1)
    rig = np.zeros((H, W)); 
    for fine, lung, peso_ in ((1, 160, .5), (3, 240, .35), (9, 300, .3)): m = np.repeat(rn.standard_normal((H // 8, W // fine + 1)), fine, 1)[:, :W]; m = al(m, lung // 8); m = np.repeat(m, 8, 0); rig += peso_ * m / m.std()
    rig /= rig.std(); vy = (np.arange(H) + .5)[:, None] / H; ux = (np.arange(W) + .5)[None] / W; az = np.abs(ux / .70 * 360 - 180); top = np.clip((vy - .16) / .2, 0, 1) * (az > 62) + np.clip((vy - .02) / .08, 0, 1) * (az <= 62); lum_ = (scuro + (chiaro - scuro) * top) * (1 + .34 * rig)
    punte = np.repeat(rn.random((1, W // 5 + 1)), 5, 1)[:, :W] * .6 + np.repeat(rn.random((1, W // 2 + 1)), 2, 1)[:, :W] * .4; A = np.clip((vy - .014 - punte * .045) / .016, 0, 1)
    car = ux >= .71; uc = (np.clip((ux - .72) / .28, 0, .9999) * 6) % 1; pc = np.repeat(rn.random((1, W // 4 + 1)), 4, 1)[:, :W]; lato_ = np.clip((.5 - np.abs(uc - .5)) / (.10 + .55 * pc), 0, 1); fine_ = np.clip((vy - .02 - .22 * pc) / .06, 0, 1) * np.clip((1 - vy - .38 * pc) / .12, 0, 1); A = np.where(car, lato_ * fine_, A); lum_ = np.where(car, chiaro * (1 + .36 * rig) * (.82 + .3 * np.sin(np.pi * np.clip(vy, 0, 1))), lum_)
    px = np.zeros((H, W, 4), 'f4'); px[..., :3] = np.clip(.36 * lum_, .02, 1)[..., None]; px[..., 3] = A; f = tempfile.mktemp('.png'); im = bpy.data.images.new('chioma', W, H, alpha=True); im.pixels.foreach_set(px.ravel()); im.filepath_raw = f; im.file_format = 'PNG'; im.save()
    nuovo('chioma', V, F, UV, 'head', tipo='capelli'); parti[-1]['dif'] = f; parti[-1]['contrasto'] = 1.15; parti[-1]['densita'] = 1.7
def frangia(ciocche=26, semi=5, alto=33, basso=-20, giro=66, apre=1., spess=.0045, allunga=1.):
    """frangia a tendina: ciocche che partono dalla riga in mezzo, scoprono la fronte e scendono sulle tempie. allunga = quanto si allungano le punte dei capelli sotto il mento"""
    rn = np.random.default_rng(semi); Lp = np.array(C['punti']); ez = Lp[[33, 133, 362, 263], 2].mean(); u_ = ez - Lp[152, 2]
    if allunga != 1:
        for o in di('capelli'):
            for v in o.data.vertices:
                w = o.matrix_world @ v.co; g = Lp[152, 2] - w.z
                if g > 0: w.z -= g * (allunga - 1); w.x *= 1 + .10 * math.sin(w.z * 46) * min(1, g * 9); v.co = o.matrix_world.inverted() @ w
    t = bvh(di('pelle', 'capelli')); tp = bvh(di('pelle')); c = Vector((0, O['head'].y - .008, ez + .030)); V, F, UV = [], [], []
    def punto(a, e, su): # sulla superficie di fuori, a quell'azimut e quell'altezza (gradi)
        r, e = math.radians(a), math.radians(e); d = Vector((math.sin(r) * math.cos(e), -math.cos(r) * math.cos(e), math.sin(e))); L = .26; h = t.ray_cast(c + d * L, -d, L); q = h[0] if h[0] else c + d * .09; return q + d * su
    for s_ in (1, -1):
        for k in range(ciocche):
            f = (k + .5) / ciocche; f = f + rn.normal(0, .02); fuori = max(0, min(1, f)); n = 9; q0 = len(V); la = rn.uniform(.0065, .0105); g = rn.integers(0, 6); gonfia = rn.uniform(.6, 1.25)
            for j in range(n):
                s = j / (n - 1); a = (2 + 10 * fuori) + (giro * (.86 + .22 * fuori) - 2 - 10 * fuori) * s ** (apre + .25 * fuori); z = (alto + 16 * fuori) + (basso + 6 * fuori - alto - 16 * fuori) * s ** (1.12 - .1 * fuori); su = spess * (.35 + gonfia * math.sin(math.pi * min(1, .1 + s * .8))) + .0012 * (k % 3)
                p_ = punto(s_ * a, z, su); a2 = a + 2; tg = Vector((s_ * math.cos(math.radians(a)), math.sin(math.radians(a)), -.9 * (.3 + s))).normalized(); no = Vector((s_ * math.sin(math.radians(a)), -math.cos(math.radians(a)), .15)).normalized(); w = tg.cross(no).normalized() * la * (.7 + .5 * math.sin(math.pi * s)) * (1 - .55 * s ** 4)
                for i in (-1, 0, 1): V.append(tuple(p_ + w * i + no * (.0011 if i == 0 else 0))); UV.append(((g + .5 + i * .46) / 6, .02 + .96 * s))
            F += [[q0 + j * 3 + i, q0 + j * 3 + i + 1, q0 + j * 3 + i + 4, q0 + j * 3 + i + 3] for j in range(n - 1) for i in range(2)]
    W, H = 512, 512; rig = np.zeros((1, W))
    for fine, peso_ in ((2, .5), (5, .35), (12, .3)): rig += peso_ * np.repeat(rn.standard_normal((1, W // fine + 1)), fine, 1)[:, :W]
    vy = (np.arange(H) + .5)[:, None] / H; uc = ((np.arange(W) + .5)[None] / W * 6) % 1; pc = np.repeat(rn.random((1, W // 3 + 1)), 3, 1)[:, :W]; A = np.clip((.5 - np.abs(uc - .5)) / (.06 + .4 * pc), 0, 1) * np.clip((vy - .05 * pc) / .16, 0, 1) * np.clip((1 - vy - .30 * pc) / .14, 0, 1)
    px = np.zeros((H, W, 4), 'f4'); px[..., :3] = np.clip(.36 * (1 + .15 * rig / rig.std()) * (.9 + .25 * np.sin(np.pi * vy)), .02, 1)[..., None]; px[..., 3] = A; f = tempfile.mktemp('.png'); im = bpy.data.images.new('frangia', W, H, alpha=True); im.pixels.foreach_set(px.ravel()); im.filepath_raw = f; im.file_format = 'PNG'; im.save()
    nuovo('frangia', V, F, UV, 'head', tipo='capelli'); parti[-1]['dif'] = f; parti[-1]['contrasto'] = 1.; parti[-1]['densita'] = 1.5
ORO = (.62, .40, .12)
def filo(n, P_, r, colore, osso, lati_=5, chiuso=False):
    P_ = [Vector(p) for p in P_]; N = len(P_); V, F = [], []
    for i, p in enumerate(P_):
        t = (P_[(i + 1) % N if chiuso else min(N - 1, i + 1)] - P_[(i - 1) % N if chiuso else max(0, i - 1)]).normalized(); a = t.cross(Vector((0, 1, .01))).normalized(); b = t.cross(a); V += [tuple(p + (a * math.cos(q) + b * math.sin(q)) * r) for q in np.linspace(0, 2 * math.pi, lati_ + 1)[:-1]]
    F = [[i * lati_ + k, i * lati_ + (k + 1) % lati_, ((i + 1) % N) * lati_ + (k + 1) % lati_, ((i + 1) % N) * lati_ + k] for i in range(N if chiuso else N - 1) for k in range(lati_)]; nuovo(n, V, F, None, osso, colore=colore, ruvido=.25, pieghe=0)
def cerchi(r=.0125, spess=.0024, colore=ORO):
    vs = [o.matrix_world @ v.co for o in di('pelle') for v in o.data.vertices]; hz = O['head'].z
    for s in (1, -1):
        zl = C['punti'][2][2] - .002; c = max((v for v in vs if abs(v.z - zl) < .012 and s * v.x > 0), key=lambda v: s * v.x); c = Vector((c.x + s * .008, c.y - .014, zl - r)); filo('orecchino', [c + Vector((s * .6 * math.cos(q), -.8 * math.cos(q), math.sin(q))) * r for q in np.linspace(0, 2 * math.pi, 15)[:-1]], spess, colore, 'head', 6, True)
def collana(largo=.047, alto=.03, giu=.085, colore=ORO, ciondolo=.0075, r=.0011):
    t = busto(); z0 = O['neck_01'].z + alto; P_ = []
    for u in np.linspace(-1, 1, 25): x = largo * u; z = z0 - giu * (1 - abs(u) ** 1.35); h = t.ray_cast(Vector((x, O['spine_03'].y - .4, z)), Vector((0, 1, 0)), .6); P_.append(h[0] + Vector((0, -.0022, 0)) if h[0] else Vector((x, O['spine_03'].y - .08, z)))
    filo('collana', P_, r, colore, 'spine_03', 4)
    if ciondolo: c = P_[12] + Vector((0, -.003, -ciondolo)); V = [c + Vector((0, -.0015, 0))] + [c + Vector((math.cos(q) * ciondolo, 0, math.sin(q) * ciondolo)) for q in np.linspace(0, 2 * math.pi, 13)[:-1]]; nuovo('ciondolo', V, [[0, 1 + i, 1 + (i + 1) % 12] for i in range(12)], None, 'spine_03', colore=colore, ruvido=.3, pieghe=0)
AZIONI = dict(frangia=frangia, cerchi=cerchi, collana=collana, toppa=toppa, stampa=stampa, bottoni_veri=bottoni_veri, coreana=coreana, chioma=chioma, panto=panto, orecchino=orecchino, goccia=goccia, anello=anello, bracciale=bracciale, cintura=cintura, cappello_a_visiera=cappello_a_visiera, cappello_cuoco=cappello_cuoco, casco=casco, grembiule=grembiule, tasconi=tasconi, orologio=orologio, bandoliera=bandoliera)
QUOTE = {'vita': O['spine_01'].z + .035, 'fianchi': O['pelvis'].z + .06, 'petto': O['spine_03'].z - .06, 'petto_alto': O['spine_03'].z + .035, 'cavallo': O['pelvis'].z - .02, 'sterno': O['spine_03'].z + .085, 'taschino': O['spine_03'].z - .008, 'sterno_giu': O['spine_03'].z + .062, 'ginocchio': O['calf_l'].z - .06}
for az in C.get('extra', []):
    k = {x: (QUOTE.get(y, y) if isinstance(y, str) and x in ('z', 'alto', 'basso') else y) for x, y in az.items() if x != 'fai'}; n_ = len(parti); AZIONI[az['fai']](**k)
    if az['fai'] in ('panto', 'goccia'):
        for p in parti[n_:]: p['lenti'] = True
for p in parti: p['etichetta'] = p['o'].name


# strati: quello sotto rientra e sparisce dove e' coperto con margine
SOPRA = {'pelle': ('maglia', 'completo', 'abito', 'pantaloni'), 'scarpe': ('pantaloni', 'completo'), 'pantaloni': ('maglia', 'abito', 'grembiule'), 'maglia': ('abito', 'grembiule'), 'completo': ('grembiule',), 'abito': ('grembiule',)}
for p in list(parti):
    for t in SOPRA.get(p['tipo'], ()):
        if not di(t): continue
        ts = bvh(di(t)); bm = bmesh.new(); bm.from_mesh(p['o'].data); bm.normal_update(); G_ = {}
        for v in bm.verts:
            n = v.normal.copy(); k = (t == 'grembiule'); d = Vector((0, -1, 0)) if k and n.y < -.1 else Vector((v.co.x, v.co.y - O['pelvis'].y, 0)).normalized() if p['tipo'] == 'pantaloni' and t == 'maglia' else n; h = ts.ray_cast(v.co - d * .03, d, .09)
            if h[0] and (p['tipo'] != 'pelle' or v.co.z < O['neck_01'].z - .01) and (p['tipo'] != 'pantaloni' or t != 'maglia' or v.co.z > O['pelvis'].z - .16): G_[v] = d * max(.004, min(.03, .038 - h[3]))
        for v, n in G_.items(): v.co -= n
        cop = {f for f in bm.faces if all(v in G_ for v in f.verts)}
        for _ in range(2): cop = {f for f in cop if all(g in cop for v in f.verts for g in v.link_faces)}
        # margine misurato in metri, non in facce
        orlo = [v.co.copy() for v in bm.verts if v not in G_ and any(e.other_vert(v) in G_ for e in v.link_edges)]
        if orlo:
            from mathutils.kdtree import KDTree
            kd = KDTree(len(orlo)); [kd.insert(c, i) for i, c in enumerate(orlo)]; kd.balance(); cop = {f for f in cop if kd.find(f.calc_center_median())[2] > (.07 if t == 'abito' else .045 if p['tipo'] == 'pelle' else .035)}
        if cop: bmesh.ops.delete(bm, geom=list(cop), context='FACES')
        bm.to_mesh(p['o'].data); bm.free()
# lenti degli occhiali: via (resta la montatura); piedi: via se le scarpe sono chiuse
def pixel(f):
    im = bpy.data.images.load(f); w, h = im.size; a = np.zeros(w * h * 4, 'f'); im.pixels.foreach_get(a); a = a.reshape(h, w, 4); bpy.data.images.remove(im); return a
for p in parti:
    if p['tipo'] == 'occhiali' and p['dif'] and p.get('via_lenti', True):
        px = pixel(p['dif']); h, w = px.shape[:2]; bm = bmesh.new(); bm.from_mesh(p['o'].data); L = bm.loops.layers.uv[0]; q = []
        for f in bm.faces:
            u = sum((l[L].uv for l in f.loops), Vector((0, 0))) / len(f.loops); c = px[int(u.y % 1 * h) % h, int(u.x % 1 * w) % w]
            if c[3] < .9 or (c[2] > c[0] + .06 and c[2] > .3): q.append(f)
        log('lenti tolte', len(q), 'su', len(bm.faces)); bmesh.ops.delete(bm, geom=q, context='FACES'); bm.to_mesh(p['o'].data); bm.free()
if not C.get('sandali') and not any('flats' in p['id'] for p in parti):
    bm = bmesh.new(); bm.from_mesh(b.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < O['foot_l'].z - .005], context='FACES'); bm.to_mesh(b.data); bm.free()
# ---------- toglie quello che non si vede mai
random.seed(1); RAGGI = []
for i in range(44): z = 1 - 2 * (i + .5) / 44; a = i * 2.39996; r = math.sqrt(1 - z * z); RAGGI.append(Vector((r * math.cos(a), r * math.sin(a), z)))
opachi = [p['o'] for p in parti if p['tipo'] not in ('capelli', 'ciglia', 'sopracciglia', 'occhiali', 'scarpe') or p['tipo'] == 'scarpe']; tutto = bvh(opachi)
for p in parti:
    if p['tipo'] in ('capelli', 'ciglia', 'sopracciglia', 'occhiali', 'occhi', 'cappello'): continue
    o = p['o']; bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); vis = set()
    for f in bm.faces:
        c = f.calc_center_median(); n = f.normal
        for r in RAGGI:
            if r.dot(n) > .08 and tutto.ray_cast(c + n * .0012 + r * .0008, r, .16)[0] is None: vis.add(f); break
    for i in range(3 if p['tipo'] == 'pelle' else 2): vis |= {g for f in vis if not (i and f.calc_center_median().z > O['head'].z - .02) for v in f.verts for g in v.link_faces}
    q = [f for f in bm.faces if f not in vis]
    if len(q) < len(bm.faces): bmesh.ops.delete(bm, geom=q, context='FACES')
    bm.to_mesh(o.data); bm.free()
if di('cappello') or C.get('cappello'):
    cz = O['head'].z + .08; tb = bvh([p['o'] for p in parti if p['tipo'] == 'cappello']); cc = Vector((0, O['head'].y, cz))
    for p in parti:
        if p['tipo'] == 'capelli':
            bm = bmesh.new(); bm.from_mesh(p['o'].data); q = [f for f in bm.faces if (lambda d: tb.ray_cast(cc, d.normalized(), d.length + .05)[0])(f.calc_center_median() - cc)]; bmesh.ops.delete(bm, geom=q, context='FACES'); bm.to_mesh(p['o'].data); bm.free()
# il corpo rientra di qualche millimetro dove sta sotto la stoffa, cosi non buca nei movimenti
stoffe = bvh([p['o'] for p in parti if p['tipo'] in ('maglia', 'pantaloni', 'completo', 'abito', 'scarpe', 'grembiule', 'calze')]); n0 = [v.normal.copy() for v in b.data.vertices]
if di('capelli'):
    tc = bvh(di('capelli')); sc = []
    for v in b.data.vertices:
        y, z = v.co.y - O['head'].y, v.co.z - O['head'].z; sc.append(max(0, min(1, (z - .10) / .03)) * max(0, min(1, (y + .06) / .03)) + max(0, min(1, (y - .015) / .025)) * max(0, min(1, (z - .01) / .03)) if tc.find_nearest(v.co, .02)[0] else 0)
    for v, k in zip(b.data.vertices, sc): v.co -= v.normal * .009 * min(1, k)
for v, n in zip(b.data.vertices, n0):
    if v.co.z > O['neck_01'].z + .05: continue
    h = stoffe.ray_cast(v.co - n * .004, n, .035)
    if h[0]: v.co -= n * .008
log('facce', {p['id'][:18]: len(p['o'].data.polygons) for p in parti if p['id'] != 'nostro'})

dip = {}
for t in ('sopracciglia', 'ciglia'):
    for p in [p for p in parti if p['tipo'] == t]:
        o = p['o']; o.data.calc_loop_triangles(); L = o.data.uv_layers[0].data; dip[t + '_co'] = np.array([[o.data.vertices[i].co[:] for i in q.vertices] for q in o.data.loop_triangles], 'f'); dip[t + '_uv'] = np.array([[L[i].uv[:] for i in q.loops] for q in o.data.loop_triangles], 'f'); dip[t + '_tex'] = p['dif']
        if t == 'sopracciglia' or not C.get('ciglia_vere', PIENE and TOTC > 9000): parti.remove(p); bpy.data.objects.remove(o)
# ---------- decimazione, con le normali del modello fitto
TOT = C.get('triangoli', 6700); fissi = {'occhi': 172, 'sopracciglia': 130, 'ciglia': 190 if TOT > 9000 else 120, 'capelli': C.get('capelli_tri', int(TOT * .19)), 'pelle': C.get('pelle_tri', int(TOT * .32)), 'occhiali': int(700 if TOT > 9000 else 420)}
def tri(o): return sum(len(f.vertices) - 2 for f in o.data.polygons)
def area(o): return sum(f.area for f in o.data.polygons)
PES = {'scarpe': 3.6, 'maglia': 1.15, 'completo': 1.1}
usati = 0; resto = []
for p in parti:
    t = p.get('facce') or fissi.get(p['tipo'])
    if t is None and p['id'] == 'nostro': t = tri(p['o'])
    if t is None: resto.append(p)
    else: p['meta_tri'] = min(t, tri(p['o'])); usati += p['meta_tri']
aperti = list(resto); lib = TOT - usati
while aperti:
    s = sum(area(p['o']) * PES.get(p['tipo'], 1) for p in aperti); pieni = [p for p in aperti if tri(p['o']) <= lib * area(p['o']) * PES.get(p['tipo'], 1) / s]
    if not pieni:
        for p in aperti: p['meta_tri'] = lib * area(p['o']) * PES.get(p['tipo'], 1) / s
        break
    for p in pieni: p['meta_tri'] = tri(p['o']); lib -= p['meta_tri']; aperti.remove(p)
testa = Vector((0, O['head'].y - .02, O['head'].z + .07))
def decima(o, n, protetto=None):
    t = tri(o)
    if t <= n * 1.02: return
    md = o.modifiers.new('d', 'DECIMATE'); md.ratio = max(.01, n / t); md.use_collapse_triangulate = True
    if protetto: md.vertex_group = protetto; md.vertex_group_factor = 14
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
def normali_da(o, V, F, N, radiali=False):
    tb = BVHTree.FromPolygons(V, F); R = []
    for v in o.data.vertices:
        n = v.normal.copy(); h = tb.find_nearest(v.co)
        if h[0]:
            f = F[h[2]]; w = [1 / ((V[i] - h[0]).length + 1e-5) for i in f]; q = sum((N[i] * x for i, x in zip(f, w)), Vector()); q.normalize()
            if q.dot(n) > .2: n = q
        if radiali: n = (n * .45 + (v.co - testa).normalized()).normalized()
        R.append(n)
    
    if o.name.startswith('chioma'): # ciocche illuminate come la testa: di taglio rifletterebbero il cielo
        ct = Vector((0, O['head'].y, max(v.co.z for v in o.data.vertices) - .115)); R = [((v.co - ct).normalized() * .8 + Vector(tuple(x)) * .2).normalized() for v, x in zip(o.data.vertices, R)]
    a = o.data.attributes.new('nor', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.array([tuple(x) for x in R], 'f').ravel())
for p in parti:
    o = p['o']; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(o.data); bm.free()
    V = [v.co.copy() for v in o.data.vertices]; F = [list(f.vertices) for f in o.data.polygons]; N = [v.normal.copy() for v in o.data.vertices]; g = None
    if p['tipo'] == 'pelle' and tri(o) > p['meta_tri']:
        zona = []; yv = O['head'].y - .03; sott = O['head'].z - .06; xm = abs(O['hand_l'].x) - .02
        for f in o.data.polygons: c = f.center; zona.append(0 if sott < c.z < O['head'].z + .15 and c.y < yv and abs(c.x) < .1 else 1 if abs(c.x) > xm and c.z < O['neck_01'].z else 2)
        quanti = [zona.count(k) for k in range(3)]; parti_ = [.52, .20, .28] if area(o) < .42 else [.44, .16, .40]; n = [min(q, p['meta_tri'] * w) for q, w in zip(quanti, parti_)]; av = p['meta_tri'] - sum(n); k = max(range(3), key=lambda k: quanti[k] - n[k]); n[k] = min(quanti[k], n[k] + av)
        a = o.data.attributes.new('zona', 'INT', 'FACE'); a.data.foreach_set('value', zona); bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
        for k in range(3):
            if n[k] >= quanti[k] or not quanti[k]: continue
            z = [a_.value == k for a_ in o.data.attributes['zona'].data]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT'); o.data.polygons.foreach_set('select', z); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.decimate(ratio=max(.01, n[k] / quanti[k])); bpy.ops.object.mode_set(mode='OBJECT')
        o.data.attributes.remove(o.data.attributes['zona']); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if p['tipo'] != 'pelle': decima(o, p['meta_tri'])
    normali_da(o, V, F, N, p['tipo'] == 'capelli')
    if p['id'] in PETTO: # i bordi dei taschini, ormai piatti, piegherebbero ancora la luce: qui le normali sono quelle della superficie liscia
        base_, q_, zb, za, cy, lisc = PETTO[p['id']]; a_ = o.data.attributes['nor']; S_ = lambda x, z: float(base_(np.array(x), np.array(z)) @ q_)
        for v in o.data.vertices:
            c = v.co
            if c.y > cy: continue
            k = lisc((c.z - zb + .02) / .05) * lisc((za + .01 - c.z) / .04) * lisc((.20 - abs(c.x)) / .06)
            if k <= 0: continue
            n = Vector((S_(c.x + .004, c.z) - S_(c.x - .004, c.z), -.008, S_(c.x, c.z + .004) - S_(c.x, c.z - .004))).normalized(); w = Vector(a_.data[v.index].vector); w = (w * (1 - k) + n * k).normalized(); a_.data[v.index].vector = w
log('triangoli', {p['id'][:14]: tri(p['o']) for p in parti if tri(p['o']) > 150}, sum(tri(p['o']) for p in parti))

# ---------- unione, ombre negli angoli, atlante
cap = bvh(di('capelli')) if di('capelli') and not C.get('niente_cuoio') else None
for k, p in enumerate(parti):
    o = p['o']; me = o.data; me.uv_layers[0].name = 'UVMap'
    while len(me.uv_layers) > 1: me.uv_layers.remove(me.uv_layers[-1])
    for a in [a.name for a in me.color_attributes]: me.color_attributes.remove(me.color_attributes[a])
    if p['tipo'] == 'completo': # maglia e pantaloni nello stesso modello: divide per isole
        bm = bmesh.new(); bm.from_mesh(me); zt = O['pelvis'].z + p.get('taglio', .10);
        gg = {x for f in bm.faces if abs(f.calc_center_median().x) < abs(O['thigh_l'].x) + .14 for x in (f, *f.edges, *f.verts)}; bmesh.ops.bisect_plane(bm, geom=list(gg), plane_co=(0, 0, zt), plane_no=(0, 0, 1)); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.verts.ensure_lookup_table(); bm.verts.index_update(); visto = [-1] * len(bm.verts); alto = []
        for v in bm.verts:
            if visto[v.index] >= 0: continue
            pila = [v]; visto[v.index] = len(alto); zz = []
            while pila:
                w = pila.pop(); zz.append(w.co.z)
                for e in w.link_edges:
                    u = e.other_vert(w)
                    if visto[u.index] < 0: visto[u.index] = len(alto); pila.append(u)
            alto.append(sum(zz) / len(zz) > O['pelvis'].z + .10)
        z = [alto[visto[f.vertices[0]]] for f in me.polygons]; bm.free()
        if sum(z) > .92 * len(z) or sum(z) < .08 * len(z) or p.get('taglio'): z = [f.center.z > O['pelvis'].z + p.get('taglio', .10) or (abs(f.center.x) > abs(O['thigh_l'].x) + .14 and f.center.z > O['pelvis'].z - .3) for f in me.polygons]
    else: z = [p['tipo'] in ('maglia', 'abito')] * len(me.polygons)
    p['alto'] = z
    a = me.attributes.new('parte', 'INT', 'FACE'); a.data.foreach_set('value', [k * 2 + (0 if q else 1) for q in z]); me.materials.clear()
    q = me.attributes.new('cuoio', 'FLOAT', 'POINT')
    if p['tipo'] == 'pelle' and cap:
        for v in me.vertices:
            n = v.normal; h = cap.ray_cast(v.co - n * .004, n, .05); sm = lambda a, x, y: max(0, min(1, (a - x) / (y - x)))
            y, z = v.co.y - O['head'].y, v.co.z - O['head'].z; q.data[v.index].value = (1 if h[0] else 0) * max(sm(z, .135, .155), sm(y, .0, .025) * sm(z, .0, .03))
AOB = bvh([p['o'] for p in parti if p['tipo'] not in ('occhiali', 'capelli', 'ciglia', 'sopracciglia')])
bpy.ops.object.select_all(action='DESELECT')
for p in parti: p['o'].select_set(True)
bpy.context.view_layer.objects.active = b; bpy.ops.object.join(); o = b; me = o.data; o.name = 'lod0'; nv, nf = len(me.vertices), len(me.polygons)
def leggi(a, t, n, k): x = np.zeros(n * k, t); a.data.foreach_get({'f': 'vector' if k == 3 else 'value', 'i': 'value'}[t], x); return x.reshape(n, k) if k > 1 else x
parte = leggi(me.attributes['parte'], 'i', nf, 1); nor = leggi(me.attributes['nor'], 'f', nv, 3); cuoio = leggi(me.attributes['cuoio'], 'f', nv, 1)
co = np.zeros(nv * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); fv = np.zeros(nf * 3, 'i'); me.polygons.foreach_get('vertices', fv); fv = fv.reshape(-1, 3); uv = np.zeros(nf * 6, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2)
tb = AOB; ao = np.ones(nv, 'f')
for i in range(nv):
    n = Vector(nor[i]); c = Vector(co[i]) + n * .003; q = s = 0
    for r in RAGGI:
        d = r.dot(n)
        if d > .05: s += d; h = tb.ray_cast(c, r, .11); q += d * (1 if h[0] is None else min(1, h[3] / .11) ** .7)
    ao[i] = max(.3, q / s) if s else 1
vic = [set() for _ in range(nv)] # un punto molto piu' buio dei vicini (una piega chiusa su se stessa) sembrerebbe un buco nero: si allinea a loro
for a_, b_, c_ in fv: vic[a_] |= {b_, c_}; vic[b_] |= {a_, c_}; vic[c_] |= {a_, b_}
for _ in range(2): ao = np.array([max(ao[i], np.median(ao[list(v)]) - .06) if v else ao[i] for i, v in enumerate(vic)], 'f')
desc = [{x: y for x, y in p.items() if x not in ('o', 'alto', 'meta_tri')} for p in parti]; base = f'{LAV}/{nome}'
np.savez(base + '.npz', co=co, fv=fv, uv=uv, parte=parte, nor=nor, ao=ao, cuoio=cuoio, **dip); json.dump({'parti': desc, 'conf': C, 'ossa': {k: list(v) for k, v in O.items()}, 'code': {k: list(v) for k, v in CODA.items()}}, open(base + '.txt', 'w'))
r = subprocess.run([PY, '-I', QUI + '/persone_atlante.py', base], capture_output=True, text=True); log(r.stdout.strip()[-600:], r.stderr[-1500:]); r.check_returncode()
nuv = np.load(base + '_uv.npy'); me.uv_layers[0].data.foreach_set('uv', nuv.astype('f').ravel())
# maschera delle tinte
col = np.zeros((nf * 3, 4), 'f'); col[:, 3] = 1
for k, p in enumerate(parti):
    t = p.get('tinta')
    if C.get('zone'): # colori gia' dipinti ma zone segnate: armadio, parrucchiere e occhiali sanno dove mettere le mani (bianco = occhiali)
        nm = p['etichetta']; t = 'maglia' if p['tipo'] == 'maglia' or nm.startswith('stampa') else 'pantaloni' if p['tipo'] == 'pantaloni' or nm.startswith('tasca') else None
        if p['tipo'] == 'occhiali' or p.get('lenti'): col[np.repeat(parte // 2 == k, 3), :3] = 1; continue
    for alto in (0, 1):
        s = np.repeat(parte == k * 2 + (1 - alto), 3); c = None
        if p['tipo'] == 'capelli' and (C.get('tinge_capelli', True) or C.get('zone')): c = 2
        elif t: c = {'maglia': 0, 'pantaloni': 1}[t] if t in ('maglia', 'pantaloni') else (0 if alto else 1)
        if c is not None: col[s, c] = 1
ca = me.color_attributes.new('Tinte', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', col.ravel()); me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
for n in ('nor', 'cuoio'): me.attributes.remove(me.attributes[n])
mt = bpy.data.materials.new('persona'); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes['Principled BSDF']; mt.use_backface_culling = False
def im(f, colore): x = nt.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(f); x.image.colorspace_settings.name = 'sRGB' if colore else 'Non-Color'; return x
a = im(base + '_c.png', True); nt.links.new(a.outputs[0], bs.inputs['Base Color']); q = nt.nodes.new('ShaderNodeMath'); q.operation = 'GREATER_THAN'; q.inputs[1].default_value = .42; nt.links.new(a.outputs[1], q.inputs[0]); nt.links.new(q.outputs[0], bs.inputs['Alpha'])
g = im(base + '_n.png', False); nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(g.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], bs.inputs['Normal'])
g = im(base + '_a.png', False); sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(g.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[1], bs.inputs['Roughness']); nt.links.new(sp.outputs[2], bs.inputs['Metallic'])
me.materials.append(mt); me.polygons.foreach_set('material_index', np.zeros(nf, 'i'))
lenti = [k for k, p in enumerate(parti) if p.get('lenti')]
me.polygons.foreach_set('use_smooth', np.ones(nf, bool)); me.normals_split_custom_set_from_vertices([tuple(x / (np.linalg.norm(x) or 1)) for x in nor])
# ---------- lod1
ol = o.copy(); ol.data = o.data.copy(); ol.name = 'lod1'; bpy.context.scene.collection.objects.link(ol); via = {k for k, p in enumerate(parti) if p['tipo'] in ('ciglia', 'occhiali')}
bm = bmesh.new(); bm.from_mesh(ol.data); L = bm.faces.layers.int['parte']; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[L] // 2 in via], context='FACES'); bm.to_mesh(ol.data); bm.free(); decima(ol, C.get('lod1', 1500))
arm = rig
for x in (o, ol):
    x.data.name = x.name; x.parent = arm; md = x.modifiers.new('Armature', 'ARMATURE'); md.object = arm; x.matrix_parent_inverse = arm.matrix_world.inverted()
    for g in [g for g in x.vertex_groups if g.name not in GRUPPI]: x.vertex_groups.remove(g)
    if 'parte' in x.data.attributes: x.data.attributes.remove(x.data.attributes['parte'])
bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in (o, ol, arm)]; bpy.context.view_layer.objects.active = o
bpy.ops.export_scene.gltf(filepath=base + '.glb', export_format='GLB', use_selection=True, export_animations=False, export_yup=True, export_skins=True, export_morph=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_image_format='AUTO')
z = co[:, 2]; json.dump({'altezza': round(float(z.max() - z.min()), 3), 'triangoli': nf, 'lod1': len(ol.data.polygons)}, open(base + '_misure.txt', 'w')); log('FATTO', nf, len(ol.data.polygons), 'alto', round(float(z.max() - z.min()), 3))
