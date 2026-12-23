# Scarica i materiali grezzi CC0 (Poly Haven e ambientCG) in /opt/lavoro/verde/mat/<id>/{c,n,r,a,d,m,o}.png|jpg
# Uso: python3 -I verde_scarica.py [--2k|--1k] id id ...   (minuscolo = Poly Haven, Maiuscolo = ambientCG)
# c colore, n normale OpenGL, r ruvidita, a occlusione, d altezza, m metallo, o trasparenza
import sys, os, json, io, zipfile, urllib.request
from concurrent.futures import ThreadPoolExecutor
D = '/opt/lavoro/verde/mat/'
arg = sys.argv[1:]; K = '1' if '--1k' in arg else '2'; ids = [a for a in arg if not a.startswith('--')]
def giu(u):
    for v in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=90).read()
        except Exception as e: err = e
    raise err
def uno(i):
    p = D + i; os.makedirs(p, exist_ok=True)
    if any(f.startswith('c.') for f in os.listdir(p)): return i + ' c\'e gia'
    try:
        if i[0].isupper():
            z = zipfile.ZipFile(io.BytesIO(giu(f'https://ambientcg.com/get?file={i}_{K}K-JPG.zip')))
            for n in z.namelist():
                b = os.path.basename(n).lower()
                for s, k in (('_color.', 'c'), ('_normalgl.', 'n'), ('_roughness.', 'r'), ('_ambientocclusion.', 'a'), ('_displacement.', 'd'), ('_metalness.', 'm'), ('_opacity.', 'o')):
                    if s in b: open(f'{p}/{k}.{b[-3:]}', 'wb').write(z.read(n))
        else:
            f = json.loads(giu('https://api.polyhaven.com/files/' + i))
            for q, k in (('Diffuse', 'c'), ('nor_gl', 'n'), ('Rough', 'r'), ('AO', 'a'), ('Displacement', 'd'), ('Metal', 'm'), ('Mask', 'o'), ('alpha', 'o'), ('Alpha', 'o')):
                if q in f:
                    r = f[q].get(K + 'k') or f[q].get('1k'); t = r.get('jpg') or r.get('png')
                    if k == 'd' and 'png' in r: t = r['png']
                    open(f'{p}/{k}.{t["url"][-3:]}', 'wb').write(giu(t['url']))
        return i + ' ' + ','.join(sorted(os.listdir(p)))
    except Exception as e: return i + ' ERRORE ' + repr(e)
with ThreadPoolExecutor(8) as ex:
    for r in ex.map(uno, ids): print(r, flush=True)
