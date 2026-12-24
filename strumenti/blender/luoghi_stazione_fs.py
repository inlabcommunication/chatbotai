# Stazione ferroviaria di oggi: fabbricato basso a un piano con fascia piana, avancorpo d'ingresso, due pensiline scure lungo i binari, cabina ocra, orologio.
# Coordinate locali: +x lungo i binari verso est, +z verso i binari (sud); origine al centro del fabbricato, y=0 = marciapiede (quota 5.70).
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from luoghi_base import *
QUOTA=5.70; ORI=(678.5,237.25); ROT=.1862; C,S=math.cos(ROT),math.sin(ROT)
MAT.update({'pannelli':('pannelli',3.6,(1,1,1),.9,0),'masselli':('masselli',.9,(1,1,1),.9,0),'cemliscio':('cemliscio',4,(1,1,1),.9,0),'ocra':('ocra',4,(1,1,1),.9,0),'acciaio':(None,1,(.055,.062,.066),.5,.4),'tettolam':(None,1,(.30,.31,.31),.55,.4),'grigioferro':(None,1,(.30,.31,.31),.5,.5),'giallo':(None,1,(.62,.44,.05),.8,0),'telaiob':(None,1,(.62,.60,.54),.6,.1),'neon':(None,1,(.8,.8,.78),.5,0)}); MAT['cemliscio']=('calce',4,(1,1,1),.9,0)
W=lambda x,z:(ORI[0]+x*C+z*S,ORI[1]-x*S+z*C); L=lambda X,Z:((X-ORI[0])*C-(Z-ORI[1])*S,(X-ORI[0])*S+(Z-ORI[1])*C); terr=lambda x,z:terra_vera(*W(x,z))-QUOTA
def costruisci(B):
    B.semplice=True; B.passo=6; m='pannelli'; hx,hz=20.15,5.85; H=4.85; XP=3.6; rnd=B.rnd
    # --- marciapiedi: attorno al fabbricato, primo e secondo binario
    def piastra(x0,x1,z0,z1,y=0,sotto=1.9,strato='masselli',bordi=True):
        B.piano([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y,strato,passo=6)
        for a,b in (((x0,z1),(x1,z1)),((x1,z1),(x1,z0)),((x1,z0),(x0,z0)),((x0,z0),(x0,z1))): P=Parete(B,a,b); P.muro([(0,y-sotto),(P.L,y-sotto),(P.L,y),(0,y)],'cemliscio')
        B.urto(x0,x1,z0,z1,y-sotto,y)
    E1,E2=14.65,22.35; XA,XB=-48,57
    piastra(-30.2,24.4,-8.3,E1); piastra(XA,-30.2,5.85,E1); piastra(24.4,XB,5.85,E1); piastra(XA+3,XB+2,E2,30.9)
    for z0,z1,zz,x0,x1 in ((E1-.62,E1+.03,E1-1.15,XA,XB),(E2-.03,E2+.62,E2+1.15,XA+3,XB+2)):
        n=1 if B.lod else 13
        for i in range(n): a,b=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n; B.scatola(a+.01,b-.01,-.22,.03,z0,z1,'pietra',0,None,rnd.uniform(.9,1.04))
        B.scatola(x0,x1,-.01,.012,zz-.2,zz+.2,'giallo')
    for x,s,zs in ((XA,-1,(8,11)),(XB,1,(8,11)),(XA+3,-1,(24.5,27.5)),(XB+2,1,(24.5,27.5))):    # scalette in testa ai marciapiedi
        y=terr(x+s*1.5,sum(zs)/2); n=max(1,math.ceil(-y/.2)); a=-y/n
        for k in range(1,n): B.scatola(*sorted((x,x+s*.32*(n-k))),y-.5,y+k*a,*zs,'cemliscio'); B.urto(*sorted((x,x+s*.32*(n-k))),*zs,y-1,y+k*a)
    B.passo=1.6  # --- fabbricato
    FN=dict(prof=.22,stile='finestra',nu=4,trav=[.38,.78],telaio='telaiob',dav=1); lon=dict(stile='finestra')
    def corpo(a,b,h,F,y=0,mt=m): P=Parete(B,a,b,y); P.muro([(0,-.6),(P.L,-.6),(P.L,h),(0,h)],mt,F); return P
    # fronte strada (nord): finestre misurate sulla foto, larghe 1,3-1,7 m
    fx=[-17.7,-14.6,-11.8,-5.9,-3.1]; P=corpo((hx,-hz),(-hx,-hz),H,[dict(FN,u=hx-x,v=1.68,w=1.35,h=1.2) for x in fx])
    for x in fx:
        if not B.lod: u=hx-x; [P.box(u-.68+k*.17,u-.655+k*.17,1.68,2.88,-.06,-.035,'telaiob') for k in range(1,8)]; P.box(u-.78,u+.78,1.58,1.68,0,.05,'cemliscio',.01)
    corpo((-hx,-hz),(-hx,hz),H,[dict(FN,u=u,v=1.68,w=1.35,h=1.2) for u in (3.2,8.4)])
    corpo((hx,hz),(hx,-hz),H,[dict(FN,u=u,v=1.68,w=1.35,h=1.2) for u in (3.2,8.4)])
    # fronte binari (sud): porte e vetrate della sala d'attesa, cartelli del nome
    q=[(-16.5,0),(-13,1),(-8,0),(-3.5,2),(1.5,2),(6.5,1),(11,0),(15.5,1)]
    R=corpo((-hx,hz),(hx,hz),H,[dict(u=x+hx,v=.02,w=2.4,h=2.5,prof=.22,stile='vetrata',nu=3,trav=[2.05],telaio='telaiob') if t==2 else dict(u=x+hx,v=.02,w=1.0,h=2.2,prof=.18,stile='porta',nu=1) if t else dict(FN,u=x+hx,v=1.4,w=1.5,h=1.3) for x,t in q])
    for x in (-10.6,4.0): B.scatola(x-1.6,x+1.6,2.75,3.35,hz+.0,hz+.05,'grigioferro',.01); B.f([(x-1.57,2.77,hz+.06),(x+1.57,2.77,hz+.06),(x+1.57,3.33,hz+.06),(x-1.57,3.33,hz+.06)],'scritta',(0,0,1),[(0,0),(1,0),(1,1),(0,1)])
    # fascia piana in alto, soletta sporgente a meta', tetto
    ang=[(-hx,hz),(hx,hz),(hx,-hz),(-hx,-hz)]
    B.cornicione(ang,H,[(0,-.04),(.07,-.04),(.07,.16),(-.25,.16),(-.25,-.5)],'cemliscio',True,.93); B.piano([(-hx+.2,-hz+.2),(hx-.2,-hz+.2),(hx-.2,hz-.2),(-hx+.2,hz-.2)],H-.35,'cemliscio',tono=.75)
    for a,b in ((-19.6,-9.2),(-7.6,XP)): B.scatola(a,b,3.36,3.50,-hz-1.05,-hz,'cemliscio',.015,None,.85)
    for x,z in ((-12,1),(-4,-2),(8,2)): B.scatola(x-.7,x+.7,H-.4,H+.75,z-.45,z+.45,'grigioferro',.03)
    B.tubo((-6,H-.3,2),(-6,H+3.2,2),.025,'grigioferro'); [B.tubo((-6-w,H+h,2),(-6+w,H+h,2),.012,'grigioferro',4) for w,h in ((.6,2.4),(.5,2.7),(.4,3.0))] if not B.lod else None
    # avancorpo d'ingresso piu' basso a est, col tetto rossiccio e il portico
    x0,x1,z0=XP,15.6,-hz-4.2; h=3.05
    corpo((x1,z0),(x0+3.4,z0),h,[dict(u=2.0,v=1.2,w=1.6,h=1.2,**{k:FN[k] for k in FN}),dict(u=5.6,v=.02,w=2.2,h=2.35,prof=.2,stile='vetrata',nu=2,trav=[1.95],telaio='telaiob')],mt='cemliscio'); corpo((x1,-hz),(x1,z0),h,[],mt='cemliscio'); corpo((x0+3.4,z0),(x0+3.4,-hz),h,[dict(u=2.1,v=.02,w=2.6,h=2.35,prof=.2,stile='vetrata',nu=3,trav=[1.95],telaio='telaiob')],mt='cemliscio')
    B.scatola(x0-.3,x1+.35,h,h+.30,z0-.45,-hz,'cemliscio',.02,None,1.02); B.piano([(x0-.1,z0-.25),(x1+.15,z0-.25),(x1+.15,-hz),(x0-.1,-hz)],h+.31,'cotto'); [B.scatola(x-.14,x+.14,-.2,h,z0-.1,z0+.18,'cemliscio',.02) for x in (x0+.05,)]; B.scatola(x0+.9,x0+1.7,2.35,2.95,z0-.02,z0+.06,'acciaio',.01)
    B.f([(x0-.2,-.5,z0-.3),(x1+.2,-.5,z0-.3),(x1+.2,0,z0-.3),(x0-.2,0,z0-.3)],'cemliscio',(0,0,-1)); B.piano([(x0-.2,z0-.3),(x1+.2,z0-.3),(x1+.2,-8.3),(x0-.2,-8.3)],0,'masselli'); B.urto(x0-.2,x1+.2,z0-.3,-8.2,-1.5,0)
    B.urto(-hx,hx,-hz,hz,0,H+.2); B.urto(x0+3.4,x1,z0,-hz,0,h+.3); B.urto(x0-.1,x0+.2,z0-.1,z0+.2,0,h)
    B.porte=[dict(nome='stazione_fs',p=[-3.5,0,hz],verso=0,larghezza=2.4),dict(nome='stazione_fs',p=[x0+3.4,0,z0+2.1],verso=-pi/2,larghezza=2.6)]
    # --- pensiline: colonne a Y, travi, lamiera a impluvio, neon
    def pensilina(x0,x1,zc,mz,y=4.05):
        n=15; pa=(x1-x0)/n; d=.42
        for s in (-1,1):
            for nn,yy in ((1,.07),(-1,0)): B.f([(x0,y+yy,zc),(x1,y+yy,zc),(x1,y+yy+d,zc+s*mz),(x0,y+yy+d,zc+s*mz)],'tettolam' if nn>0 else 'acciaio',(0,nn,0),None,1 if nn>0 else .9)
            B.scatola(x0,x1,y+d-.22,y+d+.12,zc+s*mz-.05,zc+s*mz+.05,'acciaio'); 
            if not B.lod: [B.f([(x0,y-.10+d*k,zc+s*mz*k+w),(x1,y-.10+d*k,zc+s*mz*k+w),(x1,y+d*k,zc+s*mz*k+w),(x0,y+d*k,zc+s*mz*k+w)],'acciaio',(0,0,w)) for k in (.35,.7) for w in (-.04,.04)]
        for x in (x0,x1): B.f([(x,y+.1+d,zc-mz),(x,y+.1,zc),(x,y+.1+d,zc+mz),(x,y+d-.2,zc+mz),(x,y-.25,zc),(x,y+d-.2,zc-mz)],'acciaio',(-1 if x==x0 else 1,0,0))
        for i in range(n):
            x=x0+(i+.5)*pa; B.scatola(x-.13,x+.13,0,y,zc-.13,zc+.13,'acciaio'); B.urto(x-.15,x+.15,zc-.15,zc+.15,0,y)
            for s in (-1,1):
                B.f([(x-.08,y-.55,zc),(x-.08,y-.02,zc),(x-.08,y+d*.92,zc+s*mz*.92),(x-.08,y+d*.92-.12,zc+s*mz*.92)],'acciaio',(-1,0,0)); B.f([(x+.08,y-.55,zc),(x+.08,y-.02,zc),(x+.08,y+d*.92,zc+s*mz*.92),(x+.08,y+d*.92-.12,zc+s*mz*.92)],'acciaio',(1,0,0)); B.f([(x-.08,y-.55,zc),(x+.08,y-.55,zc),(x+.08,y+d*.92-.12,zc+s*mz*.92),(x-.08,y+d*.92-.12,zc+s*mz*.92)],'acciaio',(0,-1,0))
                if not B.lod: B.scatola(x+pa/2-.75,x+pa/2+.75,y+.06,y+.12,zc+s*1.7-.06,zc+s*1.7+.06,'luce') if i<n-1 else None
            if i%3==1: B.luci.append([round(x,1),3.8,zc])
            if not B.lod and i%3==1:   # panche e cestini attorno alle colonne
                for s in (-1,1): B.scatola(x-.9,x+.9,.42,.47,zc+s*.45-.2,zc+s*.45+.2,'legno'); B.scatola(x-.85,x+.85,0,.42,zc+s*.45-.03,zc+s*.45+.03,'acciaio')
    pensilina(XA+.5,XB-.5,10.4,4.1); pensilina(XA+3.5,XB+1.5,26.6,4.1)
    for x,z in ((-22,10.4),(20,10.4),(-15,26.6),(27,26.6)): # cartelli appesi
        for s in (-1,1): B.f([(x-s*1.4,2.75,z+s*.31),(x+s*1.4,2.75,z+s*.31),(x+s*1.4,3.27,z+s*.31),(x-s*1.4,3.27,z+s*.31)],'scritta',(0,0,s),[(0,0),(1,0),(1,1),(0,1)])
        B.scatola(x-1.43,x+1.43,2.72,3.30,z-.3,z+.3,'acciaio'); [B.tubo((x+k,3.3,z),(x+k,4.0,z),.02,'acciaio',4) for k in (-1,1)]
    P2=[(XA+3,30.75),(XB+2,30.75)]
    for i in range(8): a,b=[P2[0][0]+(P2[1][0]-P2[0][0])*t/8 for t in (i,i+1)]; ringhiera_salita(B,(a,0,30.75),(b,0,30.75),1.05,'grigioferro',1.7,.02,2)
    B.urto(XA+3,XB+2,30.7,30.85,-1.5,1.1)
    # --- cabina ocra bassa a ovest, con due porte chiare e tettino
    cx,cz=-34.5,.6; g=terr(cx,cz); B.scatola(cx-4,cx+4,g-.5,g+2.75,cz-1.9,cz+1.9,'ocra',.02); B.scatola(cx-4.15,cx+4.15,g+2.75,g+2.9,cz-2.05,cz+2.05,'cemliscio',.02); B.urto(cx-4,cx+4,cz-1.9,cz+1.9,-3,g+2.9); K=Parete(B,(cx+4,cz-1.9),(cx-4,cz-1.9),g)
    for u in (1.6,3.0,5.6): K.box(u-.5,u+.5,.05,2.15,0,.04,'telaiob',.01); K.box(u-.4,u+.4,.35,.8,.04,.055,'grigioferro') if not B.lod else None
    # antenna, panche sul fronte, orologio su palo, fioriere
    B.tornio((-31.5,terr(-31.5,4),4.2),[(.22,-.3),(.2,.1),(.1,17.5)],'grigioferro',8); B.urto(-31.7,-31.3,4,4.4,-2,17)
    for k in range(3): a=2*pi*k/3; B.scatola(-31.5+.38*math.cos(a)-.09,-31.5+.38*math.cos(a)+.09,14.9,16.7,4.2+.38*math.sin(a)-.09,4.2+.38*math.sin(a)+.09,'telaiob',.02)
    for x in (-15.9,-10,-8.6,-1.2):
        B.scatola(x-.85,x+.85,.42,.47,-hz-.62,-hz-.2,'acciaio',.01); B.scatola(x-.85,x+.85,.55,.85,-hz-.2,-hz-.16,'acciaio',.01); [B.scatola(x+k-.03,x+k+.03,0,.55,-hz-.6,-hz-.18,'acciaio') for k in (-.7,.7)]
    ox,oz=1.6,-hz-3.4; B.tubo((ox,0,oz),(ox,3.3,oz),.05,'acciaio',8); B.urto(ox-.1,ox+.1,oz-.1,oz+.1,0,3.3)
    for s in (-1,1):
        c=V((ox,3.65,oz+s*.09)); n=8 if B.lod else 24; B.f([c+V((.36*math.cos(t),.36*math.sin(t),0)) for t in [2*pi*j/n for j in range(n)]],'neon',(0,0,s))
        if not B.lod:
            B.tubo(c+V((0,0,s*.008)),c+V((.13,.15,s*.008)),.014,'acciaio',4); B.tubo(c+V((0,0,s*.008)),c+V((-.03,.29,s*.008)),.010,'acciaio',4)
            for j in range(12): t=pi/6*j; B.tubo(c+V((.29*math.cos(t),.29*math.sin(t),s*.004)),c+V((.33*math.cos(t),.33*math.sin(t),s*.004)),.009,'acciaio',3)
    B.tornio((0,0,0),[(.40,-.09),(.40,.09)],'acciaio',22,lambda x,yy,z:V((ox+x,3.65+z,oz+yy)))
    # pali alti del parcheggio con due luci
    for X_,Z_,h in ((690,221.5,9),(712,222,9),(656.5,217.6,9),(668,199.5,9)):
        x,z=L(X_,Z_); y=terr(x,z); B.tornio((x,y,z),[(.11,-.3),(.10,.1),(.055,h)],'grigioferro',8); B.urto(x-.13,x+.13,z-.13,z+.13,-1,y+h)
        for s in (-1,1): B.scatola(x+s*.45-.38,x+s*.45+.38,y+h-.04,y+h+.10,z-.14,z+.14,'grigioferro',.04); B.scatola(x+s*.5-.25,x+s*.5+.25,y+h-.06,y+h-.04,z-.1,z+.1,'luce'); B.luci.append([round(x+s*.5,1),round(y+h-.2,1),round(z,1)])
Q=lambda x,z:[round(v,1) for v in W(x,z)]
produci('stazione_fs',costruisci,ORI,ROT,[Q(-49,-11),Q(59,-11),Q(59,32),Q(-49,32)],0,4.,extra=dict(quota=QUOTA,fronte=pi,alberi=[['pino_domestico',661.5,225.0,1.0],['cipresso',681.2,224.6,.9],['cipresso',679.9,225.4,.75],['oleandro',674,227.6,.7],['oleandro',666.5,229,.7],['oleandro',655,221,.8],['oleandro',650.5,218.5,.8],['oleandro',686,224.5,.7],['leccio',640,212,1.0],['leccio',694,224,.9]],nota='+x locale = est lungo i binari, +z = verso i binari; fronte strada a nord (verso pi); bordo del primo marciapiede a z 14.65, asse dei binari del gioco a z 18.5, secondo marciapiede da z 22.35; alberi = consigliati dalla foto 111'))
