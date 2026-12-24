# Municipio (via D'Azeglio) come nelle foto vere I_075 e I_076: corpo anni '80 a tre piani, fasce di pannelli rigati beige e rosa, finestre a nastro coi telai verdi, torrette di vetro negli angoli,
# bovindi triangolari sfalsati, piano terra arretrato, coronamento di tessere. Pianta vera (carta + foto dall'alto). Coordinate mondo; y=0 = terreno in (58,-280), cioe' 33.65.
import sys; sys.path.insert(0,'/home/user/chatbotai/game/strumenti/blender')
from luoghi_base import *
IMP=json.load(open('/home/user/chatbotai/game/src/mappa.json'))['edifici'][47]['p']; ORI=(58,-280)
CAMBIO=67.7   # a est di qui le fasce diventano rosa
zf=lambda x:-277.3+(x-58.1)*.0470  # linea della facciata sud
OVEST=[(48.9,-303),(48.9,-300.5),(48,-299.6),(48.7,-298.7),(44.8,-295.2),(48.5,-291.1),(47.7,-290.3),(51,-286.6),(51.1,-284.5),(48,-284.4),(47.8,-277),(56.8,-276.1),(58.1,-277.3)]
EST=[(98.5,-275.4),(98.9,-281.9),(97.3,-283.7),(99.7,-285.9),(96.7,-288.9),(95.0,-288.6),(89.2,-284.2),(80.4,-284.5),(75.2,-289.8),(70.2,-284.8),(57.4,-285.9),(61.6,-293.8),(57.8,-298.6),(53.6,-303)]
P1=OVEST+[(CAMBIO,zf(CAMBIO)),(70.5,-276.65),(71.6,-275.55),(72.8,-276.6)]+EST
P2=OVEST+[(CAMBIO,zf(CAMBIO)),(69.5,-276.7),(70.27,-275.93),(71.05,-276.65)]+EST
PT=OVEST+[(58.1,-278.25),(69.2,-277.7),(69.85,-277.05),(70.5,-277.6),(98.3,-276.3)]+EST[1:]
BB=[(48.95,-303),(64,-303),(64.2,-313.3),(66.3,-315.1),(61.8,-320.4),(59.2,-318.2),(49.4,-318.4)]
CC=[(57,-286),(90,-285),(96.7,-289.2),(99.5,-291.6),(95.2,-295.8),(63.8,-297),(63.8,-303.2),(57,-303.2)]
L0,L1,L2=(1.9,2.85),(4.85,6.15),(7.75,9.05)   # finestre: terra, primo, secondo
def torre(i,a,b): return math.dist(a,b)<2.5 and abs(a[1]-b[1])>.4 and not(a[0]>69 and a[0]<73 and a[1]>-280)   # spigoli tagliati = torrette di vetro
def interno(a,b): return a[1]<-283.5 and b[1]<-283.5 and a[0]>=53 and b[0]>=53 and not(a[0]>95)  # lati verso il cortile basso
def tinta(i,a,b): x=(a[0]+b[0])/2; return 'beige' if x<CAMBIO-.01 and not interno(a,b) else 'rosa'
def fascia(i,a,b): return None if torre(i,a,b) else tinta(i,a,b)
def bianco(i,a,b): return None if torre(i,a,b) or interno(a,b) else 'biancop'
def costruisci(B):
    B.passo=4; no=lambda i,a,b:torre(i,a,b); nt=lambda i,a,b:torre(i,a,b) or interno(a,b)
    # piano terra: zoccolo bianco con finestrelle basse, nastro, parete rosa arretrata sotto lo sbalzo
    entra=lambda a,b:abs(a[0]-58.1)<.01 and abs(b[0]-58.1)<.01 or (abs(a[0]-58.1)<.01 and b[0]>69 and a[1]<-278)
    zoc=lambda i,a,b:None if entra(a,b) else bianco(i,a,b)
    strato(B,PT,[(0,-2.6),(0,.28),(-.12,.28)],zoc,True); strato(B,PT,[(-.12,.66),(.05,.66),(.05,1.86),(-.14,1.9)],zoc,True); strato(B,PT,[(-.12,.28),(-.12,.66)],lambda i,a,b:zoc(i,a,b) and 'brunoscuro',True)
    if not B.lod:
        for i,a,b in _l(PT):
            if zoc(i,a,b):
                P=Parete(B,a,b); n=max(1,round(P.L/1.35)); [P.box(P.L*k/n-.03,P.L*k/n+.03,.28,.66,-.12,-.04,'lamella') for k in range(1,n)]
    # parte con l'ingresso: porta a vetri sul pianerottolo, poi zoccolo fino al bovindo
    P=Parete(B,(58.1,-278.25),(69.2,-277.7)); D=(.45,3.0)
    for u0,u1,v0,v1,m in ((0,D[0],-1,2.85,'rosa'),(D[1],3.6,-1,2.85,'rosa')): B.f([P.p(u0,v0),P.p(u1,v0),P.p(u1,v1),P.p(u0,v1)],m,P.n)
    B.f([P.p(3.6,-2),P.p(P.L,-2),P.p(P.L,.28),P.p(3.6,.28)],'biancop',P.n); B.f([P.p(3.6,.28,-.02),P.p(P.L,.28,-.02),P.p(P.L,.66,-.02),P.p(3.6,.66,-.02)],'brunoscuro',P.n); P.box(3.6,P.L,.66,1.9,-.02,.05,'biancop')
    nastro(B,[tuple(P.p(3.6,0).xz),tuple(P.p(P.L,0).xz)],*L0)
    nastro(B,[tuple(P.p(D[0],0).xz),tuple(P.p(D[1],0).xz)],.75,2.85,dentro=.2,passo=.85,tende=0,trav=(2.35,) if not B.lod else ()); B.f([P.p(D[0],.75,-.2),P.p(D[1],.75,-.2),P.p(D[1],.75),P.p(D[0],.75)],'cementov',SU)
    if not B.lod:
        for u in (1.62,1.84): P.box(u-.015,u+.015,1.45,2.1,-.1,-.03,'grata')
    P.box(3.75,6.15,2.98,3.58,0,.05,'bianco'); B.f([P.p(3.8,3.01,.055),P.p(6.1,3.01,.055),P.p(6.1,3.55,.055),P.p(3.8,3.55,.055)],'scritta',P.n,[(0,0),(1,0),(1,1),(0,1)])
    nastro(B,PT,*L0,salta=lambda i,a,b:nt(i,a,b) or entra(a,b),chiuso=True)
    sotto=lambda i,a,b:None if torre(i,a,b) or interno(a,b) else ('rosa' if a[0]>=58 and a[1]>-279 else tinta(i,a,b)); strato(B,PT,[(0,2.85),(0,3.98)],sotto,True)
    sof=[(58.1,-277.3),(CAMBIO,zf(CAMBIO)),(70.5,-276.65),(71.6,-275.55),(72.8,-276.6),(98.5,-275.4),(98.3,-276.35),(70.5,-277.65),(69.85,-277.1),(69.2,-277.75),(58.1,-278.3)]; B.piano(sof,3.95,'rosa',su=False,passo=6)
    # fasce del primo e del secondo piano, nastri, bovindi
    strato(B,P1,[(0,3.95),(.04,4.02),(.04,4.80),(-.14,4.85)],fascia,True); nastro(B,P1,*L1,salta=no,chiuso=True)
    strato(B,P1,[(-.14,6.15),(.02,6.17),(.02,6.95),(0,6.97)],fascia,True); strato(B,P2,[(0,6.93),(.02,6.95),(.02,7.7),(-.14,7.75)],fascia,True)
    B.piano([(70.5,-276.65),(71.6,-275.55),(72.8,-276.6)],6.96,'cementov'); B.piano([(69.5,-276.75),(70.27,-275.93),(71.05,-276.7)],6.94,'rosa',su=False)
    nastro(B,P2,*L2,salta=no,chiuso=True); strato(B,P2,[(-.14,9.05),(.0,9.05),(.0,9.72)],lambda i,a,b:tinta(i,a,b),True)
    cor=lambda i,a,b:'tessere' if tinta(i,a,b)=='beige' else 'rosa'
    strato(B,P2,[(0,9.72),(.45,9.95)],tinta,True); strato(B,P2,[(.45,9.95),(.5,9.98),(.5,11.2)],cor,True); strato(B,P2,[(.5,11.2),(.55,11.2),(.55,11.32),(.1,11.32),(.1,10.5)],'cementov',True); B.piano(P2,10.55,'guaina',passo=12)
    # torrette di vetro negli spigoli tagliati: dallo zoccolo al coronamento
    for i,a,b in _l(P1):
        if torre(i,a,b): strato(B,[a,b],[(0,-2.6),(0,1.0)],'biancop'); nastro(B,[a,b],1.0,9.72,dentro=0,passo=.62,trav=[1.0+8.72*k/8 for k in range(1,8)],tende=0)
    # ala nord (due piani) e corpo basso nel cortile
    for Q,su in ((BB,1),(CC,0)):
        t=lambda i,a,b:None if (a[1]>-287 and b[1]>-287) or (a[1]==-303 and b[1]==-303) or (a[0]==57 or b[0]==57) else 'rosa'; s=lambda i,a,b:not t(i,a,b)
        strato(B,Q,[(0,-2.6),(0,1.9),(-.14,1.9)],lambda i,a,b:t(i,a,b) and 'biancop',True); nastro(B,Q,*L0,salta=s,chiuso=True); h=4.75 if not su else 7.9
        strato(B,Q,[(-.14,2.85),(.03,2.87),(.03,4.8 if su else h),(-.14 if su else -.25,4.85 if su else h)],t,True)
        if su: nastro(B,Q,*L1,salta=s,chiuso=True); strato(B,Q,[(-.14,6.15),(.03,6.17),(.03,h),(-.25,h)],t,True)
        strato(B,Q,[(-.25,h),(-.25,h-.6)],t,True); B.piano(Q,h-.55,'guaina',passo=12)
    # scala d'ingresso, terrazza con muro di cemento e ringhiera, piastrone di betonelle
    TE=(56.95,71.2,-278.3,-274.3)
    B.scatola(TE[0],TE[1],-1.6,.07,TE[2],TE[3],'betonelle',senza='b'); B.piani.append([TE[0],TE[2],TE[1],TE[3],.07])
    for k,y in enumerate((.24,.41,.58,.75)):
        e=.32*(3-k); r=(58.2,61.5+e,-278.3,-276.35+e); B.scatola(r[0],r[1],-.4,y,r[2],r[3],'cementov',.015,senza='bxz'); B.piani.append([r[0],r[2],r[1],r[3],y])
    B.scatola(56.95,70.7,-1.7,.27,-274.3,-274.05,'cementov',.02,senza='b'); B.ringhiera([(57,-274.17),(70.7,-274.17)],.27,.92,'ringhv',.15); B.urto(56.95,70.7,-274.32,-274.03,-1.5,1.2)
    B.scatola(70.7,72.1,-1.7,1.15,-274.35,-274.0,'cementov',.02,senza='b'); B.urto(70.7,72.1,-274.35,-274,-1.5,1.15)
    B.scatola(56.75,56.95,-1.7,.27,-276.0,-274.05,'cementov',.02,senza='b'); B.ringhiera([(56.85,-276.0),(56.85,-274.17)],.27,.92,'ringhv',.15); B.urto(56.75,56.95,-276.1,-274.05,-1.5,1.2)
    for x0,x1,z0,z1,y in ((71.2,98.9,-277.7,-274.0,-.10),(72.1,98.9,-274.0,-272.5,-.26)): 
        B.f([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],'betonelle',SU) if B.lod else B.piano([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y,'betonelle',passo=4); B.piani.append([x0,z0,x1,z1,y]); B.scatola(x0,x1,y-.9,y+.005,z1-.02,z1+.12,'cementov',.015,senza='b'); B.scatola(x1,x1+.12,y-.9,y+.005,z0,z1+.12,'cementov',.015,senza='b')
    # aiuola con l'oleandro
    x0,x1,z0,z1=73.0,77.4,-274.3,-272.75; B.scatola(x0,x1,-1.2,-.02,z0,z1,'cementov',.02,senza='b'); B.f([(x0+.12,-.01,z0+.12),(x1-.12,-.01,z0+.12),(x1-.12,-.01,z1-.12),(x0+.12,-.01,z1-.12)],'terraros',SU); B.urto(x0,x1,z0,z1,-1,.4)
    R=random.Random(4); C=V((74.9,0,-273.55))
    if B.lod: B.cespuglio((C.x,-.1,C.z),1.2,3.2,1,8)
    else:   # oleandro: rametti radi che si aprono in alto, fitto e scuro in basso
        for k in range(400):
            h=.1+3.4*R.random()**.85; w=(.95 if h<1.3 else .75+.38*(h-1.3)) if h<2.6 else 1.24-.9*(h-2.6); w*=R.random()**.42; t=R.uniform(0,2*pi); o=V((math.cos(t),0,math.sin(t))); p=C+o*w+SU*h
            a=(SU*1.1+o*R.uniform(.2,.9)+V([R.gauss(0,.3) for _ in '123'])).normalized(); l=a.cross(V([R.gauss(0,1) for _ in '123'])).normalized(); r=R.uniform(.17,.27)*(1.25 if h<1.3 else 1); n=a.cross(l); n=n if n.dot(o+SU*.4)>0 else -n
            B.f([p-l*r*.8-a*r,p+l*r*.8-a*r,p+l*r*.8+a*r,p-l*r*.8+a*r],'foglie',n,[(.5,.5),(1,.5),(1,1),(.5,1)],(.75 if h<1.2 else 1.25)*R.uniform(.8,1.2))
        for k in range(9): t=k*2.4; B.tubo((C.x+.12*math.cos(t),-.05,C.z+.12*math.sin(t)),(C.x+.75*math.cos(t),2.4,C.z+.75*math.sin(t)),.022,'legno',4)
    # cabina elettrica bianca davanti all'angolo ovest
    a,b,c,d=45.5,52.5,-275.7,-272.35; y0,y1=-.30,2.55; B.scatola(a-.3,b+.6,-1.5,y0,d-.5,d+.85,'betonelle',senza='b'); B.piani.append([a-.3,d,b+.6,d+.85,y0]); B.scatola(a,b,-1.5,y1,c,d,'muro',senza='bt'); B.scatola(a-.1,b+.1,y1,y1+.14,c-.1,d+.1,'muro',.02); B.urto(a,b,c,d,-1.5,2.7)
    P=Parete(B,(a,d),(b,d),y0)
    for u in (1.95,4.95):
        P.box(u-.05,u+1.5,0,2.68,0,.03,'portagr',tono=.7)
        for k in (0,1): 
            x=u+.72*k; P.box(x+.01,x+.70,.03,2.64,.02,.06,'portagr',.008)
            if not B.lod:
                for v in (.32,2.2): [P.box(x+.17,x+.53,v+.045*j,v+.045*j+.022,.06,.07,'brunoscuro') for j in range(5)]
        if not B.lod: B.f([P.p(u+.36,1.72,.065),P.p(u+.62,1.72,.065),P.p(u+.49,1.95,.065)],'avviso',P.n); P.box(u+.76,u+.95,1.0,1.18,.06,.09,'grata')
    if not B.lod:
        for x in (47.8,49.7): B.tornio((x,y1+.14,-274),[(.12,0),(.12,.12),(.22,.18),(.25,.28),(.2,.38),(.08,.43),(0,.44)],'grata',12)
        B.tubo((46.6,y1,-273.0),(46.6,y1+1.5,-273.0),.045,'bianco',6)
    B.scatola(42.4,45.3,-1.5,.35,-272.6,-272.35,'cementov',.03,senza='b'); B.scatola(42.4,42.65,-1.5,.35,-276.5,-272.6,'cementov',.03,senza='b'); B.scatola(52.6,56.7,-1.5,.15,-273.2,-272.95,'cementov',.03,senza='b'); B.urto(42.4,45.3,-272.6,-272.35,-1,.35); B.urto(52.6,56.7,-273.2,-272.95,-1,.15)
    cancellata(B,(52.8,-273.08),(56.6,-273.08),.15,1.0,'verdetel')
    # condizionatori sotto lo sbalzo e sui lati
    for x in (60.9,65.0): condizionatore(Parete(B,(x,zf(x)-.93),(x+2,zf(x+2)-.93)),.6,3.0)
    P=Parete(B,(47.8,-277),(56.8,-276.1)); [condizionatore(P,u,3.05) for u in (2.2,3.4)]
    if not B.lod:  # pannelli solari sul tetto
        for z in (-283.2,-279.0): 
            for k in range(6): x=51.5+2.6*k; B.f([(x,10.75,z+.8),(x+2.4,10.75,z+.8),(x+2.4,11.3,z-.4),(x,11.3,z-.4)],'pannello',SU)
    # urti
    for k in range(6): x0=58.1+6.7*k; x1=x0+6.7; B.urto(x0,x1,-284.6,zf(x0+3.3)-1.0,-2,11)
    for u in ((48,58.1,-284.6,-276.7),(48.8,57.6,-303,-284.6),(45.8,48.8,-296.6,-293.8),(57.6,60.4,-296,-291),(49.1,64,-318.3,-303),(61,65,-318,-314.5),(57.6,95.5,-296.6,-284.6),(95.5,98.4,-292.5,-284.6)): B.urto(*u,-2,10)
    d=Parete(B,(58.1,-278.25),(69.2,-277.7)).p(1.72,.75,0); B.porte=[dict(nome='comune',p=[d.x,.75,d.z],verso=-.05,larghezza=1.7)]; B.luci=[[59.8,3.8,-277.6],[64.2,3.8,-277.4],[75,3.7,-276.8]]
_l=lambda Q:[(i,Q[i],Q[(i+1)%len(Q)]) for i in range(len(Q))]
from mathutils import Vector
MAT['terraros']=(None,1,(.22,.10,.05),1,0)
# l'impronta comprende la cabina elettrica (casa 2111 della carta), che qui e' rifatta
i=min(range(len(IMP)),key=lambda k:math.dist(IMP[k],(47.8,-277))); j=min(range(len(IMP)),key=lambda k:math.dist(IMP[k],(56.8,-276.1))); CAB=[(53.6,-276.3),(53.6,-271.5),(41.1,-272.2),(41.3,-276),(47.6,-276.7)]
assert abs(i-j)==1; IMP2=IMP[:max(i,j)]+(CAB if j<i else CAB[::-1])+IMP[max(i,j):]
produci('comune',costruisci,ORI,0,IMP2,None,extra=dict(fronte=0,nota="Municipio come nelle foto vere; y=0 = terreno in (58,-280); terrazza a +0.07, porta a +0.75 in cima a quattro gradini; compresa la cabina elettrica"))
