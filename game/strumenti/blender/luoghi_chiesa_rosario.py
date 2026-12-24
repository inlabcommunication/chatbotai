# Chiesa Maria SS. del Rosario: rifatta sulle foto vere 23, 88, 89 (misure prese con le foto tarate: gronda a quota 27, spigolo 27,85, tamburi, gradoni, campanile alto 26 m). Coordinate mondo, quote vere.
import sys; sys.path.insert(0,'/home/user/chatbotai/game/strumenti/blender')
from luoghi_chiese_base import *
IMP=[(15.0,17.7),(36.6,12.7),(41.2,12.4),(59.2,8.6),(60.4,7.9),(61.9,8.6),(62,10.4),(67.6,9.2),(68.8,14.4),(72.7,13.5),(75.3,24.6),(75.4,32.7),(64.4,38.6),(62.6,36.2),(36,42.4),(33.2,40.4)]   # edificio (casa 2161 della pianta) piu' sagrato e aiuole
NW,SW=(40.6,15.2),(33.0,39.4); T_=((SW[0]-NW[0])/25.365,(SW[1]-NW[1])/25.365); I_=(T_[1],-T_[0])   # lungo il bordo verso la piazza; dentro
W=lambda d,i:(NW[0]+T_[0]*d+I_[0]*i,NW[1]+T_[1]*d+I_[1]*i)
EN=(.978,-.207); NN=(.207,.978); N_=lambda e,i:(NW[0]+EN[0]*e+NN[0]*i,NW[1]+EN[1]*e+NN[1]*i)
ES=(.9743,-.2252); NS=(-.2252,-.9743); S_=lambda e,i:(SW[0]+ES[0]*e+NS[0]*i,SW[1]+ES[1]*e+NS[1]*i)
def incrocio(p,u,q,v): k=((q[0]-p[0])*v[1]-(q[1]-p[1])*v[0])/(u[0]*v[1]-u[1]*v[0]); return (p[0]+u[0]*k,p[1]+u[1]*k)
def taglia(P,lato): # tiene la parte dove lato(p)>=0
    R=[]
    for a,b in zip(P,P[1:]+P[:1]):
        x,y=lato(a),lato(b)
        if x>=0: R.append(a)
        if (x>=0)!=(y>=0): t=x/(x-y); R.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
    return R
