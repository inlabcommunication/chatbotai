"""Disegna la cartina del gioco dai dati veri: risorse/mappa/tutto.webp (tutta l'area) e paese.webp (il paese, nitido). Nomi e icone li scrive il gioco.
Uso: cartina.py   (python con shapely, numpy, PIL, scipy)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from comune import *; import pickle; from PIL import Image,ImageDraw,ImageFilter; from scipy.ndimage import zoom,gaussian_filter
QUI=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(QUI,'../../risorse/mappa/'); os.makedirs(OUT,exist_ok=True); RETE=json.load(open(os.path.join(QUI,'../../risorse/mondo/rete.json')))
fin,BU,PO=pickle.load(open(LAV+'suolo.pkl','rb')); v=pickle.load(open(LAV+'verde.pkl','rb')); d=np.load(LAV+'dtm.npz'); H=d['H'].astype(float); X0,Z0,S=-1300.,-1500.,5.
NAT=dict(incolto=(30,33,31),uliveto=(29,37,30),vigneto=(32,36,30),frutteto=(30,38,31),seminativo=(34,34,30),macchia=(26,36,29),bosco=(23,36,28),pineta=(23,37,30),roccia=(40,39,36),cava=(42,41,38))
SU=[('campo',(38,39,34)),('orto',(29,38,31)),('prato',(31,45,34)),('cemento',(37,40,43)),('vialetto',(52,54,56)),('sterrato',(88,84,74)),('marciapiede',(62,67,72)),('piazza',(104,106,104)),('cordolo',(62,67,72)),('basole',(196,194,186)),('asfalto',(190,194,197))]
def disegna(nome,x0,z0,x1,z1,w,q,ombra=1.):
    k=2; m=(x1-x0)/w/k; W,A=w*k,round((z1-z0)/m); P=lambda c:[((x-x0)/m,(z-z0)/m) for x,z in c]
    i0,i1,j0,j1=[int(round(t)) for t in((x0-X0)/S,(x1-X0)/S,(z0-Z0)/S,(z1-Z0)/S)]; r=v['raster'][j0:j1+1,i0:i1+1]; col=np.array([NAT[c] for c in v['classi']],float)[r]; h=H[j0:j1+1,i0:i1+1]
    gz,gx=np.gradient(gaussian_filter(h,1.2),S); luce=np.clip(1+(-gx-gz)*1.5*ombra,.62,1.5); a=np.stack([zoom(gaussian_filter(col[:,:,c],.8)*luce,(A/r.shape[0],W/r.shape[1]),order=1,mode='nearest',grid_mode=True) for c in range(3)],-1)
    im=Image.fromarray(np.clip(a,0,255).astype('uint8')); D=ImageDraw.Draw(im)
    riq=box(x0-20,z0-20,x1+20,z1+20)
    def riempi(g,c,bordo=None):
        for p in pezzi(g):
            if not p.intersects(riq): continue
            if p.interiors:
                b=p.bounds; ox,oz=int((b[0]-x0)/m)-2,int((b[1]-z0)/m)-2; tw,th=int((b[2]-b[0])/m)+5,int((b[3]-b[1])/m)+5; ma=Image.new('L',(tw,th),0); dm=ImageDraw.Draw(ma); Q=lambda c:[(a-ox,b-oz) for a,b in P(c)]; dm.polygon(Q(p.exterior.coords),fill=255); [dm.polygon(Q(i.coords),fill=0) for i in p.interiors]; im.paste(c,(ox,oz),ma)
            else: D.polygon(P(p.exterior.coords),fill=c)
            if bordo:
                for l in [p.exterior,*p.interiors]: D.line(P(l.coords),fill=bordo,width=max(1,round(.45/m)))
    # ombra morbida sotto le case, poi strade, poi case
    for n,c in SU[:-2]: riempi(fin[n],c)
    for l in v['ferrovia']:
        c=getattr(l,'coords',None) or (l[0] if len(l) and hasattr(l[0][0],'__len__') else l)
        try: c=[tuple(p[:2]) for p in c]; D.line(P(c),fill=(120,112,104),width=max(2,round(1.6/m)))
        except Exception as e: print('ferrovia',e); break
    riempi(BU,(58,64,71),(82,89,97))
    for n,c in SU[-2:]: riempi(fin[n],c)
    nd=RETE['nodi']
    for giro in(0,1):
        for a,b,mm,c,mar,ow,so,vv,n,ponte,kk,cl in RETE['archi']:
            p=[nd[a]]+[mm[i:i+2] for i in range(0,len(mm),2)]+[nd[b]]; pri=kk in('pri','mot'); ter=kk in('ter','sec'); lar=max(c,2.6 if kk in('liv','ser','unc') else 5)*(1.15 if pri or ter else 1.)
            if giro==0: D.line(P(p),fill=(20,22,24),width=round((lar+2.4)/m),joint='curve'); continue
            co=(226,204,150) if pri else (222,223,221) if ter else (150,148,140) if kk=='unc' or cl=='ste' else (190,194,197); D.line(P(p),fill=co,width=max(2,round(lar/m)),joint='curve')
            for t in(p[0],p[-1]): X,Y=P([t])[0]; R=lar/m/2; D.ellipse((X-R,Y-R,X+R,Y+R),fill=co)
        if giro==0: riempi(BU,(58,64,71),(82,89,97)); [riempi(fin[n],c) for n,c in SU[-2:]]
    im=im.resize((w,round(A/k)),Image.LANCZOS); im.save(OUT+nome+'.webp',quality=q,method=6); print(nome,im.size,round(m*k,3),'m/punto',os.path.getsize(OUT+nome+'.webp')//1000,'KB'); return dict(file=nome+'.webp',x0=x0,z0=z0,x1=x1,z1=z1,w=w,h=im.size[1])
r=dict(tutto=disegna('tutto',-1300,-1500,1500,2700,1536,80),paese=disegna('paese',-720,-900,680,500,2048,82,.8)); json.dump(r,open(OUT+'indice.json','w')); print(r)
