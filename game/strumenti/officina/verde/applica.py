import re
f='/home/user/chatbotai/game/strumenti/blender/verde_alberi.mjs'; s=open(f).read()
def ch(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:60]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
ch("Prima: verde_foglie.py (atlanti).","Prima: verde_foglie.py e verde_foglie2.py (atlanti).")
ch("const cella = i =>","""// secondo atlante (1024) con le piante delle foto del paese: due = true
const R2 = { abete: [0, 0, 512, 128], araucaria: [0, 128, 512, 128], aleppo: [512, 0, 256, 256], siepeF: [768, 0, 256, 256], arancio: [0, 256, 256, 256], oleandro: [256, 256, 256, 256], salice: [512, 256, 256, 256], rampicante: [768, 256, 256, 256],
  banano: [0, 896, 512, 128], yucca: [512, 896, 512, 64], arancia: [516, 964, 56, 56], rosso: [644, 964, 56, 56], secco: [708, 964, 56, 56] };
const cella2 = i => i < 4 ? [i * 256, 512, 256, 256] : [(i - 4) * 128, 768, 128, 128];
const due = r => { r.due = true; return r; }; Object.values(R2).forEach(due);
const cella = i =>""")
ch("const uvr = (r, u, v) => [(r[0] + 1.5 + u * (r[2] - 3)) / 2048, (r[1] + 1.5 + v * (r[3] - 3)) / 2048];","const uvr = (r, u, v) => { const L = r.due ? 1024 : 2048; return [(r[0] + 1.5 + u * (r[2] - 3)) / L, (r[1] + 1.5 + v * (r[3] - 3)) / L]; };")
ch("constructor() { this.m = { tronco:","constructor() { const F2 = { p: [], n: [], t: [], c: [], i: [] }; this.m = { foglie2: F2, tronco:")
ch("this.m.piatte.i.length) / 3","this.m.piatte.i.length + this.m.foglie2.i.length) / 3")
ch("fuori, mat = 'foglie') {","fuori, mat = 'foglie') {\n    if (riq.due) mat = 'foglie2';")
ch("mat = piatte ? 'piatte' : 'foglie';","mat = riq.due ? 'foglie2' : piatte ? 'piatte' : 'foglie';")
# pallina
ch("this.v('foglie', add(c, [p[0] * r","this.v(riq.due ? 'foglie2' : 'foglie', add(c, [p[0] * r")
ch("this.tri('foglie', id[f[0]], id[f[1]], id[f[2]]);","this.tri(riq.due ? 'foglie2' : 'foglie', id[f[0]], id[f[1]], id[f[2]]);")
nuove=open('/opt/lavoro/verde/specie_nuove.js').read()
ch("const SPECIE = {",nuove+"\nconst SPECIE = {")
ch("""17, .95, .6, .26, .38, 3)],
};""","""17, .95, .6, .26, .38, 3)],
  ...NUOVE,
};""")
ch("erba_alta: 0 };","erba_alta: 0, ...TRONCHI2 };")
ch("/* ---------- glb ---------- */","const COTTI2 = ['pino_aleppo_1', 'pino_aleppo_2', 'conifera_1', 'conifera_2', 'arancio_1', 'palla_1', 'palma_bassa_1', 'banano_1', 'salice_1', 'ulivo_antico_1', 'yucca_1', 'oleandro_alto_1'], TUTTI = [...COTTI, ...COTTI2];\nconst COME = { arancio_2: 'arancio_1', palla_2: 'palla_1' };   // sagome lontane divise\n\n/* ---------- glb ---------- */")
ch("function documento(nodi, atlante) {","function documento(nodi, atlante, atlante2) {")
ch("  const acc = (tipo, arr, norm)","  mat.foglie2 = d.createMaterial('foglie').setBaseColorTexture(tex('foglie2', atlante2)).setRoughnessFactor(.72).setMetallicFactor(0).setAlphaMode('MASK').setAlphaCutoff(.38).setDoubleSided(true);\n  const acc = (tipo, arr, norm)")
ch("for (const k of ['tronco', 'foglie', 'piatte'])","for (const k of ['tronco', 'foglie', 'piatte', 'foglie2'])")
ch("const p = [...m[0].m.tronco.p, ...m[0].m.foglie.p, ...m[0].m.piatte.p];","const p = Object.values(m[0].m).flatMap(q => q.p);")
ch("documento(COTTI.map(n => [n, misure[n].m[0]]), W + '/foglie.png')","documento(TUTTI.map(n => [n, misure[n].m[0]]), W + '/foglie.png', W + '/foglie2.png')")
ch("const voci = COTTI.map(","const voci = TUTTI.map(")
ch("A.save('${W}/foglie_finale.png')\n","""A.save('${W}/foglie_finale.png')
A=Image.open('${W}/foglie2.png').convert('RGBA')
for i,n in enumerate(${JSON.stringify(COTTI2)}):
    L=256 if i<4 else 128
    im=np.asarray(Image.open('${W}/lontani/%s.png'%n).convert('RGBA').resize((L,L),Image.LANCZOS)).copy()
    m=im[...,3]>100
    _,(y,x)=ndimage.distance_transform_edt(~m,return_indices=True)
    im[...,:3]=im[y,x,:3]
    im[...,3]=np.clip((im[...,3].astype(float)-90)*1.9+90,0,255)
    A.paste(Image.fromarray(im,'RGBA'),(i*256,512) if i<4 else ((i-4)*128,768))
A.save('${W}/foglie2_finale.png')
""")
ch("m = misure[nome], M = new Maglia(), i0 = COTTI.indexOf(nome), h = m.y1;","m = misure[nome], M = new Maglia(), i0 = COTTI.indexOf(nome), i2 = COTTI2.indexOf(COME[nome] || nome), h = m.y1;")
ch("const riq = i0 >= 0 ? cella(i0) :","const riq = i2 >= 0 ? due(cella2(i2)) : i0 >= 0 ? cella(i0) :")
ch("  if (sp === 'siepe') {","""  // nel secondo atlante le due facce stanno a pochi centimetri l'una dall'altra, cosi' ognuna ha la sua luce giusta
  const doppio = (ax, fn, mw = w) => { for (const s of [1, -1]) M.carta(add([0, h / 2, 0], mul(fn, s * .03)), mul(ax, mw / 2), [0, h / 2, 0], riq, p => nor([p[0] / w * 1.1 + fn[0] * s * .5, .5 + (p[1] - h * .5) / h * .6, p[2] / w * 1.1 + fn[2] * s * .5]), .25, () => 1, mul(fn, s)); };
  if (i2 >= 0) { doppio([1, 0, 0], [0, 0, 1]); doppio([0, 0, 1], [1, 0, 0]); }
  else if (sp === 'rampicante') rampicante(M, 2, 81);
  else if (sp === 'siepe_fiorita') siepeFiorita(M, 2, 82);
  else if (sp === 'siepe') {""")
ch("documento(nodi, W + '/foglie_finale.png')","documento(nodi, W + '/foglie_finale.png', W + '/foglie2_finale.png')")
ch("erbe, canne, fiori, pale'","erbe, canne, fiori, pale, conifere, aghi d Aleppo, salice, banano, yucca'")
open(f,'w').write(s)
