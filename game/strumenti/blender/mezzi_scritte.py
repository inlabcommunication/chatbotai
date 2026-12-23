# Striscia comune dell'atlante (1024x128): 16 campioni di materia 64x64, faro, stop, freccia, targa, scritta. Uso: python mezzi_scritte.py cartella
import sys,random
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D=sys.argv[1]; rng=np.random.RandomState(1)
def font(n,k=True):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        try: return ImageFont.truetype(f,n)
        except OSError: pass
    return ImageFont.load_default(n)
G=4
def tondo(base,righe,chiaro):
    n=128*G; y,x=np.mgrid[0:n,0:n]/(n-1)*2-1; r=np.hypot(x,y); im=np.ones((n,n,3))*base
    if righe=='faro':
        im=im*(.62+.38*np.cos(r*5.2)[...,None]**2); a=np.arctan2(y,x); im*= (.90+.10*np.sign(np.cos(x*46)))[...,None]; im*=(.93+.07*np.sign(np.cos(a*16)))[...,None]; im=np.where((r<.24)[...,None],np.clip(im*1.5+.12,0,1),im); im=np.where((r<.12)[...,None],[1,.98,.9],im); im=np.where((r>.93)[...,None],im*.55,im)
    else:
        im=im*(.72+.28*np.abs(np.cos(x*22))[...,None])*(.8+.2*np.abs(np.cos(y*22))[...,None]); im=im+chiaro*np.exp(-r*r*3)[...,None]
    return Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).resize((128,128),Image.LANCZOS)
F=Image.new('RGB',(1024,128),(20,20,20))
F.paste(tondo(np.array([.86,.89,.92]),'faro',0),(512,0)); F.paste(tondo(np.array([.62,.02,.025]),'stop',np.array([.3,.02,.02])).resize((64,64),Image.LANCZOS),(640,0)); F.paste(tondo(np.array([.95,.36,.03]),'stop',np.array([.1,.15,.02])).resize((64,64),Image.LANCZOS),(640,64))
def targa(t):
    w,h=320*G,64*G; m=Image.new('RGB',(w,h),(238,238,232)); d=ImageDraw.Draw(m); b=int(w*.085); d.rectangle((0,0,b,h),fill=(16,52,150)); d.rectangle((w-b,0,w,h),fill=(16,52,150)); d.text((b*.5,h*.80),'I',font=font(13*G),fill=(255,255,255),anchor='mm')
    for k in range(12):
        a=k*np.pi/6; d.ellipse((b*.5+np.cos(a)*b*.3-3,h*.34+np.sin(a)*b*.3-3,b*.5+np.cos(a)*b*.3+3,h*.34+np.sin(a)*b*.3+3),fill=(250,205,40))
    d.text((w/2,h*.52),t,font=font(46*G),fill=(18,18,22),anchor='mm'); d.rectangle((0,0,w-1,h-1),outline=(90,90,90),width=G); return m.resize((320,64),Image.LANCZOS)
F.paste(targa('GK 482 LP'),(704,0))
n=256; y,x=np.mgrid[0:n,0:n]/(n-1)*2-1; q=np.ones((n,n,3))*np.array([.84,.87,.90]); q*=(.80+.20*np.sign(np.cos(x*30)))[...,None]; q*=(.72+.28*np.exp(-((y+.1)**2)*3))[...,None]; r=np.hypot(x,y*1.1); q=np.where((r<.42)[...,None],np.clip(q*1.25,0,1),q); q=np.where((np.maximum(abs(x),abs(y))>.93)[...,None],.12,q)
F.paste(Image.fromarray((np.clip(q,0,1)*255).astype(np.uint8)).resize((64,64),Image.LANCZOS),(704,64))
F.save(D+'/striscia.png'); 
# livrea dei carabinieri: 4,9 m x 2,45 m visti di fianco, 1024x512 (il testo si legge giusto sui due lati)
W,H=2048,1024; m=Image.new('RGB',(W,H),(15,27,82)); d=ImageDraw.Draw(m); X=lambda y:int((.5+y/4.9)*W); Z=lambda z:int((1-z/2.45)*H)
d.rectangle((0,0,W,Z(1.37)),fill=(236,236,232)); d.rectangle((X(-1.95),Z(.665),X(1.95),Z(.615)),fill=(190,14,22)); d.text((X(.07),Z(.80)),'CARABINIERI',font=font(int(.185*H/2.45*1.25)),fill=(240,240,238),anchor='mm')
m.resize((1024,512),Image.LANCZOS).save(D+'/livrea.png'); print('ok')
