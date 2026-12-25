# I colori veri (campi azzurri, bordo rosso vivo, prato oliva) si danno dopo con strumenti/ritocca_colori.py
# Due campi da padel 10x20 (locale: lato lungo lungo z), casetta con insegna, recinzione. Posizione vera dalla foto est.
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from luoghi_base import *
ORI=(137.7,-515.0); ROT=-.07
def rete(B,a,b,y0,y1,m='rete'):
    a,b=V((a[0],0,a[1])),V((b[0],0,b[1])); l=(b-a).length; n=(b-a).normalized().cross(SU); u=l/.8
    B.f([a+SU*y0,b+SU*y0,b+SU*y1,a+SU*y1],m,n,[(0,0),(u,0),(u,(y1-y0)/.8),(0,(y1-y0)/.8)])
def costruisci(B):
    B.piano([(-21,-16.5),(16,-16.5),(16,17.5),(-21,17.5)],.015,'sinteticov',passo=5)
    for cx,(r0,r1) in ((-7.55,(-10.4,8.6-1.6)),(7.55,(-6.2,6.6))):
        B.piano([(cx-5-(2.6 if cx<0 else 1.1),-11.4),(cx+5+(2.4 if cx<0 else 1.1),-11.4),(cx+5+(2.4 if cx<0 else 1.1),10.8),(cx-5-(2.6 if cx<0 else 1.1),10.8)],.03,'rosso',passo=4)
        B.piano([(cx-5,-10),(cx+5,-10),(cx+5,10),(cx-5,10)],.045,'sintetico',passo=2.5)
        li=lambda x0,x1,z0,z1:B.quad((cx+x0,.051,z0),(cx+x1,.051,z0),(cx+x1,.051,z1),(cx+x0,.051,z1),'bianco',SU)
        for z in (-6.95,6.95): li(-5,5,z-.025,z+.025)
        li(-.025,.025,-7.1,7.1)
        # rete centrale
        rete(B,(cx-5,0),(cx+5,0),.08,.86); B.scatola(cx-5,cx+5,.84,.92,-.02,.02,'bianco'); [B.tubo((cx+s*5,0,0),(cx+s*5,1.0,0),.045,'ferro',8) for s in (-1,1)]; B.scatola(cx-.025,cx+.025,.05,.86,-.012,.012,'bianco')
        pal=lambda x,z,h,s=.04:B.scatola(cx+x-s,cx+x+s,0,h,z-s,z+s,'telaio',.008 if not B.lod else 0)
        for s in (-1,1):
            z=s*10.05
            for i in range(6): pal(-5+2*i,z,4.0)
            for i in range(5): B.scatola(cx-5+2*i+.05,cx-3+2*i-.05,.05,2.97,z-.006,z+.006,'vetrob')
            for h in (3.0,4.0): B.scatola(cx-5,cx+5,h-.025,h+.025,z-.03,z+.03,'telaio')
            rete(B,(cx-5,z),(cx+5,z),3.0,4.0)
            for k in (-1,1): # lati: vetro 4 m a gradino, poi rete con porta centrale
                x=k*5.05
                for i in range(2): B.scatola(cx+x-.006,cx+x+.006,.05,2.97 if i==0 else 1.97,min(s*(10-2*i-.05),s*(8-2*i+.05)),max(s*(10-2*i-.05),s*(8-2*i+.05)),'vetrob')
                for q in (8,6,4,2,.95): pal(x,s*q,4.0 if q>6 else 3.0)
                rete(B,(cx+x,s*10),(cx+x,s*8),3.0,4.0); rete(B,(cx+x,s*8),(cx+x,s*6),2.0,3.0); rete(B,(cx+x,s*6),(cx+x,s*.95),.05,3.0)
                for h,a,b in ((3.0,.95,10),(4.0,8,10),(2.0,6,8),(1.0,.95,6)): B.scatola(cx+x-.025,cx+x+.025,h-.022,h+.022,min(s*a,s*b),max(s*a,s*b),'telaio')
                B.urto(cx+x-.1,cx+x+.1,min(s*1,s*10),max(s*1,s*10),0,3)
            B.urto(cx-5,cx+5,z-.1,z+.1,0,3.5)
        B.urto(cx-5,cx+5,-.05,.05,0,.9)
        # fari
        for k in (-1,1):
            for z in (-6,6):
                x=cx+k*5.18; B.tubo((x,0,z),(x,6.0,z),.055,'telaio',8); B.tubo((x,6.0,z),(x-k*.7,6.12,z),.035,'telaio',6); B.scatola(x-k*.95-.24,x-k*.95+.24,6.06,6.13,z-.17,z+.17,'ferro',.015); B.quad((x-k*.95-.20,6.055,z-.14),(x-k*.95+.20,6.055,z-.14),(x-k*.95+.20,6.055,z+.14),(x-k*.95-.20,6.055,z+.14),'luce',-SU); B.luci.append([round(x-k*.95,2),6,z])
    # recinzione del centro: rete verde alta 3 m, varco a sud con insegna
    ang=[(-20.8,17.3),(-20.8,-16.3),(15.8,-16.3),(15.8,17.3)]
    for a,b in [(ang[0],ang[1]),(ang[1],ang[2]),(ang[2],ang[3]),(ang[3],(3.2,17.3)),((-2.2,17.3),ang[0])]:
        d=math.dist(a,b); n=max(1,round(d/3)); rete(B,a,b,.05,2.8,'reteverde')
        for i in range(n+1): x,z=a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n; B.tubo((x,0,z),(x,2.9,z),.03,'verdeferro',6)
        B.tubo((a[0],2.85,a[1]),(b[0],2.85,b[1]),.02,'verdeferro',5); x=sorted((a[0],b[0])); z=sorted((a[1],b[1])); B.urto(x[0]-.05,x[1]+.05,z[0]-.05,z[1]+.05,0,2.8)
    for x in (-2.2,3.2): B.scatola(x-.09,x+.09,0,4.1,17.2,17.4,'telaio',.02); B.urto(x-.1,x+.1,17.2,17.4,0,4)
    B.scatola(-2.3,3.3,3.15,4.05,17.24,17.36,'telaio',.03); 
    for z,s in ((17.375,1),(17.225,-1)): B.f([(-2.1*s+.5*(1-s),3.25,z),(3.1*s+.5*(1-s),3.25,z),(3.1*s+.5*(1-s),3.95,z),(-2.1*s+.5*(1-s),3.95,z)],'scritta',(0,0,s),[(0,0),(1,0),(1,1),(0,1)])
    # casetta (bar e spogliatoi) a ovest dei campi, prima di loro
    x0,x1,z0,z1=-20.3,-16.4,4.5,13.5; E=Parete(B,(x1,z1),(x1,z0),0); F=[dict(u=1.5,v=.05,w=.95,h=2.15,stile='porta',prof=.12),dict(u=4.6,v=1.05,w=2.6,h=1.15,prof=.15,stile='buio' if not B.lod else 'finestra'),dict(u=7.7,v=.05,w=.95,h=2.15,stile='porta',prof=.12)]; E.muro(2.95,'intonaco',F); [E.mostra(f,.07,.03,'telaio') for f in F]
    for a,b in (((x0,z1),(x1,z1)),((x1,z0),(x0,z0)),((x0,z0),(x0,z1))): P=Parete(B,a,b,0); f=[dict(u=P.L/2,v=1.5,w=1.2,h=.7,prof=.15)] ; P.muro(2.95,'intonaco',f)
    B.scatola(x0-.25,x1+1.7,2.95,3.12,z0-.25,z1+.25,'bianco',.03); [B.scatola(x1+1.55-.05,x1+1.55+.05,0,2.95,z-.05,z+.05,'telaio',.01) for z in (z0+.1,(z0+z1)/2,z1-.1)]
    E.box(3.1,6.1,.92,1.04,-.1,.45,'legno',.02); E.f=None; B.f([E.p(2.7,2.42,.03),E.p(6.5,2.42,.03),E.p(6.5,2.87,.03),E.p(2.7,2.87,.03)],'scritta',E.n,[(0,0),(1,0),(1,1),(0,1)])
    if not B.lod:
        for i in range(3): u=3.4+i*1.2; q=E.p(u,0,.95); B.tornio((q.x,0,q.z),[(.2,.02),(.2,.04),(.03,.06),(.03,.72),(.17,.74),(.17,.80),(0,.81)],'ferro',10)
        E.box(3.5,5.7,1.35,1.4,-.14,-.1,'luce')
        for x,z in ((-14.6,12.3),(-13.2,14.6),(-9.5,14.5)): # panche
            B.scatola(x-.9,x+.9,.42,.47,z-.2,z+.2,'legno',.015); [B.scatola(x+s*.7-.03,x+s*.7+.03,0,.42,z-.18,z+.18,'telaio') for s in (-1,1)]
        for x in (-20.2,15.2): B.siepe((x,-15.8),(x,-2),.8,1.4,0,0,5)
    B.urto(x0,x1,z0,z1,0,3.1); B.porte=[dict(nome='padel',p=[x1+.4,0,8.9],verso=pi/2,larghezza=1)]
MAT.update({'rete':('rete',1,(1,1,1),.6,0),'reteverde':('reteverde',1,(1,1,1),.6,0),'telaio':(None,1,(.012,.03,.075),.45,.4),'verdeferro':(None,1,(.01,.05,.025),.5,.2)})
def mondo(o,r,L): return [[round(o[0]+x*math.cos(r)+z*math.sin(r),2),round(o[1]-x*math.sin(r)+z*math.cos(r),2)] for x,z in L]
produci('padel',costruisci,ORI,ROT,mondo(ORI,ROT,[(-21,-16.5),(16,-16.5),(16,17.5),(-21,17.5)]),0,extra=dict(fronte=0,campi=[dict(c=[-7.55,0],m=[5,10]),dict(c=[7.55,0],m=[5,10])],spiana=mondo(ORI,ROT,[(-21,-16.5),(16,-16.5),(16,17.5),(-21,17.5)])))
