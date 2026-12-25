# Stazione ferroviaria di oggi: fabbricato basso in lastre di travertino, veranda bianca della sala d'attesa, tettoie grigie sfalsate, panchine verdi, due pensiline scure lungo i binari, cabina ocra. Prima: luoghi_trame_stazione.py.
# Coordinate locali: +x lungo i binari verso est, +z verso i binari (sud); origine al centro del fabbricato, y=0 = marciapiede (quota 5.70).
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from luoghi_base import *
QUOTA=5.70; ORI=(678.5,237.25); ROT=.1862; C,S=math.cos(ROT),math.sin(ROT)
MAT.update({'pannelli':('pannelli',3.6,(1,1,1),.9,0),'masselli':('masselli',.9,(1,1,1),.9,0),'cemliscio':('cemliscio',4,(1,1,1),.9,0),'ocra':('ocra',4,(1,1,1),.9,0),'acciaio':(None,1,(.055,.062,.066),.5,.4),'tettolam':(None,1,(.30,.31,.31),.55,.4),'grigioferro':(None,1,(.30,.31,.31),.5,.5),'giallo':(None,1,(.62,.44,.05),.8,0),'telaiob':(None,1,(.62,.60,.54),.6,.1),'neon':(None,1,(.8,.8,.78),.5,0)}); MAT.update({'travertino':('travertino',4,(1,1,1),.85,0),'biancov':(None,1,(.80,.80,.78),.55,0),'verdep':(None,1,(.012,.085,.045),.5,.2),'grata':(None,1,(.085,.042,.022),.7,0),'serrgr':(None,1,(.36,.38,.39),.6,.2)}); MAT['cemliscio']=('calce',4,(1,1,1),.9,0)
W=lambda x,z:(ORI[0]+x*C+z*S,ORI[1]-x*S+z*C); L=lambda X,Z:((X-ORI[0])*C-(Z-ORI[1])*S,(X-ORI[0])*S+(Z-ORI[1])*C); terr=lambda x,z:terra_vera(*W(x,z))-QUOTA
def costruisci(B):
    B.semplice=True; B.passo=6; m='travertino'; hx,hz=20.15,5.85; H=4.85; XP=3.6; rnd=B.rnd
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
    fx=[-17.2,-13.2,-9.2,-5.2,-1.2,2.6]; P=corpo((hx,-hz),(-hx,-hz),H,[dict(FN,u=hx-x,v=1.68,w=1.5,h=1.45) for x in fx])
    for x in fx:
        u=hx-x; P.box(u-.95,u+.95,1.5,1.68,0,.05,'cemliscio'); P.box(u-.95,u+.95,3.13,3.3,0,.05,'cemliscio'); [P.box(u+k-.09,u+k+.09,1.68,3.13,0,.05,'cemliscio') for k in (-.86,.86)]
        if not B.lod: [P.box(u-.72+k*.18,u-.68+k*.18,1.70,3.11,-.03,.01,'grata') for k in range(9)]; [P.box(u-.75,u+.75,1.7+k*.2,1.74+k*.2,-.03,.005,'grata') for k in range(8)]
        else: P.box(u-.75,u+.75,1.7,3.1,-.02,.005,'grata')
    corpo((-hx,-hz),(-hx,hz),H,[dict(FN,u=u,v=1.68,w=1.35,h=1.2) for u in (3.2,8.4)])
    K=corpo((hx,hz),(hx,-hz),H,[]); [(K.box(u-w,u+w,y0,y1,0,.05,'serrgr'),K.box(u-w-.1,u+w+.1,y1,y1+.16,0,.12,'cemliscio')) for u,w,y0,y1 in ((2.6,1.1,.05,2.7),(6.2,.9,1.1,2.7),(9.4,1.1,.05,2.7))]
    if not B.lod: [K.box(u-w,u+w,.2+k*.22,.215+k*.22,.05,.062,'cemliscio',tono=.7) for u,w,k0 in ((2.6,1.1,0),(6.2,.9,5),(9.4,1.1,0)) for k in range(k0,11)]
    # fronte binari (sud): porte e vetrate della sala d'attesa, cartelli del nome
    q=[(-16.5,0),(-13,1),(-8,0),(-3.5,2),(1.5,2),(6.5,1),(11,0),(15.5,1)]
    R=corpo((-hx,hz),(hx,hz),H,[dict(u=x+hx,v=.02,w=2.4,h=2.5,prof=.22,stile='vetrata',nu=3,trav=[2.05],telaio='telaiob') if t==2 else dict(u=x+hx,v=.02,w=1.0,h=2.2,prof=.18,stile='porta',nu=1) if t else dict(FN,u=x+hx,v=1.4,w=1.5,h=1.3) for x,t in q])
    for x in (-10.6,4.0): B.scatola(x-1.6,x+1.6,2.75,3.35,hz+.0,hz+.05,'grigioferro',.01); B.f([(x-1.57,2.77,hz+.06),(x+1.57,2.77,hz+.06),(x+1.57,3.33,hz+.06),(x-1.57,3.33,hz+.06)],'scritta',(0,0,1),[(0,0),(1,0),(1,1),(0,1)])
    # fascia piana in alto, soletta sporgente a meta', tetto
    ang=[(-hx,hz),(hx,hz),(hx,-hz),(-hx,-hz)]
    B.cornicione(ang,H,[(0,-.04),(.07,-.04),(.07,.16),(-.25,.16),(-.25,-.5)],'cemliscio',True,.93); B.piano([(-hx+.2,-hz+.2),(hx-.2,-hz+.2),(hx-.2,hz-.2),(-hx+.2,hz-.2)],H-.35,'cemliscio',tono=.75)
    for a,b,y,w in ((-20.3,-13.6,3.95,1.75),(-14.4,-7.2,3.62,1.5),(-8.0,-1.4,3.95,1.75),(-2.2,4.4,3.62,1.5)): # tettoie grigie sfalsate
        B.scatola(a,b,y,y+.2,-hz-w,-hz,'tettolam',.015); B.scatola(a+.1,b-.1,y-.05,y,-hz-w+.1,-hz,'acciaio')
    for x in (-7.6,-.2): B.tubo((x,0,-hz-.07),(x,3.6,-hz-.07),.05,'grigioferro',6)
    for x,z in ((-12,1),(-4,-2),(8,2)): B.scatola(x-.7,x+.7,H-.4,H+.75,z-.45,z+.45,'grigioferro',.03)
    B.tubo((-6,H-.3,2),(-6,H+3.2,2),.025,'grigioferro'); [B.tubo((-6-w,H+h,2),(-6+w,H+h,2),.012,'grigioferro',4) for w,h in ((.6,2.4),(.5,2.7),(.4,3.0))] if not B.lod else None
    # veranda bianca della sala d'attesa: zoccolo a pannelli, finestre in fila, porta a vetri verso ovest
    x0,x1,z0=5.2,18.2,-hz-4.2; h=2.75; ve=dict(prof=.1,stile='finestra',nu=1,trav=[],telaio='biancov')
    corpo((x1,z0),(x0,z0),h,[dict(ve,u=1.0+i*1.38,v=.95,w=1.05,h=1.35) for i in range(9)],mt='biancov'); corpo((x1,-hz),(x1,z0),h,[dict(ve,u=u,v=.95,w=1.05,h=1.35) for u in (1.1,2.9)],mt='biancov')
    corpo((x0,z0),(x0,-hz),h,[dict(u=1.15,v=.95,w=1.1,h=1.35,**ve),dict(u=2.95,v=.02,w=1.5,h=2.2,prof=.1,stile='vetrata',nu=2,trav=[],telaio='biancov')],mt='biancov')
    B.scatola(x0-.25,x1+.25,h,h+.24,z0-.3,-hz,'biancov',.02); B.piano([(x0-.2,z0-.25),(x1+.2,z0-.25),(x1+.2,-hz),(x0-.2,-hz)],h+.245,'cemliscio',tono=.85)
    B.scatola(15.2,19.2,3.62,4.42,-hz-.14,-hz-.02,'acciaio'); B.f([(19.15,3.67,-hz-.15),(15.25,3.67,-hz-.15),(15.25,4.37,-hz-.15),(19.15,4.37,-hz-.15)],'scritta',(0,0,-1),[(0,0),(1,0),(1,1),(0,1)])
    B.scatola(x0-1.6,x1+1.6,-.6,0,z0-1.3,-8.3,'masselli'); B.urto(x0-1.6,x1+1.6,z0-1.3,-8.3,-1.5,0)
    B.urto(-hx,hx,-hz,hz,0,H+.2); B.urto(x0,x1,z0,-hz,0,h+.24)
    B.porte=[dict(nome='stazione_fs',p=[-3.5,0,hz],verso=0,larghezza=2.4),dict(nome='stazione_fs',p=[x0,0,z0+2.95],verso=-pi/2,larghezza=1.5)]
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
    for x in (-15.2,-11.2,-3.2,.7):
        for k in (-1,1): B.scatola(x+k*.95-.07,x+k*.95+.07,0,.5,-hz-.95,-hz-.35,'biancov',.03)
        for k in range(4): B.scatola(x-.88,x+.88,.42,.46,-hz-.92+k*.13,-hz-.82+k*.13,'verdep'); 
        for k in range(3): B.scatola(x-.88,x+.88,.56+k*.13,.66+k*.13,-hz-.41+k*.03,-hz-.37+k*.03,'verdep')
        for k in (-.8,.8): B.scatola(x+k-.03,x+k+.03,.4,.92,-hz-.36,-hz-.31,'verdep')
        B.urto(x-1,x+1,-hz-.95,-hz-.3,0,.5)
    # pali alti del parcheggio con due luci
    for X_,Z_,h in ((690,221.5,9),(712,222,9),(656.5,217.6,9),(668,199.5,9)):
        x,z=L(X_,Z_); y=terr(x,z); B.tornio((x,y,z),[(.11,-.3),(.10,.1),(.055,h)],'grigioferro',8); B.urto(x-.13,x+.13,z-.13,z+.13,-1,y+h)
        for s in (-1,1): B.scatola(x+s*.45-.38,x+s*.45+.38,y+h-.04,y+h+.10,z-.14,z+.14,'grigioferro',.04); B.scatola(x+s*.5-.25,x+s*.5+.25,y+h-.06,y+h-.04,z-.1,z+.1,'luce'); B.luci.append([round(x+s*.5,1),round(y+h-.2,1),round(z,1)])
Q=lambda x,z:[round(v,1) for v in W(x,z)]
produci('stazione_fs',costruisci,ORI,ROT,[Q(-49,-11),Q(59,-11),Q(59,32),Q(-49,32)],0,4.,extra=dict(quota=QUOTA,fronte=pi,alberi=[['pino_aleppo',700.5,205.5,1.0],['pino_aleppo',683,217.6,.95],['pino_aleppo',667.5,221,.85],['oleandro_alto',695,209.5,.7],['cespuglio',704,203.5,1.1],['cespuglio',689,215.8,1.2],['cespuglio',678,218.8,1.1],['cespuglio',673.5,219.8,1.2],['cespuglio',662.5,221.8,1.1]],nota='+x locale = est lungo i binari, +z = verso i binari; fronte strada a nord (verso pi); bordo del primo marciapiede a z 14.65, asse dei binari del gioco a z 18.5, secondo marciapiede da z 22.35; alberi = consigliati dalla foto 111'))
