import sys; sys.path.insert(0,'/opt/lavoro/mondo')
from comune import *
from PIL import Image,ImageDraw
M=json.load(open('/home/user/chatbotai/game/src/mappa.json'))
O=[Polygon(e['p']).buffer(0) for e in M['edifici']]
C=[(f['attributes']['DESCR'],poli(f)) for f in ctr(5)]
box0=box(-450,-650,500,450)
uo=unary_union([p for p in O]).intersection(box0); uc=unary_union([p for d,p in C if p is not None and ('edificio' in d or d in('capannone','chiesa','castello','baracca','tettoia'))]).intersection(box0)
print('area osm/overture',round(uo.area),'ctr',round(uc.area),'comune',round(uo.intersection(uc).area))
import statistics as st
ce=[p for d,p in C if d=='edificio civile' and p is not None and p.intersects(box0)]; oe=[p for p in O if p.intersects(box0)]
print('n',len(oe),len(ce),'mediana aree',st.median(p.area for p in oe),st.median(p.area for p in ce), 'max', max(p.area for p in oe), max(p.area for p in ce))
import subprocess
def tavola(x0,z0,x1,z1,px,out):
    subprocess.run(['/tmp/gta/ov/bin/python','/opt/lavoro/geo/orto.py','2023',str(x0),str(z0),str(x1),str(z1),str(px),'/tmp/orto.jpg'],check=True)
    im=Image.open('/tmp/orto.jpg').convert('RGB'); s=2; im=im.resize((im.width*s,im.height*s)); d=ImageDraw.Draw(im); k=s/px
    def dis(g,c,w):
        for p in (g.geoms if hasattr(g,'geoms') else [g]):
            for r in [p.exterior,*p.interiors]: d.line([((x-x0)*k,(z-z0)*k) for x,z in r.coords],fill=c,width=w)
    for p in O: dis(p,(255,40,40),2)
    for de,p in C:
        if p is not None and p.area>8: dis(p,(40,120,255) if 'civile' in de else (255,220,0),2)
    im.save(out,quality=88)
tavola(-330,-560,-130,-360,0.4,'/tmp/gta/cfr1.jpg')
tavola(-130,-60,70,140,0.4,'/tmp/gta/cfr2.jpg')
