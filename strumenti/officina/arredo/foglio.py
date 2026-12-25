import sys
from PIL import Image
# foglio.py uscita colonne larghezza file[:x0,y0,x1,y1] ...
Z='foto_utente/'
import glob
u,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);im=[]
for a in sys.argv[4:]:
    n,_,r=a.partition(':');i=Image.open(glob.glob(Z+n+'*')[0] if not n.startswith('/') else n).convert('RGB')
    if r:i=i.crop(tuple(map(int,r.split(','))))
    im.append(i.resize((w,int(i.height*w/i.width)),Image.LANCZOS))
righe=[im[i:i+c] for i in range(0,len(im),c)]
H=[max(i.height for i in r) for r in righe];t=Image.new('RGB',(w*c,sum(H)));y=0
for r,h in zip(righe,H):
    for k,i in enumerate(r):t.paste(i,(k*w,y))
    y+=h
t.save(u,quality=88)
