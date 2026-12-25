# Chiesa Cristiana Evangelica: dalla foto vera 110 (tarata) e dalla pianta (case 2646-2651, che sono un solo edificio). Quote vere: strada 10,2, pavimento 11,64, gronda 17,2-17,95.
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from luoghi_chiese_base import *
NE,OV,SU_=(257.4,210.9),(-.9835,.181),(.1855,.9827); P_=lambda a,b:(NE[0]+OV[0]*a+SU_[0]*b,NE[1]+OV[1]*a+SU_[1]*b)   # a: dalla facciata verso ovest, b: dal filo nord verso sud
LU,LA=25.4,14.55; F,SO,H=11.64,16.45,17.95; ROT=round(math.atan2(-OV[0],-OV[1]),4); p3=lambda q,y:V((q[0],y,q[1])); EST=V((-OV[0],0,-OV[1])); NORD=V((-SU_[0],0,-SU_[1]))
def costruisci(B):
    R,C,G='ch_rosso','ch_rivest','ch_infissorosso'; bx=lambda a0,a1,b0,b1,y0,y1,m,sm=0,senza='':B.scatola(a0,a1,y0,y1,b0,b1,m,sm,lambda x,y,z:p3(P_(x,z),y),1,senza)
    # ---- fascia di gronda rossiccia larga, con le tacche dei giunti, e soffitto inclinato
    ang=[(0,0),(LU,0),(LU,LA),(0,LA)]; ing=lambda a,b,k:(min(max(a,k),LU-k),min(max(b,k),LA-k)); cen=P_(LU/2,LA/2)
    for i in range(4):
        (a0,b0),(a1,b1)=ang[i],ang[(i+1)%4]; L=math.dist((a0,b0),(a1,b1)); q=lambda t,k,y:p3(P_(*ing(a0+(a1-a0)*t/L,b0+(b1-b0)*t/L,k)),y); n=(q(L/2,0,0)-p3(P_(LU/2,LA/2),0)).normalized(); d=(q(L,0,0)-q(0,0,0)).normalized(); nt=round(L/2.55); X=[0]
        for k in range(1,nt): X+=[L*k/nt-.13,L*k/nt+.13]
        X.append(L)
        if B.lod: X=[0,L]
        for k in range(len(X)-1):
            t0,t1=X[k],X[k+1]; tac=k%2; y=H-(.24 if tac else 0); B.f([q(t0,.13,17.18),q(t1,.13,17.18),q(t1,0,y),q(t0,0,y)],R,n); B.f([q(t0,0,y),q(t1,0,y),q(t1,.35,y),q(t0,.35,y)],R,SU,tono=1.05); B.f([q(t0,.35,17.4),q(t1,.35,17.4),q(t1,.35,y),q(t0,.35,y)],R,-n)
            if tac: B.f([q(t0,0,y),q(t0,.35,y),q(t0,.35,H),q(t0,0,H)],R,d); B.f([q(t1,0,y),q(t1,.35,y),q(t1,.35,H),q(t1,0,H)],R,-d)
    B.piano([P_(.35,.35),P_(LU-.35,.35),P_(LU-.35,LA-.35),P_(.35,LA-.35)],17.42,'ch_guaina',passo=9)
    fa=3.23; k=.13; ni,si=.75,LA-.75
    for q,n in (([(k,k),(k,LA-k),(fa,si),(fa,ni)],0),([(k,k),(fa,ni),(LU-.6,ni),(LU-k,k)],1),([(k,LA-k),(fa,si),(LU-.6,si),(LU-k,LA-k)],2),([(LU-k,k),(LU-.6,ni),(LU-.6,si),(LU-k,LA-k)],3)):
        ys=[17.18,17.18,SO,SO] if n==0 else [17.18,SO,SO+.25,17.18]; Q=[p3(P_(*c),y) for c,y in zip(q,ys)]
        if n==0 and not B.lod:   # suddiviso, per l'ombra sotto il portico
            for i in range(5): t,s=i/5,(i+1)/5; B.f([Q[0].lerp(Q[1],t),Q[0].lerp(Q[1],s),Q[3].lerp(Q[2],s),Q[3].lerp(Q[2],t)],R,-SU)
        else: B.f(Q,R,-SU)
    if not B.lod:
        for b in (2.4,5.4,8.6,11.8): c=p3(P_(1.75,b),17.18-(1.75-k)/(fa-k)*(17.18-SO)-.015); u,w=p3(SU_,0)*.42,(EST*1+SU*(17.18-SO)/(fa-k)).normalized()*.16; B.f([c+u*math.cos(t)+w*math.sin(t) for t in [2*pi*j/12 for j in range(12)]],'luce',-SU)
    for b in (4,10.5): c=P_(1.75,b); B.luci.append([c[0],16.5,c[1]])
    # ---- facciata: lastre crema, nastro di finestre alte, portone verde scuro
    PF=Parete(B,P_(fa,si),P_(fa,ni),0); PF=PF if PF.n.dot(EST)>0 else Parete(B,P_(fa,ni),P_(fa,si),0); ub=(lambda b:si-b) if (PF.p(0,0)-p3(P_(fa,si),0)).length<.1 else (lambda b:b-ni)
    fin=lambda b0,b1,nu:dict(u=ub((b0+b1)/2),v=14.95,w=b1-b0,h=.74,prof=.16,telaio=G,vetro='ch_opaco',nu=nu,m1='ch_opaco',mi=C); po=dict(u=ub(7.42),v=F,w=2.25,h=2.15,prof=.42,stile='niente',m1='ch_verdone')
    PF.muro([(0,10.0),(PF.L,10.0),(PF.L,SO+.02),(0,SO+.02)],C,[fin(9.05,13.55,4),fin(6.3,8.45,2),fin(1.0,5.65,4),po])
    u=po['u']; z=-.36; B.f([PF.p(u-1.125,F,z),PF.p(u+1.125,F,z),PF.p(u+1.125,F+2.15,z),PF.p(u-1.125,F+2.15,z)],'ch_verdone',PF.n); 
    if not B.lod:
        for s in (-1,1): PF.box(u+s*.55-.50,u+s*.55+.50,F+.06,F+2.05,z,z+.05,'ch_verdone',.015,1.15); PF.box(u+s*1.10-.04,u+s*1.10+.04,F,F+2.15,z,z+.09,'ch_opaco'); PF.curva([(u+s*(.12+.10*math.sin(t)),F+.98+.16*math.cos(t)) for t in [pi*j/8 for j in range(9)]],.028,z+.05,z+.10,'ch_opaco')
        for b in (11.7,3.35): PF.box(ub(b)-.06,ub(b)+.06,14.2,14.36,0,.12,'ferro')
        PF.box(ub(5.3)-.32,ub(5.3)+.32,13.05,13.62,0,.02,'bianco')
    o=.012; us=ub(7.45); B.f([PF.p(us-1.45,14.28,o),PF.p(us+1.45,14.28,o),PF.p(us+1.45,14.64,o),PF.p(us-1.45,14.64,o)],'scritta',PF.n,[(0,0),(1,0),(1,1),(0,1)])
    d=PF.p(u,F,.05); B.porte=[dict(nome='chiesa_evangelica',p=[d.x,F,d.z],verso=round(math.atan2(PF.n.x,PF.n.z),3),larghezza=2.2)]
    # ---- fianchi: lastre crema fra coppie di pilastri rossi, feritoia scura fra i due
    for lato in (0,1):
        bb=(lambda b:LA-b) if lato else (lambda b:b); nn=-NORD if lato else NORD; seg=[fa]+[LU-.6]; B.parete([P_(fa,bb(ni)),P_(LU-.6,bb(ni))],9.6,SO+.27,C,verso=P_(12,LA/2))
        def pil(a0,a1,m=R,b0=.22,b1=.8,y1=17.12): 
            c=sorted((bb(b0),bb(b1))); bx(a0,a1,c[0],c[1],9.6,y1-.12,m,.02,'bt')
        pil(fa-.35,fa+1.0)
        for a in (6.0,13.6,21.2):
            pil(a,a+1.15); pil(a+1.95,a+3.1); c=[P_(a+1.15,bb(ni-.03)),P_(a+1.95,bb(ni-.03))]; B.f([p3(c[0],11.9),p3(c[1],11.9),p3(c[1],16.5),p3(c[0],16.5)],'ch_vetro',nn)
            if not B.lod:
                for y in (13.2,14.6): c0=sorted((bb(ni-.08),bb(ni))); bx(a+1.15,a+1.95,c0[0],c0[1],y,y+.07,G)
        if not B.lod:
            for a in (10.8,18.4): c=sorted((bb(ni-.1),bb(ni))); bx(a,a+.12,c[0],c[1],14.2,14.36,'ferro')
        # pilastro crema grande del portico, con la trave verso il muro
        c=sorted((bb(.64),bb(1.75))); bx(1.1,2.0,c[0],c[1],10.0,17.0,C,.02,'bt'); c=sorted((bb(.7),bb(1.2))); bx(2.0,fa-.3,c[0],c[1],16.0,16.75,C,0)
    B.parete([P_(LU-.6,ni),P_(LU-.6,si)],9.6,SO+.27,C,verso=P_(12,7))
    # ---- pianale, scala bianca, rampa con ringhiera, marciapiede sul fianco
    fr=-.35; q=[P_(fr,-.9),P_(fr,LA+.3),P_(fa+.1,LA+.3),P_(fa+.1,-.9)]; B.piano(q,F,'ch_lastre',passo=3); B.parete([P_(fr,-.9),P_(fr,LA+.3)],9.4,F,C,verso=P_(5,7)); B.parete([P_(fr,-.9),P_(fa,-.9)],9.4,F,C,verso=P_(5,7)); B.parete([P_(fr,LA+.3),P_(fa,LA+.3)],9.4,F,C,verso=P_(5,7)); B.calpesta(q,F,2)
    for bb,vv in ((lambda b:b,0),(lambda b:LA-b,1)): q=[P_(fa,bb(-.9)),P_(LU+.3,bb(-.9)),P_(LU+.3,bb(ni)),P_(fa,bb(ni))]; y=F-.18; B.piano(q,y,'ch_lastre',passo=6); B.parete([q[0],q[1]],9.4,y,'ch_cemento',verso=P_(9,7)); B.parete([q[1],q[2]],9.4,y,'ch_cemento',verso=P_(9,7)); B.calpesta(q,y,2)
    n=8; al=(F-10.16)/n; b0,b1=5.6,9.6
    for k in range(n): y=F-al*(k+1); a=fr-.31*k; B.f([p3(P_(a,b0),y),p3(P_(a,b1),y),p3(P_(a,b1),y+al),p3(P_(a,b0),y+al)],'ch_lastre',EST,tono=.72)
    for k in range(n-1):
        y=F-al*(k+1); a,a2=fr-.31*k,fr-.31*(k+1); q=[P_(a2,b0),P_(a2,b1),P_(a,b1),P_(a,b0)]; B.piano(q,y,'ch_lastre',passo=5)
        for b,d in ((b0,NORD),(b1,-NORD)): B.f([p3(P_(a2,b),9.6),p3(P_(a,b),9.6),p3(P_(a,b),y),p3(P_(a2,b),y)],C,d)
    r0,r1=fr,fr-1.35; ym=lambda b:F-(F-10.5)*min(1,max(0,(b0-.6-b)/6.2)); m=1 if B.lod else 4; bs=[b0-.02,b0-.6]+[b0-.6-6.2*j/m for j in range(1,m+1)]
    for u0,u1 in zip(bs,bs[1:]): B.f([p3(P_(r0,u0),ym(u0)),p3(P_(r1,u0),ym(u0)),p3(P_(r1,u1),ym(u1)),p3(P_(r0,u1),ym(u1))],'ch_lastre',SU); B.f([p3(P_(r1,u0),9.6),p3(P_(r1,u1),9.6),p3(P_(r1,u1),ym(u1)+.12),p3(P_(r1,u0),ym(u0)+.12)],C,EST); B.f([p3(P_(r1,u0),ym(u0)+.12),p3(P_(r1,u1),ym(u1)+.12),p3(P_(r1+.14,u1),ym(u1)+.12),p3(P_(r1+.14,u0),ym(u0)+.12)],C,SU)
    B.rampa(P_(fr-.31*n-.25,b0),P_(fr-.31*n-.25,b1),P_(fr,b0),P_(fr,b1),F-al*n-.09,F); B.rampa(P_(r1,b0-6.8),P_(r0,b0-6.8),P_(r1,b0-.6),P_(r0,b0-.6),10.4,F); B.calpesta([P_(r1,b0-.6),P_(r0,b0-.6),P_(r0,b0),P_(r1,b0)],F,9)
    def ring(a,b,ya,yb): # ringhiera scura anche in pendenza
        a,b=p3(a,ya),p3(b,yb); L=(b-a).length; k=max(1,round(L/(.5 if B.lod else .125))); up=SU*1.0
        B.tubo(a+up,b+up,.028,'ferro',4); B.tubo(a+SU*.12,b+SU*.12,.018,'ferro',4)
        if B.lod: return
        for i in range(k+1): q=a+(b-a)*i/k; g=.03 if i in(0,k) or i%12==0 else .009; B.tubo(q,q+up*(1.06 if g>.02 else 1),g,'ferro',4)
    rr=r1+.07; ring(P_(rr,b0-.02),P_(rr,b0-.6),F+.1,F+.1); ring(P_(rr,b0-.6),P_(rr,b0-6.8),F+.1,10.6); ring(P_(rr,b0-.02),P_(fr-.02,b0-.02),F+.1,F+.1) if 0 else None; ring(P_(fr+.08,b1+.05),P_(fr+.08,LA+.2),F,F); ring(P_(fr+.08,LA+.2),P_(fa-.4,LA+.2),F,F); ring(P_(fr+.08,b1+.05),P_(fr-2.1,b1+.05),F,10.4)
    # cassetta dei contatori, vasi grandi, fioriera
    bx(.25,.85,-.88,.42,F-.6,F+.95,C,.02); c=[P_(.235,-.6),P_(.235,.12)]; B.f([p3(c[0],F+.1),p3(c[1],F+.1),p3(c[1],F+.78),p3(c[0],F+.78)],'ferro',EST)
    for a,b in ((2.2,11.0),(2.2,4.3)): x,z=P_(a,b); B.vaso(x,z,F,.42,.72,0,.62,.95); B.solido(B.arco((x,z),.4,0,2*pi,8),F,F+.8)
    bx(.5,.95,2.6,3.7,F,F+.36,'cotto',.02); x,z=P_(.72,3.15); B.cespuglio((x,F+.3,z),.4,.4,1,12) if not B.lod else None
    # ---- urti
    B.solido([P_(fa,.3),P_(LU-.4,.3),P_(LU-.4,LA-.3),P_(fa,LA-.3)],9.5,17.9,3)
    for b in (.64,LA-1.75): B.solido([P_(1.1,b),P_(2,b),P_(2,b+1.1),P_(1.1,b+1.1)],9.5,17,2)
    B.sottile(P_(fr+.1,-.8),P_(fr+.1,b0-.1),.2,9.4,F-.1,2); B.sottile(P_(fr+.1,b1+.1),P_(fr+.1,LA+.2),.2,9.4,F+1,2); B.sottile(P_(fr,-.85),P_(LU+.2,-.85),.2,9.4,F-.3,2); B.sottile(P_(0,LA+.8),P_(LU+.2,LA+.8),.2,9.4,F-.3,2); B.sottile(P_(rr,b0),P_(rr,b0-6.8),.12,9.5,F+.9,2); B.sottile(P_(fr,b0),P_(r1,b0),.1,9.5,F-.4,2); B.solido([P_(.25,-.88),P_(.85,-.88),P_(.85,.42),P_(.25,.42)],9.5,F+.95,2); B.sottile(P_(fr,b1+.05),P_(fr-2.1,b1+.05),.1,9.5,F+.6,2)
IMP=[P_(-2.8,-1.6),P_(LU+.4,-1.2),P_(LU+.4,LA+1.2),P_(-2.8,LA+1.2)]
if __name__=='__main__': produci_mondo('chiesa_evangelica',costruisci,P_(0,LA/2),ROT,10.2,10.2,[[round(c,2) for c in p] for p in IMP],dict(nome='Chiesa Cristiana Evangelica',nota='rilevata dalla foto vera 110; retro ricostruito'))