ROT=round(math.atan2(-I_[0],-I_[1]),4); dentro_=lambda p:(p[0]-NW[0])*I_[0]+(p[1]-NW[1])*I_[1]
F=19.75; SOF=24.9
def costruisci(B):
    p3=lambda q,y:V((q[0],y,q[1])); mix=lambda a,b,t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
    # ---- la vela
    Ic=incrocio(N_(0,3.6),EN,W(0,2.6),T_); Is=incrocio(S_(0,2.4),ES,W(0,2.6),T_); dc=(Ic[0]-NW[0])*T_[0]+(Ic[1]-NW[1])*T_[1]; ds=(Is[0]-NW[0])*T_[0]+(Is[1]-NW[1])*T_[1]
    bis=(I_[0]+NN[0],I_[1]+NN[1]); L=math.hypot(*bis); bis=(bis[0]/L,bis[1]/L); add=lambda p,v,k:(p[0]+v[0]*k,p[1]+v[1]*k)
    yw=lambda d:27.0+.85*math.exp(-d/1.15); S=[]
    for e in (19,16,12.5,9,6,4.4): y=27.85-.02*max(0,e-13); S.append([p3(N_(e,0),y),p3(N_(e,.05),y-.16),p3(N_(e,.8),y-1.0),p3(N_(e,1.7),y-1.85),p3(N_(e,2.6),y-2.45),p3(N_(e,3.6),SOF)])
    for r,f,yf,yr,inn in [(N_(3.2,0),N_(3.2,.1),27.62,27.85,N_(max(3.2,(Ic[0]-NW[0]-NN[0]*3.6)/EN[0]),3.6)),(N_(2.2,0),add(N_(2.2,0),NN,.55),27.1,27.85,Ic),(N_(1.2,0),add(N_(1.2,0),NN,.9),26.45,27.85,Ic),(N_(.4,0),add(N_(.4,0),bis,1.0),25.9,27.85,Ic),(NW,add(NW,bis,.98),25.62,27.85,Ic)]+[(W(d,0),W(d+.1,i),yf,yw(d),W(max(d,dc),2.6)) for d,i,yf in ((.45,.85,25.32),(1.1,.7,24.98),(2.1,.58,24.7),(3.5,.5,24.52),(6,.46,24.45),(10,.45,24.45),(14.5,.4,24.5),(18.5,.3,24.66))]+[(W(d,0),W(d,i),yf,yw(d),W(min(d,ds),2.6)) for d,i,yf in ((22,.12,24.95),(25.365,0,25.2))]:
        S.append([p3(r,yr),p3(f,yf),*[p3(mix(f,inn,t),yf+(SOF-yf)*(1-(1-t)**(1.7 if yf>25.3 else 1))) for t in (.33,.66)],p3(inn,SOF),p3(inn,SOF)])
    fuori=lambda c:V((c.x-50,-3.5,c.z-25)) if c.y>25.4 else V((c.x-50,-60,c.z-25)).normalized()
    for A,C in zip(S,S[1:]):
        for i in range(5):
            q=[A[i],A[i+1],C[i+1],C[i]]; c=sum(q,V((0,0,0)))/4; g=V((c.x-55,0,c.z-24)).normalized(); B.f(q,'ch_vela',g*(1 if i==0 else .35)+V((0,-.25 if i==0 else -1,0)))
    # bordo sud: fascia dritta
    for e0,e1 in ((0,9),(9,18),(18,27),(27,38)):
        a,b=S_(e0,0),S_(e1,0); y0,y1=27.0+.01*e0,27.0+.01*e1; B.f([p3(a,25.2),p3(b,25.2),p3(b,y1),p3(a,y0)],'ch_vela',(-NS[0],0,-NS[1])); c,d=(S_(e1,2.4),S_(max(e0,(Is[0]-SW[0]-NS[0]*2.4)/ES[0]),2.4)); B.f([p3(a,25.2),p3(b,25.2),p3(c,SOF),p3(d,SOF)],'ch_vela',(0,-1,0))
    rim=[N_(19,0),N_(9,0),N_(3.2,0),N_(1.2,0),NW,W(.45,0),W(1.1,0),W(2.1,0),W(3.5,0),W(10,0),SW,S_(18,0),S_(38,0)]; ry=[27.73,27.85,27.85,27.85,27.85]+[yw(d) for d in (.45,1.1,2.1,3.5,10)]+[27.0,27.18,27.38]
    din=rientra(rim+[(68.5,14.7)],.28)[:-1]
    for i in range(len(rim)-1): B.f([p3(rim[i],ry[i]),p3(rim[i+1],ry[i+1]),p3(din[i+1],ry[i+1]),p3(din[i],ry[i])],'ch_vela',SU); B.f([p3(din[i],ry[i]),p3(din[i+1],ry[i+1]),p3(din[i+1],26.7),p3(din[i],26.7)],'ch_vela',(55-din[i][0],0,24-din[i][1]))
    B.piano(din+[(67,16)],26.72,'ch_bianco',passo=9)
    for a,b,d0,d1 in ((3,17,3.2,9.6),(3.6,20,12.6,16.4)):   # pannelli solari veri: due campi
        for k in range(4 if d0<5 else 3): z=d0+k*1.72; q=[N_(a-z*.27,z+1.2),N_(b-z*.1,z+1.2),N_(b-z*.1,z+2.7),N_(a-z*.27,z+2.7)]; B.f([p3(q[0],27.0),p3(q[1],27.0),p3(q[2],26.82),p3(q[3],26.82)],'pannello',SU)
    B.piano([N_(19,3.6),N_(9,3.6),N_(4.4,3.6),Ic,W(10,2.6),Is,S_(18,2.4),S_(38,2.4)],SOF,'ch_vela',su=False,passo=6)
    # ---- volumi di intonaco crema sotto la vela
    def tamburo(c,r,y0,yt,n):
        P=B.arco(c,r,0,2*pi,n if not B.lod else n//2); B.parete(P,y0,yt,'ch_crema',verso=c); P2=B.arco(c,r-.22,0,2*pi,n if not B.lod else n//2)
        for a,b,d,e in zip(P,P[1:],P2[1:],P2): B.f([p3(a,yt),p3(b,yt),p3(d,yt),p3(e,yt)],'ch_crema',SU)
        B.parete(P2,yt,SOF+.02,'ch_vetro',verso=c)
        if not B.lod:
            for a in P2[::1]: d=V((a[0]-c[0],0,a[1]-c[1])).normalized(); w=V((-d.z,0,d.x)); o=p3(a,0); B.f([o+w*.035+d*.03+SU*yt,o-w*.035+d*.03+SU*yt,o-w*.035+d*.03+SU*SOF,o+w*.035+d*.03+SU*SOF],'ch_infissi',d)
    c1,c2=(43.5,17.0),(41.27,32.17); tamburo(c1,2.4,18.4,24.05,28); tamburo(c2,3.85,17.6,24.38,44)
    B.parete([W(2.6,3.0),W(4.15,3.0),W(4.15,7.3)],F-.1,SOF,'ch_crema',verso=W(2.6,7))
    B.scatola(4.5,5.35,F,SOF,4.2,4.8,'ch_vela',.02,lambda x,y,z:p3(W(x,z),y))
    # vetrata d'ingresso arretrata: porte sotto, sopraluce grande, trave in mezzo
    a,b=W(4.15,7.2),W(12.6,7.2); P=Parete(B,a,b,0); G=lambda u0,u1,v0,v1,w0,w1,m:P.box(u0,u1,v0,v1,w0*sg,w1*sg,m) if sg>0 else B.scatola(u0,u1,v0,v1,min(-w0,-w1),max(-w0,-w1),m,0,P.T)
    sg=1 if (P.n.x*-I_[0]+P.n.z*-I_[1])>0 else -1; est=P.n*sg; L=P.L
    B.f([P.p(0,20.0),P.p(L,20.0),P.p(L,SOF),P.p(0,SOF)],'ch_vetro',est); G(0,L,22.55,22.85,0,.16,'ch_infissi'); G(0,L,20.0,20.10,0,.07,'ch_infissi'); G(0,L,SOF-.12,SOF,0,.07,'ch_infissi')
    if not B.lod:
        for k in range(9): u=L*k/8; G(u-.045,u+.045,20.0,22.6,0,.09,'ch_infissi'); 
        for k in range(5): u=L*k/4; G(u-.04,u+.04,22.8,SOF,0,.08,'ch_infissi')
        for k in range(8): u=L*(k+.5)/8; G(u-L/16+.1,u+L/16-.1,21.0,21.06,.03,.09,'ch_infissi')
        for k in (3,5): u=L*k/8; G(u-.10,u-.07,20.9,21.5,.09,.14,'ferro'); G(u+.07,u+.10,20.9,21.5,.09,.14,'ferro')
        for u in (2.4,6): c=P.p(u,SOF-.012)+est*1.8; B.quad(c+P.d*.35+est*.12,c-P.d*.35+est*.12,c-P.d*.35-est*.12,c+P.d*.35-est*.12,'luce',-SU)
    for u in (2.4,6): c=P.p(u,SOF-.3)+est*1.8; B.luci.append([c.x,c.y,c.z])
    d=P.p(L*.5,20.0)+est*.05; B.porte=[dict(nome='chiesa_rosario',p=[d.x,20.0,d.z],verso=round(math.atan2(est.x,est.z),3),larghezza=3.2)]
    # muro nord con lesene e finestrone a nastro sotto la vela, muro sud
    def fianco(Q,e0,e1,off,y0,yt,passo,verso):
        n=round((e1-e0)/passo)
        for k in range(n):
            u0,u1=e0+(e1-e0)*k/n,e0+(e1-e0)*(k+1)/n; s_=.0 if k%2 else .45; B.parete([Q(u0,off+s_),Q(u1,off+s_)],y0,yt,'ch_crema',verso=verso)
            if s_ or 1: 
                for u in (u0,u1): B.parete([Q(u,off),Q(u,off+.45)],y0,yt,'ch_crema',verso=Q((u0+u1)/2,off) if s_==0 else Q(u+(3 if u==u1 else -3),off))
            B.parete([Q(u0,off+.5),Q(u1,off+.5)],yt,SOF,'ch_vetro',verso=verso); B.f([p3(Q(u0,off+s_),yt),p3(Q(u1,off+s_),yt),p3(Q(u1,off+.5),yt),p3(Q(u0,off+.5),yt)],'ch_crema',SU)
            if not B.lod:
                for j in range(4): u=u0+(u1-u0)*j/4; q=p3(Q(u,off+.47),0); w=p3(Q(u+.07,off+.47),0); B.f([q+SU*yt,w+SU*yt,w+SU*SOF,q+SU*SOF],'ch_infissi',p3(Q(u,-9),0)-p3(Q(u,0),0))
    fianco(N_,3.9,18.4,3.1,18.2,24.15,2.42,N_(10,12)); fianco(S_,9.5,36,2.3,17.0,24.15,3.3,S_(20,12))
    # ---- presbiterio alto con volta, ala nord-est, ala bassa a sud-est
    B.blocco([(61.6,10.7),(67.4,9.6),(68.6,14.9),(62.5,16.2)],18,25.6,'ch_crema','ch_guaina')
    A0,A1,E0,E1=(66.4,14.9),(68.6,28.4),(72.6,13.8),(75.0,26.6); n=5 if B.lod else 10; sec=[]
    for k in range(n+1): t=k/n; y=25.2+6.6*math.sqrt(max(0,1-t**2.2)); sec.append([p3(mix(A0,E0,t),y),p3(mix(A1,E1,t),y)])
    for a,b in zip(sec,sec[1:]): B.f([a[0],a[1],b[1],b[0]],'ch_bianco',V((b[0].y-a[0].y>-1 and .2 or 1,1,0)))
    for j,q in ((0,-1),(1,1)): 
        for a,b in zip(sec,sec[1:]): B.f([V((a[j].x,17.4,a[j].z)),V((b[j].x,17.4,b[j].z)),b[j],a[j]],'ch_crema',(0,0,q))
    B.parete([A0,A1],24,31.8,'ch_bianco',verso=(72,20)); B.parete([E0,E1],17.4,25.2,'ch_crema',verso=(66,20))
    if not B.lod:
        P=Parete(B,A0,A1,0); s2=1 if P.n.x<0 else -1
        for k in range(11): u=1.2+k*1.1; o=P.n*s2*.02; B.f([P.p(u,29.0)+o,P.p(u+.35,29.0)+o,P.p(u+.35,29.7)+o,P.p(u,29.7)+o],'ch_infissi',P.n*s2)
    bas=[(64.2,38.1),(75,32.5),(72.5,27.6),(68.5,30.4),(61,32.1)]; g=giro_(bas); B.piano(bas,21.5,'ch_guaina',passo=9)
    for a,b in zip(g,g[1:]+g[:1]): P=Parete(B,a,b,0); n=int(P.L/3); P.muro([(0,16.9),(P.L,16.9),(P.L,21.8),(0,21.8)],'ch_crema',[dict(u=P.L*(k+.5)/n,v=18.8,w=1.2,h=1.4,prof=.2,telaio='ch_infissi') for k in range(n)] if P.L>6 else [])
    # ---- campanile: due gusci bianchi arrotondati, fessura scura con la croce, corona di feritoie
    TX,TZ,r=60.85,(8.3,13.7),1.15; m=6 if B.lod else 14
    nord=[(TX-r,10.95),(TX-r,TZ[0]+r)]+[(TX-r*math.cos(pi*k/m),TZ[0]+r-r*math.sin(pi*k/m)) for k in range(1,m)]+[(TX+r,TZ[0]+r),(TX+r,10.95)]; sud=[(x,TZ[0]+TZ[1]+.4-z) for x,z in nord]; ZS=(10.95,11.45)
    for G_ in (nord,sud):
        c=(TX,sum(q[1] for q in G_)/len(G_)); B.parete(G_,17.6,42.1,'ch_bianco',verso=c); B.parete([G_[0],G_[-1]],17.6,45.1,'ch_bianco',verso=c); B.parete(G_,44.55,45.1,'ch_bianco',verso=c); B.piano(G_,45.1,'ch_bianco',passo=9); B.piano(G_,42.1,'ch_bianco',passo=9); B.piano(G_,44.55,'ch_bianco',su=False,passo=9)
        # feritoie: pieni e vuoti lungo il guscio
        P=[];tot=0
        for a,b in zip(G_,G_[1:]): L=math.dist(a,b); n=max(1,round(L/.14)); P+=[mix(a,b,k/n) for k in range(n)]
        P.append(G_[-1]); c3=V((c[0],0,c[1])); k=0; pieno,vuoto=(3,2) if not B.lod else (99,0)
        while k<len(P)-1:
            q=P[k:min(len(P),k+pieno+1)]; din_=[(p[0]+(c[0]-p[0])*.16,p[1]+(c[1]-p[1])*.16) for p in q]; B.parete([q[0],q[-1]] if not B.lod else q,42.1,44.55,'ch_bianco',verso=c)
            if not B.lod: B.parete([q[0],din_[0]],42.1,44.55,'ch_bianco',verso=q[-1]); B.parete([q[-1],din_[-1]],42.1,44.55,'ch_bianco',verso=q[0])
            k+=pieno+vuoto
        B.parete([(p[0]+(c[0]-p[0])*.3,p[1]+(c[1]-p[1])*.3) for p in G_[1:-1]],42.1,44.55,'ch_infissi',verso=c)
    for s in (-1,1):
        x=TX+s*(r-.3); B.f([V((x,17.6,ZS[0])),V((x,17.6,ZS[1])),V((x,44.6,ZS[1])),V((x,44.6,ZS[0]))],'ch_vetro',(s,0,0)); X=TX+s*(r+.02); cr=lambda z0,z1,y0,y1:B.scatola(min(X-s*.2,X+s*.1),max(X-s*.2,X+s*.1),y0,y1,z0,z1,'ch_infissi',.01)
        cr(11.08,11.32,37.4,42.0); cr(10.45,11.95,39.75,40.05)
        if not B.lod:
            for k in range(11): B.scatola(min(x,x+s*.1),max(x,x+s*.1),20+k*1.6,20.12+k*1.6,ZS[0],ZS[1],'ch_infissi')
    # ---- sagrato: pianale e quattro gradoni larghi paralleli alla gronda, cordolo verso strada
    HW,HE,NNp=(15.8,18.3),(33.3,38.7),(41.0,13.3); Q=[HW,HE,W(26,3),W(-3.4,3),NNp]; lim=[(9,.9,F),(.9,-1.1,F-.15),(-1.1,-4.4,F-.30),(-4.4,-8.0,F-.45),(-8.0,-17.5,F-.60),(-17.5,-40,F-.60)]
    for k,(i1,i0,y) in enumerate(lim):
        if k==0: pol=[W(-1.4,.9),W(24.6,.9),S_(4,.5),S_(36,.5),S_(36,3),W(14,9),N_(9,4),N_(4.6,1.2)]
        else: pol=taglia(taglia(Q,lambda p,i0=i0:dentro_(p)-i0),lambda p,i1=i1:i1-dentro_(p))
        if len(pol)<3: continue
        if k==5: # la punta scende dolce fino alla strada
            yy=lambda x,z:F-.60-.055*max(0,-17.5-dentro_((x,z))); B.piano(pol,yy,'ch_lastre',passo=3.5)
            for j in range(6): 
                q=taglia(taglia(pol,lambda p:-17.5-j-dentro_(p)),lambda p:dentro_(p)+18.5+j)
                if len(q)>2: B.calpesta(q,F-.60-.055*(j+.5),9)
            continue
        B.piano(pol,y,'ch_lastre',passo=3.5); B.parete(giro_(pol),y-.16,y,'ch_lastre',True,tono=.5)
        B.calpesta(pol,y)
        if k: B.calpesta(taglia(pol,lambda p,i1=i1:dentro_(p)-i1+.3),y+.075,9)
        for a,b in zip(pol,pol[1:]+pol[:1]): # fianchi fino a terra solo sui bordi esterni
            est_=lambda p:min(dist(p,HW,HE),dist(p,HW,NNp),dist(p,S_(3,.5),S_(37,.5)))<.12
            if est_(a) and est_(b): B.parete([a,b],16.9,y-.16,'ch_crema',verso=(sum(p[0] for p in pol)/len(pol),sum(p[1] for p in pol)/len(pol)))
    B.blocco([W(4.2,2.7),W(12.9,2.7),W(12.9,7.3),W(4.2,7.3)],F,20.0,'ch_lastre','ch_lastre'); B.calpesta([W(4.2,2.7),W(12.9,2.7),W(12.9,7.3),W(4.2,7.3)],20.0); B.rampa(W(4.2,2.2),W(12.9,2.2),W(4.2,2.72),W(12.9,2.72),F,20.0,.08)
    # marciapiede basso lungo la strada (diagonale) e muretto con siepi a nord
    dv=(HE[0]-HW[0],HE[1]-HW[1]); L=math.hypot(*dv); dv=(dv[0]/L,dv[1]/L); fu=(-dv[1],dv[0]); n=6
    for k in range(n):
        t0,t1=L*k/n,L*(k+1)/n; q=[(HW[0]+dv[0]*t+fu[0]*w,HW[1]+dv[1]*t+fu[1]*w) for t,w in ((t0,0),(t1,0),(t1,1.35),(t0,1.35))]; y=lambda t:18.98-.0325*t
        B.f([p3(q[0],y(t0)),p3(q[1],y(t1)),p3(q[2],y(t1)-.02),p3(q[3],y(t0)-.02)],'ch_lastre',SU); B.f([p3(q[3],y(t0)-.02),p3(q[2],y(t1)-.02),p3(q[2],y(t1)-.6),p3(q[3],y(t0)-.6)],'ch_cemento',(fu[0],0,fu[1]))
        if k<3: B.calpesta(q,y((t0+t1)/2)); B.calpesta([q[0],q[1],(q[1][0]+fu[0]*.35,q[1][1]+fu[1]*.35),(q[0][0]+fu[0]*.35,q[0][1]+fu[1]*.35)],F-.68)
    def aiuola(q,yt,h,cesp=(),tipo=0):   # q: rettangolo (a,b lato strada; c,d interno)
        inn=rientra(q,.22); B.parete(giro_(q),16.9,yt,'ch_cemento',True); 
        for i in range(4): j=(i+1)%4; B.f([p3(q[i],yt),p3(q[j],yt),p3(inn[j],yt),p3(inn[i],yt)],'ch_cemento',SU,tono=1.08)
        B.piano(inn,yt-.03,'ch_terra',passo=9); m0,m1=mix(inn[0],inn[3],.5),mix(inn[1],inn[2],.5); L=math.dist(m0,m1); n=max(1,round(L/4.2)); la=math.dist(inn[0],inn[3])*.78
        for k in range(n): B.siepe(mix(m0,m1,(k+.04)/n),mix(m0,m1,(k+.96)/n),la,h*(.8+.4*((k*7)%3)/2),yt-.05,(tipo+k)%3%2,13)
        for t,ra,al in cesp: v=mix(m0,m1,t); B.cespuglio((v[0],yt,v[1]),ra,al,0,30)
        B.solido(q,yt-1.5,yt+h*.8)
    aiuola([(16.4,17.45),(36.6,13.3),(36.95,14.95),(17.6,18.95)],19.33,.55,((.12,.55,1.0),(.62,.7,1.35)))
    aiuola([N_(4.6,-1.0),N_(18.2,-1.0),N_(18.2,1.5),N_(4.6,1.5)],19.5,.5,((.2,.6,1.0),(.55,.6,1.0)),1)
    aiuola([S_(8,-3.4),S_(30,-3.4),S_(30,-2.0),S_(8,-2.0)],18.15,.55,(),1)
    # ---- urti
    for k in range(5): t0,t1=.42+.116*k,.42+.116*(k+1); B.sottile(mix(HW,HE,t0),mix(HW,HE,t1),.25,17,F-.62+.15*min(4,k))
    B.sottile(S_(4,.55),S_(36,.55),.25,16.5,F-.1)
    B.solido(B.arco(c1,2.4,0,2*pi,16),17,SOF); B.solido(B.arco(c2,3.85,0,2*pi,20),17,SOF); B.solido([W(2.4,3.0),W(4.15,3.0),W(4.15,7.5),W(2.4,7.5)],17,SOF); B.solido([W(4.5,4.2),W(5.35,4.2),W(5.35,4.8),W(4.5,4.8)],17,SOF)
    B.solido([N_(3.6,3.3),N_(18.4,3.3),(60,14),(68,14),(70,28),S_(36,2.5),S_(9.5,2.5),W(14,7.5),W(3,7.4)],17,SOF,.8); B.solido([(66.4,14.9),(72.6,13.8),(75,26.6),(68.6,28.4)],17,31); B.solido(bas,17,21.8); B.solido([(61.6,10.7),(67.4,9.6),(68.6,14.9),(62.5,16.2)],17,25.6); B.solido([(59.7,8.7),(62,8.7),(62,13.3),(59.7,13.3)],17,45)
if __name__=='__main__': produci_mondo('chiesa_rosario',costruisci,(50,24),ROT,19.0,18.9,[list(p) for p in IMP],dict(sagrato=[[16.9,18.2],[33.2,37.6],[40.6,14.9]],nota='alzato rilevato dalle foto vere 23, 88, 89'))
