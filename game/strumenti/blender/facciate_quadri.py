# Dipinge con Cycles i "quadri" delle facciate: tende e stanze dietro i vetri, interni di bottega, gerani, foglie.
# strumenti/blender.sh strumenti/blender/facciate_quadri.py <uscita> nome [nome...]
import bpy, sys, math, random
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index('--') + 1:]; DOVE = A[0]; QUALI = A[1:]
S = bpy.context.scene
def pulisci():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 40; s.cycles.use_denoising = True; s.cycles.max_bounces = 5
    s.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('m'); s.world = w; w.use_nodes = True; return s
def mat(nome, col, ruv=.7, emi=0, trasl=0):
    m = bpy.data.materials.get(nome)
    if m: return m
    m = bpy.data.materials.new(nome); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = ruv
    if emi: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emi
    if trasl:
        n = m.node_tree; t = n.nodes.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value = (*col, 1); d = n.nodes.new('ShaderNodeBsdfTransparent'); x = n.nodes.new('ShaderNodeMixShader'); y = n.nodes.new('ShaderNodeMixShader')
        x.inputs[0].default_value = trasl; y.inputs[0].default_value = .12; n.links.new(b.outputs[0], x.inputs[1]); n.links.new(t.outputs[0], x.inputs[2]); n.links.new(x.outputs[0], y.inputs[1]); n.links.new(d.outputs[0], y.inputs[2]); n.links.new(y.outputs[0], n.nodes['Material Output'].inputs[0])
    return m
def maglia(v, f, m, liscio=False):
    me = bpy.data.meshes.new('x'); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new('x', me); bpy.context.collection.objects.link(o)
    if liscio: me.shade_smooth()
    return o
def scatola(x0, x1, y0, y1, z0, z1, m):  # x destra, y dentro la stanza, z alto
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    return maglia(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
def giro(prof, n, m, dove=(0, 0, 0)):
    v = [(r * math.cos(2 * math.pi * i / n) + dove[0], r * math.sin(2 * math.pi * i / n) + dove[1], z + dove[2]) for r, z in prof for i in range(n)]
    return maglia(v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)], m, True)
def fondo(s, col, forza): b = s.world.node_tree.nodes['Background']; b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = forza
def scatta(s, nome, w, h, da, a, larg, orto=False, trasp=False):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); s.collection.objects.link(o); d = Vector(a) - Vector(da); o.location = da; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); s.camera = o
    if orto: c.type = 'ORTHO'; c.ortho_scale = max(larg, larg * h / w)
    else: c.sensor_fit = 'HORIZONTAL'; c.angle = 2 * math.atan(larg / 2 / d.length)
    s.render.resolution_x = w; s.render.resolution_y = h; s.render.film_transparent = trasp; s.render.image_settings.color_mode = 'RGBA' if trasp else 'RGB'; s.render.filepath = f'{DOVE}/{nome}.png'; bpy.ops.render.render(write_still=True); print('fatto', nome)
