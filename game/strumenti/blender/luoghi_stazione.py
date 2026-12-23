# Ex stazione di Palagianello: fabbricato a due piani, ocra e pietra. Locale: +z = lato binari (sud). Impronta vera 22,7 x 10,5.
import sys; sys.path.insert(0,'/home/user/chatbotai/game/strumenti/blender')
from luoghi_base import *
ORI=(-112.35,-224.8); ROT=.022
def costruisci(B):
    B.semplice=True; hx,hz=11.35,5.25; S=.18; H1,H=4.7,8.9
    B.scatola(-hx-.9,hx+.9,-.6,S,-hz-.9,hz+3.4,'lastre',.03); B.piani.append([-hx-.9,-hz-.9,hx+.9,hz+3.4,S])
    lati=[((-hx,hz),(hx,hz)),((hx,hz),(hx,-hz)),((hx,-hz),(-hx,-hz)),((-hx,-hz),(-hx,hz))]
    for i,(a,b) in enumerate(lati):
        P=Parete(B,a,b,S); n=7 if i%2==0 else 3; F=[]
        for k in range(n):
            u=P.L*(k+.5)/n; porta=(i%2==0 and k in(1,3,5)); F.append(dict(u=u,v=.02 if porta else .95,w=1.35,h=3.1 if porta else 2.17,arco='tondo',prof=.32,stile='porta' if porta else 'finestra',nu=2,trav=[1.5],telaio='legno'))
            F.append(dict(u=u,v=H1+.95,w=1.05,h=1.95,arco=.16,prof=.26,nu=2,trav=[1.25],pers=1 if (k+i)%3 else 0,dav=1))
        P.muro(H,'ocra',F); [P.mostra(f,.20,.07,'pietra',chiave=f.get('arco')=='tondo') for f in F]
        P.cantonali(H-.5,'pietra',.75,.40,.06,'ab',.0); d=[f for f in F if f['stile']=='porta'] if 0 else [f for f in F if f.get('stile')=='porta']; us=[0]+[x for f in d for x in (f['u']-.9,f['u']+.9)]+[P.L]
        for u0,u1 in zip(us[::2],us[1::2]): P.box(u0,u1,0,.75,0,.09,'pietra',.03)
        if i==0:
            P.box(P.L/2-1.7,P.L/2+1.7,H1+3.18,H1+3.72,0,.10,'pietra',.02); B.f([P.p(P.L/2-1.6,H1+3.23,.11),P.p(P.L/2+1.6,H1+3.23,.11),P.p(P.L/2+1.6,H1+3.67,.11),P.p(P.L/2-1.6,H1+3.67,.11)],'scritta',P.n,[(0,0),(1,0),(1,1),(0,1)])
        if i==2: P.balcone(P.L/2,H1+.9,2.4,.9); 
        if i%2==1: B.f([P.p(P.L/2-1.3,3.75,.05),P.p(P.L/2+1.3,3.75,.05),P.p(P.L/2+1.3,4.1,.05),P.p(P.L/2-1.3,4.1,.05)],'scritta',P.n,[(0,0),(1,0),(1,1),(0,1)])
    q=[l[0] for l in lati]
    B.cornicione(q,S+H1,[(0,0),(.07,.0),(.12,.08),(.18,.12),(.18,.24),(0,.32)],'pietra',True); B.cornicione(q,S+H-.55,[(0,0),(.06,0),(.08,.12),(.08,.30),(.20,.36),(.34,.44),(.48,.50),(.48,.64),(0,.74)],'pietra',True)
    B.cornicione(q,S+H+.1,[(.0,0),(.0,.75),(.07,.77),(.07,.88),(-.32,.88),(-.32,.0)],'ocra',True); B.piano([(-hx+.2,-hz+.2),(hx-.2,-hz+.2),(hx-.2,hz-.2),(-hx+.2,hz-.2)],S+H+.12,'lastre')
    for x in (-7,6.5): B.scatola(x-.4,x+.4,S+H,S+H+2.0,-.5,.5,'ocra',.02); B.scatola(x-.5,x+.5,S+H+2.0,S+H+2.12,-.6,.6,'pietra',.02)
    # pensilina in ferro e vetro verso i binari
    P=Parete(B,(-hx,hz),(hx,hz),S); y=4.15
    for i in range(6): 
        x=-hx+1.6+i*(2*hx-3.2)/5; B.tornio((x,S,hz+2.6),[(.16,0),(.16,.12),(.09,.2),(.075,.5),(.06,3.3),(.10,3.4),(.12,3.5)],'ferro',10); B.tubo((x,S+3.55,hz+2.75),(x,S+3.95,hz),.045,'ferro',6); B.urto(x-.12,x+.12,hz+2.5,hz+2.7,0,3.6)
        if not B.lod:
            for s in (-1,1): p=[V((x+s*(1.0-1.0*math.cos(t)),S+3.5-1.0*(1-math.sin(t)),hz+2.6)) for t in [pi/2*j/6 for j in range(7)]]; [B.tubo(a,b,.022,'ferro',4) for a,b in zip(p,p[1:])]
    B.scatola(-hx+.6,hx-.6,S+3.48,S+3.6,hz+2.55,hz+2.65,'ferro'); B.f([(-hx+.4,S+3.98,hz),(hx-.4,S+3.98,hz),(hx-.4,S+3.56,hz+3.1),(-hx+.4,S+3.56,hz+3.1)],'cornice',SU,None,.8); B.f([(-hx+.4,S+3.94,hz),(hx-.4,S+3.94,hz),(hx-.4,S+3.52,hz+3.1),(-hx+.4,S+3.52,hz+3.1)],'bianco',-SU)
    if not B.lod:
        for i in range(76): x=-hx+.4+i*(2*hx-.8)/76; w=(2*hx-.8)/76; B.f([(x,S+3.3,hz+3.12),(x+w/2,S+3.18,hz+3.12),(x+w,S+3.3,hz+3.12),(x+w,S+3.6,hz+3.12),(x,S+3.6,hz+3.12)],'verdeferro',(0,0,1)); B.f([(x,S+3.3,hz+3.10),(x+w/2,S+3.18,hz+3.10),(x+w,S+3.3,hz+3.10),(x+w,S+3.6,hz+3.10),(x,S+3.6,hz+3.10)],'verdeferro',(0,0,-1))
        # orologio a doppia faccia, panche, lanterne
        for s in (-1,1): c=V((0,S+2.95,hz+1.6+s*.07)); B.f([c+V((.3*math.cos(t),.3*math.sin(t),0)) for t in [2*pi*j/20 for j in range(20)]],'bianco',(0,0,s)); B.tubo(c+V((0,0,s*.005)),c+V((.12,.14,s*.005)),.012,'ferro',4); B.tubo(c+V((0,0,s*.005)),c+V((-.02,.25,s*.005)),.009,'ferro',4)
        B.tornio((0,0,0),[(.33,-.075),(.33,.075)],'ferro',20,lambda x,yy,z:V((x,S+2.95+z,hz+1.6+yy))); B.tubo((0,S+3.28,hz+1.6),(0,S+3.75,hz+1.6),.025,'ferro')
        for x in (-6.4,6.4,-1.65): 
            for k in range(4): B.scatola(x-.9,x+.9,S+.44,S+.47,hz+.25+k*.11,hz+.33+k*.11,'legno',.008)
            for k in range(3): B.scatola(x-.9,x+.9,S+.6+k*.13,S+.7+k*.13,hz+.14,hz+.17,'legno',.008)
            for s in (-.75,.75): B.scatola(x+s-.025,x+s+.025,S,S+.44,hz+.2,hz+.62,'ferro'); B.scatola(x+s-.025,x+s+.025,S+.44,S+.95,hz+.17,hz+.21,'ferro')
        for x,z,q_ in ((-hx+.5,hz+.6,2),(hx-.5,hz+.6,2),(-1.7,-hz-.5,0),(1.7,-hz-.5,0)): B.vaso(x,z,S,.32,.55,q_,.5,.8)
    for u in (4.9,17.8): P.lanterna(u,2.6)
    Q=Parete(B,(hx,-hz),(-hx,-hz),S); Q.lanterna(9.6,2.7); Q.lanterna(13.1,2.7)
    B.urto(-hx,hx,-hz,hz,0,9.8); B.porte=[dict(nome='stazione',p=[0,S,hz],verso=0,larghezza=1.35),dict(nome='stazione',p=[0,S,-hz],verso=pi,larghezza=1.35)]
MAT['verdeferro']=(None,1,(.012,.06,.035),.5,.2)
produci('stazione',costruisci,ORI,ROT,[[-100.9,-219.8],[-123.6,-219.3],[-123.8,-229.8],[-101.1,-230.3]],0,extra=dict(fronte=0,nota='+z locale = lato binari (sud), pensilina; lato strada a nord'))
