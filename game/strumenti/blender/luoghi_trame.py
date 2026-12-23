# Trame dei luoghi: conci di tufo, pietra, intonaco, coppi, lastre, foglie, scritte. Python con numpy, scipy, PIL. Uscita in /opt/lavoro/luoghi/trame
import numpy as np, glob, os
from scipy.ndimage import gaussian_filter as gf, zoom
from PIL import Image, ImageDraw, ImageFont
A='/opt/lavoro/luoghi/acg/'; O='/opt/lavoro/luoghi/trame/'; os.makedirs(O,exist_ok=True)
R=np.random.default_rng(7)
def foto(n,t='Color',lato=1024):
    f=glob.glob(f'{A}{n}/*_{t}.jpg')[0]; return np.asarray(Image.open(f).convert('RGB').resize((lato,lato),Image.LANCZOS),float)/255
def rumore(n,s):  # rumore morbido che si ripete, media 0 scarto 1
    a=gf(R.normal(size=(n,n)),s,mode='wrap'); return (a-a.mean())/a.std()
def salva(nome,c,h=None,forza=4,lato=None,latoN=None):
    c=np.clip(c,0,1); im=Image.fromarray((c*255).astype('uint8'))
    if lato: im=im.resize((lato,lato),Image.LANCZOS)
    im.save(O+nome+'_c.png')
    if h is not None:
        gx=(np.roll(h,-1,1)-np.roll(h,1,1))*forza; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*forza
        n=np.stack([-gx,gy,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
        im=Image.fromarray(((n*.5+.5)*255).astype('uint8'))
        if latoN: im=im.resize((latoN,latoN),Image.LANCZOS)
        im.save(O+nome+'_n.png')
def grigio(a): return a.mean(-1)
def conci(nome,file,lung,base,var,giunto,fondo,scav,lato=1024,latoN=1024,N=1024,macchie=.05):
    # muratura a file sfalsate, ogni concio con tono e trama propri
    g1=grigio(foto('Plaster003')); g1=(g1-g1.mean())/g1.std(); tr=grigio(foto('Travertine009')); tr=(tr-tr.mean())/tr.std(); cc=grigio(foto('Concrete034')); cc=(cc-cc.mean())/cc.std()
    c=np.zeros((N,N,3)); h=np.zeros((N,N)); ond=rumore(N,14)*1.3; ondy=rumore(N,14)*1.3
    Y,X=np.mgrid[0:N,0:N]; bordi=np.linspace(0,N,file+1); fini=rumore(N,1.2); pori=np.clip(rumore(N,1.6)-1.4,0,3)
    c[:]=fondo; c+= (fini*.02)[...,None]
    for r in range(file):
        y0,y1=bordi[r],bordi[r+1]; tag=[]; x=0
        while x<N-lung*N*.55: x+=N*lung*R.uniform(.72,1.35); tag.append(x)
        k=N/tag[-1]; tag=[0]+[t*k for t in tag]; off=R.uniform(0,N)
        for i in range(len(tag)-1):
            xs=(X-off+ond)%N; dx=np.minimum(xs-tag[i],tag[i+1]-xs); dy=np.minimum(Y+ondy-y0,y1-Y-ondy)
            m=np.minimum(dx,dy); w=np.clip((m-giunto)/2.5,0,1)
            if not w.any(): continue
            sx,sy=R.integers(0,N,2); G=np.roll(g1,(sy,sx),(0,1)); T=np.roll(tr,(sy,sx),(0,1)); C=np.roll(cc,(sx,sy),(0,1))
            t=R.normal(0,var); tinta=np.array(base)*(1+t)*np.array([1+R.normal(0,.007),1,1+R.normal(0,.013)])
            col=tinta*(1+.05*G+.03*T+.045*C-.13*pori)[...,None]*(1-.16*np.exp(-np.clip(m-giunto,0,99)/5))[...,None]
            c=c*(1-w[...,None])+col*w[...,None]
            hh=np.clip((m-giunto)/scav,0,1)**.5*1.0+.11*G+.05*C-.3*pori+R.normal(0,.12); h=h*(1-w)+hh*w
    sp=gf(R.normal(size=(N,N)),(60,22),mode='wrap'); sp=sp/sp.std(); c*=(1+macchie*sp)[...,None]
    salva(nome,c,h,2.6,lato,latoN)
# tufo della masseria: file 30 cm, riquadro 3 m
conci('tufo',10,.19,[.86,.765,.625],.075,3.2,[.60,.55,.47],10)
conci('tufo5',10,.17,[.83,.705,.53],.10,3.4,[.55,.47,.36],10,512,512)            # castello, piu dorato (3 m)
conci('viad',6,.27,[.76,.69,.57],.09,5,[.42,.38,.32],26,512,512,macchie=.09)     # bugnato del ponte (3 m)
conci('pietra',5,.42,[.89,.79,.63],.035,1.4,[.62,.56,.47],5,512,512,macchie=.05) # pietra liscia (3 m)
conci('lastre',5,.30,[.80,.755,.67],.07,3,[.52,.47,.40],7,512,512)                # chianche (3 m)
N=1024
def intonaco(nome,base,forte=1):
    p=grigio(foto('Plaster003')); p=(p-p.mean())/p.std(); q=grigio(foto('PaintedPlaster017')); q=(q-q.mean())/q.std()
    m=rumore(N,70); col=gf(R.normal(size=(N,N)),(90,9),mode='wrap'); col/=col.std(); mac=np.clip(rumore(N,26)-1.1,0,2)
    c=np.array(base)*(1+.02*p+.02*q+forte*(.03*m+.014*col))[...,None]; c*=(1-forte*.025*mac)[...,None]
    salva(nome,c,p*.25+q*.12,1.6,512,512)
intonaco('intonaco',[.93,.87,.75]); intonaco('ocra',[.90,.69,.40],1)
# coppi: riquadro 1,6 m, 8 colonne (passo 20 cm: 10 coppo + 10 canale), 4 file da 40 cm
n=512; Y,X=np.mgrid[0:n,0:n]; c=np.zeros((n,n,3)); h=np.zeros((n,n)); gr=grigio(foto('Concrete034','Color',n)); gr=(gr-gr.mean())/gr.std(); ru=rumore(n,2)
for k in range(8):
    for tipo in (0,1):
        cx=(k+.25+.5*tipo)*n/8; sf=R.uniform(0,6)
        for r in range(4):
            y0=(r+.5*tipo)*n/4+sf+R.normal(0,2.5); d=np.abs((X-cx+n/2)%n-n/2)/(n/16); v=((Y-y0)%n)/(n/4); m=(d<1)&(v<1)
            ton=np.array([.70,.44,.30])*(1+R.normal(0,.10))*np.array([1,1+R.normal(0,.035),1+R.normal(0,.05)])
            if R.random()<.18: ton=ton*.45+np.array([.72,.62,.48])*.55
            om=(1-.42*np.exp(-(1-v)*14))*( (1-.25*d**2) if tipo==0 else (.50+.2*(1-d)) )
            c[m]=(ton*(1+.07*gr+.05*ru)[...,None]*om[...,None])[m]; h[m]=((np.sqrt(np.clip(1-d**2,0,1))*.0+(v*.8))+.12*gr)[m]
li=np.clip(rumore(n,5)-1.0,0,1.5)[...,None]*.45; c=c*(1-li)+np.array([.50,.47,.36])*li
salva('coppi',c,h,3.0)
def adatta(nome,src,tinta,lato=512,mix=1,norm=True):
    a=foto(src,'Color',lato); g=grigio(a); a=a/a.mean((0,1))*np.array(tinta); c=a*(1+.06*rumore(lato,30))[...,None]; salva(nome,c)
    if norm: Image.open(glob.glob(f'{A}{src}/*_NormalGL.jpg')[0]).resize((lato,lato),Image.LANCZOS).save(O+nome+'_n.png')
gh=foto('Gravel022','Color',512); te=foto('Ground054','Color',512); g=grigio(gh); g=(g-g.mean())/g.std()
salva('ghiaia',np.array([.80,.715,.58])*(1+.09*g+.05*rumore(512,20))[...,None]*(te/te.mean((0,1)))**.6,g*.3,1.5)
adatta('prato','Grass004',[.30,.36,.15]); adatta('legno','Wood049',[.30,.205,.135],256)
adatta('sintetico','Grass004',[.10,.24,.42],256,norm=False); adatta('sinteticov','Grass004',[.13,.27,.12],256,norm=False)
# acqua della piscina: mosaico sfocato e riflessi
n=512; Y,X=np.mgrid[0:n,0:n]; r=rumore(n,16); ca=np.exp(-np.abs(rumore(n,18))*7)+.7*np.exp(-np.abs(rumore(n,11))*8)
gri=((X+4*r)%32<2)|((Y+4*r)%32<2)
salva('acqua',np.array([.10,.52,.56])*(1+.10*r+.40*ca-.10*gri)[...,None],rumore(n,18)+.5*rumore(n,9),1.2)
# ciuffo di foglie con trasparenza (siepi e vasi): 4 riquadri: siepe, siepe chiara, gerani rossi, bouganville
fo=Image.open(glob.glob(A+'Leaf001/*_Color.jpg')[0]).convert('RGB').resize((512,512)); op=Image.open(glob.glob(A+'Leaf001/*_Opacity.jpg')[0]).convert('L').resize((512,512)); fo.putalpha(op); una=fo.crop((14,34,240,478))
at=Image.new('RGBA',(1024,1024),(0,0,0,0))
def tinge(im,t):
    a=np.asarray(im,float); g=a[...,:3].mean(-1,keepdims=True)/150; a=np.concatenate([np.clip(g*np.array(t)*255,0,255),a[...,3:]],-1); return Image.fromarray(a.astype('uint8'))
for q,(t,L,nn,fiore) in enumerate([([.25,.33,.13],74,420,None),([.36,.42,.18],66,380,None),([.25,.36,.14],80,230,[.78,.06,.07]),([.27,.34,.14],64,230,[.70,.10,.38])]):
    s=Image.new('RGBA',(512,512),(0,0,0,0))
    for i in range(nn):
        rr=215*np.sqrt(R.random()); an=R.uniform(0,6.28); pr=i/nn; l=int(L*R.uniform(.6,1.1)); tt=np.array(t)*(.75+.95*pr)*R.uniform(.85,1.15)
        f=tinge(una,tt).resize((max(4,int(l*.42)),l),Image.LANCZOS).rotate(R.uniform(0,360),expand=True,resample=Image.BICUBIC); s.alpha_composite(f,(int(np.clip(256+rr*np.cos(an)-f.width/2,2,508-f.width)),int(np.clip(256+rr*np.sin(an)-f.height/2,2,508-f.height))))
    if fiore:
        d=ImageDraw.Draw(s)
        for i in range(60 if q==2 else 170):
            rr=205*np.sqrt(R.random()); an=R.uniform(0,6.28); x,y=256+rr*np.cos(an),256+rr*np.sin(an)
            for j in range(9): 
                ox,oy=R.normal(0,10 if q==2 else 6,2); k=R.uniform(4,8); z=R.uniform(.65,1.25); d.ellipse((x+ox-k,y+oy-k,x+ox+k,y+oy+k),fill=tuple(int(min(255,v*z*255)) for v in fiore)+(255,))
    at.paste(s,((q%2)*512,(q//2)*512))
b=np.asarray(at,float); fondo=np.array([60,75,32.]); b[...,:3]=np.where(b[...,3:]>20,b[...,:3],fondo); b[...,3]=np.where(b[...,3]>110,255,0); Image.fromarray(b.astype('uint8')).resize((512,512),Image.LANCZOS).save(O+'foglie_c.png')
# scritte: un atlante per luogo, 512x256
F='/usr/share/fonts/truetype/dejavu/'; se=F+'DejaVuSerif-Bold.ttf'; sa=F+'DejaVuSans-Bold.ttf'
if not os.path.exists(se): x=glob.glob('/usr/share/fonts/**/*erif*old*.ttf',recursive=True)+glob.glob('/usr/share/fonts/**/*.ttf',recursive=True); se=x[0]; sa=x[-1]
def scritta(nome,righe,fondo,testo,car,w=512,h=128,bordo=None,inciso=False):
    im=Image.new('RGB',(w,h),fondo); d=ImageDraw.Draw(im); H=h/(len(righe)+.35)
    for i,t in enumerate(righe):
        k=int(H*.92)
        while d.textlength(t,font=ImageFont.truetype(car,k))>w*.88: k-=1
        f=ImageFont.truetype(car,k); y=H*(i+.67)
        if inciso: d.text((w/2+2,y+2),t,font=f,fill=(250,244,228),anchor='mm')
        d.text((w/2,y),t,font=f,fill=testo,anchor='mm')
    if bordo: d.rectangle((4,4,w-5,h-5),outline=bordo,width=4)
    im.save(O+'scritta_'+nome+'_c.png')
scritta('masseria',['MASSERIA','SACRAMENTO'],(236,226,203),(74,84,52),se,512,256,(74,84,52)); scritta('chiesa_madre',['CHIESA MADRE','SAN PIETRO APOSTOLO'],(226,212,184),(84,68,50),se,512,128,(140,120,92),True)
scritta('padel',['PADEL PALAGIANELLO'],(20,52,110),(245,247,250),sa,1024,128); scritta('comune',['MUNICIPIO'],(224,211,184),(70,58,46),se,512,64,None,True)
scritta('stazione',['PALAGIANELLO'],(24,48,104),(246,246,242),sa,512,64,(246,246,242)); scritta('chiesa_rosario',['REGINA DEL ROSARIO'],(238,236,230),(92,74,58),se,512,64)
for f in glob.glob(O+'*_n.png'):  # normali piccole: pesano molto e si vedono poco
    im=Image.open(f); k=512 if 'tufo' in f else 256; im.resize((k,k),Image.LANCZOS).save(f) if im.width>k else None
L=[f for f in sorted(os.listdir(O)) if f.endswith('_c.png')]; s=Image.new('RGB',(5*300,-(-len(L)//5)*300),(90,90,90))
for i,f in enumerate(L): im=Image.open(O+f).convert('RGBA'); im.thumbnail((296,296)); s.paste(im,(i%5*300,i//5*300),im)
s.save('/opt/lavoro/luoghi/trame.jpg')
# rete metallica: riquadro 0,8 m
for nome,t in (('rete',(38,44,56)),('reteverde',(24,66,40))):
    k=256; im=Image.new('RGBA',(k*2,k*2),t+(0,)); d=ImageDraw.Draw(im); p=k*2//16
    for i in range(-16,33):
        if nome=='rete': d.line((i*p,0,i*p,k*2),fill=t+(255,),width=7); d.line((0,i*p,k*2,i*p),fill=t+(255,),width=7)
        else: d.line((i*p,0,i*p+k*2,k*2),fill=t+(255,),width=7); d.line((i*p+k*2,0,i*p,k*2),fill=t+(255,),width=7)
    im.resize((k,k),Image.LANCZOS).save(O+nome+'_c.png')
