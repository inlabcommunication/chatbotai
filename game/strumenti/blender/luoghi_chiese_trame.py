# Trame delle chiese moderne (Rosario, Madonna delle Grazie, evangelica): tutte disegnate da noi, niente foto. Python con numpy, scipy, PIL. Uscita /opt/lavoro/luoghi/trame/ch_*.png
import numpy as np, math
from scipy.ndimage import gaussian_filter as gf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
O='/opt/lavoro/luoghi/trame/'; R=np.random.default_rng(21); N=512
def rum(sy,sx=None,n=N): a=gf(R.normal(size=(n,n)),(sy,sx or sy),mode='wrap'); return (a-a.mean())/a.std()
def salva(nome,c,h=None,forza=2.,latoN=256):
    Image.fromarray((np.clip(c,0,1)*255).astype('uint8')).save(O+nome+'_c.png')
    if h is not None:
        gx=(np.roll(h,-1,1)-np.roll(h,1,1))*forza; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*forza; n=np.stack([-gx,gy,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
        im=Image.fromarray(((n*.5+.5)*255).astype('uint8')); im=im.resize((latoN,latoN),Image.LANCZOS) if latoN else im; im.save(O+nome+'_n.png')
col=lambda c,t:np.array(c)[None,None]*(1+t)[...,None]
Y,X=np.mgrid[0:N,0:N]/N
# intonaco crema rigato in verticale (3 m): graffi fini, colature, polvere
rig=rum(26,.8); fin=rum(3,.7); co=rum(70,5); ma=rum(45)
salva('ch_crema',col([.865,.822,.765],.005*rig+.010*fin+.010*co+.012*ma),.12*rig+.5*fin,.3)
# intonaco bianco invecchiato (4 m)
g=rum(1.2); co=rum(80,4); ma=rum(40)
c=col([.945,.935,.915],.012*g+.014*co+.015*ma); c-=np.clip(co-1.7,0,2)[...,None]*np.array([.03,.035,.045]); salva('ch_bianco',c,.6*g+.4*rum(4),.35)
# cemento da intonaco grigio con riprese di getto ogni 60 cm, scrostature bianche (3 m)
g=rum(1.); ma=rum(28); co=rum(60,6); c=col([.75,.725,.685],.018*g+.022*ma+.02*co); h=.35*g
for k in range(5):
    y=(k+.5)/5+.004*np.sin(X*6.28*2+k); d=np.abs(Y-y)*N; w=np.exp(-(d/1.3)**2); c*=(1-.16*w*(.5+.5*np.clip(rum(2,18),-1,1)))[...,None]; h-=1.8*w
s=rum(7); s2=rum(2.2); m=np.clip((s+.45*s2-2.45)*6,0,1); c=c*(1-m[...,None])+np.array([.87,.86,.84])*m[...,None]*(1+.02*g[...,None]); h-=1.2*m; salva('ch_cemento',c,h,.35)
# lastre bianche del sagrato e dei gradini (2,4 m: file da 60 cm, lastre da 1,2)
g=rum(1.); ma=rum(20); v=rum(3,30); c=col([.86,.835,.79],.02*g+.025*ma+.018*v); h=.3*g
for f in range(4):
    y0=f/4; F=(Y>=y0)&(Y<y0+.25); d=np.minimum(Y-y0,y0+.25-Y)*N
    for j in range(2):
        x0=j/2+(f%2)*.25; xx=(X-x0)%1; L=F&(xx<.5); dd=np.minimum(d,np.minimum(xx,.5-xx)*N); c[L]*=1+R.normal(0,.022); w=np.exp(-(dd/1.15)**2)*L; c*=(1-.34*w)[...,None]; h-=2*w
salva('ch_lastre',c,h,.8)
# rivestimento in lastre crema larghe (2,72 m = 4 corsi da 68 cm), venature orizzontali
g=rum(.8); v=rum(1.6,40); ma=rum(30); c=col([.83,.765,.665],.014*g+.026*v+.016*ma); h=.2*g+.15*v
for f in range(4):
    y0=f/4; F=(Y>=y0)&(Y<y0+.25); d=np.minimum(Y-y0,y0+.25-Y)*N; x0=(f*.37)%1; xx=(X-x0)%1; dd=np.minimum(d,np.minimum(xx,1-xx)*N); c[F]*=1+R.normal(0,.016); w=np.exp(-(dd/1.1)**2)*F; c*=(1-.38*w)[...,None]; h-=2.5*w
salva('ch_rivest',c,h,.9)
# intonaco rosso mattone (3 m) e cemento bronzato della vela (4 m)
g=rum(1.); ma=rum(35); co=rum(70,4); salva('ch_rosso',col([.545,.39,.335],.015*g+.02*ma+.008*co),g,.4)
g=rum(1.); ma=rum(30); co=rum(90,3); fi=rum(3,60); salva('ch_vela',col([.425,.402,.372],.012*g+.016*ma+.012*co),.5*g,.2)
# pannelli scolpiti (pietra bronzata): atlante 1024x1024. A sinistra (0-.5) raggi, in alto; in basso a sinistra archi a squame; a destra colonna di archi e raggi. Nervature chiare su fondo scavato
S=2; W=1024*S; H=Image.new('L',(W,W),0); D=ImageDraw.Draw(H); rr=np.random.default_rng(4)
def linea(p,w,t=255): D.line([(a*S,b*S) for a,b in p],fill=t,width=int(w*S),joint='curve')
def riquadro(x0,y0,x1,y1,fun,cell=(1,1)):
    D.rectangle([x0*S,y0*S,x1*S,y1*S],fill=0); fun(x0,y0,x1-x0,y1-y0); im=np.array(H); m=6*S
    for i in range(cell[0]+1): x=x0+(x1-x0)*i/cell[0]; linea([(x,y0),(x,y1)],9 if 0<i<cell[0] else 16,235)
    for j in range(cell[1]+1): y=y0+(y1-y0)*j/cell[1]; linea([(x0,y),(x1,y)],7 if 0<j<cell[1] else 16,235)
def raggi(x0,y0,w,h):
    cx,cy=x0+w*.5,y0+h*.52
    for a in np.arange(0,6.283,.115):   # raggi spezzati dal sole centrale
        r=rr.uniform(26,60); a0=a+rr.normal(0,.03); p=[(cx+math.cos(a0)*r,cy+math.sin(a0)*r)]
        while True:
            r+=rr.uniform(35,80); a0+=rr.normal(0,.045); q=(cx+math.cos(a0)*r,cy+math.sin(a0)*r)
            q2=(min(max(q[0],x0+4),x0+w-4),min(max(q[1],y0+4),y0+h-4)); p.append(q2)
            if q2!=q: break
        linea(p,rr.uniform(4,7.5),int(rr.uniform(190,255)))
    for k in range(5):   # onde concentriche spezzate
        r=55+k*58
        for a in np.arange(0,6.283,.5):
            if rr.random()<.72: P=[(cx+math.cos(a+t)*(r+rr.normal(0,3)),cy+math.sin(a+t)*(r*1.05+rr.normal(0,3))) for t in np.linspace(0,rr.uniform(.25,.5),5)]; linea([(min(max(u,x0+4),x0+w-4),min(max(v,y0+4),y0+h-4)) for u,v in P],rr.uniform(4,7))
    D.ellipse([(cx-24)*S,(cy-24)*S,(cx+24)*S,(cy+24)*S],fill=230)
def archi(x0,y0,w,h):
    for cy,verso in ((y0+h*.49,1),(y0+h*1.0,1),(y0+h*.0,-1),(y0+h*.51,-1)):
        cx=x0+w*.5; D.ellipse([(cx-w*.13)*S,(cy-w*.13)*S,(cx+w*.13)*S,(cy+w*.13)*S],fill=225)
        for k in range(1,9):
            r=w*.13+k*w*.085; n=int(5+k*1.7); A=np.linspace(math.pi*1.03,math.pi*1.97,40); 
            if verso<0: A=A-math.pi
            clip=lambda p:[(min(max(u,x0+3),x0+w-3),min(max(v,y0+3),y0+h-3)) for u,v in p]
            linea(clip([(cx+math.cos(a)*r,cy+math.sin(a)*r) for a in A]),4.5)
            for a in np.linspace(A[0],A[-1],n)+rr.normal(0,.02): linea(clip([(cx+math.cos(a)*(r-w*.085),cy+math.sin(a)*(r-w*.085)),(cx+math.cos(a)*r,cy+math.sin(a)*r)]),4)
riquadro(8,8,504,760,raggi,(2,3)); riquadro(520,8,760,760,archi,(1,2)); riquadro(776,8,1016,760,archi,(1,2)); riquadro(8,776,340,1016,raggi,(1,1)); riquadro(356,776,1016,1016,raggi,(3,1))
h=np.array(H.resize((1024,1024),Image.LANCZOS),float)/255; h=gf(h,.9); g=gf(R.normal(size=h.shape),1.1); g/=g.std(); g2=gf(R.normal(size=h.shape),14); g2/=g2.std(); k=np.clip(h*1.25,0,1)
fondo=np.where(((np.mgrid[0:1024,0:1024][1]<512)|(np.mgrid[0:1024,0:1024][0]>768))[...,None],[[[.66,.58,.475]]],[[[.36,.31,.26]]]); c=fondo*(1-k[...,None])+np.array([.90,.80,.65])*k[...,None]; c*=(1+.035*g+.05*g2)[...,None]; salva('ch_scolpito',c,h*2.2+.05*g,1.5,512)
# scritte: nere su fondo della lastra (evangelica) e bianche
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',s)
im=Image.new('RGB',(1024,128),(212,195,170)); d=ImageDraw.Draw(im); d.text((512,64),'CHIESA CRISTIANA EVANGELICA',font=F(58),fill=(30,26,24),anchor='mm'); im.save(O+'scritta_chiesa_evangelica_c.png')