def luce(s, pos, m, forza, col=(1, 1, 1), tipo='AREA', a=(0, 0, 0)):
    l = bpy.data.lights.new('l', tipo); l.energy = forza; l.color = col; o = bpy.data.objects.new('l', l); s.collection.objects.link(o); o.location = pos; o.rotation_euler = (Vector(a) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    if tipo == 'AREA': l.size = m
    elif tipo == 'POINT': l.shadow_soft_size = m
    elif tipo == 'SUN': l.angle = m
def tenda(x0, x1, z0, z1, y, pieghe, amp, m, legata=0, seme=1):
    r = random.Random(seme); N = int((x1 - x0) * 160) + 20; M = 36; f = [r.uniform(0, 6.28) for _ in range(6)]; v = []
    for j in range(M + 1):
        t = j / M; z = z0 + (z1 - z0) * t; k = 1
        if legata: k = 1 - .62 * math.exp(-((t - .36) / .24) ** 2) if t > .36 else 1 - .62 * math.exp(-((t - .36) / .5) ** 2)
        for i in range(N + 1):
            u = i / N; x = x0 + (x1 - x0) * u if not legata else (x0 + (x1 - x0) * u * k if legata > 0 else x1 - (x1 - x0) * (1 - u) * k)
            q = u * pieghe * 6.283; g = amp * (.55 + .45 * (1 - t)) * (math.sin(q + .8 * math.sin(q * .37 + f[0]) + f[1]) + .35 * math.sin(2.1 * q + f[2] + t * 1.3)); v.append((x + .012 * math.sin(3 * t + q * .3), y + g, z))
    return maglia(v, [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(M) for i in range(N)], m, True)
def stanza(w, h, col=(.42, .36, .29), prof=3.6):
    m = mat('muro', col); X = 1.9
    scatola(-X, X, prof, prof + .1, -1, 2.4, m); scatola(-X - .1, -X, 0, prof, -1, 2.4, m); scatola(X, X + .1, 0, prof, -1, 2.4, m); scatola(-X, X, 0, prof, 2.3, 2.4, m); scatola(-X, X, 0, prof, -1.1, -1, mat('pav', (.22, .13, .08)))
    for q in ((-4, -w / 2, -4, 4), (w / 2, 4, -4, 4), (-w / 2, w / 2, -4, 0), (-w / 2, w / 2, h, 4)): scatola(q[0], q[1], -.12, 0, q[2], q[3], m)
def finestra(nome, W, H, w, h, tipo):
    s = pulisci(); fondo(s, (.86, .92, 1), 1.0); stanza(W, H); b = mat('tenda', (.86, .82, .74), .9, 0, .45); legno = mat('legno', (.14, .07, .035), .4)
    scatola(-1.5, .1, 2.9, 3.55, -1, .55, legno); scatola(.5, 1.5, 3.2, 3.55, -1, 1.5, legno); scatola(-1.2, -.3, 3.5, 3.58, .9, 1.6, mat('quadro', (.5, .42, .3))); (giro([(.0, .9), (.08, .92), (.15, .70), (.14, .70)], 24, mat('para', (.6, .5, .36), .8), (.34, 3.1, 0)), giro([(.05, .5), (.03, .7)], 12, legno, (.34, 3.1, 0))) if tipo == 'aperta' else 0
    luce(s, (0, 1.6, 2.2), .5, 10, (1, .8, .55), a=(0, 1.6, 0))
    if tipo == 'chiusa': tenda(-W * .56, W * .02, -.1, H + .1, .1, 9, .018, b, 0, 3); tenda(W * .045, W * .56, -.1, H + .1, .12, 8, .019, b, 0, 5)
    if tipo == 'aperta': tenda(-W * .56, -W * .02, -.1, H + .1, .11, 8, .02, b, 1, 7); tenda(W * .05, W * .56, -.1, H + .1, .11, 8, .02, b, -1, 8); tenda(-W * .6, W * .6, H - .16, H + .1, .06, 13, .014, b, 0, 9)
    if tipo == 'mezza': tenda(-W * .56, W * .56, -.1, H * .60, .07, 12, .014, b, 0, 4); scatola(-W, W, .05, .06, H * .60, H * .60 + .012, legno)
    scatta(s, nome, w, h, (0, -6, H / 2), (0, 0, H / 2), W)
def bottega(nome, W, H, w, h, seme, accesa=True):
    s = pulisci(); r = random.Random(seme); fondo(s, (.8, .88, 1), .35); X = W / 2 + .5; P = 3.4; m = mat('muro', (.62, .5, .34)); legno = mat('legno', (.17, .085, .04), .45); scuro = mat('scuro', (.05, .035, .03), .5)
    scatola(-X, X, P, P + .1, 0, 3, m); scatola(-X - .1, -X, 0, P, 0, 3, m); scatola(X, X + .1, 0, P, 0, 3, m); scatola(-X, X, 0, P, 2.95, 3, mat('soff', (.55, .5, .42))); scatola(-X, X, 0, P, -.1, 0, mat('pav', (.3, .22, .15), .3))
    colori = [(.32, .05, .035), (.55, .36, .12), (.045, .11, .055), (.6, .5, .36), (.06, .08, .15), (.30, .15, .06), (.68, .62, .5), (.14, .03, .04), (.5, .42, .28), (.09, .05, .03)]; mm = [mat(f'c{i}', c, .4) for i, c in enumerate(colori)]
    for k in range(6):
        z = .45 + k * .37; scatola(-X, X, P - .42, P, z - .03, z, legno); x = -X + .05
        while x < X - .1:
            t = r.random(); q = r.choice(mm)
            if t < .45: g = r.uniform(.04, .055); a = r.uniform(.2, .3); [giro([(g, 0), (g, a * .62), (g * .35, a * .8), (g * .35, a), (0, a)], 10, q, (x + g + i * g * 2.15, P - .3, z)) for i in range(r.randint(2, 5))]; x += .45
            elif t < .9: l = r.uniform(.08, .22); a = r.uniform(.12, .28); scatola(x, x + l, P - .34, P - .1, z, z + a, q); x += l + .015
            else: x += .15
    for x in (-X, -X / 3, X / 3, X): scatola(x - .025, x + .025, P - .43, P, 0, 2.7, legno)
    scatola(-X * .75, X * .45, 1.7, 2.3, 0, 1.0, legno); scatola(-X * .78, X * .48, 1.65, 2.35, 1.0, 1.05, mat('banco', (.6, .56, .5), .25))
    # merce in mostra dietro il vetro
    if W > 1.5:
        scatola(-X, X, .05, .55, 0, .55, legno); x = -W / 2 + .1
        while x < W / 2 - .2:
            t = r.random(); l = r.uniform(.14, .3); a = r.uniform(.1, .34)
            if t < .6:  # cesto con pani tondi
                l = .3; giro([(.10, 0), (.135, .10), (.145, .10), (.13, .06), (0, .06)], 18, mat('vimini', (.42, .26, .12), .9), (x + l / 2, .3, .55))
                for _ in range(7): q = r.uniform(.035, .05); giro([(0, 0), (q * .8, q * .1), (q, q * .5), (q * .75, q * .95), (0, q * 1.15)], 14, mat('pane', (.55, .29, .10), .7), (x + l / 2 + r.uniform(-.08, .08), .3 + r.uniform(-.08, .05), .62 + r.uniform(0, .06)))
            else:  # bottiglie basse e barattoli
                for i in range(3): q = l * .16; giro([(q, 0), (q, .16), (q * .85, .175), (q * .85, .2), (0, .2)], 14, r.choice(mm), (x + q + i * q * 2.1, .3 + r.uniform(-.04, .04), .55))
            x += l + r.uniform(.02, .1)
    if accesa:
        for x in ([-W * .3, 0, W * .3] if W > 1.5 else [0]): giro([(0, 2.35), (.05, 2.34), (.13, 2.2), (.0, 2.19)], 16, mat('lampada', (1, .72, .4), .5, 9), (x, 1.5, 0)); luce(s, (x, 1.5, 2.05), .1, 26, (1, .72, .42), 'POINT'); luce(s, (x, P - .8, 2.6), .1, 14, (1, .75, .45), 'POINT')
    scatta(s, nome, w, h, (0, -5, H / 2 + .1), (0, 0, H / 2), W)
# ---- piante: foglie vere modellate una a una
def foglia_tonda(q, r, m, rnd):
    n = 14; v = [(0, 0, 0)]; 
    for i in range(n):
        a = -2.7 + 5.4 * i / (n - 1); k = r * (1 + .09 * math.cos(a * 7)); v.append((k * math.sin(a), k * math.cos(a), .22 * r * (1 + .5 * math.cos(a * 3.5))))
    v = [q @ Vector(p) for p in v]; maglia(v, [(0, i, i + 1) for i in range(1, n)], m, True)
def verso(d, giro_, p): z = Vector(d).normalized(); x = z.orthogonal().normalized(); x.rotate(Matrix.Rotation(giro_, 3, z)); y = z.cross(x); return Matrix.Translation(p) @ Matrix((x, y, z)).transposed().to_4x4()
def ombrella(c, r, m, rnd, n=26):
    for _ in range(n):
        d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1) - .9, rnd.gauss(0, 1) + .5)).normalized(); q = verso(d, rnd.random() * 6, Vector(c) + d * r * rnd.uniform(.75, 1.05)); k = r * .5
        for i in range(5):
            a = i * 1.2566; v = [(0, 0, 0), (k * .75 * math.cos(a - .5), k * .75 * math.sin(a - .5), .1 * k), (k * 1.05 * math.cos(a), k * 1.05 * math.sin(a), .22 * k), (k * .75 * math.cos(a + .5), k * .75 * math.sin(a + .5), .1 * k)]; maglia([q @ Vector(p) for p in v], [(0, 1, 2, 3)], rnd.choice(m), True)
