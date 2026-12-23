# Municipio: impronta vera (edificio 47 della mappa, grande corpo spezzato). Coordinate mondo. Fronte principale a sud, angolo ovest.
import sys; sys.path.insert(0,'/home/user/chatbotai/game/strumenti/blender')
from luoghi_base import *
IMP=json.load(open('/home/user/chatbotai/game/src/mappa.json'))['edifici'][47]['p']; ORI=(58,-280)
def giro(p):
    a=sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))); return p if a<0 else p[::-1]
def costruisci(B):
    B.passo=2.4; q=giro([tuple(p) for p in IMP]); 
    # tolgo i vertici piu' vicini di 1 m
    q=[p for i,p in enumerate(q) if math.dist(p,q[i-1])>1.05]; H1,H=4.2,8.3
    for i in range(len(q)):
        P=Parete(B,q[i],q[(i+1)%len(q)]); F=[]; fronte=P.n.z>.95 and P.L>11 and P.p(P.L/2,0).x<66
        n=int(P.L/3.05); 
        if fronte: n=0
        for k in range(n):
            u=P.L*(k+.5)/n; F.append(dict(u=u,v=1.0,w=1.35,h=1.9,arco=.2,prof=.28,nu=2,trav=[1.25],telaio='legno',dav=1)); F.append(dict(u=u,v=H1+.95,w=1.25,h=1.95,prof=.28,nu=2,trav=[1.25],telaio='legno',dav=1))
        if fronte:
            C=P.L/2; F=[dict(u=C+s*3.05,v=.45,w=2.1,h=3.2,arco='tondo',prof=.9,stile='vetrata',telaio='legno',nu=2,trav=[2.15]) for s in (-1,1)]+[dict(u=C,v=.45,w=2.1,h=3.2,arco='tondo',prof=.9,stile='porta')]+[dict(u=C+s*3.05,v=H1+.35,w=1.35,h=2.6,prof=.3,nu=2,trav=[1.9],telaio='legno') for s in (-1,0,1)]
        B.semplice=not fronte; P.muro(H,'intonaco',F,sotto=2.5); 
        for f in F: P.mostra(f,.18,.06,'pietra',mens=f['v']>H1 and fronte,dav=not fronte,chiave=bool(f.get('arco')))
        if P.L>9: P.cantonali(H-.4,'pietra',.6,.42,.05,'ab',.9)
        if not fronte: P.box(0,P.L,-2.5,.85,0,.07,'pietra',.03)
        else:
            us=[0,C-4.3,C-1.85,C-1.2,C+1.2,C+1.85,C+4.3,P.L]
            for u0,u1 in ((0,C-4.3),(C+4.3,P.L)): P.box(u0,u1,-2.5,.95,0,.07,'pietra',.03)
            for s in (-1.53,1.53,-4.6,4.6): P.lesena(C+s,.62,.45,H1-.1,.14,'pietra')
            P.balcone(C,H1+.33,8.6,1.35,'pietra',True); P.fascia(C-1.9,C+1.9,H1+3.35,[(0,0),(.1,.03),(.2,.10),(.2,.2),(0,.24)],'pietra')
            # targa e attico con orologio
            P.box(C-1.75,C+1.75,H1+3.28,H1+3.78,0,.12,'pietra',.02); B.f([P.p(C-1.65,H1+3.33,.125),P.p(C+1.65,H1+3.33,.125),P.p(C+1.65,H1+3.73,.125),P.p(C-1.65,H1+3.73,.125)],'scritta',P.n,[(0,0),(1,0),(1,1),(0,1)])
            y0=H+1.0; at=[(C-2.4,y0),(C+2.4,y0),(C+2.4,y0+.9)]+[(C+2.0*math.cos(pi*k/14),y0+.95+1.25*math.sin(pi*k/14)) for k in range(15)]+[(C-2.4,y0+.9)]
            for t in triangola(at,[],3): B.f([P.p(a,b,.05) for a,b in t],'intonaco',P.n); B.f([P.p(a,b,-.4) for a,b in t],'intonaco',-P.n)
            P.curva(at[2:],.2,-.42,.16,'pietra'); r=.72; cy=y0+1.05; Z=lambda R,z:[P.p(C+R*math.cos(2*pi*k/28),cy+R*math.sin(2*pi*k/28),z) for k in range(28)]; B.f(Z(r,.08),'bianco',P.n); P.curva([(C+r*math.cos(2*pi*k/28),cy+r*math.sin(2*pi*k/28)) for k in range(28)],.14,0,.16,'pietra',True)
            if not B.lod:
                for k in range(12): a=2*pi*k/12; P.curva([(C+.5*math.cos(a),cy+.5*math.sin(a)),(C+.61*math.cos(a),cy+.61*math.sin(a))],.045,.08,.09,'ferro')
                for a,l in ((pi*.62,.44),(pi*.1,.32)): P.curva([(C,cy),(C+l*math.cos(a),cy+l*math.sin(a))],.05,.08,.10,'ferro')
            # tre bandiere sul balcone: Italia, Europa, Puglia (campo semplice)
            for s,cc in ((-1.55,('blu',)),(0,('bverde','bianco','brosso')),(1.55,('stoffa',))):
                a,b=P.p(C+s,H1+1.35,1.25),P.p(C+s,H1+3.6,2.55); B.tubo(P.p(C+s,H1+1.0,1.05),b,.028,'legno',7); d=(b-a).normalized(); nn=len(cc); K=1 if B.lod else 8
                T=lambda t,h:b-d*(.05+1.15*h)+(-SU*.86+P.n*.10)*(1.65*t)*(1)+P.d*(.16*math.sin(t*7+s+h*2)*t)+P.d*.28*t
                for j in range(nn):
                    for k in range(K):
                        t0,t1=(j+k/K)/nn,(j+(k+1)/K)/nn; 
                        for h0,h1 in ((0,.5),(.5,1)): B.f([T(t0,h0),T(t1,h0),T(t1,h1),T(t0,h1)],cc[j])
            # gradini
            for k in range(3): p=[P.p(C-5.2-.32*k,0,0),P.p(C+5.2+.32*k,0,0),P.p(C+5.2+.32*k,0,1.7+.32*k),P.p(C-5.2-.32*k,0,1.7+.32*k)]; x=[v.x for v in p]; z=[v.z for v in p]; P.box(C-5.2-.32*k,C+5.2+.32*k,-.6,.45-.15*k,0,1.7+.32*k,'pietra',.02); B.piani.insert(0,[min(x),min(z),max(x),max(z),round(.45-.15*k,2)])
            for s in (-1,1): v=P.p(C+s*4.75,.45,.8); B.vaso(v.x,v.z,.45,.36,.6,0,.55,1.1); P.lanterna(C+s*1.53,2.5,.5)
            d=P.p(C,.45,0); B.porte=[dict(nome='comune',p=[d.x,.45,d.z],verso=round(math.atan2(P.n.x,P.n.z),3),larghezza=2.1)]
    B.cornicione(q,H1,[(0,0),(.06,0),(.10,.08),(.16,.12),(.16,.24),(0,.32)],'pietra',True); B.cornicione(q,H-.5,[(0,0),(.05,0),(.08,.14),(.18,.22),(.36,.34),(.46,.40),(.46,.54),(0,.62)],'pietra',True)
    B.cornicione(q,H+.05,[(0,0),(0,.85),(.07,.87),(.07,.98),(-.3,.98),(-.3,0)],'intonaco',True); B.piano(q,H+.1,'lastre',passo=6)
    for x0,x1,z0,z1 in ((48,95,-296.5,-277),(49.5,64,-318,-296.5),(45.5,51,-300,-290)): B.urto(x0,x1,z0,z1,-1,9)
MAT.update({'blu':(None,1,(.015,.05,.30),.9,0),'bverde':(None,1,(.0,.22,.07),.9,0),'brosso':(None,1,(.55,.02,.03),.9,0)})
produci('comune',costruisci,ORI,0,IMP,None,extra=dict(fronte=0,nota='grande edificio pubblico della mappa: facciata municipale ricostruita, non rilevata dal vero'))
