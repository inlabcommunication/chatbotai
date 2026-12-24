# Castello Stella Caracciolo: vertici veri presi dalla foto dall'alto (coordinate mondo), portati in locale. Facciata sud = +z locale.
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from luoghi_base import *
ORI=(-212.0,-501.5); ROT=-.19
def L(x,z): dx,dz=x-ORI[0],z-ORI[1]; c,s=math.cos(ROT),math.sin(ROT); return (dx*c-dz*s,dx*s+dz*c)
im=lambda pts:[L(-250+a/10,-535+b/10) for a,b in pts]   # punti in pixel di foto/castello.jpg
NO=im([(320,143),(262,212)]); 
quad=im([(232,468),(498,512),(572,205),(300,142)])          # SO SE NE NO
corte=im([(316,370),(441,398),(471,262),(362,238)])
bast={'no':im([(254,72),(340,104),(318,190),(300,208),(240,168)]),'ne':im([(556,158),(664,164),(612,264),(566,246)]),'se':im([(472,498),(500,494),(554,500),(552,584),(530,582),(454,548)]),'so':im([(177,420),(236,420),(262,440),(234,492),(155,490)])}
def giro(p): # da visto da sopra: ordina perche' il fuori sia d x su
    a=sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))); return p if a<0 else p[::-1]
def dentro_di(p,d): # restringe un poligono (gia' in giro) verso l'interno
    r=[];n=len(p)
    for i in range(n):
        a,b,c=[V((q[0],0,q[1])) for q in (p[i-1],p[i],p[(i+1)%n])]; n1=(b-a).normalized().cross(SU); n2=(c-b).normalized().cross(SU); m=n1+n2; m=m/max(m.length_squared/2,.3); q=b-m*d; r.append((q.x,q.z))
    return r
