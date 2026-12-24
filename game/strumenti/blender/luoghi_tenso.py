# Centro sportivo: tensostruttura (cupola di telo beige su muretti di blocchi, piazzale con cancello color ruggine) e campetto sintetico recintato con pali e rete verdi, gradinata verde, scuola bianca a ovest.
# Coordinate locali: origine (130,30) del mondo, +x est, +z sud, girate di 2,7 gradi come gli edifici veri; y=0 = quota 17.60 (il terreno scende verso sud).
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from luoghi_base import *
QUOTA=17.60; ORI=(130,30); ROT=.0475; C,S=math.cos(ROT),math.sin(ROT)
MAT.update({'telone':('telone',4,(1,1,1),.6,0),'blocchi':('blocchi',2,(1,1,1),.95,0),'calce':('calce',4,(1,1,1),.9,0),'retegriglia':('retegriglia',.5,(1,1,1),.5,.4),'retealta':('retealta',1,(1,1,1),.8,0),'ruggine':(None,1,(.17,.06,.028),.75,.1),'lamiera':(None,1,(.30,.31,.31),.5,.35),'grigioferro':(None,1,(.42,.43,.43),.5,.5),'paloverde':(None,1,(.015,.09,.05),.5,.2),'erbafinta':('erbafinta',1.5,(1,1,1),.95,0),'riga':(None,1,(.80,.80,.76),.9,0),'verdechiaro':(None,1,(.16,.36,.20),.7,.1),'telaiob':(None,1,(.16,.19,.17),.6,.1)})
W=lambda x,z:(ORI[0]+x*C+z*S,ORI[1]-x*S+z*C); L=lambda X,Z:((X-ORI[0])*C-(Z-ORI[1])*S,(X-ORI[0])*S+(Z-ORI[1])*C); terr=lambda x,z:terra_vera(*W(x,z))-QUOTA
def recinto(B,a,b,hm,hg,sp=.3,m='calce',montante=2.4):
    """muretto con sopra griglia zincata e montanti"""
    muretto(B,a,b,lambda x,z:terr(x,z)-.4,lambda x,z:terr(x,z)+hm,sp,m,3,.62); n=max(1,round(math.dist(a,b)/montante)); d=V((b[0]-a[0],0,b[1]-a[1])).normalized(); w=d.cross(SU)*(-sp/2); A=(a[0]+w.x,a[1]+w.z); Z=(b[0]+w.x,b[1]+w.z)
    telo(B,A,Z,lambda x,z:terr(x,z)+hm+.05,lambda x,z:terr(x,z)+hm+hg,'retegriglia',.5,montante)
    for i in range(n+1 if not B.lod else 0): x,z=A[0]+(Z[0]-A[0])*i/n,A[1]+(Z[1]-A[1])*i/n; y=terr(x,z); B.scatola(x-.03,x+.03,y+hm-.05,y+hm+hg+.03,z-.03,z+.03,'grigioferro')
    y0,y1=min(terr(*a),terr(*b)),max(terr(*a),terr(*b)); B.urto(min(a[0],b[0],Z[0]),max(a[0],b[0],A[0])+.02,min(a[1],b[1],Z[1]),max(a[1],b[1],A[1])+.02,y0-1,y1+hm+hg)
