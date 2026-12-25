import re
def sost(f, coppie):
    t = open(f).read()
    for a, b in coppie:
        assert t.count(a) >= 1, (f, a[:60]); t = t.replace(a, b)
    open(f, 'w').write(t)
B = '/home/user/chatbotai/game/strumenti/'
sost(B + 'blender/facciate_moduli.py', [
 ("Matrix.Rotation(math.radians((a - 180) if s < 0 else (180 - a)), 4, 'Y')", "Matrix.Rotation(math.radians((180 - a) if s < 0 else (a - 180)), 4, 'Y')"),
 ("ang=(172, 168)", "ang=(175, 172)"), ("ang=(160, 171)", "ang=(158, 171)"),
 ("m.box(x - .012, x + .012, y0 - .008, y0 + .055, z + .066, z + .075, 'ferro', NERO, .003, '')", "m.box(x - .012, x + .012, y0 - .008, y0 + .055, z + .085, z + .094, 'ferro', NERO, .003, '')"), ("y0 - .02, y0 + .012, 0, z + .075", "y0 - .02, y0 + .008, 0, z + .09"),
 ("T = [0, .13, .27, .42, .6, .78, 1] if seg > 5 else [0, .16, .34, .56, .78, 1]", "T = [0, .15, .32, .54, .78, 1] if seg > 5 else [0, .18, .40, .72, 1]"),
 ("n = round(2 * x / .26); h", "n = round(2 * x / .34); h"), ("d * (i + .5) / 3), h * 1.05, 1, 'z') for i in range(3)]", "d * (i + .5) / 2), h * 1.05, 1, 'z') for i in range(2)]"),
 ("sp=.006, n=11, med=0", "sp=.0065, n=8, med=0"), ("ricci=ricci, passo=passo)", "ricci=ricci, passo=passo, seg=6 if X < 1.5 else 5)"), ("def balc(m, X, n, ricci=True, passo=.125)", "def balc(m, X, n, ricci=True, passo=.132)"), ("balc(m, 1.9, 4, passo=.145)", "balc(m, 1.9, 4, passo=.155)"), ("balc(m, 1.1, 3, False, .13)", "balc(m, 1.1, 3, False, .14)"),
 ("RAME = (.75, .38, .22)", "RAME = (.42, .255, .185)"),
 (", y0 + H * .72, z), .075, 1 if i % 2 else -1, n=9)", ", y0 + H * .71, z), .13, 1 if i % 2 else -1, n=10)"),
 ("n = 12 if m.f else 6; arco = [(-R, 0)", "n = 16 if m.f else 6; arco = [(-R, 0)"),
 ("""n = 5 if m.f else 2; P = [(0, yt), (prof, yt), (prof, yt - alto * .22)]
    for i in range(1, n + 1): t = i / n; P.append((prof * (1 - t) ** 1.0 * (1 - .28 * math.sin(math.pi * t)) + .05 * t, yt - alto * (.22 + .78 * t ** .8) - alto * .05 * math.sin(2 * math.pi * t)))
    P.append((0, yt - alto));""", """F = [(1, 0), (1, .17), (.985, .27), (.93, .37), (.82, .45), (.66, .50), (.53, .55), (.455, .62), (.45, .70), (.455, .80), (.41, .90), (.30, .98), (.18, 1)] if m.f else [(1, 0), (1, .22), (.66, .50), (.45, .66), (.40, .92), (.18, 1)]
    P = [(0, yt)] + [(prof * a, yt - alto * b) for a, b in F] + [(0, yt - alto)];"""),
 ("cc = [] ; tn", "cc = []; tn"),
])
sost(B + 'blender/facciate_quadri.py', [
 ("giro([(.0, .9), (.1, .92), (.19, .66), (.18, .66)], 24, mat('para', (1, .72, .38), .8, 1.6), (.28, 2.9, 0)); giro([(.05, .5), (.03, .7)], 12, legno, (.28, 2.9, 0))", "(giro([(.0, .9), (.08, .92), (.15, .70), (.14, .70)], 24, mat('para', (.6, .5, .36), .8), (.34, 3.1, 0)), giro([(.05, .5), (.03, .7)], 12, legno, (.34, 3.1, 0))) if tipo == 'aperta' else 0"),
 ("colori = [(.55, .06, .04), (.75, .5, .12), (.08, .2, .1), (.7, .62, .5), (.1, .14, .3), (.45, .2, .06), (.8, .75, .65), (.3, .05, .08)]", "colori = [(.32, .05, .035), (.55, .36, .12), (.045, .11, .055), (.6, .5, .36), (.06, .08, .15), (.30, .15, .06), (.68, .62, .5), (.14, .03, .04), (.5, .42, .28), (.09, .05, .03)]"),
 ("""            if t < .55: scatola(x, x + l, .15 + r.random() * .1, .42, .55, .55 + a, r.choice(mm))
            else: giro([(l * .35, 0), (l * .5, a * .5), (l * .3, a), (0, a)], 16, r.choice(mm), (x + l / 2, .3, .55))""", """            if t < .6:  # cesto con pani tondi
                l = .3; giro([(.10, 0), (.135, .10), (.145, .10), (.13, .06), (0, .06)], 18, mat('vimini', (.42, .26, .12), .9), (x + l / 2, .3, .55))
                for _ in range(7): q = r.uniform(.035, .05); giro([(0, 0), (q * .8, q * .1), (q, q * .5), (q * .75, q * .95), (0, q * 1.15)], 14, mat('pane', (.55, .29, .10), .7), (x + l / 2 + r.uniform(-.08, .08), .3 + r.uniform(-.08, .05), .62 + r.uniform(0, .06)))
            else:  # bottiglie basse e barattoli
                for i in range(3): q = l * .16; giro([(q, 0), (q, .16), (q * .85, .175), (q * .85, .2), (0, .2)], 14, r.choice(mm), (x + q + i * q * 2.1, .3 + r.uniform(-.04, .04), .55))"""),
])
sost(B + 'lab/facciate_prova.js', [
 ("const lar = Math.max(", "if (o.spazio) g.letterSpacing = o.spazio + 'px'; const lar = Math.max("), ("  if (o.spazio) g.letterSpacing = o.spazio + 'px'; righe.forEach", "  righe.forEach"),
 ("""const tinteMuro = new Map();
function pelle(nome, tinta, lato = 2) { const k = nome + tinta; if (!tinteMuro.has(k)) tinteMuro.set(k, new THREE""", """// Il muro: oltre alla trama ripetuta legge la stessa immagine molto ingrandita (macchie larghe) e stirata in verticale (colature): toglie la ripetizione e l'aria di cartone.
const tinteMuro = new Map();
function pelle(nome, tinta, vecchio = 1) { const k = nome + tinta; if (!tinteMuro.has(k)) { const m = new THREE"""),
 ("vertexColors: true, normalScale: new THREE.Vector2(1, -1) })); return tinteMuro.get(k); }", """vertexColors: true, normalScale: new THREE.Vector2(.7, -.7) });
  m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
    { float a = texture2D( map, vMapUv * .13 + .37 ).g / .75, b = texture2D( map, vMapUv * vec2( .9, .045 ) + .11 ).g / .75, c = texture2D( map, vMapUv * .041 + .7 ).g / .75;
      float patina = clamp( 1. + ( a - 1. ) * 1.1 + ( b - 1. ) * 1.0 + ( c - 1. ) * .8, .62, 1.12 ); diffuseColor.rgb *= mix( vec3( 1. ), vec3( patina, pow( patina, 1.12 ), pow( patina, 1.35 ) ), ${vecchio.toFixed(2)} ); }`); }; m.customProgramCacheKey = () => 'muro' + vecchio; tinteMuro.set(k, m); } return tinteMuro.get(k); }"""),
 ("new THREE.MeshStandardMaterial({ color: '#5b4636', roughness: .9 })); sotto", "new THREE.MeshStandardMaterial({ color: '#a08468', roughness: .9 })); sotto"),
 ("{ m: 'finestra_persiane_aperte', x: 4.6, piano: 1, tinta: VERDE }],\n      pezzi: [{ m: 'scala_esterna', x: 5.8, y: 0 }, { m: 'lampione_muro', x: 9, y: 3.1 }", "{ m: 'finestra_persiane_aperte', x: 4.6, piano: 1, tinta: VERDE }, { m: 'portafinestra_persiane_chiuse', x: 8.22, y: 3.23, tinta: VERDE }],\n      pezzi: [{ m: 'scala_esterna', x: 5.8, y: 0 }, { m: 'lampione_muro', x: 9.4, y: 5.6 }"),
])
