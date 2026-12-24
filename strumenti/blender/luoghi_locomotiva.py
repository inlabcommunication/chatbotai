# La locomotiva della piazza, vista nelle foto dell'utente: gruppo 851, tre assi, serbatoi sui fianchi, senza tender, muso verso ovest; attorno i paletti neri con la catena, accanto il vecchio segnale ad ala. Tutto disegnato qui, nessun modello scaricato.
# Coordinate locali: +z = muso, y in alto, x = destra di chi la guarda di fronte (sud nel mondo, con rot -90 gradi).
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from luoghi_base import *
MAT.update({'nero':(None,1,(.022,.022,.025),.40,.25),'rossol':(None,1,(.42,.016,.014),.45,.05),'acciaio':(None,1,(.40,.40,.41),.36,.85),'ottone':(None,1,(.50,.33,.12),.32,.9),'ruggine':(None,1,(.12,.06,.035),.85,.2),'ghiaia':(None,1,(.62,.60,.55),.95,0),'legno':(None,1,(.075,.055,.042),.9,0),
 'biancos':(None,1,(.80,.80,.78),.55,0),'grigios':(None,1,(.42,.44,.45),.55,.1),'rosa':(None,1,(.72,.24,.22),.6,0),'base':(None,1,(.52,.52,.40),.92,0),'vetrol':(None,1,(.10,.11,.12),.08,.2)})
RO=.415; RR=.755; ASSI=(2.05,.25,-1.55)
def disco(B,x,y,z,prof,m,n=20): # tornito con l'asse lungo x (prof = [(raggio, x)])
    B.tornio((0,0,0),prof,m,n,lambda a,b,c:V((x+b,y+a,z+c)))
def tondo(B,x,y,z,prof,m,n=24): # asse lungo z
    B.tornio((0,0,0),prof,m,n,lambda a,b,c:V((x+a,y+c,z+b)))
def scritta(B,testo,cx,cy,z,alto,m):
    c=bpy.data.curves.new('t','FONT'); c.body=testo; c.size=1; c.resolution_u=2; o=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
    P=[v.co.copy() for v in me.vertices]; x0,x1=min(p.x for p in P),max(p.x for p in P); y0,y1=min(p.y for p in P),max(p.y for p in P); k=alto/(y1-y0)
    for t in me.loop_triangles: B.f([(cx+(P[i].x-(x0+x1)/2)*k*.82,cy+(P[i].y-(y0+y1)/2)*k,z) for i in t.vertices],m,(0,0,1))
    bpy.data.objects.remove(o)
def chiodi(B,pts,n):
    if B.lod: return
    n=V(n); u=n.orthogonal().normalized(); w=n.cross(u)
    for p in pts:
        p=V(p); q=[p+(u*math.cos(a)+w*math.sin(a))*.022 for a in (0,2.09,4.19)]; c=p+n*.016
        for i in range(3): B.f([q[i],q[(i+1)%3],c],'nero',n)
def catena(B,a,b,y):
    n=2 if B.lod else 9; P=[V((a[0]+(b[0]-a[0])*i/n,y-.26*4*(i/n)*(1-i/n),a[1]+(b[1]-a[1])*i/n)) for i in range(n+1)]
    for p,q in zip(P,P[1:]): B.tubo(p,q,.016,'acciaio',4)
