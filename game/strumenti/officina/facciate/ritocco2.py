exec(open('/opt/lavoro/facciate/ritocco1.py').read().split("B = '/home")[0]); B = '/home/user/chatbotai/game/strumenti/'
sost(B + 'blender/facciate_tinte.py', [("384, 512, .62)", "384, 512, 1.0)"), ("256, 512, .62)", "256, 512, 1.0)"), ("640, 512, .66)", "640, 512, .85)"), ("512, 256, 512, .66)", "512, 256, 512, .85)"),
 ("s = Image.new('RGB', (2060, 520)", """# --- patina dei muri (la usa chi fa i muri): R macchie larghe, G colature verticali, B chiazze fini; .5 = neutro
N = 512; fb = lambda s, k: sum(macchie(N, N, s / 2 ** i, k + i) * .55 ** i for i in range(5)); norma = lambda a, f: np.clip(.5 + a / a.std() * f, 0, 1)
r = fb(60, 60); d = nd.gaussian_filter1d(np.random.default_rng(70).normal(size=(N, N)), 70, axis=0, mode='wrap'); d = nd.gaussian_filter1d(d, 1.6, axis=1, mode='wrap'); d /= d.std(); d = d * np.clip(fb(45, 71) * .6 + .6, 0, 2); b = fb(9, 80); b = np.where(b > .9, (b - .9) * 1.2, 0)
Image.fromarray((np.dstack([norma(r, .17), norma(d, .15), np.clip(.5 - b * .4, 0, 1)]) * 255).astype('uint8')).save('/home/user/chatbotai/game/risorse/kit/patina.webp', quality=80)
s = Image.new('RGB', (2060, 520)""")])
sost(B + 'blender/facciate_moduli.py', [
 ("sp=.0065, n=8, med=0", "sp=.0065, n=7, med=0"), ("n = round(2 * x / .34); h", "n = round(2 * x / (.34 if X < 1.5 else .46)); h"), ("passo=.132)", "passo=.142)"), ("passo=.155)", "passo=.17)"), ("False, .14)", "False, .15)"),
 ("[(.0, 0), (.02, .008), (.027, .03), (.018, .052), (0, .06)], (s * x, y + alto + .01, d), 8,", "[(.012, 0), (.028, .028), (0, .06)], (s * x, y + alto + .01, d), 6,"),
 ("yt - .045, yt, 0, prof + .02, 'pietra', m.tono(PIET), .008, 'z- y+')", "yt - .045, yt, 0, prof + .02, 'pietra', m.tono(PIET), 0, 'z- y+')"),
 ("else [(0, 0), (.02, .04), (sporge - .035, .072), (sporge - .035, alto)]", "else [(0, 0), (sporge - .035, .065), (sporge - .035, alto)]"),
 ("prof = prof if len(prof) < 5 else [prof[0]] + prof[2:-1:2] + [prof[-1]]", "prof = prof if len(prof) < 5 else [prof[0]] + (prof[2:-1:2] if len(prof) < 9 else prof[2:-1:3]) + [prof[-1]]"),
 ("[(0, 0), (.035, .04), (.035, .11), (.088, .13), (.08, .18), (0, .19)]", "[(0, 0), (.085, .13), (0, .19)]"),
 ("m.tubo([(x, 2.2, -l), (x, 2.2, l)], .005, 3, col=ALLU, med=2)", "m.tubo([(x, 2.2, -l), (x, 2.2, l)], .005, 3, col=ALLU, med=2 if i % 3 == 0 else 0)"),
 ("[(0, .04), (0, .045), (.02, .045), (.02, 0)] if m.f else [(0, .045), (.02, .045), (.02, 0)], 'ferro', ALLU, True)", "[(0, .04), (0, .045), (.02, .045), (.02, 0)], 'ferro', ALLU, True) if m.f else None"),
])
t = open(B + 'lab/facciate_prova.js').read(); a = t.index('    { float a = texture2D( map, vMapUv * .13'); b = t.index("}`); };", a)
t = t[:a] + """    { vec3 a = texture2D( patina, vMapUv * .29 + .37 ).rgb, b = texture2D( patina, vMapUv * vec2( .55, .21 ) + .11 ).rgb; // il giro della mappa e' 2 m: macchie ogni 7 m, colature ogni 3.6 x 9 m
      float p = clamp( 1. + ( a.r - .5 ) * .75 + ( b.g - .5 ) * .85 + ( b.b - .5 ) * .7, .5, 1.12 ); diffuseColor.rgb *= mix( vec3( 1. ), vec3( p, pow( p, 1.10 ), pow( p, 1.28 ) ), ${vecchio.toFixed(2)} ); """ + t[b:]
t = t.replace("m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>'", "m.onBeforeCompile = s => { s.uniforms.patina = { value: immagine('kit/patina.webp') }; s.fragmentShader = 'uniform sampler2D patina;\\n' + s.fragmentShader.replace('#include <map_fragment>'")
t = t.replace("legge la stessa immagine molto ingrandita (macchie larghe) e stirata in verticale (colature): toglie", "legge kit/patina.webp (R macchie larghe, G colature, B chiazze fini): toglie")
t = t.replace("mat = pelle(o.muro.nome, o.muro.tinta);", "mat = pelle(o.muro.nome, o.muro.tinta, o.muro.vecchio ?? .8);").replace("nome: 'intonaco_scrostato', tinta: '#fff4e2'", "nome: 'intonaco_scrostato', tinta: '#fff4e2', vecchio: .7").replace("const k = nome + tinta; if (!tinteMuro", "const k = nome + tinta + vecchio; if (!tinteMuro")
# notte
t = t.replace("export async function via(scena, o = {}) {", """/** Di notte: i vetri si accendono con la loro stessa immagine. Per averne solo alcuni accesi usa due InstancedMesh, una con vetro e una con questo clone. */
export function vetroAcceso(vetro, forza = 1.6) { const m = vetro.clone(); m.emissiveMap = m.map; m.emissive = new THREE.Color('#ffd7a0'); m.emissiveIntensity = forza; return m; }
export async function via(scena, o = {}) {""")
t = t.replace("  mont.crea(g); g.traverse(", """  mont.crea(g); if (o.ora > 20.2) { let q = null; g.traverse(n => { if (n.material?.name === 'vetro') n.material = q ||= vetroAcceso(n.material); }); for (const p of mont.posti.get('lampione_muro')) { const l = new THREE.PointLight('#ffc27a', 9, 14, 1.8), [a, b, c] = mont.meta.lampione_muro.luce; l.position.set(a, b - .15, c + .1).applyMatrix4(p.m4); g.add(l); } }
  g.traverse(""")
open(B + 'lab/facciate_prova.js', 'w').write(t)