def stelo(a, b, r, m, curva=.0):
    a, b = Vector(a), Vector(b); P = [a.lerp(b, t / 4) + Vector((0, 0, curva * math.sin(math.pi * t / 4))) for t in range(5)]; v = []; f = []
    for p in P: v += [p + Vector((r, 0, 0)), p + Vector((-r * .5, r * .8, 0)), p + Vector((-r * .5, -r * .8, 0))]
    for j in range(4): f += [(j * 3 + i, j * 3 + (i + 1) % 3, j * 3 + 3 + (i + 1) % 3, j * 3 + 3 + i) for i in range(3)]
    maglia(v, f, m, True)
def pianta(nome, w, h, tipo, seme):
    s = pulisci(); r = random.Random(seme); fondo(s, (1, 1, 1), .75); luce(s, (-2, -3, 6), .3, 2.2, tipo='SUN')
    V = [mat(f'v{i}', c, .55, 0, 0) for i, c in enumerate([(.05, .13, .025), (.075, .18, .035), (.11, .23, .05), (.04, .10, .025), (.16, .27, .06)])]; F = [mat(f'f{i}', c, .5) for i, c in enumerate([(.62, .015, .012), (.75, .03, .02), (.45, .008, .012), (.8, .06, .04)])]; G = mat('gambo', (.10, .17, .05))
    if tipo == 'geranio':  # cespo 0.5 x 0.5
        for i in range(150):
            a = r.uniform(0, 6.283); e = r.uniform(-.25, 1.4); R = r.uniform(.8, 1.05); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); p = Vector((d.x * .215 * R, d.y * .16 * R, .13 + d.z * .19 * R)); stelo((p.x * .3, p.y * .3, .03), p, .0022, G); foglia_tonda(verso(d + Vector((r.gauss(0, .35), -.35 + r.gauss(0, .3), .45)), r.random() * 6, p), r.uniform(.026, .046), r.choice(V), r)
        for i in range(10):
            x = -.19 + i * .042 + r.uniform(-.02, .02); z = r.uniform(.30, .44) - abs(x) * .55; y = r.uniform(-.16, -.02); stelo((x * .4, 0, .1), (x, y, z), .003, G); ombrella((x, y, z), r.uniform(.028, .042), F, r)
        scatta(s, nome, w, h, (0, -4, .55), (0, 0, .235), .5, True, True)
    if tipo == 'cascata':  # verde ricadente 0.5 x 0.6, attaccato in alto
        for k in range(26):
            x = r.uniform(-.2, .2); y = r.uniform(-.06, .04); z = .0; vx = r.gauss(0, .16); L = r.uniform(.22, .56); n = int(L / .02); a = Vector((x, y, 0))
            for i in range(n):
                t = i / n; b = Vector((x + vx * t * .35 + .012 * math.sin(i * .9 + k), y - .05 * math.sin(t * 3) - .02, .02 + .04 * math.sin(min(t * 6, 3.14)) - L * t)); stelo(a, b, .0018, G); a = b
                foglia_tonda(verso((r.gauss(0, .5), -1, .7 + r.gauss(0, .3)), r.random() * 6, b + Vector((r.uniform(-.022, .022), -.01, 0))), r.uniform(.013, .026) * (1.1 - .4 * t), r.choice(V), r)
                if r.random() < .05: ombrella(b + Vector((0, -.03, .01)), r.uniform(.016, .026), F, r, 14)
        scatta(s, nome, w, h, (0, -4, -.1), (0, 0, -.265), .5, True, True)
    if tipo in ('palma', 'cespo'):  # fogliame lungo: 0.9 x 1.1, base in basso al centro
        n = 60 if tipo == 'cespo' else 26
        for i in range(n):
            a = r.uniform(0, 6.283); inc = r.uniform(.05, 1.0 if tipo == 'cespo' else .85); L = r.uniform(.55, 1.05) * (1.0 if tipo == 'palma' else .85); P = []; 
            for t in range(9): u = t / 8; g = inc * (.35 + u * 1.0); P.append((P[-1] if t else Vector((r.gauss(0, .03), r.gauss(0, .03), 0))) + (Vector((math.sin(g) * math.cos(a), math.sin(g) * math.sin(a), math.cos(g))) * L / 8 if t else Vector((0, 0, 0))))
            for t in range(8): stelo(P[t], P[t + 1], .0045 * (1 - t / 10), G)
            for t in range(1, 9):
                d = (P[t] - P[t - 1]).normalized(); lato = d.cross(Vector((0, 0, 1))).normalized()
                for sg in ((-1, 1) if t < 8 else (0,)):
                    for q in ((0, .5) if t < 8 else (0,)):
                        l = r.uniform(.13, .2) * (1.15 - .5 * abs(t / 8 - .45)); e = (d * (.75 if sg else 1) + lato * sg * .8 + Vector((0, 0, r.uniform(-.25, .1)))).normalized(); o = P[t - 1].lerp(P[t], q); su = e.cross(d + Vector((.01, .02, .3))).normalized(); la = l * .11; o2 = o + e * l * .5 + Vector((0, 0, .008)); o3 = o + e * l + Vector((0, 0, -.02)); maglia([o, o2 + su * la, o3, o2 - su * la], [(0, 1, 2, 3)], r.choice(V), True)
        scatta(s, nome, w, h, (0, -6, 1.6), (0, 0, .53), .9, True, True)
tutto = {'tende_chiuse': lambda n: finestra(n, .9, 1.3, 384, 512, 'chiusa'), 'tende_aperte': lambda n: finestra(n, .9, 1.3, 384, 512, 'aperta'), 'tende_mezze': lambda n: finestra(n, .6, 1.2, 256, 512, 'mezza'), 'bottega': lambda n: bottega(n, 2.6, 2.05, 640, 512, 4), 'bottega_porta': lambda n: bottega(n, 1.05, 2.1, 256, 512, 9),
  'geranio': lambda n: pianta(n, 256, 256, 'geranio', 2), 'cascata': lambda n: pianta(n, 256, 288, 'cascata', 3), 'palma': lambda n: pianta(n, 256, 320, 'palma', 5), 'cespo': lambda n: pianta(n, 256, 320, 'cespo', 6)}
for n in QUALI or tutto: tutto[n](n)
