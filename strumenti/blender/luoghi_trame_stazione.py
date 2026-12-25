# Trame della stazione: quelle di prima si riprendono dal pacco gia' fatto (risorse/luoghi/stazione_fs.json), il travertino e il cartello si disegnano qui. Va lanciato prima di luoghi_stazione_fs.py quando la cartella delle trame e' vuota.
import json,base64,struct,io,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
O='/opt/lavoro/luoghi/trame/'; os.makedirs(O,exist_ok=True); b=base64.b64decode(json.load(open('risorse/luoghi/stazione_fs.json'))['dati']); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); o=28+n
for im in j['images']:
    v=j['bufferViews'][im['bufferView']]; a=o+v.get('byteOffset',0)
    if not im['name'].startswith(('scritta','travertino')): Image.open(io.BytesIO(b[a:a+v['byteLength']])).convert('RGB').save(O+im['name']+'.png')
# travertino: lastre da 100x60 a giunti sfalsati, chiare e un po' diverse fra loro, colature grigie dall'alto; 4 m x 2,4 -> trama quadrata da 4 m con filari da 57 cm
R=np.random.default_rng(12); N=512; F=7; K=4
def liscia(a,sy,sx):
    f=np.fft.fft2(a); y=np.fft.fftfreq(N)[:,None]; x=np.fft.fftfreq(N)[None]; q=np.real(np.fft.ifft2(f*np.exp(-2*np.pi**2*((sy*y)**2+(sx*x)**2)))); return (q-q.mean())/q.std()
rum=lambda sy,sx:liscia(R.normal(size=(N,N)),sy,sx); Y,X=np.mgrid[0:N,0:N]; r=(Y*F//N); x=(X+(r%2)*N//K//2)%N; k=x*K//N; T=R.normal(0,.035,(F,K))[r,k]; G=R.normal(0,.012,(F,K))[r,k]
d=np.minimum(np.minimum(x%(N//K),N//K-1-x%(N//K)),np.minimum(Y*F%N,N-1-Y*F%N)/F); c=np.array([.87,.83,.76])*(1+T+.02*rum(1,14)+.02*rum(30,30))[...,None]; c[...,2]*=1-G; c*=(1-.05*np.clip(rum(70,5)-.7,0,2))[...,None]; c*=(1-.28*np.exp(-d/1.1))[...,None]
Image.fromarray((np.clip(c,0,1)*255).astype('uint8')).save(O+'travertino_c.png')
im=Image.new('RGB',(512,96),(18,62,150)); D=ImageDraw.Draw(im); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',56); q=D.textbbox((0,0),'Palagianello',font=f); D.text((256-(q[0]+q[2])/2,48-(q[1]+q[3])/2),'Palagianello',font=f,fill=(248,248,248)); im.save(O+'scritta_stazione_fs_c.png')
