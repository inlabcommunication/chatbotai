# Pianta delle case con numeri e punti foto: python3 -I mappina.py uscita.png x0 z0 x1 z1 pixelPerMetro [muri]
import sys,json,csv,math
from PIL import Image,ImageDraw,ImageFont
import os; QUI=os.path.dirname(os.path.abspath(__file__)); FOTO=(os.environ.get('FOTO_VERE') or QUI+'/../../foto_utente').rstrip('/')+'/'; out=sys.argv[1]; x0,z0,x1,z1,S=map(float,sys.argv[2:7]); muri=len(sys.argv)>7
d=json.load(open(QUI+'/pianta.json')); W,H=int((x1-x0)*S),int((z1-z0)*S); im=Image.new('RGB',(W,H),(214,214,210)); g=ImageDraw.Draw(im,'RGBA')
try: F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13); f2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',9); F3=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
except Exception: F=f2=F3=ImageFont.load_default()
X=lambda p:((p[0]-x0)*S,(p[1]-z0)*S); col={'antico':(246,238,214),'anni50':(240,214,170),'anni70':(214,190,160),'moderno':(224,224,232),'rurale':(220,232,206)}
loc={v['casa']:k for k,v in d['locali'].items()}
for u in d['case']:
    xs=[p[0] for p in u['p']]; zs=[p[1] for p in u['p']]
    if max(xs)<x0 or min(xs)>x1 or max(zs)<z0 or min(zs)>z1: continue
    g.polygon([X(p) for p in u['p']],fill=(255,150,120) if u['id'] in loc else col.get(u['stile'],(230,230,230)),outline=(90,80,70))
for u in d['case']:
    n=len(u['p']); cx=sum(p[0] for p in u['p'])/n; cz=sum(p[1] for p in u['p'])/n
    if not(x0<cx<x1 and z0<cz<z1): continue
    if u['area']<14: continue
    g.text(X((cx,cz)),str(u['id'])+(' '+loc[u['id']] if u['id'] in loc else ''),fill=(20,20,20),font=F,anchor='mm'); g.text((X((cx,cz))[0],X((cx,cz))[1]+12),str(u['piani'])+'p '+str(round(u['y']-u['ymin'],1)),fill=(110,60,20),font=f2,anchor='mm')
    if muri:
        for j in range(n):
            a,b=u['p'][j],u['p'][(j+1)%n]
            if math.hypot(a[0]-b[0],a[1]-b[1])<2.5: continue
            m=((a[0]+b[0])/2,(a[1]+b[1])/2); q=(m[0]+(cx-m[0])*.12,m[1]+(cz-m[1])*.12); g.text(X(q),str(j),fill=(0,90,200),font=f2,anchor='mm')
for n,L in d['luoghi'].items():
    if L.get('impronta'): g.polygon([X(p) for p in L['impronta']],outline=(200,0,0,255),width=3)
    p=L.get('pos'); 
    if p: g.text(X(p),n,fill=(200,0,0),font=F3,anchor='mm')
for r in csv.DictReader(open(FOTO+'punti_foto.csv',encoding='utf-8-sig')):
    x=(float(r['lon'])-16.9765)*111320*math.cos(math.radians(40.609)); z=-(float(r['lat'])-40.609)*110950
    if not(x0<x<x1 and z0<z<z1): continue
    c=X((x,z))
    if r['direzione_gradi']:
        a=math.radians(float(r['direzione_gradi']))
        for da in (-.65,0,.65): q=(x+math.sin(a+da)*(14 if da else 18),z-math.cos(a+da)*(14 if da else 18)); g.line([c,X(q)],fill=(0,120,0,255) if da==0 else (0,150,0,140),width=3 if da==0 else 1)
    g.ellipse([c[0]-11,c[1]-11,c[0]+11,c[1]+11],fill=(0,120,0),outline='white'); g.text(c,r['foto'],fill='white',font=F,anchor='mm')
im.save(out); print(im.size)
