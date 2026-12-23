import sys,os,subprocess; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from comune import *; import pickle
from PIL import Image,ImageDraw
def tavola(x0,z0,x1,z1,px,out,disegna,foto=True,s=1,alfa=110):
    w,h=int((x1-x0)/px),int((z1-z0)/px)
    if foto: subprocess.run([sys.executable,'/opt/lavoro/geo/orto.py','2023',str(x0),str(z0),str(x1),str(z1),str(px),'/tmp/orto_g.jpg'],check=True,capture_output=True); im=Image.open('/tmp/orto_g.jpg').convert('RGB')
    else: im=Image.new('RGB',(w,h),(225,220,205))
    k=1/px; ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov); P=lambda c:[((x-x0)*k,(z-z0)*k) for x,z in c]
    disegna(d,P); im=Image.alpha_composite(im.convert('RGBA'),ov).convert('RGB'); im.save(out,quality=88)
def riempi(d,P,g,c):
    for p in pezzi(g): d.polygon(P(p.exterior.coords),fill=c)