def costruisci(B):
    rnd=B.rnd; B.semplice=True
    # ===== cupola: 37 x 19,5 m, gronda a 2,8 m, colmo a 8,9 m
    x0,x1,z0,z1=-21.1,15.3,28.9,48.4; g=terr(-3,z0+4); EV,HC=2.75,6.15; cx,cz,ax,az=(x0+x1)/2,(z0+z1)/2,(x1-x0)/2,(z1-z0)/2; TE=8.2; bx,bz=ax-1.2,az-1.0   # il telo nasce arretrato rispetto alla gronda
    nu,nv=(10,6) if B.lod else (30,18)
    # x: fitte in testa (dove curva), rade in mezzo
    U=[]; k=nu//3
    for i in range(k+1): a=pi/2*i/k; U.append(-bx+TE*(1-math.cos(a)))
    U+=[-(bx-TE)+2*(bx-TE)*i/(nu-2*k) for i in range(1,nu-2*k)]; U+=[-u for u in U[:k+1][::-1]]
    Vv=[-math.cos(pi*j/nv) for j in range(nv+1)]
    def punto(u,v):
        e=max(0,(abs(u)-(bx-TE))/TE); f=max(0,1-e**2.2)**.5; r=1-.24*e**3; y=.35+(HC-.35)*max(0,1-abs(v)**2.3)**.5*f; return V((cx+u,g+EV+y,cz+v*bz*r))
    G=[[punto(u,v) for v in Vv] for u in U]; arco=[0]
    for j in range(nv): arco.append(arco[-1]+(punto(0,Vv[j+1])-punto(0,Vv[j])).length)
    for i in range(len(U)-1):
        for j in range(nv):
            P=[G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]]; c=sum(P,V((0,0,0)))/4; n=c-V((max(cx-bx+TE,min(cx+bx-TE,c.x)),g+EV-3,cz)); te=i<k or i>=len(U)-1-k; w=lambda q,uu:((q.z-cz)/4*1.6,uu/4*1.7); B.f(P,'telone',n,[w(P[0],U[i]),w(P[1],U[i+1]),w(P[2],U[i+1]),w(P[3],U[i])] if te else [(U[i]/4,arco[j]/4),(U[i+1]/4,arco[j]/4),(U[i+1]/4,arco[j+1]/4),(U[i]/4,arco[j+1]/4)])
    # falda bianca di gronda tirata in fuori, con tubo rosso sotto
    bo=[(u,-1) for u in range(0)]; K=[(cx-ax,cz-az*.84),(cx-ax+3.5,cz-az),(cx+ax-3.5,cz-az),(cx+ax,cz-az*.84),(cx+ax,cz+az*.84),(cx+ax-3.5,cz+az),(cx-ax+3.5,cz+az),(cx-ax,cz+az*.84)]
    for a,b in zip(K,K[1:]+K[:1]):
        k=1 if B.lod else max(1,round(math.dist(a,b)/3)); q=lambda p,f,y:V((cx+(p[0]-cx)*f,g+y,cz+(p[1]-cz)*f)) if 0 else V((p[0]+(1 if p[0]>cx else -1)*f,g+y,p[1]+(1 if p[1]>cz else -1)*f))
        for i in range(k):
            p=[a[t]+(b[t]-a[t])*i/k for t in(0,1)]; r=[a[t]+(b[t]-a[t])*(i+1)/k for t in(0,1)]; o=V(((p[0]+r[0])/2-cx,0,((p[1]+r[1])/2-cz)*2)); B.f([q(p,.55,EV-.22),q(r,.55,EV-.22),q(r,-1.6,EV+.45),q(p,-1.6,EV+.45)],'riga',SU+o*.02,None,.95); B.f([q(p,.55,EV-.24),q(r,.55,EV-.24),q(r,-.3,EV-.10),q(p,-.3,EV-.10)],'riga',(0,-1,0),None,.6)
        A_,Z_=q(a,.5,EV-.27),q(b,.5,EV-.27); B.tubo(A_,Z_,.045,'ruggine',5)
    muri=[(x0+.5,z1-.5),(x1-.5,z1-.5),(x1-.5,z0+.5),(x0+.5,z0+.5)]
    for a,b in zip(muri,muri[1:]+muri[:1]):
        P=Parete(B,a,b,g); est=a[0]==b[0] and a[0]>cx; P.muro([(0,-1.2),(P.L,-1.2),(P.L,EV),(0,EV)],'blocchi')
        if est: # porte di lamiera grigia al centro, verso il cancello
            for k in range(4): u=P.L/2-2.6+k*1.3; P.box(u+.01,u+1.29,.02,2.35,0,.05,'lamiera',.01,.95+.1*(k%2)); [P.box(u+.03,u+1.27,h,h+.03,.05,.065,'lamiera',0,.7) for h in (.6,1.2,1.8)] if not B.lod else None
    B.urto(x0+.4,x1-.4,z0+.4,z1-.4,g-2,g+EV); B.urto(x0+3,x1-3,z0+2,z1-2,g+EV,g+EV+5)
    # piazzale di masselli chiari, muretto con griglia, cancello color ruggine a quattro ante (due aperte)
    xf=19.9; gz=36.4; zN,zS=25.6,50.5
    recinto(B,(xf,zN),(xf,gz-2.35),.78,1.55); recinto(B,(xf,gz+2.35),(xf,zS),.78,1.55)
    y=terr(xf,gz); r='ruggine'
    for z in (gz-2.35,gz+2.35): B.scatola(xf-.3,xf-.02,y-.3,y+2.55,z-.14,z+.14,r,.012); B.tornio((xf-.16,y+2.55,z),[(.17,0),(.13,.08),(0,.26)],r,4); B.urto(xf-.3,xf,z-.14,z+.14,y-1,y+2.7)
    for k in range(4):
        a=[86,0,0,-0.0001][k] if k!=3 else 0; w_=1.10; o=V((xf-.16,y,gz-2.2+k*w_)); ang=math.radians([84,0,0,0][k]); d=V((-math.sin(ang),0,math.cos(ang))); n=d.cross(SU); T=lambda u,v,w,o=o,d=d,n=n:o+d*u+SU*v+n*w
        for u in (0.02,w_-.06): B.scatola(u,u+.045,.10,2.28,-.022,.022,r,0,T)
        for v in (.10,1.18,2.24): B.scatola(.02,w_-.02,v,v+.045,-.022,.022,r,0,T)
        if not B.lod: [B.scatola(u,u+.018,.12,2.26,-.009,.009,r,0,T) for u in [.02+(w_-.06)*i/9 for i in range(1,9)]]
        p,q=o,o+d*w_; B.urto(min(p.x,q.x)-.03,max(p.x,q.x)+.03,min(p.z,q.z),max(p.z,q.z),y-1,y+2.3)
    # ===== campetto sintetico 20,4 x 41
    a0,a1,b0,b1=-11.4,8.9,-31.6,8.6; Yt=lambda x,z:terr(0,z)+.10+.0*x
    nz=2 if B.lod else 8
    for i in range(nz):
        p,q=b0+(b1-b0)*i/nz,b0+(b1-b0)*(i+1)/nz; B.f([(a0,Yt(0,p),p),(a1,Yt(0,p),p),(a1,Yt(0,q),q),(a0,Yt(0,q),q)],'erbafinta',SU,None,1.0)
    def riga(p,q,s=.05):
        d=V((q[0]-p[0],0,q[1]-p[1])).normalized(); w=d.cross(SU)*s; B.f([(p[0]+w.x,Yt(0,p[1]+w.z)+.012,p[1]+w.z),(q[0]+w.x,Yt(0,q[1]+w.z)+.012,q[1]+w.z),(q[0]-w.x,Yt(0,q[1]-w.z)+.012,q[1]-w.z),(p[0]-w.x,Yt(0,p[1]-w.z)+.012,p[1]-w.z)],'riga',SU)
    c0,c1,d0,d1=a0+1.1,a1-1.1,b0+1.1,b1-1.1; mx,mz=(c0+c1)/2,(d0+d1)/2
    for p,q in (((c0,d0),(c1,d0)),((c0,d1),(c1,d1)),((c0,d0),(c0,mz)),((c0,mz),(c0,d1)),((c1,d0),(c1,mz)),((c1,mz),(c1,d1)),((c0,mz),(c1,mz))): riga(p,q)
    if not B.lod:
        ar=lambda cx_,cz_,R,t0,t1,n:[(cx_+R*math.cos(t0+(t1-t0)*i/n),cz_+R*math.sin(t0+(t1-t0)*i/n)) for i in range(n+1)]
        for Q in (ar(mx,mz,3,0,2*pi,24),ar(mx,d0,6,0,pi,18),ar(mx,d1,6,pi,2*pi,18)): [riga(p,q) for p,q in zip(Q,Q[1:])]
        for zp,sg in ((d0,-1),(d1,1)):  # porte da calcetto
            y=Yt(0,zp); [B.tubo((mx+s*1.5,y,zp),(mx+s*1.5,y+2.05,zp),.045,'riga',6) for s in (-1,1)]; B.tubo((mx-1.5,y+2.02,zp),(mx+1.5,y+2.02,zp),.045,'riga',6); [B.tubo((mx+s*1.5,y+2.02,zp),(mx+s*1.5,y,zp+sg*.9),.025,'riga',4) for s in (-1,1)]
            B.f([(mx-1.5,y+2.0,zp),(mx+1.5,y+2.0,zp),(mx+1.5,y,zp+sg*.9),(mx-1.5,y,zp+sg*.9)],'retealta',SU,[(0,0),(3,0),(3,2.2),(0,2.2)]); [B.urto(mx+s*1.5-.05,mx+s*1.5+.05,zp-.05,zp+.05,y,y+2.1) for s in (-1,1)]
    # muretto e griglia sulla strada (nord), varco pedonale a est; pali verdi alti con la rete
    recinto(B,(a1+.6,b0-.75),(a0-3.4,b0-.75),.55,1.75); 
    for (p,q,hh) in (((a0-.3,b0-.4),(a1+.3,b0-.4),8.6),((a0-.3,b1+.3),(a1+.3,b1+.3),6.6),((a0-.3,b0-.4),(a0-.3,b1+.3),4.6),((a1+.3,b0-.4),(a1+.3,b1+.3),4.6)):
        telo(B,p,q,lambda x,z:terr(x,z)+.05,lambda x,z,hh=hh:terr(x,z)+hh,'retealta',1,10); n=max(2,round(math.dist(p,q)/10.4))
        for i in range(n+1):
            x,z=p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n; y=terr(x,z); hp=hh+.3 if p[1]!=q[1] else 10.4 if i in(0,n) and p[1]<0 else hh+.3
            if p[1]!=q[1] and i in(0,n): continue
            B.tornio((x,y,z),[(.13,-.3),(.12,.05),(.07,hp)],'paloverde',8); B.urto(x-.14,x+.14,z-.14,z+.14,y-1,y+hp)
            if hp>9: B.scatola(x-.5,x+.5,y+hp-.25,y+hp-.05,z-.12,z+.12,'grigioferro',.03); B.scatola(x-.45,x+.45,y+hp-.27,y+hp-.25,z-.1,z+.1,'luce'); B.luci.append([round(x,1),round(y+hp-.4,1),round(z,1)])
    y0,y1=terr(0,b1),terr(0,b0); B.urto(a0-.4,a0-.2,b0-.4,b1+.3,y0-1,y1+4.6); B.urto(a0-.3,a1+.3,b1+.2,b1+.4,y0-1,y0+6); B.urto(a1+.2,a1+.4,b0-.4,-14.0,y0-1,y1+4.6); B.urto(a1+.2,a1+.4,-12.4,b1+.3,y0-1,y1+4.6); B.urto(a0-.3,a1+.3,b0-.5,b0-.3,y0,y1+8)
    B.siepe((a0-1.2,b0+.4),(a0-1.2,b0+14),1.2,1.7,terr(a0,b0+9)-.35,0,2.2) if not B.lod else B.siepe((a0-1.2,b0+.4),(a0-1.2,b0+14),1.2,1.7,terr(a0,b0+9)-.35,0)
    # gradinata verde a est: 5 file, verso il campo
    s0,s1,t0,t1=12.6,19.2,-24.6,-3.0; gg=terr(16,-14); 
    for i in range(5):
        x=s0+.5+i*1.15; h=gg+.45+i*.42; B.scatola(x,x+.62,h,h+.05,t0,t1,'verdechiaro'); B.scatola(x+.62,x+1.15,h-.02,h+.02,t0,t1,'verdechiaro',0,None,.75); B.f([(x,h,t0),(x,h,t1),(x,h-.40,t1),(x,h-.40,t0)],'verdechiaro',(-1,0,0),None,.6); B.urto(x,s1,t0,t1,gg-1,h+.05)
    for z in (t0,t1): B.f([(s0+.5,gg-.4,z),(s1,gg-.4,z),(s1,gg+2.1,z),(s0+.5,gg+.4,z)],'verdechiaro',(0,0,-1 if z==t0 else 1),None,.7); ringhiera_salita(B,(s0+.6,gg+.5,z),(s1-.1,gg+2.2,z),1.0,'paloverde',.5,.012,4)
    B.f([(s1,gg-.5,t0),(s1,gg-.5,t1),(s1,gg+2.2,t1),(s1,gg+2.2,t0)],'verdechiaro',(1,0,0),None,.7); [ringhiera_salita(B,(s1-.06,gg+2.15,t0+(t1-t0)*i/3),(s1-.06,gg+2.15,t0+(t1-t0)*(i+1)/3),1.0,'paloverde',.5,.012,5) for i in range(3)]; B.urto(s1-.1,s1,t0,t1,gg-1,gg+3.2)
    # ===== scuola bianca: volume alto a sbalzo su pilastri verso la strada, ala bassa con finestre a sud
    q=L(115.2,-2.4); A0,A1,D0,D1=q[0]-15.5,q[0],q[1],q[1]+15.5; g1=terr(A1,D0+3); u0,u1=g1+3.05,g1+8.6; c='calce'
    P=Parete(B,(A1,D1),(A1,D0),0); P.muro([(0,u0),(P.L,u0),(P.L,u1),(0,u1)],c,[dict(u=7.6,v=u0+1.5,w=9.5,h=1.05,prof=.35,stile='finestra',nu=8,telaio='telaiob')])
    P=Parete(B,(A1,D0),(A0,D0),0); P.muro([(0,u0),(P.L,u0),(P.L,u1),(0,u1)],c); P=Parete(B,(A0,D0),(A0,D1),0); P.muro([(0,g1-1),(P.L,g1-1),(P.L,u1),(0,u1)],c); P=Parete(B,(A0,D1),(A1,D1),0); P.muro([(0,g1-1),(P.L,g1-1),(P.L,u1),(0,u1)],c)
    B.piano([(A0,D0),(A1,D0),(A1,D1),(A0,D1)],u0,c,su=False,tono=.8); B.cornicione([(A0,D1),(A1,D1),(A1,D0),(A0,D0)],u1,[(0,-.05),(.05,-.05),(.05,.12),(-.3,.12),(-.3,-.4)],'grigioferro',True); B.piano([(A0,D0),(A1,D0),(A1,D1),(A0,D1)],u1-.3,c,tono=.7)
    P=Parete(B,(A1-2.6,D1),(A1-2.6,D0+3),0); P.muro([(0,g1-1),(P.L,g1-1),(P.L,u0),(0,u0)],c,[dict(u=u,v=g1+.9,w=2.0,h=1.6,prof=.2,stile='finestra',nu=3,telaio='telaiob') for u in (2.5,6.2,9.9)],.8); P=Parete(B,(A1-2.6,D0+3),(A0,D0+3),0); P.muro([(0,g1-1),(P.L,g1-1),(P.L,u0),(0,u0)],c,[dict(u=5,v=g1+.05,w=2.4,h=2.4,prof=.2,stile='vetrata',nu=2,telaio='telaiob')],.8)
    for x,z in ((A1-.45,D0+.45),(A1-.45,D0+5.2),(A1-.45,D0+10),(A0+7.7,D0+.45),(A0+1,D0+.45)): B.scatola(x-.24,x+.24,g1-1,u0,z-.24,z+.24,c,.03); B.urto(x-.25,x+.25,z-.25,z+.25,g1-1,u0)
    B.urto(A0,A1-2.6,D0+3,D1,g1-1,u1); B.urto(A0,A1,D0,D1,u0,u1)
    F0,F1=D1,D1+25; Xa,Xb=A0-3.5,A1-1.0; g2=terr(Xb,F0+12); h=g2+7.0; P=Parete(B,(Xb,F1),(Xb,F0),0); fi=[]
    for k in range(6):
        for v in (1.0,4.4): fi.append(dict(u=2.2+k*4.1,v=g2+v,w=2.3,h=1.5,prof=.2,stile='finestra',nu=3,telaio='telaiob'))
    P.muro([(0,g2-1.4),(P.L,g2-1.4),(P.L,h),(0,h)],c,fi)
    for a,b in (((Xb,F0),(Xa,F0)),((Xa,F0),(Xa,F1)),((Xa,F1),(Xb,F1))): P=Parete(B,a,b,0); P.muro([(0,g2-1.4),(P.L,g2-1.4),(P.L,h),(0,h)],c,[dict(u=3+k*4.2,v=g2+v,w=2.2,h=1.5,prof=.2,stile='finestra',nu=2,telaio='telaiob') for k in range(int((P.L-3)/4.2)) for v in (1.0,4.4)] if P.L>13 and b[0]!=Xa or a[0]==b[0] else [])
    B.piano([(Xa,F0),(Xb,F0),(Xb,F1),(Xa,F1)],h-.3,c,tono=.75); B.cornicione([(Xa,F1),(Xb,F1),(Xb,F0),(Xa,F0)],h,[(0,-.05),(.05,-.05),(.05,.1),(-.3,.1),(-.3,-.4)],'grigioferro',True); B.urto(Xa,Xb,F0,F1,g2-2,h)
IMP=[[94,-6],[117,-6.5],[117,4.6],[150.6,4.6],[150.6,28.6],[118.5,28.6],[118.5,41],[112,41],[112,57],[112,51],[156,49],[156,82],[107,80.5],[107,41],[94,41]]
produci('tensostruttura',costruisci,ORI,ROT,IMP,None,4.,extra=dict(quota=QUOTA,fronte=0,alberi=[['pino_domestico',151.6,54.6,.8],['leccio',150.8,72,.8]],nota='un solo file per cupola, piazzale con cancello (mondo x 153, z 66), campetto, gradinata verde e scuola bianca; l\'impronta toglie le case 2153-2160, 2348 e 2351-2356; campetto: varco a est a z locale -13'))
