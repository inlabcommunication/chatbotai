# Castello Stella Caracciolo: vertici veri presi dalla foto dall'alto (coordinate mondo), portati in locale. Facciata sud = +z locale.
import sys; sys.path.insert(0,'/home/user/chatbotai/game/strumenti/blender')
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
TORO=[(0,0),(.10,.03),(.18,.10),(.21,.19),(.18,.28),(.10,.35),(0,.38)]; GRON=[(0,0),(.10,.0),(.14,.10),(.26,.16),(.30,.28),(.36,.32),(.36,.42),(0,.46)]
BECC=[(0,0),(.12,.05),(.22,.18),(.30,.34),(.30,.5),(.34,.52),(.34,.62),(0,.62)]
T5='tufo5'
def costruisci(B):
    B.passo=2.4; B.semplice=True; H=10.2; S=3.2; G=-7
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
    # lati del quadrilatero: 0..3; riconosco il lato sud (normale +z)
    for i in range(4):
        a,b=q[i],q[(i+1)%4]; W=Parete(B,a,b); sud=W.n.z>.8; ovest=W.n.x<-.8; n=5 if not sud else 6; mar=5.0; F=[]
        for k in range(n):
            u=mar+(W.L-2*mar)*(k+.5)/n
            if sud and abs(u-porta_u(W))<2.0: continue
            F.append(dict(u=u,v=6.1,w=1.15,h=2.0,prof=.5,nu=2,dav=1,telaio='legno') if (sud or ovest) else dict(u=u,v=6.3,w=1.05,h=1.9,arco='tondo',prof=.5,nu=2,telaio='legno',dav=1))
            if k%2==0 or sud: F.append(dict(u=u,v=S+.75 if not sud else 3.9,w=.6,h=.8,prof=.45,nu=1,telaio='ferro',dav=1))
        if sud:
            up=porta_u(W); F.append(dict(u=up,v=.02,w=3.0,h=4.5,arco='tondo',prof=.9,stile='porta')); F.append(dict(u=up,v=5.9,w=1.5,h=2.6,prof=.45,nu=2,telaio='legno',dav=1))
            scarpa(q,S,.0,None) if 0 else None
            # basamento a scarpa interrotto al portale
            for e0,e1 in ((0,up-2.6),(up+2.6,W.L)):
                p0,p1=W.p(e0,0),W.p(e1,0); n2=1 if B.lod else max(1,round((e1-e0)/2.6))
                for k in range(n2):
                    r=lambda t,y,w:W.p(e0+(e1-e0)*t,y,w); t0,t1=k/n2,(k+1)/n2; B.f([r(t0,0,.55),r(t1,0,.55),r(t1,S,0),r(t0,S,0)],T5,W.n); B.f([r(t0,G,1.3),r(t1,G,1.3),r(t1,0,.55),r(t0,0,.55)],T5,W.n)
                for e in (e0,e1): B.f([W.p(e,0,0),W.p(e,0,.55),W.p(e,S,0)],T5,W.d*(1 if e==e0 and e>1 else -1) if 0 else (W.d if e==up-2.6 else -W.d))
            W.muro([(0,0),(W.L,0),(W.L,H),(0,H)],T5,F); B.quad(W.p(up-2.6,G,.55),W.p(up+2.6,G,.55),W.p(up+2.6,0,.55),W.p(up-2.6,0,.55),T5,W.n)
            for e0,e1 in ((0,up-2.6),(up+2.6,W.L)): W.fascia(e0,e1,S,TORO,'pietra',.92)
            # portale bugnato, stemma liscio, balcone
            W.conci_arco(F[-2],.75,.22,'pietra',15)
            if not B.lod:
                for s in (-1,1):
                    for k in range(7): W.box(up+s*1.9-.42 if k%2 else up+s*1.95-.52,up+s*1.9+.42 if k%2 else up+s*1.95+.52,.02+k*.43,.42+k*.43,0,.24,'pietra',.05,B.rnd.uniform(.9,1.05))
            W.balcone(up,5.85,3.2,1.0,'pietra',False); W.mostra(F[-1],.24,.10,'pietra',mens=True)
            if not B.lod: W.curva([(up-.42,8.98+.35),(up-.42,9.75),(up+.42,9.75),(up+.42,9.33),(up+.25,9.05),(up,8.93),(up-.25,9.05)],.12,0,.16,'pietra',True)
            for s in (-1,1): W.lanterna(up+s*2.9,2.6,.55)
        else:
            j=(i+1)%4; W.muro([(0,S),(W.L,S),(W.L,H),(0,H)],T5,F); b0=0
            n2=1 if B.lod else round(W.L/2.6)
            for k in range(n2): r=lambda t,y,w:W.p(W.L*t,y,w); t0,t1=k/n2,(k+1)/n2; B.f([r(t0,0,.7),r(t1,0,.7),r(t1,S,0),r(t0,S,0)],T5,W.n); B.f([r(t0,G,2),r(t1,G,2),r(t1,0,.7),r(t0,0,.7)],T5,W.n)
            W.fascia(0,W.L,S,TORO,'pietra',.92)
        [W.mostra(f,.20 if f['w']>1 else .13,.09,'pietra',mens=f['w']>1 and not f.get('arco')) for f in F if f.get('stile')!='porta' and f['v']!=5.9]
        # sommita': gronda sui lati con tetto, merli su nord ed est
        if sud or ovest: W.fascia(0,W.L,H-.42,GRON,'pietra',.95)
        else:
            W.fascia(0,W.L,H-.55,BECC,'pietra',.95); B.merli([(W.p(0,0,.3).x,W.p(0,0,.3).z),(W.p(W.L,0,.3).x,W.p(W.L,0,.3).z)],H+.9,T5,False,.95,.75,.85,.45); W.box(0,W.L,H+.05,H+.92,-.15,.30,T5); B.f([W.p(0,H+.05,-.15),W.p(W.L,H+.05,-.15),W.p(W.L,H+.92,-.15),W.p(0,H+.92,-.15)],T5,-W.n)
    # corte: muri verso l'interno con archi in basso e finestre sopra
    for i in range(4):
        b,a=C[i],C[(i+1)%4]; W=Parete(B,a,b); n=max(2,round(W.L/3.3)); F=[dict(u=W.L*(k+.5)/n,v=.02,w=2.2,h=3.3,arco='tondo',prof=1.2,stile='porta' if k%3==1 else 'buio') for k in range(n)]+[dict(u=W.L*(k+.5)/n,v=6,w=1.0,h=1.8,prof=.3,stile='buio') for k in range(n)]
        W.muro(H,T5,F); [W.mostra(f,.16,.06,'pietra',dav=False) for f in F if not f.get('arco')]; W.fascia(0,W.L,4.6,[(0,0),(.12,.04),(.14,.16),(0,.2)],'pietra'); W.fascia(0,W.L,H-.4,GRON,'pietra')
    B.piano(C,.03,'lastre',passo=3)
    if not B.lod: # pozzo
        cx=sum(p[0] for p in C)/4; cz=sum(p[1] for p in C)/4; B.tornio((cx,0,cz),[(1.0,0),(1.0,.12),(.85,.14),(.85,.8),(.95,.84),(.95,.96),(.62,.96),(.62,.2)],'pietra',14)
        for s in (-1,1): B.scatola(cx+s*.78-.1,cx+s*.78+.1,.9,2.5,cz-.1,cz+.1,'pietra',.02)
        B.scatola(cx-1,cx+1,2.5,2.7,cz-.14,cz+.14,'pietra',.02)
    # coperture: nord ed est terrazza, ovest e sud coppi
    v=lambda s,p:min(p,key=lambda t:(t[0]*s[0]+t[1]*s[1])); NOq,NEq,SEq,SOq=[v(s,q) for s in ((1,1),(-1,1),(-1,-1),(1,-1))]; nc,ec,sc,oc=[v(s,C) for s in ((1,1),(-1,1),(-1,-1),(1,-1))]
    B.piano(giro(quad),H+.06,'lastre',[C[::-1]],passo=5)
    def due(a0,a1,b1,b0,hh,pad,on=True): # falda doppia fra gronda esterna a0-a1 e interna b0-b1
        m=lambda p,r,t=.5:(p[0]+(r[0]-p[0])*t,p[1]+(r[1]-p[1])*t); f=.3; A0,A1,B0,B1=m(a0,b0,-.04),m(a1,b1,-.04),m(b0,a0,-.04),m(b1,a1,-.04); c0,c1=m(a0,b0),m(a1,b1); d=math.dist(c0,c1); r0,r1=(m(c0,c1,pad[0]/d),m(c1,c0,pad[1]/d)); P=lambda p,y:V((p[0],y,p[1])); y=H+.05
        B.falda(P(A0,y),P(A1,y),P(r1,y+hh),P(r0,y+hh),onde=on); B.falda(P(B1,y),P(B0,y),P(r0,y+hh),P(r1,y+hh),onde=False); B.colmo(P(r0,y+hh+.05),P(r1,y+hh+.05))
        for (p,s,r) in ((A0,B0,r0),(B1,A1,r1)): B.falda(P(s,y),P(p,y),P(r,y+hh),P(r,y+hh),onde=False); 
        for p,r in ((A0,r0),(B0,r0),(A1,r1),(B1,r1)): B.colmo(P(p,y+.05),P(r,y+hh+.05)) if not B.lod else None
    mz=lambda a,b,t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
    # ala ovest intera, ala sud fino all'angolo est
    oN=mz(NOq,SOq,.16); iN=(oc[0]+(nc[0]-oc[0])*.95,oc[1]+(nc[1]-oc[1])*.95); w=(SOq[0]+ (sc[0]-oc[0])*0,SOq[1])
    iS=(oc[0]+(oc[0]-nc[0])*.62,oc[1]+(oc[1]-nc[1])*.62); due(oN,SOq,iS,iN,2.1,(3.6,3.6),False)
    a=mz(SOq,SEq,.33); due(a,SEq,mz(SEq,NEq,.33),oc,1.7,(.5,3.2))
    # bastioni a punta
    for k,p in bast.items():
        p=giro(p); h=12.6 if k in('se','no') else 11.8; fuori=[]
        for i in range(len(p)):
            W=Parete(B,p[i],p[(i+1)%len(p)]); m=W.p(W.L/2,0,.6); lib=not dentro((m.x,m.z),[(x,z) for x,z in giro(quad)]) ; fuori.append(lib)
            F=[dict(u=W.L/2,v=6.8,w=.95,h=1.6,arco='tondo',prof=.45,nu=2,dav=1)] if W.L>5 and lib else []
            W.muro([(0,S),(W.L,S),(W.L,h),(0,h)],T5,F); [W.mostra(f,.18,.08,'pietra') for f in F]; 
            if lib and not B.lod: W.cantonali(h-.7,'pietra',.8,.86,.045,'ab',S+.5) if W.L>3 else None
        scarpa(p,S,.75); B.cornicione(p,S,TORO,'pietra',True,.92); B.cornicione(p,h-.62,BECC,'pietra',True,.95)
        e=dentro_di(p,-.32); B.cornicione(e,h,[(0,0),(0,.95),(-.45,.95),(-.45,0)],T5,True); B.merli(e,h+.95,T5,True,.9,.65,.85,.45)
        i2=dentro_di(p,.15); c=(sum(a for a,b in i2)/len(i2),sum(b for a,b in i2)/len(i2)); n=len(i2)
        for i in range(n): a,b=i2[i],i2[(i+1)%n]; B.falda((a[0],h+.25,a[1]),(b[0],h+.25,b[1]),(c[0],h+1.9,c[1]),(c[0],h+1.9,c[1]),onde=False); B.colmo((a[0],h+.3,a[1]),(c[0],h+1.95,c[1])) if not B.lod else None
        if k=='se' and not B.lod: B.tubo((c[0],h+1.8,c[1]),(c[0],h+6,c[1]),.045,'ferro',6); [B.quad((c[0],h+4.6+0,c[1]),(c[0]+x1,h+4.5,c[1]+.15),(c[0]+x1,h+5.7,c[1]+.15),(c[0],h+5.85,c[1]),m,(0,0,1)) for x1,m in ((1.8,'stoffa'),)]
        xs=[a for a,b in p]; zs=[b for a,b in p]; B.urto(min(xs)+.6,max(xs)-.6,min(zs)+.6,max(zs)-.6,-5,h)
    # comignoli
    if not B.lod:
        for x,z in ((mz(oN,iN,.7)[0],mz(oN,SOq,.4)[1]),(mz(a,SEq,.4)[0],SEq[1]-4)): B.scatola(x-.4,x+.4,H+.5,H+2.9,z-.4,z+.4,T5,.03); B.scatola(x-.5,x+.5,H+2.9,H+3.05,z-.5,z+.5,'pietra',.03)
    W=lato_sud(B); u=porta_u(W); g=W.p(u,0,.5)
    B.scatola(g.x-2.7,g.x+2.7,-1.5,.0,g.z-.6,g.z+3.2,'lastre',.03)
    # urti: quattro ali (la corte resta libera ma chiusa dal portone)
    X=lambda P,i:[p[i] for p in P]; B.urto(min(X(q,0))+1,min(X(C,0)),min(X(q,1))+1,max(X(q,1))-1,-5,H); B.urto(max(X(C,0)),max(X(q,0))-1,min(X(q,1))+1,max(X(q,1))-1,-5,H); B.urto(min(X(q,0))+1,max(X(q,0))-1,min(X(q,1))+.5,min(X(C,1)),-5,H); B.urto(min(X(q,0))+1,max(X(q,0))-1,max(X(C,1)),max(X(q,1))-1,-5,H)
    d=W.p(u,0,0); B.porte=[dict(nome='castello',p=[d.x,0,d.z],verso=round(math.atan2(W.n.x,W.n.z),3),larghezza=3)]; d=W.p(u,3,1); B.luci.append([d.x,3,d.z])
def lato_sud(B):
    q=giro(quad)
    for i in range(4):
        W=Parete(B,q[i],q[(i+1)%4])
        if W.n.z>.8: return W
def porta_u(W): p=L(-215.8,-486); return (V((p[0],0,p[1]))-W.o).dot(W.d)
def mondo(L_): return [[round(ORI[0]+x*math.cos(ROT)+z*math.sin(ROT),2),round(ORI[1]-x*math.sin(ROT)+z*math.cos(ROT),2)] for x,z in L_]
w=lambda pts:[[round(-250+a/10,1),round(-535+b/10,1)] for a,b in pts]
IMP=w([(155,490),(177,420),(213,420),(262,212),(240,168),(254,72),(340,104),(330,143),(556,190),(556,158),(664,164),(612,264),(572,250),(520,498),(554,500),(552,584),(530,582),(454,548),(470,508),(238,470),(234,492)])
produci('castello',costruisci,ORI,ROT,IMP,None,extra=dict(fronte=0,nota='y=0 = soglia del portone a sud; muri fino a -7 m per il pendio'))