TORO=[(0,0),(.06,.02),(.10,.07),(.11,.12),(.10,.17),(.06,.22),(0,.24)]; GRON=[(0,0),(.10,.0),(.14,.10),(.26,.16),(.30,.28),(.36,.32),(.36,.42),(0,.46)]
BECC=[(0,0),(.12,.05),(.22,.18),(.30,.34),(.30,.5),(.34,.52),(.34,.62),(0,.62)]
T5='castel'; TV=terreno_vero(); Y0=TV(*ORI); LO,MO=telaio(ORI,ROT)
ARCH=[(0,0),(.05,.0),(.07,.05),(.16,.08),(.16,.16),(0,.18)]
def costruisci(B):
    B.passo=2.4; B.semplice=True; H=8.7; S=5.3; G=-7
    q=giro(quad); C=giro(corte); 
    def scarpa(pol,h,sp,lati=None):
        b=dentro_di(pol,-sp); g=dentro_di(pol,-sp*2.4)
        for i in range(len(pol)):
            if lati and i not in lati: continue
            j=(i+1)%len(pol); W=Parete(B,pol[i],pol[j]); 
            n=1 if B.lod else max(1,round(W.L/2.6)); mx=lambda a,b,t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
            for (p0,y0),(p1,y1) in (((g,G),(b,0)),((b,0),(pol,h))):
                for k in range(n):
                    c=[mx(p0[i],p0[j],k/n),mx(p0[i],p0[j],(k+1)/n),mx(p1[i],p1[j],(k+1)/n),mx(p1[i],p1[j],k/n)]; B.f([(c[0][0],y0,c[0][1]),(c[1][0],y0,c[1][1]),(c[2][0],y1,c[2][1]),(c[3][0],y1,c[3][1])],T5,W.n+SU*.05)
    def archetti(W,h,u0=0,u1=None): # fila di archetti pensili sotto il parapetto, come sulla torre vera
        u1=u1 or W.L; W.fascia(u0,u1,h,ARCH,T5,1.0)
        if B.lod: return
        n=max(2,round((u1-u0)/.62)); p=(u1-u0)/n
        for i in range(n): u=u0+p*(i+.5); W.box(u-.10,u+.10,h-.30,h,0,.13,T5,0,.95,senza='t')
    for i in range(4):
        a,b=q[i],q[(i+1)%4]; W=Parete(B,a,b); sud=W.n.z>.8; ovest=W.n.x<-.8; n=6 if sud else 5; mar=5.0; F=[]
        for k in range(n):
            u=mar+(W.L-2*mar)*(k+.5)/n
            if sud and abs(u-porta_u(W))<2.0: continue
            F.append(dict(u=u,v=5.85,w=.95,h=1.5,prof=.5,nu=2,telaio='legno'))
            if k%2==0: F.append(dict(u=u+.8,v=2.9,w=.5,h=.7,prof=.45,nu=1,telaio='ferro'))
        if sud: up=porta_u(W); F+=[dict(u=up,v=.02,w=2.9,h=4.2,arco='tondo',prof=.9,stile='porta')]; F+=[dict(u=up,v=5.75,w=1.2,h=1.7,prof=.45,nu=2,telaio='legno')]
        n2=1 if B.lod else round(W.L/3.2); r=lambda t,y,w:W.p(W.L*t,y,w)
        # scarpa leggera sotto il cordone, interrotta al portale
        for e0,e1 in (((0,up-2.3),(up+2.3,W.L)) if sud else ((0,W.L),)):
            n2=1 if B.lod else max(1,round((e1-e0)/3.2))
            for k in range(n2): r=lambda t,y,w:W.p(e0+(e1-e0)*t,y,w); t0,t1=k/n2,(k+1)/n2; B.f([r(t0,G,.55),r(t1,G,.55),r(t1,0,.18),r(t0,0,.18)],T5,W.n)
        W.muro([(0,-.2),(W.L,-.2),(W.L,H+.45),(0,H+.45)],T5,F)
        for e0,e1 in (((0,up-2.3),(up+2.3,W.L)) if sud else ((0,W.L),)): B.f([W.p(e0,-.2,.2),W.p(e1,-.2,.2),W.p(e1,.02,.0),W.p(e0,.02,.0)],T5,W.n+SU)
        W.fascia(0,W.L,S,TORO,'profilo',.95); archetti(W,H-.55)
        if sud:
            W.conci_arco(F[-2],.62,.16,T5,15); W.mostra(F[-1],.16,.06,'profilo',mens=True)
            if not B.lod:
                for s in (-1,1):
                    for k in range(6): w_=.36 if k%2 else .46; W.box(min(up+s*1.45,up+s*(1.45+w_*1.6)),max(up+s*1.45,up+s*(1.45+w_*1.6)),.02+k*.45,.44+k*.45,0,.16,T5,.04,B.rnd.uniform(.92,1.03))
            for s in (-1,1): W.lanterna(up+s*2.9,2.5,.5)
        if not B.lod: [W.mostra(f,.13,.05,'profilo') for f in F if f['w']==.95]
        B.f([W.p(0,H,-.35),W.p(W.L,H,-.35),W.p(W.L,H+.45,-.35),W.p(0,H+.45,-.35)],T5,-W.n); B.f([W.p(0,H+.45,-.35),W.p(W.L,H+.45,-.35),W.p(W.L,H+.45,0),W.p(0,H+.45,0)],T5,SU)
    # corte: muri verso l'interno con archi in basso e finestre sopra
    for i in range(4):
        b,a=C[i],C[(i+1)%4]; W=Parete(B,a,b); n=max(2,round(W.L/3.3)); F=[dict(u=W.L*(k+.5)/n,v=.02,w=2.2,h=3.3,arco='tondo',prof=1.2,stile='porta' if k%3==1 else 'buio') for k in range(n)]+[dict(u=W.L*(k+.5)/n,v=6,w=1.0,h=1.8,prof=.3,stile='buio') for k in range(n)]
        W.muro(H,T5,F); [W.mostra(f,.16,.06,'profilo',dav=False) for f in F if not f.get('arco')]; W.fascia(0,W.L,4.6,[(0,0),(.12,.04),(.14,.16),(0,.2)],'profilo'); W.fascia(0,W.L,H-.4,ARCH,'profilo')
    B.piano(C,.03,'lastre',passo=3)
    if not B.lod: # pozzo
        cx=sum(p[0] for p in C)/4; cz=sum(p[1] for p in C)/4; B.tornio((cx,0,cz),[(1.0,0),(1.0,.12),(.85,.14),(.85,.8),(.95,.84),(.95,.96),(.62,.96),(.62,.2)],'profilo',14)
        for s in (-1,1): B.scatola(cx+s*.78-.1,cx+s*.78+.1,.9,2.5,cz-.1,cz+.1,'profilo',.02)
        B.scatola(cx-1,cx+1,2.5,2.7,cz-.14,cz+.14,'profilo',.02)
    # coperture: nord ed est terrazza, ovest e sud coppi
    v=lambda s,p:min(p,key=lambda t:(t[0]*s[0]+t[1]*s[1])); NOq,NEq,SEq,SOq=[v(s,q) for s in ((1,1),(-1,1),(-1,-1),(1,-1))]; nc,ec,sc,oc=[v(s,C) for s in ((1,1),(-1,1),(-1,-1),(1,-1))]
    B.piano(giro(quad),H+.06,'lastre',[C[::-1]],passo=5)
    def due(a0,a1,b1,b0,hh,pad,on=True): # falda doppia fra gronda esterna a0-a1 e interna b0-b1
        m=lambda p,r,t=.5:(p[0]+(r[0]-p[0])*t,p[1]+(r[1]-p[1])*t); f=.3; A0,A1,B0,B1=m(a0,b0,.05),m(a1,b1,.05),m(b0,a0,-.04),m(b1,a1,-.04); c0,c1=m(a0,b0),m(a1,b1); d=math.dist(c0,c1); r0,r1=(m(c0,c1,pad[0]/d),m(c1,c0,pad[1]/d)); P=lambda p,y:V((p[0],y,p[1])); y=H+.05
        B.falda(P(A0,y),P(A1,y),P(r1,y+hh),P(r0,y+hh),onde=on); B.falda(P(B1,y),P(B0,y),P(r0,y+hh),P(r1,y+hh),onde=False); B.colmo(P(r0,y+hh+.05),P(r1,y+hh+.05))
        for (p,s,r) in ((A0,B0,r0),(B1,A1,r1)): B.falda(P(s,y),P(p,y),P(r,y+hh),P(r,y+hh),onde=False); 
        for p,r in ((A0,r0),(B0,r0),(A1,r1),(B1,r1)): B.colmo(P(p,y+.05),P(r,y+hh+.05)) if not B.lod else None
    mz=lambda a,b,t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
    # ala ovest intera, ala sud fino all'angolo est
    oN=mz(NOq,SOq,.16); iN=(oc[0]+(nc[0]-oc[0])*.95,oc[1]+(nc[1]-oc[1])*.95); w=(SOq[0]+ (sc[0]-oc[0])*0,SOq[1])
    iS=(oc[0]+(oc[0]-nc[0])*.62,oc[1]+(oc[1]-nc[1])*.62); due(oN,SOq,iS,iN,1.5,(3.6,3.6),False)
    a=mz(SOq,SEq,.33); due(a,SEq,mz(SEq,NEq,.33),oc,1.2,(.5,3.2))
    # torri quadrate agli angoli: lisce, un cordone a mezza altezza, poche finestre, archetti e parapetto pieno
    for k,p in bast.items():
        p=giro(p); h=10.25 if k in('se','no') else 9.7; n=len(p)
        for i in range(n):
            W=Parete(B,p[i],p[(i+1)%n]); m=W.p(W.L/2,0,.6); lib=not dentro((m.x,m.z),[(x,z) for x,z in giro(quad)]); F=[]
            if lib and W.L>5: F=[dict(u=W.L*(.47 if W.n.z>.3 else .55),v=5.75,w=.85,h=1.65,prof=.5,nu=2),dict(u=W.L*.5,v=3.0,w=.55,h=.6,prof=.45,nu=1,telaio='ferro'),dict(u=W.L*.44,v=8.45,w=.3,h=.42,prof=.4,stile='buio')]
            elif lib and W.L>3: F=[dict(u=W.L*.5,v=5.9,w=.6,h=.9,prof=.45,nu=1)]
            W.muro([(0,-.2),(W.L,-.2),(W.L,h),(0,h)],T5,F); 
            if F and not B.lod: W.mostra(F[0],.13,.05,'profilo')
            archetti(W,h-.95)
        g=dentro_di(p,-.9); g0=dentro_di(p,-.05)
        for i in range(n):
            j=(i+1)%n; W=Parete(B,p[i],p[j]); B.f([(g[i][0],G,g[i][1]),(g[j][0],G,g[j][1]),(g0[j][0],S,g0[j][1]),(g0[i][0],S,g0[i][1])],T5,W.n) if 0 else B.f([(g[i][0],G,g[i][1]),(g[j][0],G,g[j][1]),(g0[j][0],-.2,g0[j][1]),(g0[i][0],-.2,g0[i][1])],T5,W.n)
        B.cornicione(p,S,TORO,'profilo',True,.95); i2=dentro_di(p,.35); B.cornicione(p,h,[(0,0),(-.35,0),(-.35,-.8)],T5,True)
        c=(sum(a for a,b in i2)/n,sum(b for a,b in i2)/n)
        for i in range(n): a,b=i2[i],i2[(i+1)%n]; B.falda((a[0],h-.7,a[1]),(b[0],h-.7,b[1]),(c[0],h+.35,c[1]),(c[0],h+.35,c[1]),onde=False)
        xs=[a for a,b in p]; zs=[b for a,b in p]; B.urto(min(xs)+.6,max(xs)-.6,min(zs)+.6,max(zs)-.6,-5,h)
    # comignoli
    if not B.lod:
        for x,z in ((mz(oN,iN,.7)[0],mz(oN,SOq,.4)[1]),(mz(a,SEq,.4)[0],SEq[1]-4)): B.scatola(x-.4,x+.4,H+.5,H+2.9,z-.4,z+.4,T5,.03); B.scatola(x-.5,x+.5,H+2.9,H+3.05,z-.5,z+.5,'profilo',.03)
    W=lato_sud(B); u=porta_u(W); g=W.p(u,0,.5)
    terrapieno(B)
    # urti: quattro ali (la corte resta libera ma chiusa dal portone)
    X=lambda P,i:[p[i] for p in P]; B.urto(min(X(q,0))+1,min(X(C,0)),min(X(q,1))+1,max(X(q,1))-1,-5,H); B.urto(max(X(C,0)),max(X(q,0))-1,min(X(q,1))+1,max(X(q,1))-1,-5,H); B.urto(min(X(q,0))+1,max(X(q,0))-1,min(X(q,1))+.5,min(X(C,1)),-5,H); B.urto(min(X(q,0))+1,max(X(q,0))-1,max(X(C,1)),max(X(q,1))-1,-5,H)
    d=W.p(u,0,0); B.porte=[dict(nome='castello',p=[d.x,0,d.z],verso=round(math.atan2(W.n.x,W.n.z),3),larghezza=3)]; d=W.p(u,3,1); B.luci.append([d.x,3,d.z])
