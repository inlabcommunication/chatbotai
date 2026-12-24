# Scalinata monumentale di Via Garibaldi: gradini di pietra chiara fra le case (ovest) e il muro bianco del giardino coi pini (est). Coordinate mondo; y=0 = strada ai piedi (quota 47.30).
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from luoghi_base import *
QUOTA=47.30; ORI=(-113,-431.6); N=26; A=.148; P=.38; Z0=-431.6; ZT=Z0-N*P; YT=N*A   # 26 gradini da 14,8 x 38 cm: su di 3,85 m
MAT.update({'gradini':('gradini',4,(1,1,1),.82,0),'calce':('calce',4,(1,1,1),.9,0),'terrapini':('terrapini',3,(1,1,1),1,0),'masselli':('masselli',1.3,(1,1,1),.9,0),'verdeferro':(None,1,(.03,.10,.055),.55,.2),'grigioferro':(None,1,(.30,.31,.31),.5,.5)})
terr=lambda x,z:terra_vera(x,z)-QUOTA
X=(-118.3,-116.62,-116.3,-109.62,-109.3,-107.9)   # muro case | scaletta | cordolo | scala grande | cordolo | scaletta | muro bianco
XG,ZG0,ZG1=-93.6,-435.0,-461.6; ZP=-450.6; NP=14; AP=(YT-1.86)/NP; PP=(ZP+463.6)/NP; yp=lambda z:YT if z>ZP else max(1.86,YT-AP*(math.floor((ZP-z)/PP)+1))
def giardino(x,z):
    """altezza del giardino a est: terrazza alta dietro il muro bianco, poi scarpata verso le strade"""
    h=5.0
    h=min(h,terr(XG,z)+.45+(XG-x)*.62); h=min(h,terr(x,ZG1)+.45+(z-ZG1)*.55)
    if z<-452: h=min(h,YT-(-452-z)*.17+.35+max(0,x+109.4)*.7)
    return h
