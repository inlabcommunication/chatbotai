# Chiesa Madre San Pietro: coordinate locali, facciata +z, origine al centro del portale. Impronta della mappa (edificio 46 + 925).
import sys; sys.path.insert(0,'/home/user/chatbotai/game/strumenti/blender')
from luoghi_base import *
ORI=(-207.0,-416.6); ROT=-.113
CORN=[(0,0),(.06,.0),(.08,.10),(.10,.12),(.10,.42),(.16,.46),(.20,.56),(.34,.62),(.42,.66),(.42,.80),(.46,.84),(.46,.92),(0,1.0)]
CORNP=[(0,0),(.05,0),(.09,.08),(.20,.14),(.26,.20),(.26,.30),(0,.36)]
def statua(B,P,u,v,h=1.7,w=-.05):
    if B.lod: return
    q=P.p(u,v,w); k=h/1.7
    def T(x,y,z): a=P.d*x*1.0+P.n*z*.8; return q+a*k+SU*y*k
    B.tornio((0,0,0),[(.30,0),(.31,.05),(.27,.12),(.24,.45),(.225,.8),(.24,1.05),(.27,1.22),(.22,1.36),(.10,1.42),(.075,1.46)],'pietra',10,lambda x,y,z:T(x*(1+.07*math.sin(5*math.atan2(z,x)+y*3)),y,z*(1+.07*math.sin(5*math.atan2(z,x)+y*3))))
    B.tornio((0,0,0),[(0,1.44),(.07,1.46),(.105,1.54),(.11,1.62),(.085,1.70),(0,1.74)],'pietra',12,lambda x,y,z:T(x,y,z+.02)); 
    for s in (-1,1): B.tubo(T(s*.25,1.28,0),T(s*.30,.98,.10),.065*k,'pietra',7); B.tubo(T(s*.30,.98,.10),T(s*.08,1.02,.28),.055*k,'pietra',7)
