# Masseria Sacramento (coordinate mondo; origine in 630,2254). Facciata a nord (-z).
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from luoghi_base import *
CX,CZ=630,2254; Q=.40   # quota del basamento
def rett(x0,x1,z0,z1): return [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
MARCA=[(0,0),(.07,.0),(.10,.05),(.10,.14),(.02,.19),(0,.19)]; COPER=[(0,0),(.08,.0),(.10,.02),(.10,.10),(.08,.12),(-.36,.12),(-.36,0)]
def comignolo(B,x,z,y0,y1,l=.42):
    B.scatola(x-l,x+l,y0,y1,z-l,z+l,'tufo',.02); B.scatola(x-l-.08,x+l+.08,y1,y1+.09,z-l-.08,z+l+.08,'pietra',.02)
    for a in (-1,1):
        for b in (-1,1): B.scatola(x+a*(l-.09)-.09,x+a*(l-.09)+.09,y1+.09,y1+.55,z+b*(l-.09)-.09,z+b*(l-.09)+.09,'tufo')
    B.scatola(x-l+.18,x+l-.18,y1+.09,y1+.5,z-l+.18,z+l-.18,'buio'); B.scatola(x-l-.12,x+l+.12,y1+.55,y1+.63,z-l-.12,z+l+.12,'pietra',.02)
    a=V((x,y1+1.0,z)); e=[V((x+i*(l+.06),y1+.63,z+j*(l+.06))) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for i in range(4): B.f([e[i],e[(i+1)%4],a],'cotto',(e[i]+e[(i+1)%4])/2-V((x,y1+.5,z)))
def tavolo(B,x,z,y,r=.55,sedie=4,rot=.4):
    if B.lod: B.scatola(x-r,x+r,y+.7,y+.75,z-r,z+r,'stoffa'); return
    B.tornio((x,y,z),[(.24,0),(.24,.03),(.035,.05),(.035,.70)],'ferro',8); B.tornio((x,y,z),[(r,.705),(r,.735),(0,.735)],'bianco',18); B.tornio((x,y,z),[(r,.70),(0,.70)][::-1],'bianco',10)
    for i in range(sedie):
        a=rot+2*pi*i/sedie; c,s=math.cos(a),math.sin(a); T=lambda X,Y,Z,c=c,s=s:V((x+(r+.18+Z)*c-X*s,y+Y,z+(r+.18+Z)*s+X*c))
        for u in (-.19,.19):
            for w in (-.19,.19): B.tubo(T(u,0,w),T(u*.95,.45,w*.95),.013,'ferro',4)
            B.tubo(T(u,.45,.19),T(u*.9,.88,.27),.014,'ferro',4)
        B.scatola(-.21,.21,.44,.475,-.21,.21,'legno',.012,T); 
        for h in (.60,.72,.84): B.scatola(-.2,.2,h,h+.06,.20+(h-.45)*.18,.222+(h-.45)*.18,'legno',0,T)
def ombrellone(B,x,z,y,r=1.55,h=2.35,m='stoffa'):
    B.tubo((x,y,z),(x,y+h+.35,z),.03,'legno',8); n=8
    if not B.lod: B.tornio((x,y,z),[(.27,0),(.27,.08),(.05,.10)],'pietra',12)
    for i in range(n):
        a,b=2*pi*i/n,2*pi*(i+1)/n; p=lambda t,R,H:V((x+R*math.cos(t),y+H,z+R*math.sin(t))); am=(a+b)/2; mid=p(am,r*.86,h+.02)
        B.f([p(a,r,h),mid,p(0,0,h+.55)],m,SU+p(am,1,0)-V((x,y,z))); B.f([mid,p(b,r,h),p(0,0,h+.55)],m,SU+p(am,1,0)-V((x,y,z)))
        if not B.lod: B.f([p(a,r,h),mid,mid-SU*.16,p(a,r,h-.16)],m,p(am,1,0)-V((x,y,z))); B.f([mid,p(b,r,h),p(b,r,h-.16),mid-SU*.16],m,p(am,1,0)-V((x,y,z))); B.tubo(p(a,r*.98,h-.01),p(0,0,h+.5),.01,'legno',3)
def lettino(B,x,z,y,rot=0):
    c,s=math.cos(rot),math.sin(rot); T=lambda X,Y,Z:V((x+X*c+Z*s,y+Y,z-X*s+Z*c))
    B.scatola(-.33,.33,.28,.36,-.95,.35,'bianco',.03,T); B.f([T(-.33,.36,.35),T(.33,.36,.35),T(.33,.78,.98),T(-.33,.78,.98)],'bianco',SU); B.f([T(-.33,.30,.38),T(.33,.30,.38),T(.33,.72,1.0),T(-.33,.72,1.0)],'bianco',-SU)
    if B.lod: return
    B.scatola(-.28,.28,.36,.40,-.9,.33,'stoffa',.02,T); B.f([T(-.28,.41,.33),T(.28,.41,.33),T(.28,.80,.93),T(-.28,.80,.93)],'stoffa',SU)
    for a in (-.28,.28):
        for b in (-.85,.3): B.tubo(T(a,0,b),T(a,.29,b),.02,'bianco',4)
def costruisci(B):
    B.coppi_fini=True; y=Q; H1=4.45   # ali basse
    # ---- ala ovest: tre arconi vetrati a nord, due a ovest, sala visibile dentro
    x0,x1,z0,z1=613.9,627.2,2254.6,2269.5
    N=Parete(B,(x1,z0),(x0,z0),y); arc=lambda u,st='vetrata',w=3.2,h=3.35,p=.55,**k:dict(u=u,v=.02,w=w,h=h,arco='tondo',prof=p,stile=st,telaio='ferro',vetro='vetrob',nu=3,trav=[h-w/2],**k)
    F=[arc(2.35),arc(6.65),arc(10.95)]; N.muro(H1,'tufo',F,sotto=Q)
    W=Parete(B,(x0,z0),(x0,z1),y); FW=[arc(3.2),arc(7.6),dict(u=12.2,v=1.0,w=1.1,h=1.4,prof=.3,telaio='legno',dav=1)]; W.muro(H1,'tufo',FW,sotto=Q)
    for P,L in ((N,F),(W,FW)):
        for f in L:
            if f.get('arco'): P.conci_arco(f,.34,.05,'tufo',21)
            else: P.mostra(f,.16,.05,'pietra')
    S=Parete(B,(x0,z1),(x1,z1),y); S.muro(H1,'tufo',[dict(u=3,v=1,w=1.2,h=1.4),dict(u=6.5,v=1,w=1.2,h=1.4)],sotto=Q); E=Parete(B,(x1,2259.5),(x1,z0),y); E.muro(H1,'tufo',sotto=Q)
    giro=[(x1,z0),(x0,z0),(x0,z1),(x1,z1)]; giro_p=[(x1,2259.5)]+giro
    B.cornicione(giro_p,y+3.95,MARCA,'tufo',tono=.92); B.cornicione(giro_p,y+H1,[(0,0),(0,.55)],'tufo'); B.cornicione(giro_p,y+H1+.55,COPER,'pietra',tono=.93); B.cornicione([(x1-.3,2259.5),(x1-.3,z0+.3),(x0+.3,z0+.3),(x0+.3,z1-.3),(x1,z1-.3)][::-1],y+H1,[(0,0),(0,.6)],'tufo')
    B.piano(rett(x0+.3,x1-.3,z0+.3,z1-.3),y+H1,'lastre'); 
    for k in (617,621): B.scatola(k,k+1.6,y+H1,y+H1+.35,2262,2263,'intonaco',.03)
    # sala
    if not B.lod:
        a0,a1,b0,b1=x0+.55,x1-.55,z0+.55,2264.6; B.piano(rett(a0,a1,b0,b1),y+.02,'lastre'); B.piano(rett(a0,a1,b0,b1),y+4.1,'sala',su=False)
        Parete(B,(a0,b1),(a1,b1),y).box(0,a1-a0,0,4.1,-.1,0,'sala'); 
        B.quad((a0,y,b1),(a0,y,b0),(a0,y+4.1,b0),(a0,y+4.1,b1),'intonaco',(1,0,0)) if 0 else None
        B.quad((a1,y,b1),(a1,y,b0),(a1,y+4.1,b0),(a1,y+4.1,b1),'sala',(-1,0,0))
        for i,X in enumerate((616.2,620.3,624.4)):
            for Z in (2257,2261.2): tavolo(B,X,Z,y,.72,5,.3*i)
            B.tornio((X,y+2.6,2257),[(.02,1.5),(.02,.30),(.10,.28),(.24,.05)],'ferro',10); B.tornio((X,y+2.6,2257),[(0,.0),(.10,.02),(.12,.10),(0,.18)],'luce',8); B.luci.append([X,y+2.6,2257])
        for X in (615.5,619,622.5,626): B.scatola(X-.5,X+.5,y+1.4,y+2.1,b1-.05,b1-.01,'legno',.02)
    # ---- ala est: portico aperto con un arcone, finestra
    x0,x1,z0,z1=634.5,644,2255.4,2269.4; N=Parete(B,(x1,z0),(x0,z0),y); F=[arc(7.4,'niente',w=3.1,h=3.25,p=.55),dict(u=2.6,v=1.15,w=1.35,h=1.25,prof=.25,dav=1,nu=2)]; N.muro(H1-.25,'tufo',F,sotto=Q); N.conci_arco(F[0],.34,.05,'tufo',21); N.mostra(F[1],.17,.05,'pietra')
    E=Parete(B,(x1,z1),(x1,z0),y); FE=[arc(11.9,'niente',w=2.4,h=3.0,p=.55),dict(u=2.2,v=0,w=1.2,h=2.5,stile='porta',prof=.25),dict(u=5.4,v=1.1,w=1.3,h=1.4,prof=.25,dav=1),dict(u=8.3,v=1.1,w=1.3,h=1.4,prof=.25,dav=1)]; E.muro(H1-.25,'tufo',FE,sotto=Q); E.conci_arco(FE[0],.30,.05,'tufo',17)
    for f in FE[1:]: E.mostra(f,.16,.05,'pietra')
    W=Parete(B,(x0,z0),(x0,2259.5),y); W.muro(H1-.25,'tufo',sotto=Q); S=Parete(B,(x0,z1),(x1,z1),y); S.muro(H1-.25,'tufo',[dict(u=4,v=1,w=1.2,h=1.4)],sotto=Q)
    g=[(x1,z1),(x1,z0),(x0,z0),(x0,2259.5)]; h=H1-.25; B.cornicione(g,y+h-.42,MARCA,'tufo',tono=.92); B.cornicione(g,y+h,COPER,'pietra',tono=.93); B.piano(rett(x0,x1,z0,z1),y+h+.02,'lastre'); B.ringhiera([(x1-.15,2266),(x1-.15,z0+.15),(x0+.15,z0+.15),(x0+.15,2259.4)],y+h+.12,.95)
    # interno del portico: parete di fondo con porta, soffitto, pavimento
    if not B.lod:
        P=Parete(B,(643.45,2258.9),(635.05,2258.9),y); f=[dict(u=5.7,v=0,w=1.3,h=2.5,stile='porta',prof=.2),dict(u=2.2,v=.9,w=1.4,h=1.4,prof=.2)]; P.muro(4.0,'tufo',f); P.mostra(f[0],.15,.04,'pietra'); P.mostra(f[1],.15,.04,'pietra')
        B.quad((635.05,y,2255.9),(635.05,y,2258.9),(635.05,y+4,2258.9),(635.05,y+4,2255.9),'tufo',(1,0,0)); B.quad((643.45,y,2258.9),(643.45,y,2258.2),(643.45,y+4,2258.2),(643.45,y+4,2258.9),'tufo',(-1,0,0))
        Parete(B,(635.05,2255.95),(639.3,2255.95),y).box(0,4,3.25,4,0,.02,'tufo') if 0 else None
        B.piano(rett(635.05,643.45,2255.4,2258.9),y+4.0,'intonaco',su=False); P.lanterna(4.3,1.9); P.lanterna(7.2,1.9); tavolo(B,641.3,2257.2,y,.5,4,.8); B.vaso(635.7,2258.3,y,.3,.55,0,.6,1.1); B.vaso(643.0,2256.6,y,.24,.45,2,.4,.5)
    # ---- corpo centrale con frontone a nord
    x0,x1,z0,z1=627,640,2259.5,2270; HG,HC=8.35,11.0; L=x1-x0; oc=dict(u=L/2,v=8.35,w=1.15,h=1.15,arco='cerchio',prof=.35,nu=2,trav=[.575],telaio='ferro')
    fin=[dict(u=u,v=5.15,w=.95,h=1.65,prof=.28,nu=2,dav=1) for u in (2.75,6.5,10.25)]; po=[dict(u=u,v=.01,w=1.25,h=2.55,prof=.30,stile='porta') for u in (7.6,11.0)]
    N=Parete(B,(x1,z0),(x0,z0),y); N.muro([(0,-Q),(L,-Q),(L,HG),(L/2,HC),(0,HG)],'tufo',[oc]+fin+po)
    N.mostra(oc,.24,.07,'pietra'); [N.mostra(f,.17,.05,'pietra') for f in fin]; [N.mostra(f,.20,.06,'pietra',mens=False,chiave=True) for f in po]
    S=Parete(B,(x0,z1),(x1,z1),y); fs=[dict(u=u,v=5.15,w=1.0,h=1.6,nu=2,dav=1) for u in (3,6.5,10)]; S.muro([(0,-Q),(L,-Q),(L,HG),(L/2,HC),(0,HG)],'tufo',fs+[dict(u=9.5,v=0,w=1.4,h=2.5,stile='porta')]); [S.mostra(f,.17,.05,'pietra') for f in fs]
    for a,b,us in (((x0,z0),(x0,z1),(5.2,)),((x1,z1),(x1,z0),(5.5,8.6))): P=Parete(B,a,b,y); fl=[dict(u=u,v=5.35,w=1.0,h=1.5,nu=2,dav=1) for u in us]; P.muro(HG,'tufo',fl,sotto=Q); [P.mostra(f,.17,.05,'pietra') for f in fl]
    gg=rett(x0,x1,z0,z1)[::-1]; B.cornicione(gg,y+7.30,[(0,0),(.05,0),(.08,.06),(.08,.15),(.0,.20)],'tufo',True,tono=.88)
    Tz=lambda x,z:(x,z); 
    pend=(HC-HG)/(L/2); e=.28
    for zz in ((z0-.10,z1+.10),):
        a,b=(633.5,y+HC+.06),0
        B.falda((x0-e,y+HG-e*pend+.06,zz[0]),(x0-e,y+HG-e*pend+.06,zz[1]),(633.5,y+HC+.06,zz[1]),(633.5,y+HC+.06,zz[0])); B.falda((x1+e,y+HG-e*pend+.06,zz[1]),(x1+e,y+HG-e*pend+.06,zz[0]),(633.5,y+HC+.06,zz[0]),(633.5,y+HC+.06,zz[1])); B.colmo((633.5,y+HC+.10,zz[0]),(633.5,y+HC+.10,zz[1]))
        for s,zf,nn in ((1,zz[0],(0,0,-1)),(-1,zz[1],(0,0,1))):
            for X in (x0-e,x1+e):
                yb=y+HG-e*pend+.06; B.f([(X,yb,zf),(633.5,y+HC+.06,zf),(633.5,y+HC-.13,zf),(X,yb-.17,zf)],'pietra',nn,None,.85); B.f([(X,yb-.17,zf),(633.5,y+HC-.13,zf),(633.5,y+HC-.13,zf+s*.12),(X,yb-.17,zf+s*.12)],'pietra',(0,-1,0),None,.8)
    for u in (.75,4.6,8.4,12.25): N.box(u-.09,u+.09,6.15,6.55,0,.16,'ferro',.01); N.box(u-.06,u+.06,6.13,6.16,.03,.13,'luce') if not B.lod else None; B.luci.append([round(x1-u,2),y+6.1,z0-.15])
    N.lanterna(9.3,1.9)
    comignolo(B,627.9,2261.6,y+8.4,y+10.6); comignolo(B,627.9,2264.6,y+8.4,y+10.9)
    if not B.lod:
        for X,Z in ((633.5,2262),(633.5,2265.5)): B.tornio((X,y+HC,Z),[(.10,0),(.10,.35),(.17,.36),(.05,.52),(0,.53)],'cotto',10)
    # corpi alti dietro
    for a0,a1,b0,b1,hh in ((622.3,627,2266.3,2269.5,7.1),(640,644,2266.2,2269.6,6.9)):
        for p,q in (((a1,b0),(a0,b0)),((a0,b0),(a0,b1)),((a0,b1),(a1,b1)),((a1,b1),(a1,b0))): P=Parete(B,p,q,y+4.2); P.muro(hh-4.2,'tufo',[dict(u=P.L/2,v=.6,w=.9,h=1.3,nu=2)] if P.L>4.2 else [])
        B.piano(rett(a0,a1,b0,b1),y+4.2,'tufo',su=False)  # il sotto: il corpo sporge di 20 cm dal muro, senza questo si vedeva il cielo
        g=[(a1,b0),(a0,b0),(a0,b1),(a1,b1)]; B.cornicione(g,y+hh,COPER,'pietra',True); B.piano(rett(a0,a1,b0,b1),y+hh+.04,'lastre')
    # tettoia bianca a sud
    B.scatola(626,631.6,y+2.95,y+3.15,2270,2275.2,'bianco',.03); [B.scatola(X-.12,X+.12,0,y+2.95,2274.8,2275.04,'tufo') for X in (626.3,631.3)]
    # ---- basamento, gradini larghi, vialetto
    pav=[(612.2,2250.2),(646.2,2250.2),(646.2,2272),(631.8,2272),(631.8,2275.6),(625.8,2275.6),(625.8,2272),(612.2,2272)]
    B.piano(pav,Q,'lastre',passo=2.2); B.cornicione(pav[::-1],0,[(0,0),(0,Q-.07),(.05,Q-.06),(.05,Q-.01),(.03,Q),(-.35,Q+.004)],'pietra',True)
    for i in range(4): B.scatola(627.1-.0,634.5,0,.32-i*.08,2250.2-1.25*(i+1),2250.2-1.25*i,'pietra',.02); B.piani.append([627.1,2250.2-1.25*(i+1),634.5,2250.2-1.25*i,.32-i*.08])
    for i in range(3): B.scatola(646.2+.4*i,646.6+.4*i,0,.30-.1*i,2254,2270,'pietra',.02); B.piani.append([646.2+.4*i,2254,646.6+.4*i,2270,.30-.1*i])
    B.piani+= [[612.2,2250.2,646.2,2272,Q],[625.8,2272,631.8,2275.6,Q]]
    # terreno del recinto: ghiaia, prato, lastricato della piscina
    if not B.lod or 1:
        rec=rett(584.7,673.3,2227.2,2285.8); g=[(627.4,2227.2),(633.2,2227.2),(633.4,2239.8),(664,2239.8),(664,2252.5),(647.6,2252.5),(646.2,2250.2),(609,2248.2),(607.8,2271.5),(611,2272),(588.4,2272),(592,2268.5),(594.6,2262),(596.5,2252),(601,2245),(608,2240.8),(616,2239.6),(627.2,2239.6)]
        B.piano(rec,.02,'prato',passo=6); B.piano(g,.045,'ghiaia',passo=3)
        B.piano([(646.2,2252.5),(664,2252.5),(664,2285.6),(641.5,2285.6),(641.5,2272),(646.2,2272)],.06,'lastre',[rett(646.7,661.3,2275.2,2280.4)],passo=3); 
        if not B.lod:
            bo=[(612,2239.6),(616,2239.5),(627.2,2239.5),(627.2,2227.5)]; B.cornicione(bo[::-1],0,[(.0,0),(0,.14),(.12,.14),(.12,0)],'pietra'); B.cornicione([(633.4,2227.5),(633.4,2239.6),(664,2239.6)][::-1],0,[(0,0),(0,.14),(.12,.14),(.12,0)],'pietra')
    # siepi e aiuole davanti
    for a,b,l,h,q in (((608.6,2250.3),(608.6,2266.4),1.5,1.0,0),((608.0,2249.2),(626.4,2249.2),1.3,.95,0),((635.2,2249.0),(647.5,2249.0),1.3,.95,0),((636,2251.6),(644,2251.6),.9,.6,1),((614,2252),(626,2252),1.2,.55,1)): B.siepe(a,b,l,h,.0 if a[1]<2250 or a[0]<612 else Q,q,13)
    if not B.lod:
        for x,z,r,h,q in ((611,2253.6,.8,1.1,1),(617,2252.6,.7,1,1),(622.5,2252.6,.65,.9,0),(637.5,2252.3,.7,.9,1),(648.9,2255.3,1.0,1.3,0),(642,2252.2,.6,.8,3)): B.cespuglio((x,Q if x<646 else .06,z),r,h,q,30)
        for x in (627.75,633.9): B.vaso(x,2254.2,Q,.33,.55,2,.55,.6); B.vaso(x,2258.9,Q,.26,.5,0,.4,1.3)
    # vista sotto il muro: panche e tavoli in cortile
    if not B.lod:
        for x,z in ((650.5,2258),(654.5,2260),(650.8,2263),(655,2265)): tavolo(B,x,z,.06,.6,4,x); 
        ombrellone(B,650.5,2258+.05,.06); ombrellone(B,655,2265.05,.06)
        B.urti+=[[x-.6,0,z-.6,x+.6,.8,z+.6] for x,z in ((650.5,2258),(654.5,2260),(650.8,2263),(655,2265))]
    # ---- piscina
    x0,x1,z0,z1=646.7,661.3,2275.2,2280.4; B.piano(rett(x0+.1,x1-.1,z0+.1,z1-.1),.09,'acqua',passo=2.5); B.cornicione(rett(x0,x1,z0,z1)[::-1],0,[(.42,.05),(.42,.16),(.39,.19),(.03,.19),(-.02,.16),(-.02,.03)],'pietra',True); B.urto(x0,x1,z0,z1,0,.2) # nel meta c'e' anche vasche=[{r:[16.72,21.22,31.28,26.38],y:.09,bordo:.2}]: li' si nuota (app/gioco/nuoto.js)
    if not B.lod:
        for z in (2276.2,2276.75): B.tubo((x1-.2,.05,z),(x1-.15,.95,z),.022,'bianco'); B.tubo((x1-.15,.95,z),(x1+.35,.95,z),.022,'bianco'); B.tubo((x1+.35,.95,z),(x1+.4,.1,z),.022,'bianco')
    for i in range(6): lettino(B,647.6+i*2.3,2283.0,.06,0); 
    for i in (0,2,4): ombrellone(B,648.75+i*2.3,2283.3,.06,1.4,2.25)
    # ---- fabbricato di servizio a est con pannelli solari
    x0,x1,z0,z1=665,672.8,2248.6,2269; W=Parete(B,(x0,z0),(x0,z1),0); fw=[dict(u=2+i*3.28,v=.02,w=2.3,h=2.45,arco=.35,prof=.4,stile='porta' if i in(1,4) else 'vetrata',telaio='legno',nu=3,trav=[2.1]) for i in range(6)]; W.muro(3.3,'tufo',fw)
    [W.mostra(f,.16,.04,'pietra',dav=False) for f in fw]
    for a,b in (((x1,z0),(x0,z0)),((x0,z1),(x1,z1)),((x1,z1),(x1,z0))): Parete(B,a,b,0).muro(3.3,'tufo')
    B.cornicione([(x1,z0),(x0,z0),(x0,z1),(x1,z1)],3.3,COPER,'pietra',True); B.piano(rett(x0,x1,z0,z1),3.34,'lastre')
    for i in range(5): B.scatola(x0+1.2,x1-1.2,3.7,3.74,z0+1+i*3.9,z0+4.6+i*3.9,'pannello',0,lambda x,yy,z:V((x,yy+(x-x0-3.9)*-.12,z)))
    # ---- muro di cinta con cancello
    mu=[((627.2,2227),(584.5,2227)),((584.5,2227),(584.5,2286)),((584.5,2286),(673.5,2286)),((673.5,2286),(673.5,2227)),((673.5,2227),(633.4,2227))]
    for a,b in mu:
        P=Parete(B,a,b,0); L=P.L; P.box(0,L,-.5,1.45,-.35,0,'tufo') if B.lod else [B.f([P.p(u0,v0,w),P.p(u1,v0,w),P.p(u1,v1,w),P.p(u0,v1,w)],'tufo',P.n*(1 if w==0 else -1)) for w in (0,-.35) for k in range(int(L/3)+1) for u0,u1 in [(k*L/(int(L/3)+1),(k+1)*L/(int(L/3)+1))] for v0,v1 in ((-.5,.5),(.5,1.45))]
        P.fascia(0,L,1.45,[(-.41,0),(.06,0),(.08,.05),(.0,.13),(-.35,.13),(-.43,.05),(-.41,0)],'pietra')
        x=sorted((a[0],b[0])); z=sorted((a[1],b[1])); B.urto(x[0],x[1]+(.35 if x[0]==x[1] and a[1]<b[1] else 0),z[0],z[1]+(.35 if z[0]==z[1] and a[1]<2230 else 0),0,1.6)
    for x in (627.0,633.6):
        B.scatola(x-.42,x+.42,-.5,2.55,2226.75,2227.6,'tufo',.03); B.scatola(x-.52,x+.52,2.55,2.72,2226.65,2227.7,'pietra',.04); B.tornio((x,2.72,2227.17),[(.16,0),(.10,.06),(.09,.10),(.24,.26),(.27,.40),(.20,.55),(.08,.63),(0,.64)],'pietra',14); B.urto(x-.42,x+.42,2226.75,2227.6,0,2.6); B.luci.append([x,2.3,2226.4])
        s=1 if x<630 else -1; px=x+s*.5; T=lambda X,Y,Z,px=px,s=s:V((px+s*Z,Y,2227.3+X))   # anta aperta verso l'interno
        if not B.lod:
            for h in (.12,1.0,1.75): B.scatola(.03,2.65,h,h+.05,-.02,.02,'ferro',0,T)
            for i in range(21): B.scatola(.05+i*.128,.075+i*.128,.12,1.95+.25*math.sin(i/20*pi*.5),-.012,.012,'ferro',0,T)
        else: B.scatola(.03,2.65,.1,1.9,-.01,.01,'ferro',0,T)
    B.urto(627.4,627.6,2227.3,2230,0,2); B.urto(633,633.2,2227.3,2230,0,2)
    P=Parete(B,(638.2,2226.98),(634.4,2226.98),0); P.box(0,3.8,-.3,1.95,-.3,.12,'tufo',.02); P.box(-.08,3.88,1.95,2.07,-.36,.2,'pietra',.03); B.f([P.p(.3,.75,.14),P.p(3.5,.75,.14),P.p(3.5,1.8,.14),P.p(.3,1.8,.14)],'scritta',P.n,[(0,.0),(1,0),(1,1),(0,1)])
    # ingombri e porte
    for u in ((613.9,627.2,2254.6,2269.5,0,5.4),(634.5,644,2259.0,2269.5,0,4.7),(634.5,636.0,2255.4,2259,0,4.6),(639.1,644,2255.4,2255.95,0,4.6),(627,640,2259.5,2270,0,11),(665,672.8,2248.6,2269,0,3.5),(607.9,609.3,2250.3,2266.4,0,1),(608,626.4,2248.6,2249.8,0,1),(635.2,647.5,2248.4,2249.6,0,1),(634.4,638.2,2226.8,2227.3,0,2)): B.urto(*u)
    B.porte=[dict(nome='casa',p=[632.4,Q,2259.4],verso=pi,larghezza=1.25),dict(nome='ristorante',p=[629.0,Q,2259.4],verso=pi,larghezza=1.25)]
produci('masseria',costruisci,(CX,CZ),0,rett(584.5,673.5,2227,2286),0,extra=dict(fronte=pi,salva=[2.4,.4,3.6],parcheggi=[[26,-8,0],[22.5,-8,0],[-22,-9,1.57]],spiana=[[x-0,z] for x,z in rett(583,675,2225,2288)],entrata=[.3,-27],spazi=dict(cortile=[18,4,33,19],piscina=[16.7,21.2,31.3,26.4]),nota='rotazione 0: coordinate = mondo meno pos; facciata verso -z (nord)'))