def costruisci(B):
    g='gradini'; rnd=B.rnd
    # --- gradini: lastre con toni diversi e labbro sporgente
    def scala(x0,x1,z0,n,y0=0,pezzo=1.35,tono=1,a=A,p=P,m=g):
        if B.lod: B.f([(x0,y0,z0),(x1,y0,z0),(x1,y0+n*a,z0-n*p),(x0,y0+n*a,z0-n*p)],m,SU,None,tono*.93); return
        for i in range(n):
            y,z=y0+i*a,z0-i*p; k=max(1,round((x1-x0)/pezzo)); xs=[x0+(x1-x0)*j/k+(rnd.uniform(-.16,.16) if 0<j<k else 0) for j in range(k+1)]
            for u,v in zip(xs,xs[1:]):
                t=tono*rnd.uniform(.93,1.05); d=rnd.uniform(-.006,.006); ya=y+a+d; zf=z+.018+d
                B.f([(u,y-.01,z),(v,y-.01,z),(v,ya-.035,z),(u,ya-.035,z)],m,(0,0,1),None,t*.82); B.f([(u,ya-.035,zf),(v,ya-.035,zf),(v,ya,zf-.006),(u,ya,zf-.006)],m,(0,.2,1),None,t*1.06); B.f([(u,ya,zf-.006),(v,ya,zf-.006),(v,ya,z-p-.004),(u,ya,z-p-.004)],m,SU,None,t)
    scala(X[2],X[3],Z0,N); scala(X[0],X[1],Z0+.05,N,pezzo=9,tono=.88); scala(X[4],X[5],Z0,N,pezzo=9,tono=.92)
    for i in range(N): B.urto(X[0],X[5],Z0-(i+1)*P-(.02 if i<N-1 else 0),Z0-i*P,-1.2,(i+1)*A)
    # cordoli inclinati lisci fra le tre rampe
    for a,b in ((X[1],X[2]),(X[3],X[4])):
        s=.24; q=[(Z0+.35,-.3),(Z0+.35,.20),(Z0+.05,A+s-.04),(ZT-.1,YT+s-.04),(ZT-.4,YT+.10),(ZT-.4,YT-.2)]; k=1 if B.lod else 8
        for x,nn in ((a,-1),(b,1)): B.f([(x,y,z) for z,y in q],g,(nn,0,0),None,1.0)
        for j in range(k): z0,z1=q[2][0]+(q[3][0]-q[2][0])*j/k,q[2][0]+(q[3][0]-q[2][0])*(j+1)/k; y0,y1=q[2][1]+(q[3][1]-q[2][1])*j/k,q[2][1]+(q[3][1]-q[2][1])*(j+1)/k; B.f([(a,y0,z0),(b,y0,z0),(b,y1,z1),(a,y1,z1)],g,SU,None,rnd.uniform(.98,1.1))
        for (z0,y0),(z1,y1) in ((q[0],q[1]),(q[1],q[2]),(q[3],q[4])): B.f([(a,y0,z0),(b,y0,z0),(b,y1,z1),(a,y1,z1)],g,(0,.4,1) if z0>-440 else (0,.8,-.6),None,1.05)
    # fioriera a sinistra col cespuglio, grande cespuglio cresciuto fra i gradini a destra
    B.scatola(-117.0,-115.55,0,2.02,-436.2,-434.7,g,.03); B.piano([(-116.9,-436.1),(-115.65,-436.1),(-115.65,-434.8),(-116.9,-434.8)],2.03,'terrapini'); B.urto(-117.0,-115.55,-436.2,-434.7,0,2.1)
    B.cespuglio((-116.3,1.98,-435.45),.75,.7,0,30); [B.cespuglio(c,r,h,q,k) for c,r,h,q,k in (((-110.3,.95,-435.0),.75,1.1,0,34),((-111.0,1.15,-435.5),.7,1.15,1,34),((-111.7,1.4,-436.0),.6,.85,0,26),((-110.3,1.45,-436.1),.65,.95,1,28),((-109.95,.7,-434.2),.5,.75,0,20),((-112.4,1.55,-436.3),.4,.5,1,14),((-110.9,.6,-434.0),.35,.4,1,12))]; B.urto(-111.6,-109.7,-436.3,-434.4,0,2.0)
    # --- pianerottolo di lastre e cordonata verso i pini
    XL=-117.75; B.piano([(XL,ZP),(X[5],ZP),(X[5],ZT),(XL,ZT)],YT,'lastre',passo=2.6); B.f([(X[0]-.0,YT,ZT),(XL,YT,ZT),(XL,YT,-447.2),(X[0],YT,-447.2)],'lastre',SU); B.urto(X[0],X[5],ZP,ZT,-1.2,YT)
    for z in (ZP+.02,): B.scatola(-114.3,-109.7,YT-.02,YT+.012,z,z+.3,g,.005)
    PX=(-114.3,-109.7)
    for i in range(NP):
        z,y=ZP-i*PP,YT-(i+1)*AP; B.urto(PX[0]-.3,PX[1]+.3,z-PP,z,-1,y)
        if not B.lod: B.f([(PX[0],y,z),(PX[1],y,z),(PX[1],y+AP,z),(PX[0],y+AP,z)],g,(0,0,-1),None,.85); B.f([(PX[0],y,z),(PX[1],y,z),(PX[1],y,z-PP+.3),(PX[0],y,z-PP+.3)],'lastre',SU); B.f([(PX[0],y,z-PP+.3),(PX[1],y,z-PP+.3),(PX[1],y,z-PP),(PX[0],y,z-PP)],g,SU,None,1.05)
    if B.lod: B.f([(PX[0],YT,ZP),(PX[1],YT,ZP),(PX[1],1.86,-463.6),(PX[0],1.86,-463.6)],'lastre',SU)
    # sponda ovest del pianerottolo oltre le case: muro e ringhiera verde
    muretto(B,(-118.0,ZP-.15),(-118.0,-446.6),lambda x,z:terr(x,z)-.4,YT+.22,.25,'calce',2.5); muretto(B,(PX[0]-.3,ZP-.15),(-118.0,ZP-.15),lambda x,z:terr(x,z)-.4,YT+.22,.25,'calce',2.5)
    B.urto(-118.1,-117.7,ZP-.2,-446.5,-1,YT+1.2); B.urto(-118.1,PX[0]-.25,ZP-.2,ZP+.15,-1,YT+1.2); B.urto(PX[1]+.25,X[5],ZP-.2,ZP+.15,-1,YT+1.2)
    ver=lambda a,b,h=.95:ringhiera_salita(B,a,b,h,'verdeferro',.16,.009,8,.022)
    ver((-117.9,YT+.2,ZP-.05),(-117.9,YT+.2,-446.9)); ver((-117.9,YT+.2,ZP-.02),(PX[0]-.3,YT+.2,ZP-.02)); 
    muretto(B,(X[5],ZP-.15),(PX[1]+.3,ZP-.15),1.2,YT+.22,.25,'calce',2.5); ver((PX[1]+.3,YT+.2,ZP-.02),(X[5],YT+.2,ZP-.02))
    # vasche con siepe ai lati in cima, come nella foto
    for x0,x1 in ((-117.3,-115.4),(-110.9,-108.3)): B.scatola(x0,x1,YT,YT+.42,ZP+.35,ZP+1.25,g,.03); B.siepe((x0+.1,ZP+.8),(x1-.1,ZP+.8),.62,.55,YT+.36,1,7); B.urto(x0,x1,ZP+.35,ZP+1.25,YT-1,YT+.9)
    # --- muro bianco a destra con copertina e ringhiera chiara
    top=lambda x,z:5.25+(-436-z)*.03 if z<-434 else 5.19
    muretto(B,(X[5],-433.35),(X[5],-452.3),-.6,top,.30,'calce',2.4); B.urto(X[5]-.02,X[5]+.32,-452.3,-433.35,-1,6.4)   # faccia bianca verso la scala (ovest)
    for i in range(8 if not B.lod else 1): k=8 if not B.lod else 1; z0,z1=-433.35-18.95*i/k,-433.35-18.95*(i+1)/k; T=lambda x,y,z,a=top(0,z0),b=top(0,z1),z0=z0,z1=z1:V((x,y+a+(b-a)*(z-z0)/(z1-z0),z)); B.scatola(X[5]-.05,X[5]+.35,0,.07,z1,z0,g,.012,T)
    k=4; ZR=(-434.6,-452.2)
    for i in range(k): z0,z1=ZR[0]+(ZR[1]-ZR[0])*i/k,ZR[0]+(ZR[1]-ZR[0])*(i+1)/k; ringhiera_salita(B,(X[5]+.15,top(0,z0)+.07,z0),(X[5]+.15,top(0,z1)+.07,z1),1.0,'grigioferro',.15,.009,10,.024)
    # --- giardino a est: terreno, muri di bordo, ringhiera verde
    gx=[X[5]+.3+(XG-X[5]-.3)*i/8 for i in range(9)]; gz=[ZG0+(ZG1-ZG0)*i/12 for i in range(13)]
    if B.lod: gx,gz=gx[::4],gz[::4]
    for x0,x1 in zip(gx,gx[1:]):
        for z0,z1 in zip(gz,gz[1:]):
            a,b,c,d=[(x,giardino(x,z),z) for x,z in ((x0,z0),(x1,z0),(x1,z1),(x0,z1))]; t=rnd.uniform(.92,1.06); B.f([a,b,c],'terrapini',SU,None,t); B.f([a,c,d],'terrapini',SU,None,t)
    zs=[-452.3+(ZG1+452.3)*i/(6 if not B.lod else 2) for i in range(7 if not B.lod else 3)]   # striscia fra la cordonata e il giardino, oltre la fine del muro bianco
    for z0,z1 in zip(zs,zs[1:]): xa,xb=PX[1]+.2,X[5]+.32; B.f([(xa,giardino(xa,z0)-.05,z0),(xb,giardino(xb,z0),z0),(xb,giardino(xb,z1),z1)],'terrapini',SU); B.f([(xa,giardino(xa,z0)-.05,z0),(xb,giardino(xb,z1),z1),(xa,giardino(xa,z1)-.05,z1)],'terrapini',SU)
    muretto(B,(XG,ZG0),(X[5]+.3,ZG0),lambda x,z:terr(x,z)-.4,lambda x,z:giardino(x,z)+.2,.25,'calce',2.5)          # dietro le case, a sud
    muretto(B,(XG+.2,ZG1-.2),(XG+.2,ZG0),lambda x,z:terr(x,z)-.4,lambda x,z:terr(x,z)+.62,.25,g,4); muretto(B,(PX[1]+.05,ZG1-.2),(XG+.2,ZG1-.2),lambda x,z:terr(x,z)-.4,lambda x,z:terr(x,z)+.62,.25,g,4) if 0 else None
    muretto(B,(XG+.2,ZG1-.2),(PX[1]+.02,ZG1-.2),lambda x,z:terr(x,z)-.4,lambda x,z:terr(x,z)+.62,.25,g,4) if 0 else muretto(B,(PX[1]+.02,ZG1+.05),(XG+.2,ZG1+.05),lambda x,z:terr(x,z)-.4,lambda x,z:terr(x,z)+.62,.25,g,4)
    bordo=lambda z:max(yp(z),yp(z+.6))+.30
    muretto(B,(PX[1]+.02,-452.3),(PX[1]+.02,ZG1),.6,lambda x,z:YT-(-452-z)*.17+.42,.25,g,2.2); 
    B.urto(PX[1]+.02,XG+.2,ZG1-.2,ZG0,-1,6.0)
    for a,b in (((XG+.08,ZG0),(XG+.08,ZG1)),((XG+.08,ZG1-.08),(PX[1]+.15,ZG1-.08))):
        for i in range(4): p,q=[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for t in (i/4,(i+1)/4)]; ver((p[0],terr(*p)+.62,p[1]),(q[0],terr(*q)+.62,q[1]),.8)
    # --- aiuola a ovest coi pini
    Q=[(-114.35,ZP-.15),(-114.35,-463.2),(-118.2,-462.2),(-121.2,-460.0),(-123.9,-457.0),(-124.4,-453.2),(-122.5,-451.8),(-118.2,ZP-.15)]; cz=(-118.8,-456.3); al=lambda x,z:terr(x,z)+.42
    m=[((x+cz[0])/2,(z+cz[1])/2) for x,z in Q]
    for i in range(8):
        j=(i+1)%8; e=lambda p:(p[0],al(*p),p[1]); f=lambda p:(p[0],terr(*p)+.95,p[1]); t=rnd.uniform(.94,1.04); B.f([e(Q[i]),e(Q[j]),f(m[j]),f(m[i])],'terrapini',SU,None,t); B.f([f(m[i]),f(m[j]),(cz[0],terr(*cz)+1.2,cz[1])],'terrapini',SU,None,t)
        if i<7: muretto(B,Q[j],Q[i],lambda x,z:terr(x,z)-.3,(lambda x,z:max(terr(x,z)+.55,YT-(ZP-z)*.155+.22)) if i==0 else (lambda x,z:terr(x,z)+.55),.25,g,2.2)
        if i in(1,2,3,4,5): ver((Q[i][0],terr(*Q[i])+.55,Q[i][1]),(Q[j][0],terr(*Q[j])+.55,Q[j][1]),.8)
    for x0,x1,z0,z1 in ((-118.2,-114.3,-462.8,ZP-.2),(-121.3,-118.2,-460.6,-451.2),(-124.1,-121.3,-457.6,-452.4)): B.urto(x0,x1,z0,z1,-1,4.2)
    # lampione moderno sul giardino e cestino
    for x,z,y in ((-107.0,-441.5,5.0),(-115.6,-449.4,YT)):
        B.tubo((x,y-.3,z),(x,y+4.3,z),.05,'grigioferro',8); B.scatola(x-.55,x+.12,y+4.25,y+4.36,z-.13,z+.13,'grigioferro',.03); B.scatola(x-.5,x-.1,y+4.235,y+4.25,z-.1,z+.1,'luce'); B.luci.append([x-.3,round(y+4.1,2),z])
    B.urto(-115.7,-115.5,-449.5,-449.3,YT-1,YT+4)
produci('scalinata',costruisci,ORI,0,[[-116,-447.5],[-118,-447.5],[-118,-457.6],[-116.6,-457.6],[-116.6,-450.6],[-108,-453.2],[-102,-455.5],[-100.5,-461],[-96.5,-461],[-96.5,-457.5],[-99.5,-456.5],[-99.6,-453],[-104,-450],[-106,-441.5],[-93,-441.5],[-93,-435],[-109,-434.5],[-109.5,-449]],None,4.,extra=dict(quota=QUOTA,fronte=0,alberi=[['pino_domestico',-119.2,-456.6,1.25],['pino_domestico',-104.2,-446.0,1.3],['pino_domestico',-101.5,-457.5,1.2],['cipresso',-97.5,-444.5,.9]],nota='y=0 = strada ai piedi (z -431.6); si sale verso nord fino a 3,85 m; gradini, pianerottolo e cordonata sono scatole d\'urto basse su cui si cammina; alberi = pini consigliati, come nella foto'))
