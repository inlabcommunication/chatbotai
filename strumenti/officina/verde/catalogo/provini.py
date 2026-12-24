# foglio provini: provini.py uscita.jpg id id ... (nome di Poly Haven minuscolo con _, ambientCG con maiuscola)
import sys, os, json, glob, urllib.request, io
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
D='/opt/lavoro/verde/catalogo/'
prev={}
for f in glob.glob(D+'acg_*.json'):
    for x in json.load(open(f))['foundAssets']:
        prev[x['assetId']]=x.get('previewImage') or {}
def prendi(i):
    p=D+'ant/'+i+'.png'
    if not os.path.exists(p):
        if i[0].isupper():
            m=prev.get(i,{}); u=m.get('256-PNG') or m.get('256-JPG-FFFFFF') or next(iter(m.values()),None)
        else: u=f'https://cdn.polyhaven.com/asset_img/thumbs/{i}.png?width=256&height=256'
        try:
            r=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}); open(p,'wb').write(urllib.request.urlopen(r,timeout=30).read())
        except Exception as e: print(i,e,u); return None
    try: return Image.open(p).convert('RGBA')
    except Exception as e: print(i,e); os.remove(p); return None
ids=sys.argv[2:]
with ThreadPoolExecutor(12) as ex: im=list(ex.map(prendi,ids))
N=min(10,len(ids)); S=190; R=(len(ids)+N-1)//N
F=Image.new('RGB',(N*S,R*(S+14)),(90,90,90)); d=ImageDraw.Draw(F)
for k,(i,m) in enumerate(zip(ids,im)):
    x,y=(k%N)*S,(k//N)*(S+14)
    if m: m=m.resize((S-4,S-4)); F.paste(m,(x+2,y+2),m)
    d.text((x+4,y+S-2),i[:30],fill=(255,255,0))
F.save(sys.argv[1],quality=88)