# Terrapieno davanti al castello: muraglia curva di contenimento, rampa a tornante, prato. Coordinate del mondo, quote assolute.
MURO=[(-219.4,-459.9,51.5),(-214,-459.0,51.9),(-208,-458.35,52.4),(-202,-458.0,52.9),(-197,-458.1,53.2),(-193.4,-458.8,53.4),(-190.9,-460.3,53.65),(-189.5,-462.6,53.85),(-188.8,-465.7,54.0),(-188.6,-470.2,54.15),(-188.35,-472.2,54.15)]
RAMPA=[(-221.2,-463.3),(-212,-461.75),(-205,-460.75),(-200,-460.55),(-196.6,-461.1),(-194.4,-462.3),(-193.2,-464.0),(-193.0,-466.0),(-193.9,-468.0),(-196,-469.5),(-199,-470.7),(-207,-473.1),(-212.5,-474.9),(-215.4,-477.4),(-216.1,-481),(-215.9,-483.6)]
MURO2=[(-239.5,-481.5,51.9),(-233,-476.4,52.4),(-226.5,-472.2,52.5),(-221.2,-468.6,52.2),(-219.9,-465.9,51.7)]
def linea(P,passo): # punti ogni "passo" metri lungo la linea, con la distanza percorsa
    r=[]; s=0
    for a,b in zip(P,P[1:]):
        l=math.dist(a[:2],b[:2]); n=max(1,round(l/passo))
        for i in range(n): t=i/n; r.append((tuple(x+(y-x)*t for x,y in zip(a,b)),s+l*t))
        s+=l
    return r+[(tuple(P[-1]),s)],s
