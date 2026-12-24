# Trame degli edifici pubblici del centro (municipio, vecchia stazione, poste, materna): quasi bianche, la tinta la mette il materiale (TINTI in luoghi_base.py). Uscita in /opt/lavoro/luoghi/trame
import numpy as np, glob
from scipy.ndimage import gaussian_filter as gf
from PIL import Image, ImageDraw, ImageFont
A='/opt/lavoro/luoghi/acg/'; O='/opt/lavoro/luoghi/trame/'; R=np.random.default_rng(11); N=1024
def g(n):
    f=glob.glob(f'{A}{n}/*_Color.jpg')[0]; a=np.asarray(Image.open(f).convert('L').resize((N,N),Image.LANCZOS),float)/255; return (a-a.mean())/a.std()
def rumore(s,asse=None):
    a=gf(R.normal(size=(N,N)),asse or s,mode='wrap'); return (a-a.mean())/a.std()
def salva(nome,c,h=None,forza=2,lato=512,latoN=256):
    Image.fromarray((np.clip(c,0,1)*255).astype('uint8')).resize((lato,lato),Image.LANCZOS).save(O+nome+'_c.png')
    if h is None: return
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*forza; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*forza; n=np.stack([-gx,gy,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    Image.fromarray(((n*.5+.5)*255).astype('uint8')).resize((latoN,latoN),Image.LANCZOS).save(O+nome+'_n.png')
Y,X=np.mgrid[0:N,0:N]; gesso,cem,pit=g('Plaster003'),g('Concrete034'),g('PaintedPlaster017'); T=lambda v,t=(1,1,1):v[...,None]*np.array(t)
colate=np.clip(rumore(0,(150,5))-.6,0,3)+.6*np.clip(rumore(0,(80,2.2))-1,0,3)   # colature scure verticali
# rigato: pannelli di cemento a righe verticali (4 m: righe ogni 5 cm, giunto verticale ogni 2 m)
k=80; fase=(X*k/N)%1; riga=np.clip(np.minimum(fase,1-fase)*5,0,1); giu=np.minimum(X%(N//2),N//2-X%(N//2)); giunto=np.clip(giu/3,0,1)
c=.93+.018*gesso+.012*cem-.075*(1-riga)*(.7+.3*rumore(9))-.045*colate-.03*np.clip(rumore(40),0,3); c=c*(.62+.38*giunto); salva('rigato',T(c,(1,.985,.96)),riga*1.6+.12*gesso+giunto*2,1.1)
# neutro: intonaco civile quasi bianco, con aloni e colature leggere (4 m)
c=.945+.012*gesso+.012*pit+.012*rumore(70)-.014*colate-.012*np.clip(rumore(22)-1,0,2); salva('neutro',T(c,(1,.99,.975)),gesso*.25+pit*.12,1.6)
# cemento a vista: casseri, colature, muffe (3 m)
assi=np.clip(np.minimum(Y%(N//6),N//6-Y%(N//6))/2.5,0,1); c=(.63+.045*cem+.04*rumore(50)-.07*colate+.015*gesso)*(.86+.14*assi)-.05*np.clip(rumore(16)-1.1,0,2); salva('cementovista',T(c,(1,.965,.90)),cem*.3+assi,1.5)
# mattoncini rosso-bruni: 30 corsi in 1,95 m, 8 mattoni per corso, sfalsati di mezzo
r=N/30; b=N/8; fila=(Y//r).astype(int); xs=(X+(fila%2)*b/2)%N; col=(xs//b).astype(int); d=np.minimum(np.minimum(xs%b,b-xs%b),np.minimum(Y%r,r-Y%r)); w=np.clip((d-2.2)/2.2,0,1); t=R.normal(0,1,(31,9))[fila,col]; t2=R.normal(0,1,(31,9))[fila,col]
base=np.stack([.56+.045*t,.355+.032*t+.012*t2,.27+.026*t],-1)*(1+.05*cem+.06*gesso-.05*rumore(60))[...,None]; malta=np.stack([.34+.03*gesso]*3,-1)*np.array([1,.90,.80]); salva('mattonrossi',base*w[...,None]+malta*(1-w[...,None]),w+.12*gesso,2.2,512,512)
# betonelle rosa-rosse autobloccanti (2 m, pezzi 20x10 con fianchi a onda)
m1=N/10; m2=N/20; on=np.sin(X/N*2*np.pi*10)*5; fila=((Y+on)//m2).astype(int)%20; xs=(X+(fila%2)*m1/2+np.sin(Y/N*2*np.pi*20)*5)%N; col=(xs//m1).astype(int)%10; d=np.minimum(np.minimum(xs%m1,m1-xs%m1),np.minimum((Y+on)%m2,m2-(Y+on)%m2)); w=np.clip((d-1.5)/3,0,1); t=R.normal(0,1,(20,10))[fila,col]
base=np.stack([.70+.035*t,.50+.035*t,.44+.035*t],-1)*(1+.02*cem+.05*rumore(45)+.03*gesso)[...,None]; salva('betonelle',base*w[...,None]+np.array([.42,.36,.31])*(1-w[...,None]),w*1.2+.15*gesso,1.4)
# tessere del coronamento: quadretti grigio-verdi da 20 cm, qualcuno caduto e azzurro (2 m)
q=N/10; i,j=(X//q).astype(int),(Y//q).astype(int); d=np.minimum(np.minimum(X%q,q-X%q),np.minimum(Y%q,q-Y%q)); w=np.clip((d-4)/4,0,1); t=R.normal(0,1,(10,10)); via=R.random((10,10))<.13; tt=t[j,i]; v=via[j,i]
base=np.stack([.66+.05*tt,.68+.045*tt,.59+.05*tt],-1); base=np.where(v[...,None],np.array([.38,.55,.58]),base)*(1+.02*cem+.06*rumore(30)-.05*colate)[...,None]; salva('tessere',base*w[...,None]+np.array([.80,.74,.62])*(1-w[...,None]),w*(1-.7*v)+.1*gesso,2)
# grecata: lamiera a onde strette (1 m: 10 onde), con polvere in basso e ruggine leggera
f=(X*10/N)%1; onda=.5+.5*np.cos(f*2*np.pi); onda=np.clip(onda*1.6-.3,0,1); c=.80+.13*onda+.012*cem-.035*np.clip(rumore(0,(120,4)),0,3); salva('grecata',T(c,(1,.985,.95)),onda*7,1.0)
def scritta(nome,testo,w,h,fondo,ink,corpo,bordo=None,due=None):
    im=Image.new('RGB',(w,h),fondo); d=ImageDraw.Draw(im); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',corpo)
    if bordo: d.rectangle((3,3,w-4,h-4),outline=bordo,width=5)
    d.text((w/2,h/2 if not due else h*.36),testo,fill=ink,font=F,anchor='mm')
    if due: d.text((w/2,h*.74),due,fill=ink,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',int(corpo*.55)),anchor='mm')
    im.save(O+'scritta_'+nome+'_c.png')
scritta('stazione','PALAGIANELLO',512,96,(22,62,128),(240,242,245),52,(240,242,245))
scritta('poste','UFFICIO POSTALE',512,96,(244,240,214),(24,50,120),47)
scritta('comune','MUNICIPIO',512,128,(236,232,222),(40,44,46),60,(90,96,92),'Comune di Palagianello')
scritta('materna',"SCUOLA DELL'INFANZIA",512,128,(240,240,232),(20,88,52),34,(20,88,52),'Parco Casale')
