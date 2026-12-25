# Scuola materna di Parco Casale come nella foto vera I_079: volume di intonaco grigio chiaro col profilo spezzato a trapezi (i tetti a denti corrono per tutta la lunghezza), una finestra quadrata sulla strada, cancelli e recinzione verdi.
# Locale (rot .1323): +x = strada (est), +z = sud; muro sulla strada a x=10.2 da z=-8.33 (spigolo nord) a z=10.54. y=0 = terreno in (340,-373), circa 45.5; allo spigolo nord il terreno e' a +0.8, a sud a -0.9.
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from luoghi_base import *
import luoghi_base; luoghi_base.occlusione=occlusione_fine
ORI=(340,-373); ROT=.1323; XE,XO,ZN,ZS=10.2,-17.9,-8.33,10.54
PROF=[(0,2.0),(1.1,3.8),(5.0,3.85),(5.6,5.2),(12.6,5.4),(13.35,4.05),(16.6,4.0),(17.1,4.8),(18.87,4.85)]   # u dallo spigolo sud, quota
def prisma(B,x0,x1,z1,prof,est=(),ovest=()):
    L=prof[-1][0]; E=Parete(B,(x1,z1),(x1,z1-L)); O=Parete(B,(x0,z1-L),(x0,z1)); B.passo=1.25
    E.muro([(0,-2.5),(L,-2.5)]+prof[::-1],'grigio',est); O.muro([(0,-2.5),(L,-2.5)]+[(L-u,v) for u,v in prof],'grigio',ovest)
    for (u0,v0),(u1,v1) in zip(prof,prof[1:]): 
        n=V((0,u1-u0,(v1-v0))); k=1 if B.lod else 4
        for q in range(k): a,b=x0+(x1-x0)*q/k,x0+(x1-x0)*(q+1)/k; B.f([(a,v0-.03,z1-u0),(b,v0-.03,z1-u0),(b,v1-.03,z1-u1),(a,v1-.03,z1-u1)],'guaina',n)
        for P,s in ((E,1),(O,-1)):   # scossalina sottile lungo il profilo
            p,q=(P.p(u0 if s>0 else L-u0,v0),P.p(u1 if s>0 else L-u1,v1)); up=(q-p).normalized().cross(P.n); up=up if up.y>0 else -up
            if not B.lod: B.f([p-up*.02+P.n*.04,q-up*.02+P.n*.04,q+up*.05+P.n*.04,p+up*.05+P.n*.04],'scoss',P.n); B.f([p+up*.05+P.n*.04,q+up*.05+P.n*.04,q+up*.05-P.n*.25,p+up*.05-P.n*.25],'scoss',up); B.f([p-up*.02+P.n*.04,q-up*.02+P.n*.04,q-up*.02,p-up*.02],'scoss',-up)
    B.passo=3; return E,O
def finestra(P,u,v,w,h,n=2,pr=.22):
    B=P.B
    if B.lod: B.f([P.p(u-w/2,v,.03),P.p(u+w/2,v,.03),P.p(u+w/2,v+h,.03),P.p(u-w/2,v+h,.03)],'vetrosp',P.n); return
    B.f([P.p(u-w/2,v,-pr+.02),P.p(u+w/2,v,-pr+.02),P.p(u+w/2,v+h,-pr+.02),P.p(u-w/2,v+h,-pr+.02)],'vetrosp',P.n); [P.box(u-w/2+w*k/n-.035,u-w/2+w*k/n+.035,v,v+h,-pr+.02,-pr+.08,'portagr') for k in range(n+1)]; [P.box(u-w/2,u+w/2,q,q+.06,-pr+.02,-pr+.07,'portagr') for q in (v,v+h-.06)]; P.box(u-w/2-.08,u+w/2+.08,v-.07,v,-.02,.07,'cementov',.01)