def costruisci(B):
    L=B.lod
    # binario su un letto di sassi chiari, nel prato
    B.quad((-1.75,.06,-6.2),(1.75,.06,-6.2),(1.75,.06,6.4),(-1.75,.06,6.4),'ghiaia',SU)
    for s in (-1,1): B.quad((s*1.75,.06,-6.2),(s*1.75,.06,6.4),(s*2.1,-.12,6.5),(s*2.1,-.12,-6.3),'ghiaia',(s*.4,1,0))
    for z,n in ((-6.2,-1),(6.4,1)): B.quad((-1.75,.06,z),(1.75,.06,z),(2.1,-.12,z+n*.35),(-2.1,-.12,z+n*.35),'ghiaia',(0,1,n*.4))
    if not L:
        for _ in range(620):
            x,z,r=B.rnd.uniform(-1.95,1.95),B.rnd.uniform(-6.3,6.5),B.rnd.uniform(.035,.075); y=.05 if abs(x)<1.7 else -.03; a=B.rnd.uniform(0,6); q=[(x+r*math.cos(a+k*1.571),y,z+r*math.sin(a+k*1.571)) for k in range(4)]; c=(x,y+r*.9,z); t=B.rnd.uniform(.72,1.12)
            for k in range(4): B.f([q[k],q[(k+1)%4],c],'ghiaia',(q[k][0]+q[(k+1)%4][0]-2*x,r,q[k][2]+q[(k+1)%4][2]-2*z),None,t)
        for i in range(20): z=-5.8+i*.62; B.scatola(-1.28,1.28,.07,.25,z-.12,z+.12,'legno',.015,senza='b',tono=B.rnd.uniform(.7,1.1))
    for s in (-1,1): x=s*.7525; B.scatola(x-.065,x+.065,.25,.275,-6.1,6.3,'ruggine',senza='b'); B.scatola(x-.012,x+.012,.275,.37,-6.1,6.3,'ruggine',senza='b'); B.scatola(x-.036,x+.036,.37,RO,-6.1,6.3,'ruggine',.008)
    B.urto(-1.5,1.5,-4.9,5.1,0,4.2)
    # telaio, traverse e pedane
    for s in (-1,1): B.scatola(s*.56-.03,s*.56+.03,.82,1.42,-4.4,4.35,'nero')
    B.scatola(-1.42,1.42,1.40,1.46,-4.45,4.3,'nero')
    B.scatola(-1.42,1.42,.98,1.44,4.3,4.40,'rossol',.01); B.scatola(-1.42,1.42,.98,1.44,-4.6,-4.45,'rossol',.01)
    scritta(B,'851 113',0,1.24,4.405,.25,'biancos')
    for zf,d in ((4.40,1),(-4.6,-1)):
        for s in (-1,1): tondo(B,s*.89,1.17,zf,[(.17,0),(.15,.06*d),(.10,.10*d),(.10,.36*d),(.235,.38*d),(.24,.43*d),(.12,.46*d),(0,.47*d)],'nero',18)
        B.scatola(-.10,.10,1.02,1.22,min(zf,zf+.12*d),max(zf,zf+.12*d),'nero'); 
        if not L:
            for k in range(4): B.scatola(-.045+.02*(k%2),.045-.02*(k%2),.98-k*.12,1.10-k*.12,zf+(.13*d if d>0 else -.17),zf+(.17*d if d>0 else -.13),'nero')
    chiodi(B,[(x,y,4.402) for x in (-1.34,-.72,.72,1.34) for y in (1.03,1.39)],(0,0,1))
    # ruote rosse col cerchio chiaro, contrappesi e bielle
    for z in ASSI:
        for s in (-1,1):
            c=(s*.70,RO+RR,z)
            if L: disco(B,*c,[(0,.09*s),(RR,.09*s),(RR,0)] ,'rossol',21); continue
            disco(B,*c,[(RR+.03,-.05*s),(RR+.03,-.02*s),(RR,0),(RR,.10*s),(RR-.075,.10*s)],'biancos',30); disco(B,*c,[(RR-.075,.10*s),(RR-.085,.03*s),(RR-.13,.03*s)],'rossol',30); disco(B,*c,[(.19,.02*s),(.17,.12*s),(0,.12*s)],'rossol',16)
            for k in range(12):
                a=2*pi*k/12+.2; u=V((0,math.sin(a),math.cos(a))); w=V((0,math.cos(a),-math.sin(a))); o=V(c)
                p=[o+u*.15+w*.045,o+u*(RR-.10)+w*.03,o+u*(RR-.10)-w*.03,o+u*.15-w*.045]; B.f([q+V((s*.075,0,0)) for q in p],'rossol',(s,0,0))
                for i,j in ((0,1),(2,3)): B.f([p[i]+V((s*.075,0,0)),p[j]+V((s*.075,0,0)),p[j],p[i]],'rossol',w*(1 if i==0 else -1))
            B.f([V(c)+V((s*.082,(RR-.1)*math.sin(a),(RR-.1)*math.cos(a))) for a in [2.2+.19*i for i in range(8)]],'rossol',(s,0,0))
        B.tubo((-.7,RO+RR,z),(.7,RO+RR,z),.08,'nero',8)
    for s in (-1,1):
        yb=RO+RR-.24; x=s*.86; B.scatola(min(x,x+s*.05),max(x,x+s*.05),yb-.05,yb+.05,ASSI[2]-.1,ASSI[0]+.1,'acciaio',.01)
        if not L:
            for z in ASSI: disco(B,x,yb,z,[(.10,0),(.10,.09*s),(.05,.10*s),(0,.10*s)],'acciaio',12)
            B.scatola(min(x+s*.07,x+s*.12),max(x+s*.07,x+s*.12),yb+.02,yb+.10,ASSI[1],3.0,'acciaio',.01); B.scatola(min(x,x+s*.14),max(x,x+s*.14),1.02,1.08,2.35,3.05,'acciaio'); B.tubo((s*.98,1.36,ASSI[1]),(s*.98,1.20,2.7),.03,'acciaio',6)
        # cilindri davanti, sotto la pedana
        tondo(B,s*1.06,1.10,2.95,[(0,-.02),(.29,0),(.31,.05),(.31,.95),(.27,1.0),(.20,1.03),(0,1.04)],'nero',20); B.scatola(min(s*.8,s*1.3),max(s*.8,s*1.3),1.2,1.42,3.05,3.85,'nero',.02)
        # scalette
        for y in (.62,1.0): B.scatola(min(s*1.05,s*1.38),max(s*1.05,s*1.38),y,y+.03,-3.6,-3.2,'nero')
        for z in (-3.6,-3.2): B.scatola(min(s*1.33,s*1.36),max(s*1.33,s*1.36),.6,1.42,z-.02,z+.02,'nero')
    # caldaia e camera a fumo
    Y=2.52
    tondo(B,0,Y,-2.0,[(.70,0),(.70,4.6)],'nero',30); tondo(B,0,Y,2.55,[(.70,0),(.77,.02),(.77,1.45),(.74,1.50),(.66,1.52),(.66,1.55),(.60,1.62),(.36,1.70),(0,1.73)],'nero',32)
    B.scatola(-.62,.62,1.46,2.1,2.65,3.95,'nero',.02)
    chiodi(B,[(.70*math.cos(a),Y+.70*math.sin(a),4.075) for a in [2*pi*k/26 for k in range(26)]],(0,0,1))
    if not L:
        tondo(B,0,Y,4.24,[(.09,0),(.09,.08),(0,.09)],'acciaio',12); B.tubo((-.24,Y+.10,4.34),(.24,Y-.10,4.34),.017,'acciaio',6); B.tubo((-.10,Y-.24,4.32),(.10,Y+.24,4.32),.017,'acciaio',6)
        for dy in (-.3,.3): B.scatola(-.70,-.02,Y+dy-.03,Y+dy+.03,4.10,4.19-.02,'nero',.01)
        for s in (-1,1): B.tubo((s*.80,Y+.38,2.3),(s*.80,Y+.38,3.95),.017,'acciaio',6)
    # camino alto e svasato, duomo, sabbiera, valvole
    B.tornio((0,3.22,3.32),[(.40,-.05),(.31,.05),(.235,.16),(.225,.55),(.255,1.12),(.30,1.20),(.31,1.27),(.25,1.29),(.22,1.05)],'nero',24)
    B.tornio((0,3.12,1.75),[(.44,-.05),(.40,.06),(.385,.16),(.385,.66),(.35,.80),(.24,.91),(0,.96)],'nero',26)
    B.tornio((0,3.14,.55),[(.33,-.05),(.31,.05),(.31,.36),(.22,.47),(0,.50)],'nero',20)
    B.tornio((0,3.18,-.55),[(.11,0),(.11,.2),(.05,.24),(.05,.52),(0,.54)],'ottone',12)
    B.tornio((-.36,3.02,2.45),[(.09,0),(.09,.38),(.13,.40),(.13,.50),(.05,.56),(0,.57)],'ottone',12)
    # serbatoi sui fianchi, coi chiodi
    for s in (-1,1):
        a,b=sorted((s*.74,s*1.40)); B.scatola(a,b,1.46,2.78,-1.95,2.25,'nero',.03)
        P=[]
        for z in [-1.85+i*.145 for i in range(29)]: P+=[(s*1.40,1.54,z),(s*1.40,2.70,z)]
        for z in (-1.87,-.5,.85,2.17): P+=[(s*1.40,1.66+i*.13,z) for i in range(8)]
        chiodi(B,P,(s,0,0)); chiodi(B,[(s*(.82+i*.13),y,2.25) for i in range(5) for y in (1.54,2.70)]+[(s*1.33,1.66+i*.13,2.25) for i in range(8)],(0,0,1))
        B.tornio((s*1.05,2.78,1.5),[(.17,0),(.17,.07),(0,.09)],'nero',14)
        if not L: B.scatola(min(s*1.40,s*1.415),max(s*1.40,s*1.415),2.02,2.24,-.5,.45,'rossol',.004); B.tubo((s*1.44,1.6,-1.98),(s*1.44,2.75,-1.98),.016,'acciaio',6)
    # cabina con tetto curvo e carboniera
    for s in (-1,1):
        x0,x1=sorted((s*1.40,s*1.36)); B.scatola(x0,x1,1.46,2.55,-4.0,-1.95,'nero'); B.scatola(x0,x1,2.55,3.45,-2.22,-1.95,'nero'); B.scatola(x0,x1,2.55,3.45,-4.0,-3.72,'nero'); B.scatola(x0,x1,3.30,3.45,-3.72,-2.22,'nero'); B.scatola(min(s*1.42,s*1.35),max(s*1.42,s*1.35),2.53,2.58,-3.72,-2.22,'legno')
    for z in (-1.98,-4.0):
        B.scatola(-1.36,1.36,1.46,2.75,z,z+.04,'nero'); B.scatola(-1.36,1.36,3.18,3.45,z,z+.04,'nero')
        for a,b in ((-1.36,-1.12),(-.62,.62),(1.12,1.36)): B.scatola(a,b,2.75,3.18,z,z+.04,'nero')
        for a,b in ((-1.12,-.62),(.62,1.12)): B.scatola(a,b,2.75,3.18,z+.015,z+.025,'vetrol')
    n=4 if L else 12; H=lambda x:3.44+.30*(1-(x/1.52)**2)
    for i in range(n):
        a,b=-1.52+3.04*i/n,-1.52+3.04*(i+1)/n; z0,z1=-4.2,-1.75
        B.quad((a,H(a)+.05,z0),(b,H(b)+.05,z0),(b,H(b)+.05,z1),(a,H(a)+.05,z1),'nero',SU); B.quad((a,H(a),z0),(b,H(b),z0),(b,H(b),z1),(a,H(a),z1),'nero',(0,-1,0))
        for z,d in ((z0,-1),(z1,1)): B.quad((a,H(a) if abs(a)<1.5 else 3.4,z),(b,H(b) if abs(b)<1.5 else 3.4,z),(b,H(b)+.05,z),(a,H(a)+.05,z),'nero',(0,0,d)); 
        for z,d in ((-1.94,1),(-4.0,-1)): B.quad((max(-1.36,a),3.44,z),(min(1.36,b),3.44,z),(min(1.36,b),H(min(1.36,b)),z),(max(-1.36,a),H(max(-1.36,a)),z),'nero',(0,0,d))
    B.scatola(-1.36,1.36,1.46,2.85,-4.5,-4.0,'nero',.03)
    # fanali
    for x,y,z in ((0,3.36,4.02),(-1.12,1.66,4.22),(1.12,1.66,4.22)):
        tondo(B,x,y,z,[(0,-.17),(.10,-.15),(.13,-.02),(.15,0),(.15,.05),(.125,.05)],'nero',16); tondo(B,x,y,z,[(.125,.045),(0,.06)],'biancos',16)
        if y<2: B.scatola(x-.03,x+.03,1.46,1.54,z-.1,z-.04,'nero')
    # paletti neri con la catena tutto attorno
    X0,X1,Z0,Z1=-3.1,3.1,-7.4,8.2; nx,nz=3,7; P=[(X0+(X1-X0)*i/nx,Z1) for i in range(nx)]+[(X1,Z1+(Z0-Z1)*i/nz) for i in range(nz)]+[(X1+(X0-X1)*i/nx,Z0) for i in range(nx)]+[(X0,Z0+(Z1-Z0)*i/nz) for i in range(nz)]
    for i,p in enumerate(P):
        B.tornio((p[0],0,p[1]),[(.045,-.15),(.045,.95),(.06,.96),(.06,1.0),(.035,1.02),(.05,1.06),(.03,1.10),(0,1.115)],'nero',10); catena(B,p,P[(i+1)%len(P)],.93)
    for a,b,c,d in ((X0,X1,Z1-.05,Z1+.05),(X0,X1,Z0-.05,Z0+.05),(X0-.05,X0+.05,Z0,Z1),(X1-.05,X1+.05,Z0,Z1)): B.urto(a,b,c,d,0,1.05)
    # il segnale ad ala: base chiara a otto lati, palo quadro nero e bianco
    x,z=5.0,7.6; B.f([(x+1.25*math.cos(pi/8+k*pi/4),.10,z+1.25*math.sin(pi/8+k*pi/4)) for k in range(8)],'base',SU)
    for k in range(8): a,b=[(x+1.25*math.cos(pi/8+j*pi/4),z+1.25*math.sin(pi/8+j*pi/4)) for j in (k,k+1)]; B.quad((a[0],-1.2,a[1]),(b[0],-1.2,b[1]),(b[0],.10,b[1]),(a[0],.10,a[1]),'base',(a[0]+b[0]-2*x,0,a[1]+b[1]-2*z))
    for a,b,m in ((.1,2.7,'nero'),(2.7,5.1,'grigios')): B.scatola(x-.15,x+.15,a,b,z-.05,z+.05,m); B.scatola(x-.15,x-.10,a,b,z-.13,z+.13,m); B.scatola(x+.10,x+.15,a,b,z-.13,z+.13,m)
    B.scatola(x-.19,x+.19,5.1,6.05,z-.19,z+.19,'biancos',.015); B.f([(x-.24,6.05,z-.24),(x+.24,6.05,z-.24),(x,6.22,z)],'biancos',(0,1,-1)); B.f([(x-.24,6.05,z+.24),(x+.24,6.05,z+.24),(x,6.22,z)],'biancos',(0,1,1)); B.f([(x-.24,6.05,z-.24),(x-.24,6.05,z+.24),(x,6.22,z)],'biancos',(-1,1,0)); B.f([(x+.24,6.05,z-.24),(x+.24,6.05,z+.24),(x,6.22,z)],'biancos',(1,1,0))
    B.scatola(x-.40,x-.19,4.75,5.35,z-.10,z+.14,'grigios',.03); B.scatola(x+.19,x+.42,4.95,5.32,z+.02,z+.06,'biancos'); B.scatola(x+.42,x+.60,4.96,5.33,z+.02,z+.06,'nero'); B.scatola(x+.60,x+1.15,4.97,5.35,z+.02,z+.06,'biancos'); tondo(B,x,5.4,z+.19,[(.10,0),(.10,.08),(.07,.08)],'nero',14); tondo(B,x+.30,4.45,z+.10,[(0,0),(.17,0),(.17,.03),(0,.03)],'rosa',18); B.scatola(x-.42,x-.17,1.95,2.65,z-.12,z+.16,'grigios',.03)
    B.tubo((x-.29,4.75,z+.1),(x-.29,2.6,z+.1),.012,'acciaio',4); B.urto(x-.2,x+.2,z-.2,z+.2,0,6)
ORI=(-180,-197); ROT=round(-pi/2,4)
def mondo(L): return [[round(ORI[0]+x*math.cos(ROT)+z*math.sin(ROT),2),round(ORI[1]-x*math.sin(ROT)+z*math.cos(ROT),2)] for x,z in L]
produci('locomotiva',costruisci,ORI,ROT,mondo([(-3.2,-7.5),(3.2,-7.5),(3.2,8.3),(-3.2,8.3)]),0,extra=dict(fronte=0,nota='muso +z locale; con rot -1.5708 guarda a ovest'))