def vaso_p(B,c,k=1,m='pietra'): B.tornio(c,[(.16*k,0),(.16*k,.06*k),(.07*k,.12*k),(.08*k,.18*k),(.20*k,.34*k),(.22*k,.52*k),(.15*k,.62*k),(.17*k,.68*k),(.08*k,.78*k),(.05*k,.98*k),(0,1.02*k)],m,7)
def croce(B,x,y,z,h=1.5): B.scatola(x-.03,x+.03,y,y+h,z-.03,z+.03,'ferro'); B.scatola(x-.33*h/1.5,x+.33*h/1.5,y+h*.62,y+h*.62+.06,z-.03,z+.03,'ferro')
def spirale(c,r0,r1,giri,a0,v=1,n=30): return [(c[0]+v*(r0+(r1-r0)*i/n)*math.cos(a0+2*pi*giri*i/n),c[1]+(r0+(r1-r0)*i/n)*math.sin(a0+2*pi*giri*i/n)) for i in range(n+1)]
def costruisci(B):
    S=.90 # sagrato: 6 gradini
    L=5.6; H1=7.2; P=Parete(B,(-L,0),(L,0),S); C=L
    B.volutine=True
    por=dict(u=C,v=0,w=2.0,h=3.9,arco='tondo',prof=.55,stile='porta'); nic=[dict(u=C+s*3.0,v=1.75,w=.95,h=2.35,arco='tondo',prof=.5,stile='niente') for s in (-1,1)]
    P.muro(H1,'intonaco',[por]+nic,sotto=S)
    for n in nic:
        if not B.lod: # fondo della nicchia curvo con catino
            for i in range(8):
                a,b=pi*i/8,pi*(i+1)/8; q=lambda t,v:P.p(n['u']-.475*math.cos(t),v,-.5*math.sin(t)); B.f([q(a,1.75),q(b,1.75),q(b,3.62),q(a,3.62)],'pietra',P.p(n['u'],2.5,0)-q((a+b)/2,2.5),None,.85)
                for j in range(4):
                    e,g=pi/2*j/4,pi/2*(j+1)/4; r=lambda t,f:P.p(n['u']-.475*math.cos(t)*math.cos(f),3.62+.475*math.sin(f),-.5*math.sin(t)*math.cos(f)); B.f([r(a,e),r(b,e),r(b,g),r(a,g)],'pietra',P.p(n['u'],3.6,0)-r((a+b)/2,(e+g)/2),None,.85)
        statua(B,P,n['u'],1.80,1.75,-.16); P.mostra(n,.16,.09,'pietra'); 
        if not B.lod: P.box(n['u']-.75,n['u']+.75,1.55,1.75,0,.24,'pietra',.04); P.box(n['u']-.5,n['u']+.5,1.15,1.55,0,.13,'pietra',.08); P.fascia(n['u']-.75,n['u']+.75,4.35,[(0,0),(.08,.02),(.16,.10),(.22,.14),(.22,.22),(0,.28)],'pietra'); P.curva([(n['u']-.72*math.cos(pi*i/12),4.62+.34*math.sin(pi*i/12)) for i in range(13)],.10,0,.14,'pietra')
    P.box(0,2*L,-S,.55,0,.12,'pietra',.03) if B.lod else [P.box(a,b,-S,.55,0,.14,'pietra',.03) for a,b in ((-.0,C-1.75),(C+1.75,2*L))]
    for s in (-1,1):
        for x,w,sp in ((5.2,.72,.28),(4.15,.62,.20),(2.0,.55,.20)): P.lesena(C+s*x,w,.55,H1,sp,'pietra')
    P.mostra(por,.30,.12,'pietra',dav=False,chiave=True)
    if not B.lod:
        for s in (-1,1): # colonne del portale
            q=P.p(C+s*1.62,0,.36); P.box(C+s*1.62-.32,C+s*1.62+.32,0,.75,0,.68,'pietra',.03); B.tornio((q.x,q.y+.75,q.z),[(.27,0),(.27,.05),(.22,.09),(.24,.14),(.205,.2),(.215,1.2),(.18,3.1),(.21,3.14),(.185,3.2),(.24,3.42),(.28,3.46),(.28,3.52)],'pietra',14); P.box(C+s*1.62-.33,C+s*1.62+.33,4.27,4.42,0,.70,'pietra',.02)
    P.box(C-1.95,C+1.95,4.42,4.80,0,.62,'pietra',.02); P.fascia(C-2.0,C+2.0,4.80,[(0,0),(.66,0),(.72,.08),(.80,.12),(.80,.22),(0,.30)],'pietra')
    arcf=lambda a0,a1,r,cy:[(C+r*math.cos(a0+(a1-a0)*i/10),cy+r*math.sin(a0+(a1-a0)*i/10)) for i in range(11)]
    P.curva(arcf(pi*.86,pi*.73,2.0,4.25),.26,0,.55,'pietra'); P.curva(arcf(pi*.14,pi*.27,2.0,4.25),.26,0,.55,'pietra')
    P.box(C-1.12,C+1.12,5.18,6.05,0,.42,'pietra',.04); B.f([P.p(C-1.06,5.34,.43),P.p(C+1.06,5.34,.43),P.p(C+1.06,5.90,.43),P.p(C-1.06,5.90,.43)],'scritta',P.n,[(0,0),(1,0),(1,1),(0,1)])
    if not B.lod: P.curva([(C-1.2,6.12),(C-.8,6.3),(C-.4,6.55),(C,6.64),(C+.4,6.55),(C+.8,6.3),(C+1.2,6.12)],.15,0,.48,'pietra')
    # trabeazione con risalti
    B.cornicione([(-L,-1.2),(-L,0),(L,0),(L,-1.2)],S+H1,CORN,'pietra')
    if not B.lod:
        for s in (-1,1): P.box(C+s*4.68-.95,C+s*4.68+.95,H1+.12,H1+.62,.05,.40,'pietra',.03); P.box(C+s*2-.36,C+s*2+.36,H1+.12,H1+.62,.05,.32,'pietra',.03)
        for i in range(24): u=.2+i*(2*L-.4)/23; P.box(u-.08,u+.08,H1+.47,H1+.60,.1,.33,'pietra')
    # ordine superiore con finestrone tondo, volute, coronamento mistilineo
    V0=H1+1.0; U=3.35; P2=Parete(B,(-U,-.12),(U,-.12),S); c=U; H2=V0+4.3
    oc=dict(u=c,v=V0+1.25,w=1.95,h=1.95,arco='cerchio',prof=.45,nu=2,trav=[.975],telaio='ferro')
    top=[(2*U,H2)]+[(c+2.75-.0*i,H2+.0) for i in range(0)]+[(c+U*.92,H2+.55),(c+U*.80,H2+.85),(c+U*.62,H2+.95),(c+U*.55,H2+1.35),(c+U*.42,H2+1.9),(c+U*.24,H2+2.3),(c,H2+2.45)]
    top=top+[(2*c-a,b) for a,b in reversed(top[:-1])]
    P2.muro([(0,V0-.4),(2*U,V0-.4)]+top,'intonaco',[oc])
    PB=Parete(B,(U,-.75),(-U,-.75),S); PB.muro([(0,V0-.4),(2*U,V0-.4)]+top,'intonaco'); 
    for (a,b),(d,e) in zip(top,top[1:]): B.f([P2.p(a,b,.0),P2.p(d,e,.0),P2.p(d,e,-.63),P2.p(a,b,-.63)],'pietra',P2.d*(b-e)*-1*0+SU+P2.d*((a+d)/2-c)*.1)
    for x,z0,z1,n in ((-U,-.75,-.12,-1),(U,-.75,-.12,1)): B.f([(x,S+V0-.4,z0),(x,S+V0-.4,z1),(x,S+H2,z1),(x,S+H2,z0)],'intonaco',(n,0,0))
    P2.mostra(oc,.34,.16,'pietra'); 
    if not B.lod:
        n=28; P2.curva([(c+1.52*math.cos(2*pi*i/n),V0+2.225+1.52*math.sin(2*pi*i/n)) for i in range(n)],.10,0,.10,'pietra',True)
        for a in range(8): t=a*pi/4+pi/8; P2.box(c+1.36*math.cos(t)-.10,c+1.36*math.cos(t)+.10,V0+2.225+1.36*math.sin(t)-.10,V0+2.225+1.36*math.sin(t)+.10,.05,.2,'pietra',.04)
        P2.curva([(c-1.5,V0+3.75),(c-1.1,V0+3.95),(c-.5,V0+4.0),(c,V0+4.12),(c+.5,V0+4.0),(c+1.1,V0+3.95),(c+1.5,V0+3.75)],.14,0,.26,'pietra')
    P2.box(0,2*U,V0-.02,V0+.42,0,.16,'pietra',.03)
    for s in (-1,1):
        for x,w,sp in ((2.95,.6,.24),(2.15,.5,.17)): P2.lesena(c+s*x,w,V0+.42,H2-.35,sp,'pietra')
    B.cornicione([(-U,-.75),(-U,-.12),(U,-.12),(U,-.75)],S+H2-.35,CORNP,'pietra')
    P2.curva([(a,b) for a,b in top],.24,-.66,.24,'pietra')
    if not B.lod:
        cu=c; P2.mostra(dict(u=c,v=H2+.75,w=.8,h=.8,arco='cerchio',prof=.1),.12,.12,'pietra'); B.f([P2.p(c+.4*math.cos(2*pi*i/16),H2+1.15+.4*math.sin(2*pi*i/16),.02) for i in range(16)],'pietra',P2.n,None,.7)
        P2.box(c-.05,c+.05,H2+.86,H2+1.44,.02,.10,'pietra',.02); P2.box(c-.22,c+.22,H2+1.16,H2+1.26,.02,.10,'pietra',.02)
        for s in (-1,1): P2.curva(spirale((c+s*2.45,H2+.55),.34,.05,1.6,pi/2,s),.11,0,.18,'pietra')
    # volute laterali
    for s in (-1,1):
        n=18; ar=[(c+s*(U+.05+1.95*(1-math.cos(pi/2*i/n))),V0+.35+2.55*(1-math.sin(pi/2*i/n))) for i in range(n+1)]; 
        base=[(c+s*U,V0),(c+s*(U+1.95),V0)]; pol=ar+[(c+s*(U+2.0),V0+.0),(c+s*U,V0+.0)]
        for t in triangola(pol if s<0 else pol,[],99): 
            for w,nn in ((0,1),(-.5,-1)): B.f([P2.p(a,b,w) for a,b in t],'intonaco' if w==0 else 'pietra',P2.n*nn)
        P2.curva(ar,.24,-.52,.18,'pietra')
        if not B.lod: P2.curva(spirale((c+s*(U+1.75),V0+.62),.52,.08,1.75,pi/2,s,36),.13,-.05,.24,'pietra'); P2.curva(spirale((c+s*(U+.42),V0+2.75),.36,.06,1.6,-pi/2,-s,30),.11,-.05,.22,'pietra')
        q=P2.p(c+s*(U+1.9),V0-.02,-.3); B.scatola(q.x-.3,q.x+.3,q.y,q.y+.5,q.z-.3,q.z+.3,'pietra',.04); vaso_p(B,(q.x,q.y+.5,q.z),1.35); q=P2.p(c+s*U*.9,H2+.72,-.3); vaso_p(B,(q.x,q.y,q.z),1.05)
    q=P2.p(c,H2+2.45,-.3); B.scatola(q.x-.3,q.x+.3,q.y-.05,q.y+.35,q.z-.3,q.z+.3,'pietra',.04); B.tornio((q.x,q.y+.35,q.z),[(.2,0),(.1,.1),(.2,.3),(.17,.42),(0,.5)],'pietra',12); croce(B,q.x,q.y+.8,q.z,1.5)
    B.volutine=False; B.semplice=True
    HN=9.2; N0,N1=-.75,-20.5; NW=4.05; AL=6.9; HA=6.1
    def lato(a,b,h,m='intonaco',fo=(),y=0): p=Parete(B,a,b,y); p.muro(h,m,fo); return p
    for s in (-1,1):
        a,b=((NW,N0),(NW,N1)) if s>0 else ((-NW,N1),(-NW,N0)); LL=N0-N1; f=[dict(u=2.9+i*4.6,v=S+7.0,w=1.1,h=1.5,arco=.3,prof=.35) for i in range(4)]; p=lato(a,b,S+HN,fo=f); [p.mostra(k,.14,.05,'pietra',dav=True) for k in f]; p.fascia(0,LL,S+HN-.36,CORNP,'pietra')
        # navate laterali (corpi bassi)
        z0,z1=(-.9,-19.5); a,b=((s*AL,z0),(s*AL,z1)) if s>0 else ((-AL,z1),(-AL,z0)); f=[dict(u=2.6+i*4.5,v=S+2.2,w=1.0,h=2.0,arco='tondo',prof=.3) for i in range(4)]; 
        if s<0: f[1]=dict(u=2.6+4.5,v=S*.0+.15,w=1.3,h=2.7,prof=.3,stile='porta')
        p=lato(a,b,S+HA-1.3,fo=f); [p.mostra(k,.15,.06,'pietra') for k in f]; p.fascia(0,p.L,S+HA-1.66,CORNP,'pietra'); p.box(0,p.L,0,.8,0,.08,'pietra',.02) if s>0 else [p.box(a0,b0,0,.8,0,.08,'pietra',.02) for a0,b0 in ((0,6.1),(8.1,p.L))]
        for i in range(5): p.lesena(.35+i*4.45 if i<4 else p.L-.35,.5,.8,S+HA-1.66,.12,'pietra',False)
        for zf,nn in ((z0,1),(z1,-1)): q0,q1=(s*NW,s*AL); a,b=((min(q0,q1),zf),(max(q0,q1),zf)) if nn>0 else ((max(q0,q1),zf),(min(q0,q1),zf)); p=Parete(B,a,b,0); hi,lo=S+HA+.1,S+HA-1.3; e0=lo if (nn>0)==(s<0) else hi; e1=hi+lo-e0; p.muro([(0,0),(p.L,0),(p.L,e1),(0,e0)],'intonaco')
        x0,x1=s*NW,s*(AL+.3); yl,yh=S+HA-1.32,S+HA+.15
        if s>0: B.falda((x1,yl,z0+.1),(x1,yl,z1-.2),(x0,yh,z1-.2),(x0,yh,z0+.1))
        else: B.falda((x1,yl,z1-.2),(x1,yl,z0+.1),(x0,yh,z0+.1),(x0,yh,z1-.2))
    B.falda((NW+.35,S+HN-.05,N0),(NW+.35,S+HN-.05,N1-.25),(0,S+HN+1.75,N1-.25),(0,S+HN+1.75,N0),onde=False); B.falda((-NW-.35,S+HN-.05,N1-.25),(-NW-.35,S+HN-.05,N0),(0,S+HN+1.75,N0),(0,S+HN+1.75,N1-.25),onde=False); B.colmo((0,S+HN+1.8,N1-.25),(0,S+HN+1.8,N0))
    p=Parete(B,(NW,N1),(-NW,N1),0); p.muro([(0,0),(2*NW,0),(2*NW,S+HN),(NW,S+HN+1.75),(0,S+HN)],'intonaco')
    # presbiterio e casa canonica dietro (edificio 925)
    q=[(3.95,-20.5),(3.95,-29.8),(-3.95,-29.8),(-3.95,-20.5)]
    for a,b in zip(q,q[1:]): L0=math.dist(a,b); f=[dict(u=L0/4+i*L0/2,v=v,w=1.0,h=1.7,dav=1) for i in (0,1) for v in (1.3,4.6)]; p=lato(a,b,7.3,fo=f); [p.mostra(k,.13,.05,'pietra') for k in f]
    B.cornicione(q,6.95,CORNP,'pietra'); B.tetto(-3.95,3.95,-29.8,-20.5,7.3,1.9,.3,onde=False)
    # campanile a destra
    w=2.15; cx,cz=8.2,-9.0; T=lambda s:[(cx+w*s,cz+w*s),(cx+w*s,cz-w*s),(cx-w*s,cz-w*s),(cx-w*s,cz+w*s)]
    def fusto(y0,y1,s,m,fo=None,les=True,cor=CORNP):
        q=T(s)
        for i in range(4):
            a,b=q[i],q[(i+1)%4]; p=Parete(B,a,b,y0); f=fo(p,i) if fo else []; p.muro(y1-y0,m,f); [p.mostra(k,.18,.07,'pietra',chiave=k.get('arco')=='tondo') for k in f]
            if les: [p.lesena(u,.55,0,y1-y0-.36,.12,'pietra') for u in (.3,p.L-.3)]
        B.cornicione(q,y1-.36,cor,'pietra',True)
    fusto(0,9.6,1.0,'intonaco',lambda p,i:[dict(u=p.L/2,v=5.2,w=.7,h=1.5,prof=.35)]+([dict(u=p.L/2,v=0,w=1.1,h=2.4,stile='porta',prof=.3)] if i==3 else []))
    B.scatola(cx-w-.15,cx+w+.15,0,.9,cz-w-.15,cz+w+.15,'pietra',.05,senza='b') if B.lod else [B.scatola(a,b,0,.9,c,d,'pietra',.03,senza='b') for a,b,c,d in ((cx-w-.14,cx-.85,cz+w,cz+w+.14),(cx+.85,cx+w+.14,cz+w,cz+w+.14),(cx+w,cx+w+.14,cz-w-.14,cz+w+.14),(cx-w-.14,cx-w,cz-w-.14,cz+w+.14),(cx-w-.14,cx+w+.14,cz-w-.14,cz-w))]
    fusto(9.6,13.6,.97,'intonaco',lambda p,i:[])
    p=Parete(B,T(.97)[3],T(.97)[0],9.6); r=.95
    if not B.lod: # orologio
        n=28; cc=lambda R,z:[p.p(p.L/2+R*math.cos(2*pi*i/n),1.85+R*math.sin(2*pi*i/n),z) for i in range(n)]; B.f(cc(r,.05),'bianco',p.n); p.curva([(p.L/2+r*math.cos(2*pi*i/n),1.85+r*math.sin(2*pi*i/n)) for i in range(n)],.2,0,.14,'pietra',True)
        for i in range(12): a=2*pi*i/12; p.curva([(p.L/2+.66*math.cos(a),1.85+.66*math.sin(a)),(p.L/2+.8*math.cos(a),1.85+.8*math.sin(a))],.06,.05,.065,'ferro')
        for a,l in ((pi*.18,.62),(-pi*.38,.44)): p.curva([(p.L/2,1.85),(p.L/2+l*math.cos(a),1.85+l*math.sin(a))],.07,.05,.08,'ferro')
    fusto(13.6,18.6,.90,'pietra',lambda p,i:[dict(u=p.L/2,v=.95,w=1.45,h=3.1,arco='tondo',prof=.45,stile='niente',m1='buio')],True,CORN[:3]+[(.20,.18),(.34,.24),(.34,.36),(0,.44)])
    if not B.lod:
        B.piano(T(.8),14.45,'pietra'); B.piano(T(.8),18.2,'pietra',su=False); B.scatola(cx-1.6,cx+1.6,16.9,17.05,cz-.08,cz+.08,'legno')
        B.tornio((cx,15.45,cz),[(.62,0),(.60,.06),(.47,.30),(.40,.75),(.34,1.05),(.18,1.2),(0,1.25)],'ferro',18); B.tornio((cx,15.45,cz),[(.56,0.02),(.34,.9),(0,1.0)][::-1],'buio',12)
        for i in range(4): a,b=T(.90)[i],T(.90)[(i+1)%4]; m=lambda t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t); B.ringhiera([m(.31),m(.69)],14.55,.8)
        for a,b in T(.86): vaso_p(B,(a,18.62,b),1.1)
    # tamburo ottagono e cupola
    B.tornio((cx,18.6,cz),[(1.72,0),(1.72,.35),(1.5,.42),(1.5,1.9),(1.62,1.96),(1.74,2.1),(1.74,2.22),(1.5,2.3)],'pietra',8,giro=(pi/8,2*pi+pi/8))
    if not B.lod:
        for i in range(8): a=i*pi/4; d=V((math.cos(a),0,math.sin(a))); t=d.cross(SU); c0=V((cx,19.55,cz))+d*(1.5*math.cos(pi/8)+.02); B.f([c0+t*.24*math.cos(k)+SU*(.42*math.sin(k)) for k in [2*pi*j/14 for j in range(14)]],'buio',d)
    B.tornio((cx,20.88,cz),[(1.5,0),(1.52,.25),(1.45,.7),(1.24,1.2),(.9,1.62),(.5,1.9),(.26,2.0),(.26,2.5),(.34,2.55),(.30,2.66),(.12,2.9),(.14,3.05),(0,3.2)],'pietra',14); croce(B,cx,24.0,cz,1.5)
    # sagrato e gradini
    for i in range(6): d=.36*i; B.scatola(-4.4-d,4.4+d,0,S-.15*i,-0.0,2.2+d,'pietra',.02,senza='bz') ; B.piani.append([-4.4-d,0,4.4+d,2.2+d,round(S-.15*i,2)])
    B.piani.reverse()
    if not B.lod:
        for s in (-1,1): B.vaso(s*3.9,.55,S,.36,.6,0,.62,1.0); B.vaso(s*6.35,.6,0,.36,.6,2,.6,.7)
    for u in ((-5.6,5.6,-.8,0,0,16),(-6.9,6.9,-19.5,-.8,0,10),(-4,4,-29.8,-19.5,0,9),(6,10.4,-11.2,-6.8,0,22)): B.urto(*u)
    B.porte=[dict(nome='chiesa',p=[0,S,.1],verso=0,larghezza=2.0)]; B.luci=[[0,S+4.0,1.2],[-4.7,.3,2.5],[4.7,.3,2.5],[8.2,14.6,-6.8]]
def mondo(o,r,L): return [[round(o[0]+x*math.cos(r)+z*math.sin(r),2),round(o[1]-x*math.sin(r)+z*math.cos(r),2)] for x,z in L]
produci('chiesa_madre',costruisci,ORI,ROT,mondo(ORI,ROT,[(-7,.2),(10.6,.2),(10.6,-11.5),(7,-20),(4,-20),(4,-30),(-4,-30),(-4,-20),(-7.2,-20)]),0,extra=dict(fronte=0))