def terrapieno(B):
    A0=TV(-220.5,-463.3)+.14; A1=Y0-.06; R,tot=linea(RAMPA,1.1); hr=lambda s:A0+(A1-A0)*min(1,s/(tot-2.5)); w3=lambda p:V((*[LO(p[0],p[1])[0]],p[2]-Y0,LO(p[0],p[1])[1]))
    sam=[(p[0],p[1],hr(s),1.0) for p,s in R]+[(x,z,Y0-.05,1.3) for x,z in ((-196,-478),(-200,-481.5),(-205,-483),(-210,-484),(-221,-486),(-226,-487),(-229,-486))]+[(p[0]+.6,p[1]-1.2,p[2]-.5,1.0) for p,s in linea(MURO2,3)[0]]
    def alto(x,z):
        d=min((math.hypot(x-a,z-b),h) for a,b,h,_ in sam[:len(R)])
        n=m=0
        for a,b,h,k in sam: g=k/(((x-a)**2+(z-b)**2)**1.6+.02); n+=g*h; m+=g
        v=n/m; t=min(1,max(0,(d[0]-2.4)/1.6))
        if d[0]<2.4: return d[1]-.13     # sotto la rampa il prato resta sotto le lastre
        return max(d[1]*(1-t)+v*t,TV(x,z)+.08)
    # muraglia: parete a scarpa, mossa in basso dove la roccia e' consumata, copertina di pietra tonda
    def muraglia(P,passo,mossa=1,sotto=.5):
        L,_=linea(P,99 if B.lod and len(P)<4 else (4 if B.lod else passo)); N=len(L); n=1 if B.lod else 6; col=[]; R2=random.Random(9)
        for i,(p,s) in enumerate(L):
            a=L[max(0,i-1)][0]; b=L[min(N-1,i+1)][0]; dx,dz=b[0]-a[0],b[1]-a[1]; l=math.hypot(dx,dz); nx,nz=-dz/l,dx/l; t0=TV(p[0],p[1])-sotto; riga=[]
            for j in range(n+1):
                t=(j/n)**1.35; y=t0+(p[2]-t0)*t+(R2.uniform(-.28,.42) if j==2 else 0); q_=max(0,1-(y-t0-sotto)/1.5); f=.34*(1-t)+mossa*(0 if B.lod else q_*R2.uniform(-.05,.24)+(1-t)*R2.uniform(-.03,.05)); riga.append(w3((p[0]+nx*f,p[1]+nz*f,y)))
            col.append((riga,w3((p[0],p[1],p[2])),V((LO(p[0]+nx,p[1]+nz)[0]-LO(p[0],p[1])[0],0,LO(p[0]+nx,p[1]+nz)[1]-LO(p[0],p[1])[1])),s))
        for (a,pa,na,sa),(b,pb,nb,sb) in zip(col,col[1:]):
            nn=na+nb; U=lambda s:s/3
            for j in range(n):
                q_=[a[j],b[j],b[j+1],a[j+1]]; uv=[(U(sa),a[j].y/3),(U(sb),b[j].y/3),(U(sb),b[j+1].y/3),(U(sa),a[j+1].y/3)]; B.f(q_,*(('roccia',nn,[(u_*1.25,v_*1.25) for u_,v_ in uv],1.0) if n>1 and j<2 else ('muraglia',nn,uv,1.0)))
            sp=.5; pr=[(.10,-.02),(.14,.10),(.10,.24),(-.08,.32),(-.42,.32),(-.58,.22),(-.60,-.02)]; pr=[pr[0],pr[2],pr[4],pr[6]] if B.lod else pr
            for (w0,h0),(w1,h1) in zip(pr,pr[1:]): B.f([pa+na*w0+SU*h0,pb+nb*w0+SU*h0,pb+nb*w1+SU*h1,pa+na*w1+SU*h1],'muraglia',nn*(h1-h0)+SU*(w0-w1)*2,[(U(sa),w0/3),(U(sb),w0/3),(U(sb),w1/3),(U(sa),w1/3)],.93)
            B.f([pa-na*.5,pb-nb*.5,pb-nb*.5-SU*3.4,pa-na*.5-SU*3.4],'muraglia',-nn,[(U(sa),0),(U(sb),0),(U(sb),-1.1),(U(sa),-1.1)])
            B.f([pa+na*.10-SU*.02,pb+nb*.10-SU*.02,pb-SU*.02,pa-SU*.02],'muraglia',(0,-1,0))
        for (r,p,n_,s) in ((col[0],col[-1]) if P[0][0]<-200 else ()): # pilastri di testa
            o=p-n_*.25; B.scatola(o.x-.42,o.x+.42,-6,p.y+.62,o.z-.42,o.z+.42,'muraglia',.05,senza='b'); B.scatola(o.x-.5,o.x+.5,p.y+.62,p.y+.78,o.z-.5,o.z+.5,'profilo',.04)
        for (r,p,n_,s),g in ((col[0],-1),(col[-1],1)): d=n_.cross(SU)*-g; B.f(r+[p+SU*.3,p-n_*.5+SU*.3,p-n_*.5-SU*3.4],'muraglia',d if g<0 else d)
    muraglia(MURO,.95); muraglia(MURO2,1.3,.6)
    # raccordo piu' scuro fra la muraglia, la casa accanto e lo spigolo della torre
    muraglia([(-188.3,-472.3,54.2),(-191,-474.1,55.0),(-194.4,-476.0,55.9)],1.3,.5)
    # superficie: prato e rampa
    pol=[(p[0],p[1]-.45) if p[0]<-196 else (p[0]-.45,p[1]-.1) for p in MURO]+[(-194.4,-476.4),(-197,-480),(-201,-484.6),(-215,-487.5),(-228,-489),(-233.5,-489.5),(-239.8,-482)]+[(p[0]+.2,p[1]-.45) for p in MURO2[1:]]+[(-220.4,-464.9)]
    bordo=[]
    if B.lod: tri=triangola(pol,[],6)
    else: tri=triangola(pol,[],2.4)
    for t in tri:
        c=(sum(p[0] for p in t)/3,sum(p[1] for p in t)/3); B.f([w3((x,z,alto(x,z)-.03)) for x,z in t],'prato',(0,1,0))
    La,_=linea(RAMPA,3 if B.lod else 1.6); lw=1.85; E=[]
    for i,(p,s) in enumerate(La):
        a=La[max(0,i-1)][0]; b=La[min(len(La)-1,i+1)][0]; dx,dz=b[0]-a[0],b[1]-a[1]; l=math.hypot(dx,dz); nx,nz=-dz/l,dx/l; h=hr(s)+.02; E.append(([w3((p[0]+nx*e,p[1]+nz*e,h)) for e in (-lw,0,lw)],V((LO(p[0]+nx,p[1]+nz)[0]-LO(p[0],p[1])[0],0,LO(p[0]+nx,p[1]+nz)[1]-LO(p[0],p[1])[1])),s))
    for (a,na,sa),(b,nb,sb) in zip(E,E[1:]):
        for j in (0,1): B.f([a[j],b[j],b[j+1],a[j+1]],'lastre',SU,[(sa/3,j*.62),(sb/3,j*.62),(sb/3,(j+1)*.62),(sa/3,(j+1)*.62)])
        for j,g in ((0,-1),(2,1)): # cordolo alto di pietra ai due lati
            if sa>tot-6: continue
            o=lambda P,n_,w,h:P+n_*g*w+SU*h; h=.42
            for (w0,h0),(w1,h1) in (((0,-.1),(0,h)),((0,h),(.28,h)),((.28,h),(.28,-.4))): B.f([o(a[j],na,w0,h0),o(b[j],nb,w0,h0),o(b[j],nb,w1,h1),o(a[j],na,w1,h1)],T5,na*g*(h1-h0)*-1+SU*(w1-w0),[(sa/3,(w0+h0)/3),(sb/3,(w0+h0)/3),(sb/3,(w1+h1)/3),(sa/3,(w1+h1)/3)])
    if B.lod: return
    # dove si cammina: tasselli lungo la rampa (y al centro, px e pz = pendenza lungo x e z locali, per chi sa usarla)
    d=(A1-A0)/(tot-2.5)
    for (p,s),(p2,s2) in zip(R,R[1:]):
        a,b=LO(p[0],p[1]),LO(p2[0],p2[1]); cx,cz=(a[0]+b[0])/2,(a[1]+b[1])/2; ux,uz=b[0]-a[0],b[1]-a[1]; l=math.hypot(ux,uz) or 1; ux/=l; uz/=l; lar=1.95; hx=abs(ux)*l/2+abs(uz)*lar+.06; hz=abs(uz)*l/2+abs(ux)*lar+.06
        if abs(ux)>.35 and abs(uz)>.35: hx=hz=1.5
        B.piani.append([cx-hx,cz-hz,cx+hx,cz+hz,round(hr((s+s2)/2)+.02-Y0,3)])
    g=LO(-215.9,-484.2); B.piani.append([g[0]-6,g[1]-3.2,g[0]+6,g[1]+1.6,-.04])
    # urti: muraglia, muro a monte, cordoli
    def catena(P,sp,y0,y1,passo=2.0):
        L,_=linea(P,passo)
        for (p,_s),(r,_t) in zip(L,L[1:]):
            a,b=LO(p[0],p[1]),LO(r[0],r[1]); B.urto(min(a[0],b[0])-sp,max(a[0],b[0])+sp,min(a[1],b[1])-sp,max(a[1],b[1])+sp,y0,y1(p,r))
    top=lambda p,r:max(p[2],r[2])-Y0+.3; catena(MURO,.22,-7,top,1.6); catena(MURO2,.22,-7,top,1.6); catena([(-188.3,-472.3,54.2),(-194.4,-476.0,55.9)],.25,-7,top,1.6)
    for g_ in (-1,1):
        pr=None
        for (e,n_,s) in E:
            if s>tot-6: break
            c=e[0 if g_<0 else 2]+n_*g_*.14
            if pr is not None: B.urto(min(pr.x,c.x)-.12,max(pr.x,c.x)+.12,min(pr.z,c.z)-.12,max(pr.z,c.z)+.12,min(pr.y,c.y)-2,max(pr.y,c.y)+.95)
            pr=c
