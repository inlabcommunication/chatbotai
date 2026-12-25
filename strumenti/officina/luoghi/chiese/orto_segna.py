import sys,json,subprocess
from PIL import Image,ImageDraw,ImageFont
a,x0,z0,x1,z1,px,out=sys.argv[1],*map(float,sys.argv[2:7]),sys.argv[7]
r=subprocess.run([sys.executable,'-I','/opt/lavoro/geo/orto.py',a,*sys.argv[2:7],out],capture_output=True,text=True); print(a,r.stdout[-100:],r.stderr[-200:])
im=Image.open(out).convert('RGB'); g=ImageDraw.Draw(im); D=json.load(open('/tmp/gta/paese/pianta.json')); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11)
X=lambda p:((p[0]-x0)/px,(p[1]-z0)/px)
for u in D['case']:
    if not any(x0<p[0]<x1 and z0<p[1]<z1 for p in u['p']): continue
    g.polygon([X(p) for p in u['p']],outline=(255,0,0))
s=5
for i in range(int(x0//s)+1,int(x1//s)+1): g.line([X((i*s,z0)),X((i*s,z0+.6))],fill=(255,255,0)); g.text(X((i*s,z0+.6)),str(i*s),fill=(255,255,0),font=F)
for i in range(int(z0//s)+1,int(z1//s)+1): g.line([X((x0,i*s)),X((x0+.6,i*s))],fill=(255,255,0)); g.text(X((x0+.7,i*s)),str(i*s),fill=(255,255,0),font=F,anchor='lm')
im.save(out,quality=90)
