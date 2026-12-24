# Stadio Conte: muro di cinta di cemento a casseforme su Via Iacovone (ovest) e verso la pineta di Via dello Sport (nord), portale con cancello aperto, tribuna con ringhiera color ruggine.
# Coordinate locali: x=0 faccia del muro sulla strada, +x verso il campo, z lungo il muro verso sud; origine davanti al portale. y=0 = quota 14.47.
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from luoghi_base import *
QUOTA=14.47; ORI=(319.7,47.0); ROT=-.0878; C,S=math.cos(ROT),math.sin(ROT)
MAT.update({'cassero':('cassero',3,(1,1,1),.93,0),'blocchi':('blocchi',2,(1,1,1),.95,0),'calce':('calce',4,(1,1,1),.9,0),'ruggine':(None,1,(.27,.088,.036),.75,.1),'lamiera':(None,1,(.17,.21,.21),.5,.35),'grigioferro':(None,1,(.30,.31,.31),.5,.5)})
W=lambda x,z:(ORI[0]+x*C+z*S,ORI[1]-x*S+z*C); L=lambda X,Z:((X-ORI[0])*C-(Z-ORI[1])*S,(X-ORI[0])*S+(Z-ORI[1])*C)
terr=lambda x,z:terra_vera(*W(x,z))-QUOTA
HM=3.05; SP=.28
def costruisci(B):
    c='cassero'; rnd=B.rnd; pie=lambda x,z:terr(x,z)-.5; cima=lambda x,z:terr(x,z)+HM+.05*math.sin(z*.31)
    def tratto(a,b,tono=1,u=True):
        muretto(B,b,a,pie,cima,SP,c,3.1,lambda i:tono*rnd.uniform(.94,1.05),None,1.12)
        n=max(1,round(math.dist(a,b)/9))
        for i in range(n):
            p,q=[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for t in (i/n,(i+1)/n)]; h=min(terr(*p),terr(*q)); m=max(terr(*p),terr(*q))
            if abs(p[0]-q[0])<.05: B.urto(p[0],p[0]+SP,p[1],q[1],h-1,m+HM)
            else: # muro di traverso: scatole corte lungo la linea
                k=max(1,round(abs(q[0]-p[0])/2.5))
                for j in range(k): r,s=[(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t) for t in (j/k,(j+1)/k)]; B.urto(min(r[0],s[0]),max(r[0],s[0]),min(r[1],s[1])-.02,max(r[1],s[1])+.25,h-1,m+HM)
    # --- muro ovest su Via Iacovone, muro nord verso la pineta
    zn=L(325.6,-23.4)[1]; tratto((0,zn),(0,-2.0),1.10); tratto((0,2.1),(0,73.5),.93)
    N=[(0,zn)]+[L(*p) for p in ((357,-21.6),(390,-18),(410,-15.8),(424,-13.6))]
    for a,b in zip(N,N[1:]): tratto(b,a,1.0)
    B.scatola(-.06,SP+.06,terr(0,73.5)-.5,terr(0,73.5)+HM+.12,73.3,73.75,c,.02)
    # --- portale: due spalle sporgenti, architrave grosso, tamponatura di blocchi, cancello di lamiera spalancato
    y0=.0; D=.95
    for z0,z1 in ((-2.0,-1.72),(1.82,2.10)): B.scatola(-D,SP,-.6,2.86,z0,z1,c,.03,None,1.02); B.urto(-D,SP,z0,z1,-1,3.2)
    B.scatola(-D-.34,SP+.12,2.84,3.32,-2.32,2.42,c,.07,None,1.06); 
    if not B.lod:
        for k in range(9): z=-2.25+k*.55; B.scatola(-D-.36,-D-.33,2.88+rnd.uniform(0,.1),3.2,z,z+rnd.uniform(.2,.5),c,.015,None,rnd.uniform(.85,1.1))
    B.scatola(.0,SP,-.6,2.86,-1.72,-.22,'blocchi',0,None,1.05); B.urto(0,SP,-1.8,-.22,-1,3.2)
    B.f([(-D,.07,-1.72),(-D,.07,1.82),(1.2,.10,1.82),(1.2,.10,-1.72)],c,SU,None,1.05); B.f([(-D,-.4,-1.72),(-D,-.4,1.82),(-D,.07,1.82),(-D,.07,-1.72)],c,(-1,0,0)); B.f([(1.2,-.4,-1.72),(1.2,-.4,1.82),(1.2,.10,1.82),(1.2,.10,-1.72)],c,(1,0,0)); B.f([(1.2,-.4,1.82),(-D,-.4,1.82),(-D,.07,1.82),(1.2,.1,1.82)],c,(0,0,1))
    for zc,sg in ((-.2,1),(1.80,-1)):   # ante aperte verso il campo
        a=math.radians(100); o=V((SP+.02,0,zc)); d=V((math.sin(a),0,sg*math.cos(a))); w=d.cross(SU); T=lambda x,y,z,o=o,d=d,w=w:o+d*x+SU*y+w*z
        B.scatola(0,1.0,.16,2.74,-.02,.02,'lamiera',0,T); B.tubo(o+SU*.05,o+SU*2.8,.035,'ruggine',6)
        if not B.lod:
            for x in (.02,.95): B.scatola(x,x+.045,.16,2.74,-.045,.045,'lamiera',.004,T,.8)
            for y in (.18,1.42,2.68): B.scatola(.02,.98,y,y+.045,-.045,.045,'lamiera',.004,T,.8)
            B.scatola(.88,.98,1.28,1.36,-.08,.08,'ruggine',.01,T)
        B.urto(min(o.x,(o+d*1.06).x),(o+d*1.06).x,min(zc,(o+d*1.06).z)-.03,max(zc,(o+d*1.06).z)+.03,-1,2.75)
    # --- tribuna: 11 gradoni da 47x75 cm che scendono verso il campo
    ZA,ZB=9.0,51.0; X0=.75; NG=11; AL,PR=.47,.75; Y1=.95; X1=X0+.9+NG*PR; by=terr(6,ZB)-.8; tz=3.0
    prof=[]                     # sezione dal campo alla strada: (x,y)
    for i in range(NG): x=X1-i*PR; prof+=[(x,Y1+(i)*AL),(x-PR,Y1+i*AL)]
    YT=Y1+NG*AL; prof+=[(X0+.9,YT),(X0,YT)]
    nz=1 if B.lod else round((ZB-ZA)/tz); zs=[ZA+(ZB-ZA)*i/nz for i in range(nz+1)]
    pp=[(X1,by)]+prof+[(X0,by)] if not B.lod else [(X1,by),(X1,Y1),(X0+.9,YT),(X0,YT),(X0,by)]
    for (xa,ya),(xb,yb) in zip(pp,pp[1:]):
        for z0,z1 in zip(zs,zs[1:]): t=rnd.uniform(.94,1.05)*(1.06 if ya==yb else .9); B.f([(xa,ya,z0),(xa,ya,z1),(xb,yb,z1),(xb,yb,z0)],c,((yb-ya),(xa-xb),0) if xb<=xa and yb>=ya else (-1,0,0),None,t)
    for z,nn in ((ZA,-1),(ZB,1)):       # fianchi a denti
        if B.lod: B.f([(x,y,z) for x,y in pp],c,(0,0,nn)); continue
        xs=[X0,X0+.9]+[X0+.9+(k+1)*PR for k in range(NG)]
        for k,(a,b) in enumerate(zip(xs,xs[1:])):
            y=YT if k==0 else YT-k*AL; B.f([(a,by,z),(b,by,z),(b,y*.45,z),(a,y*.45,z)],c,(0,0,nn),None,.86); B.f([(a,y*.45,z),(b,y*.45,z),(b,y+.0,z),(a,y+.0,z)],c,(0,0,nn),None,.98)
    for i in range(NG): B.urto(X0,X1-i*PR,ZA,ZB,by,Y1+i*AL)
    B.urto(X0,X0+.9,ZA,ZB,by,YT)
    # scalette d'accesso a mezzi gradoni, due rampe dal campo
    for zc in (17.0,42.0):
        z0,z1=zc-.75,zc+.75; fy=terr(X1+2,zc); n=max(2,math.ceil((Y1-fy)/.24)); a=(Y1-fy)/n
        for k in range(n): B.scatola(X1,X1+.32*(n-k),fy-.5 if k==0 else fy+k*a-.02,fy+(k+1)*a-(.0 if k<n-1 else .004),z0,z1,c,.01,None,1.05); B.urto(X1-.02,X1+.32*(n-k),z0,z1,by,fy+(k+1)*a)
        for i in range(NG): x=X1-i*PR; B.scatola(x-PR,x-PR+.36,Y1+i*AL-.02,Y1+(i+.5)*AL,z0,z1,c,.01,None,1.12); B.urto(x-PR,x-PR+.36,z0,z1,by,Y1+(i+.5)*AL)
        for z in (z0-.03,z1+.03): ringhiera_salita(B,(X1+.32*n,fy,z),(X1,Y1,z),1.0,'ruggine',.15,.014,9)
    # ringhiere color ruggine: dietro in alto, sui due fianchi inclinate, davanti fra le scalette
    H=1.08; r='ruggine'; ps=.17
    for k in range(6): z0,z1=ZA+(ZB-ZA)*k/6,ZA+(ZB-ZA)*(k+1)/6; ringhiera_salita(B,(X0+.08,YT,z0+.05),(X0+.08,YT,z1),H,r,.34,.02,8)
    for z in (ZA+.07,ZB-.07): ringhiera_salita(B,(X1-.1,Y1+.03,z),(X0+.95,YT+.0,z),H,r,ps,.017,10); ringhiera_salita(B,(X0+.95,YT,z),(X0+.08,YT,z),H,r,ps,.017,10)
    for z0,z1 in ((ZA+.07,16.2),(17.8,29.5),(29.5,41.2),(42.8,ZB-.07)): ringhiera_salita(B,(X1-.09,Y1,z0),(X1-.09,Y1,z1),H,r,.34,.02,8); B.urto(X1-.14,X1-.04,z0,z1,by,Y1+H)
    B.urto(X0,X0+.14,ZA,ZB,by,YT+H)
    for z in (ZA+.07,ZB-.07):
        for i in range(NG): x=X1-i*PR; B.urto(x-PR,x,z-.05,z+.05,by,Y1+i*AL+H)
    # spogliatoio bianco in fondo, panchine coperte, quattro torri faro
    f0=terr(3,62); B.scatola(.9,4.4,f0-.8,f0+2.95,57.5,67.5,'calce',.02); B.scatola(.75,4.6,f0+2.95,f0+3.12,57.35,67.65,c,.02); B.urto(.9,4.4,57.5,67.5,-3,f0+3.1)
    P=Parete(B,(4.4,67.5),(4.4,57.5),f0)
    for u in (2.2,7.6): P.box(u-.45,u+.45,.02,2.1,0,.05,'lamiera',.01)
    for u in (4.2,5.4): P.box(u-.4,u+.4,1.5,2.1,0,.04,'vetro',.01)
    for X_,Z_ in ((338.6,68),(337.4,92)):
        x,z=L(X_,Z_); y=terr(x,z); B.scatola(x-1.0,x-.95,y-.2,y+1.95,z-3,z+3,'lamiera'); B.scatola(x-1.0,x+.45,y+1.92,y+1.97,z-3,z+3,'lamiera',0,None,1.3); [B.scatola(x-1.0,x+.3,y-.2,y+1.92,q-.025,q+.025,'lamiera') for q in (z-3,z+2.98)]; B.scatola(x-.85,x-.45,y+.42,y+.47,z-2.8,z+2.8,'legno'); B.scatola(x-.7,x-.6,y-.2,y+.42,z-2.7,z+2.7,'lamiera'); B.urto(x-1.0,x+.4,z-3,z+3,-3,y+1.95)
    for X_,Z_,v in ((341.5,45,1),(337.8,103,1),(413,55,-1),(412,107,-1)):
        x,z=L(X_,Z_); y=terr(x,z); B.tornio((x,y,z),[(.34,-.3),(.32,.05),(.16,17)],'grigioferro',8); B.scatola(x-.1,x+.1,y+16.4,y+17.3,z-1.5,z+1.5,'grigioferro',.02); B.urto(x-.3,x+.3,z-.3,z+.3,-3,y+17)
        for q in (-1.15,-.4,.4,1.15): 
            for h in (16.45,16.95): B.scatola(x+v*.18-.09,x+v*.18+.09,y+h-.2,y+h+.18,z+q-.28,z+q+.28,'luce' if not B.lod else 'grigioferro') if h>16.5 or not B.lod else None
    # erbacce al piede del muro, come nella foto
    for z,q in ((2.75,1.0),(3.6,.6),(6.8,.45),(-5.5,.4),(13,.5),(-14,.4)): B.cespuglio((-.35,terr(-.35,z)-.05,z),.45*q+.12,.9*q,1,16)
P=lambda x,z:[round(v,1) for v in W(x,z)]
produci('stadio',costruisci,ORI,ROT,[[321,-27.5],[358,-25],[401,-20],[401,-14],[358,-18],[330,-20],[329,26],[336,28],[334.5,58],[329,121],[308,119],[314,48],[316,20]],None,4.,extra=dict(quota=QUOTA,fronte=0,alberi=[['pino_domestico',384.5,-26.5,1.1],['pino_domestico',378.5,-23.5,1.15],['pino_domestico',392.5,-24.5,1.05],['pino_domestico',398,-26,1.1],['pino_domestico',372,-25,1.0],['pino_domestico',404,-23,1.0],['leccio',375.5,-28.5,1.0],['pino_domestico',326,130,1.2]],nota='x locale 0 = faccia del muro su Via Iacovone, +x verso il campo; varco del cancello largo 2,1 m al centro z 0.9; lati sud ed est del campo aperti; alberi = pini consigliati (foto 108)'))