def costruisci(B):
    fs=lambda *L:[dict(u=u,v=v,w=w,h=h,prof=.22,stile='buio') for u,v,w,h in L]
    E,O=prisma(B,XO,XE,ZS,PROF,est=[dict(u=15.4,v=1.3,w=2.05,h=1.65,prof=.3,stile='buio')]); finestra(E,15.4,1.3,2.05,1.65,1,.3)
    N=Parete(B,(XE,ZN),(XO,ZN)); S=Parete(B,(XO,ZS),(XE,ZS)); hn,hs=PROF[-1][1],PROF[0][1]
    wn=[(u,2.3,1.9,1.3) for u in (3,6.2,12.4,15.6,18.8,24.6)]; N.muro([(0,-2.5),(N.L,-2.5),(N.L,hn),(0,hn)],'grigio',fs(*wn,(9.4,.95,1.6,2.4))); [finestra(N,*w) for w in wn]; finestra(N,9.4,.95,1.6,2.4,2)
    ws=[(u,-.35,2.3,1.75) for u in (2.8,8.4,14,19.6,25.2)]; S.muro([(0,-3.2),(S.L,-3.2),(S.L,hs),(0,hs)],'grigio',fs(*ws)); [finestra(S,*w,3) for w in ws]
    if not B.lod: [S.box(u-.12,u+.12,-3.2,1.2,0,3.2,'grigio') for u in (.12,5.6,11.2,16.8,22.4,27.9)]
    if not B.lod: N.box(0,N.L,hn-.02,hn+.05,-.25,.05,'scoss'); S.box(0,S.L,hs-.02,hs+.05,-.2,.05,'scoss'); [B.tubo(N.p(u,.3,.07),N.p(u,hn,.07),.05,'scoss',6) for u in (.5,14,27.5)]
    # ala ovest (il terreno li' e' piu' alto)
    p2=[(0,3.6),(.9,5.0),(4.6,5.05),(5.2,6.2),(11.2,6.3),(11.9,5.1),(12.9,5.05)]; E2,O2=prisma(B,-34.05,-17.85,-2.6,p2,ovest=fs((3.5,3.2,2.0,1.4),(8.6,3.2,2.0,1.4))); finestra(O2,3.5,3.2,2,1.4); finestra(O2,8.6,3.2,2,1.4)
    N2=Parete(B,(-17.85,-15.5),(-34.05,-15.5)); S2=Parete(B,(-34.05,-2.6),(-17.85,-2.6)); w2=[(u,2.9,2,1.4) for u in (3,8.1,13.2)]; w3=[(u,1.4,2,1.6) for u in (3,8.1,13.2)]
    N2.muro([(0,-1),(N2.L,-1),(N2.L,5.05),(0,5.05)],'grigio',fs(*w2)); S2.muro([(0,-2),(S2.L,-2),(S2.L,3.6),(0,3.6)],'grigio',fs(*w3)); [finestra(N2,*w) for w in w2]; [finestra(S2,*w) for w in w3]
    # tubazioni e chiusini sul muro della strada
    if not B.lod: E.box(17.85,18.6,1.0,1.75,0,.02,'grigio',tono=.93); E.box(13.35,13.5,1.55,1.68,0,.03,'ottone')
    # cancello grande in basso a sud-est, pannello contro il muro, pilastri
    k=lambda x,z:((x-ORI[0])*math.cos(ROT)-(z-ORI[1])*math.sin(ROT),(x-ORI[0])*math.sin(ROT)+(z-ORI[1])*math.cos(ROT)); T0=terra_vera(*ORI); q=lambda x,z:terra_vera(x,z)-T0   # mondo -> locale
    def pil(x,z,l,h): X,Z=k(x,z); y=q(x,z); B.scatola(X-l,X+l,y-1,y+h,Z-l,Z+l,'cementov',.02,senza='b'); B.urto(X-l,X+l,Z-l,Z+l,y-1,y+h)
    def rec(p,r,n,h0,h):   # muretto basso di cemento con la cancellata, a gradoni lungo il terreno
        n=1 if B.lod else n
        for i in range(n):
            a=(p[0]+(r[0]-p[0])*i/n,p[1]+(r[1]-p[1])*i/n); b=(p[0]+(r[0]-p[0])*(i+1)/n,p[1]+(r[1]-p[1])*(i+1)/n); y=max(q(*a),q(*b)) if n>1 else (q(*a)+q(*b))/2; P=Parete(B,k(*a),k(*b),y)
            if h0>.1: 
                for s in (1,-1): B.f([P.p(0,-.9,.1*s),P.p(P.L,-.9,.1*s),P.p(P.L,h0,.1*s),P.p(0,h0,.1*s)],'cementov',P.n*s)
                B.f([P.p(0,h0,-.1),P.p(P.L,h0,-.1),P.p(P.L,h0,.1),P.p(0,h0,.1)],'cementov',SU); [B.f([P.p(u,-.9,-.1),P.p(u,-.9,.1),P.p(u,h0,.1),P.p(u,h0,-.1)],'cementov',P.d*s) for u,s in ((0,-1),(P.L,1))]
            cancellata(B,k(*a),k(*b),y+h0,h); A,E_=k(*a),k(*b); m=max(1,round(P.L/1.6))
            for j in range(m): x0,z0,x1,z1=[A[e]+(E_[e]-A[e])*t for t in (j/m,(j+1)/m) for e in (0,1)]; B.urto(min(x0,x1)-.06,max(x0,x1)+.06,min(z0,z1)-.06,max(z0,z1)+.06,y-1,y+h0+h)
    pil(353.15,-372.6,.18,1.95); pil(357.3,-374.75,.2,1.8); rec((350.45,-372.15),(352.95,-372.55),1,.12,1.75); rec((353.35,-372.7),(355.2,-373.65),1,.06,1.75); rec((355.25,-373.68),(357.1,-374.65),1,.06,1.75)
    rec((353.1,-372.4),(354.4,-363.4),4,.35,1.15); rec((357.35,-374.5),(359.3,-363.4),5,.35,1.15)   # i due lati della rampa che scende a sud
    X,Z=k(358.75,-375.1); y=q(358.75,-375.1); B.scatola(X-.5,X+.5,y-1,y+.62,Z-.55,Z+.55,'cementov',.03,senza='b'); B.scatola(X-.28,X+.1,y+.62,y+1.12,Z+.28,Z+.48,'cementov',.02); B.urto(X-.5,X+.5,Z-.55,Z+.55,y-1,y+.7)
    if not B.lod: B.tubo((X,y+.62,Z),(X,y+.98,Z),.05,'ottone',8); B.tubo((X-.13,y+.9,Z),(X+.13,y+.9,Z),.035,'ottone',6); B.scatola(X+.5,X+.515,y+.1,y+.48,Z-.2,Z+.15,'bianco')
    # cancelletto a nord, montante col citofono, recinzione su muretto bianco
    y=.80; cancellata(B,(10.05,-9.95),(10.05,-8.4),y,1.95,campo=1.6); B.scatola(9.95,10.2,.2,3.2,-10.2,-9.95,'verdecanc',.01,senza='b'); B.scatola(10.2,10.26,2.2,2.5,-10.15,-10.0,'grata')
    for k in range(3): z0,z1=-10.2-3.2*k,-13.4-3.2*k; h=1.35+.45*k; B.scatola(9.95,10.2,-.5,h,z1,z0,'muro',.02,senza='b'); cancellata(B,(10.08,z1),(10.08,z0),h,1.5)
    B.urto(9.95,10.2,-19.8,-8.33,0,3.5)
    P=Parete(B,(10.2,-10.35),(10.2,-12.6)); P.box(.3,2.0,2.05,2.5,.1,.13,'bianco'); B.f([P.p(.32,2.07,.135),P.p(1.98,2.07,.135),P.p(1.98,2.48,.135),P.p(.32,2.48,.135)],'scritta',P.n,[(0,0),(1,0),(1,1),(0,1)])
    k=lambda x,z:((x-ORI[0])*math.cos(ROT)-(z-ORI[1])*math.sin(ROT),(x-ORI[0])*math.sin(ROT)+(z-ORI[1])*math.cos(ROT))   # mondo -> locale
    toppa(B,[(344.6,-383.2),(349.7,-383.4),(349.6,-386.7),(344.6,-386.6)],terra_vera(*ORI),'piastre',.03,k)
    B.urto(XO,XE,ZN,ZS,-3,5.3); B.urto(-34.05,-17.85,-15.5,-2.6,-2,6.2)
    B.porte=[dict(nome='materna',p=[10.15,.73,-9.18],verso=round(pi/2,3),larghezza=1.3)]; B.luci=[[8.5,3.6,ZN-.3]]
MAT['scoss']=(None,1,(.26,.23,.20),.6,.3); MAT['ottone']=(None,1,(.40,.30,.12),.4,.7)
if __name__=='__main__': produci('materna',costruisci,ORI,ROT,[(320.3,-386.0),(321.2,-378.9),(343.9,-382),(344.3,-386.9),(347.0,-386.9),(346.0,-393.2),(348.6,-393.2),(349.7,-382.4),(350.9,-373.3),(360.6,-377.6),(361.4,-363.2),(351.8,-363.2),(322.8,-360.1),(321.0,-373.2),(305.9,-371.1),(304.2,-383.9)],None,extra=dict(fronte=round(pi/2,3),nota='Scuola materna dalla foto vera I_079; facciata sulla strada verso est; impronta allargata per togliere casetta 2754 e muretti della carta che qui sono rifatti'))