def lato_sud(B):
    q=giro(quad)
    for i in range(4):
        W=Parete(B,q[i],q[(i+1)%4])
        if W.n.z>.8: return W
def porta_u(W): p=L(-215.8,-486); return (V((p[0],0,p[1]))-W.o).dot(W.d)
def mondo(L_): return [[round(ORI[0]+x*math.cos(ROT)+z*math.sin(ROT),2),round(ORI[1]-x*math.sin(ROT)+z*math.cos(ROT),2)] for x,z in L_]
w=lambda pts:[[round(-250+a/10,1),round(-535+b/10,1)] for a,b in pts]
# l'impronta prende anche il terrapieno: toglie i muretti e gli alberi della carta regionale dentro la muraglia
IMP=[[-240.5,-484],[-234.5,-491],[-234.5,-491.5]]+[p for p in w([(177,420),(213,420),(262,212),(240,168),(254,72),(340,104),(330,143),(556,190),(556,158),(664,164),(612,264),(572,250),(520,498),(554,500)])]+[[-194.3,-476.3],[-188.0,-473],[-185.6,-471.8],[-185.6,-460]]+[[p[0]+(.5 if p[0]>-193 else 0),p[1]+.4] for p in MURO[:7][::-1]]+[[-222.5,-464]]+[[p[0],p[1]+.5] for p in MURO2[::-1]]
if __name__=='__main__': produci('castello',costruisci,ORI,ROT,IMP,None,3.0,extra=dict(fronte=0,nota='y=0 = soglia del portone a sud; muri fino a -7 m per il pendio; terrapieno con rampa davanti'))
