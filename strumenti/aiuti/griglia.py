# griglia.py uscita.jpg colonne larghezza_cella taglio(x0,y0,x1,y1 in frazioni o -) file…
import sys
from PIL import Image
out,col,w,t=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; L=[]
for f in sys.argv[5:]:
    i=Image.open(f).convert('RGB')
    if t!='-':
        a=[float(v) for v in t.split(',')]; i=i.crop((int(a[0]*i.width),int(a[1]*i.height),int(a[2]*i.width),int(a[3]*i.height)))
    L.append(i.resize((w,int(i.height*w/i.width))))
h=max(i.height for i in L); r=(len(L)+col-1)//col; o=Image.new('RGB',(col*w,r*h))
for k,i in enumerate(L): o.paste(i,((k%col)*w,(k//col)*h))
o.save(out,quality=86); print(o.size)
