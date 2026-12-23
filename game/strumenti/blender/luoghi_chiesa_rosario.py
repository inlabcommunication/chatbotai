# Chiesa Regina del Rosario: moderna, impronta vera della mappa (edificio 45) con lo spigolo a prua a sud-ovest e il sagrato a triangolo. Coordinate mondo.
import sys; sys.path.insert(0,'/home/user/chatbotai/game/strumenti/blender')
from luoghi_base import *
IMP=json.load(open('/home/user/chatbotai/game/src/mappa.json'))['edifici'][45]['p']; ORI=(50,24)
def costruisci(B):
    B.passo=1.8
    PR,NO_,NE_,SE_=(33.4,38.3),(40.8,15.3),(66.0,10.0),(61.0,32.1)
    corpo=[PR,SE_,(64.6,20),NE_,NO_]; h=lambda x,z:7.2+4.6*max(0,min(1,(58-x)/24))**1.25   # la copertura sale verso la prua
    q=[PR,SE_,(68.5,30.4),(66.8,22),(68.5,14.7),(67.4,9.6),NO_]
    for i in range(len(q)):
        a,b=q[i],q[(i+1)%len(q)]; P=Parete(B,a,b); n=max(2,round(P.L/2.2)); alto=[(P.L*k/n,h(*(lambda v:(v.x,v.z))(P.p(P.L*k/n,0)))) for k in range(n,-1,-1)]; F=[]
        ovest=i==len(q)-1; sud=i==0; nord=i==len(q)-2
        if ovest: # facciata sul sagrato: grande vetrata a croce e portale; a -> b va da nord a sud? il fuori e' sempre d x su
            C=P.L/2; F=[dict(u=C,v=.32,w=3.4,h=3.1,prof=1.0,stile='porta'),dict(u=C,v=4.3,w=.55,h=4.6,prof=.5,nu=1,telaio='ferro'),]+[dict(u=C+s*(3.9+k*1.35),v=1.4,w=.42,h=5.6-.0*k,prof=.5,nu=1,telaio='ferro',trav=[1.4,2.8,4.2]) for s in (-1,1) for k in range(3)]
        elif sud: F=[dict(u=4+k*1.9,v=2.2,w=.5,h=h(P.p(4+k*1.9,0).x,0)-3.6,prof=.45,nu=1,telaio='ferro',trav=[1.6,3.2]) for k in range(12)]
        elif nord: F=[dict(u=P.L*(k+.6)/9,v=4.6,w=1.9,h=1.2,prof=.4,nu=3,telaio='ferro') for k in range(9) if not 5.5<k<0]
        elif P.L>5: F=[dict(u=P.L*(k+.5)/3,v=1.2,w=1.1,h=1.7,prof=.25,telaio='ferro') for k in range(3)]
        P.muro([(0,-1.2),(P.L,-1.2)]+alto,'intonaco',F)
        if not B.lod:
            for f in F: P.mostra(f,.12 if f.get('stile')!='porta' else .35,.05 if f.get('stile')!='porta' else .16,'pietra')
        P.box(0,P.L,-1.2,.9,0,.06,'pietra',.02) if not ovest else [P.box(u0,u1,-1.2,.9,0,.06,'pietra',.02) for u0,u1 in ((0,C-2.1),(C+2.1,P.L))]
        # bordo della copertura
        for (u0,v0),(u1,v1) in zip(alto,alto[1:]):
            for A,m_,nn in (([(u0,v0-.1,.0),(u1,v1-.1,0),(u1,v1-.05,.55),(u0,v0-.05,.55)],'bianco',-SU),([(u0,v0-.05,.55),(u1,v1-.05,.55),(u1,v1+.38,.55),(u0,v0+.38,.55)],'pietra',P.n),([(u0,v0+.38,.55),(u1,v1+.38,.55),(u1,v1+.38,-.2),(u0,v0+.38,-.2)],'bianco',SU),([(u0,v0+.38,-.2),(u1,v1+.38,-.2),(u1,v1-.1,-.2),(u0,v0-.1,-.2)],'bianco',-P.n)): B.f([P.p(*k) for k in A],m_,nn)
        if ovest:
            # croce in rilievo sopra il portale, pensilina, scritta
            P.box(C-.12,C+.12,4.0,9.6,.0,.35,'legno',.03) if 0 else None
            P.box(C-1.35,C+1.35,7.35,7.75,-.05,.28,'legno',.03); P.box(C-.2,C+.2,4.3,9.1,.12,.30,'legno',.03)
            P.box(C-3.0,C+3.0,3.55,3.80,0,2.3,'pietra',.05); 
            for s in (-1,1): v=P.p(C+s*2.7,0,2.05); B.tubo((v.x,.30,v.z),(v.x,3.56,v.z),.09,'ferro',10); B.urto(v.x-.12,v.x+.12,v.z-.12,v.z+.12,0,3.5)
            B.f([P.p(C-2.3,3.56,2.315),P.p(C+2.3,3.56,2.315),P.p(C+2.3,3.79,2.315),P.p(C-2.3,3.79,2.315)],'scritta',P.n,[(0,0),(1,0),(1,1),(0,1)])
            d=P.p(C,.32,0); B.porte=[dict(nome='chiesa_rosario',p=[d.x,.32,d.z],verso=round(math.atan2(P.n.x,P.n.z),3),larghezza=3.4)]; FP=P
            for s in (-1,1): v=P.p(C+s*2.5,.32,.55); B.vaso(v.x,v.z,.30,.36,.55,0,.55,1.0); e=P.p(C+s*1.2,3.5,1.2); B.luci.append([e.x,3.4,e.z])
            if not B.lod: 
                for s in (-1,1): e=P.p(C+s*1.2,3.545,1.2); B.quad(e+P.d*.3+P.n*.1,e-P.d*.3+P.n*.1,e-P.d*.3-P.n*.1,e+P.d*.3-P.n*.1,'luce',-SU)
    B.piano(q,lambda x,z:h(x,z)-.02,'lastre',passo=3)
    # pannelli solari veri sul tetto
    for r_ in range(6):
        for k in range(5): x=43+k*2.9-r_*.9; z=16.5+r_*2.4; B.scatola(x,x+2.6,h(x+1.3,z)+.35,h(x+1.3,z)+.40,z-.0-k*.62,z+1.5-k*.62,'pannello')
    # campanile: lama alta in pietra e intonaco con campane, sul semicerchio nord
    cx,cz=60.6,9.6; d=V((25.2,0,-5.3)).normalized(); n_=V((-d.z,0,d.x)); T=lambda X,Y,Z:V((cx,0,cz))+d*X+SU*Y+n_*Z
    for s in (-1,1): B.scatola(s*1.25-.28,s*1.25+.28,-1,17.5+(1.2 if s<0 else 0),-1.0,1.0,'pietra',.05,T)
    B.scatola(-1.0,1.0,-1,11.2,-.75,.75,'intonaco',.03,T); B.scatola(-1.0,1.0,16.2,16.7,-.8,.8,'pietra',.04,T); B.scatola(-1.0,1.0,13.7,13.85,-.1,.1,'ferro',0,T)
    for y in (15.95,13.65): B.tornio((cx,y-1.35,cz),[(.60,0),(.56,.08),(.42,.35),(.36,.8),(.24,1.0),(0,1.1)],'ferro',16); 
    if not B.lod:
        for y in (15.95,13.65): B.tornio((cx,y-1.35,cz),[(.55,.01),(.3,.8),(0,.9)][::-1],'buio',12)
    e=T(-1.25,18.7,0); B.scatola(-1.25-.05,-1.25+.05,18.7,21.0,-.05,.05,'ferro',0,T); B.scatola(-1.8,-.7,20.0,20.1,-.05,.05,'ferro',0,T)
    # corpo basso (canonica) a est e abside curva
    bas=giro_([(64.2,38.1),(75,32.5),(72.5,27.6),(68.5,30.4),(61,32.1)]); 
    for i in range(len(bas)): P=Parete(B,bas[i],bas[(i+1)%len(bas)]); n=int(P.L/3); P.muro(3.7,'intonaco',[dict(u=P.L*(k+.5)/n,v=1,w=1.1,h=1.5,prof=.22,telaio='ferro') for k in range(n)] if P.L>6 else [],sotto=1)
    B.cornicione(bas,3.6,[(0,0),(.12,.02),(.12,.4),(-.25,.4),(-.25,.0)],'pietra',True); B.piano(bas,3.72,'lastre')
    c=V((68.2,0,19.5)); B.tornio((c.x,-1,c.z),[(5.6,0),(5.6,7.0),(5.75,7.05),(5.75,7.4),(5.3,7.4),(5.2,7.0),(0,7.6)],'intonaco',28,giro=(-pi*.62,pi*.42))
    # sagrato triangolare a gradoni bassi, muretto, fioriera
    tri=[(16.9,18.2),(33.2,37.6),(40.6,14.9)]; g=giro_(tri)
    B.piano(g,.30,'lastre',passo=2.4); B.cornicione(g,0,[(.75,-.3),(.75,.10),(.37,.10),(.37,.20),(0,.20),(0,.30)],'pietra',True)
    B.piani=[[17,15,40.6,37.6,.30]]
    P=Parete(B,(40.4,14.6),(18.5,19.2)); P.box(0,P.L,-.4,.95,-.45,0,'pietra',.04); 
    if not B.lod: B.siepe((39.8,15.35),(19.4,19.65),.7,.55,.75,0,7); B.siepe((39.8,15.35),(19.4,19.65),.5,.35,1.0,2,5)
    for u in (3,9,15): v=P.p(u,.3,-2.2); [B.scatola(-.95,.95,.68,.76,-.24,.24,'legno',.02,lambda X,Y,Z,v=v:v-SU*.3+P.d*X+SU*Y+P.n*Z),B.scatola(-.7,.7,.30,.68,-.17,.17,'pietra',.03,lambda X,Y,Z,v=v:v-SU*.3+P.d*X+SU*Y+P.n*Z)] if not B.lod else None
    for u in ((40.8,61,15.3,32.1,-1,9),(34.5,40.8,30,37.8,-1,11),(37.5,40.8,22.5,30,-1,10),(61,74.5,10,32,-1,7.5),(59.2,62,8.5,10.7,-1,18)): B.urto(*u)
def giro_(p):
    a=sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))); return p if a<0 else p[::-1]
produci('chiesa_rosario',costruisci,ORI,0,IMP+[],None,extra=dict(fronte=round(-pi/2-.31,3),sagrato=[[16.9,18.2],[33.2,37.6],[40.6,14.9]],nota='impronta vera; alzato moderno ricostruito, non rilevato dal vero'))
