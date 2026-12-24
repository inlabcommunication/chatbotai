# Aggiunte per le chiese moderne: si costruisce in coordinate del mondo (x, quota vera, z) e il pezzo finisce da solo nel sistema del luogo (pos, rot, quota)
from luoghi_base import *
MAT.update({'ch_crema':('ch_crema',3,(1,1,1),.93,0),'ch_bianco':('ch_bianco',4,(1,1,1),.9,0),'ch_cemento':('ch_cemento',3,(1,1,1),.92,0),'ch_lastre':('ch_lastre',2.4,(1,1,1),.72,0),'ch_rivest':('ch_rivest',2.72,(1,1,1),.62,0),
 'ch_rosso':('ch_rosso',3,(1,1,1),.88,0),'ch_vela':('ch_vela',4,(1,1,1),.8,0),'ch_scolpito':('ch_scolpito',1,(1,1,1),.6,0),'ch_infissi':(None,1,(.075,.05,.035),.45,.3),'ch_vetro':(None,1,(.24,.26,.265),.04,.9),'ch_opaco':(None,1,(.30,.33,.33),.25,0),
 'ch_traliccio':(None,1,(.52,.62,.70),.5,0),'ch_guaina':(None,1,(.30,.29,.28),.95,0),'ch_guainarossa':(None,1,(.40,.20,.145),.95,0),'ch_terra':(None,1,(.17,.105,.065),1,0),'ch_porta':(None,1,(.22,.042,.022),.5,0),'ch_infissorosso':(None,1,(.17,.06,.042),.6,0),'ch_bronzo':(None,1,(.27,.21,.15),.55,.1),'ch_verdone':(None,1,(.032,.05,.042),.35,.3)})
MODERNI={'ch_crema','ch_bianco','ch_cemento','ch_rivest','ch_rosso','ch_vela'}
class Mura(Muratore):
    def __init__(s,lod,pos,rot,quota):
        super().__init__(lod); s.px,s.pz=pos; s.c,s.s=math.cos(rot),math.sin(rot); s.q0=quota; s.gl=[]; s.porteL=[]; s.boxL=[]; s.pianiL=[]
    def L(s,p): x,z=p[0]-s.px,p[2]-s.pz; return V((x*s.c-z*s.s,p[1]-s.q0,x*s.s+z*s.c))
    def Lv(s,n): return V((n[0]*s.c-n[2]*s.s,n[1],n[0]*s.s+n[2]*s.c))
    def f(s,p,m,n=None,uv=None,tono=1,ns=None): super().f([s.L(q) for q in p],m,s.Lv(n) if n is not None else None,uv,tono,None)
    # solido per gli urti: poligono del mondo -> strisce allineate al sistema del luogo
    def _strisce(s,poly,passo):
        P=[s.L((x,0,z)) for x,z in poly]; z0=min(p.z for p in P); z1=max(p.z for p in P); n=max(1,round((z1-z0)/passo)); h=(z1-z0)/n; R=[]
        for i in range(n):
            z=z0+h*(i+.5); X=[]
            for a,b in zip(P,P[1:]+P[:1]):
                if (a.z>z)!=(b.z>z): X.append(a.x+(b.x-a.x)*(z-a.z)/(b.z-a.z))
            X.sort()
            for a,b in zip(X[::2],X[1::2]):
                if b-a<.05: continue
                for r in R:
                    if abs(r[3]-(z0+h*i))<1e-6 and abs(r[0]-a)<.12 and abs(r[1]-b)<.12: r[3]=z0+h*(i+1); break
                else: R.append([a,b,z0+h*i,z0+h*(i+1)])
        return R
    def solido(s,poly,y0,y1,passo=.9):
        if not s.lod: s.boxL+=[(a,b,c,d,y0-s.q0,y1-s.q0) for a,b,c,d in s._strisce(poly,passo)]
    def calpesta(s,poly,y,passo=1.3):
        # rettangoli su cui si cammina: ogni striscia prende tutta la larghezza del pezzo, cosi' sul bordo storto non si sprofonda
        if s.lod: return
        P=[s.L((x,0,z)) for x,z in poly]; z0=min(p.z for p in P); z1=max(p.z for p in P); n=max(1,math.ceil((z1-z0)/passo-.05)); h=(z1-z0)/n; R=[]
        for i in range(n):
            a0,a1=z0+h*i,z0+h*(i+1); X=[p.x for p in P if a0-1e-6<=p.z<=a1+1e-6]
            for a,b in zip(P,P[1:]+P[:1]):
                for z in (a0,a1):
                    if (a.z>z)!=(b.z>z): X.append(a.x+(b.x-a.x)*(z-a.z)/(b.z-a.z))
            if not X: continue
            u,v=min(X),max(X)
            if R and abs(R[-1][0]-u)<.3 and abs(R[-1][1]-v)<.3 and h<3: R[-1]=[min(R[-1][0],u),max(R[-1][1],v),R[-1][2],a1]
            else: R.append([u,v,a0,a1])
        s.pianiL+=[(a,b,c,d,y-s.q0) for a,b,c,d in R]
    def loft(s,S,m,rif,tono=1,salta=1):
        # nastro fra sezioni di uguale numero di punti; rif: punto di riferimento da cui la faccia guarda via, o funzione(centro)->normale
        if s.lod and salta>1: S=S[::salta]+([S[-1]] if (len(S)-1)%salta else [])
        for A,C in zip(S,S[1:]):
            for i in range(len(A)-1):
                q=[V(A[i]),V(A[i+1]),V(C[i+1]),V(C[i])]; c=sum(q,V((0,0,0)))/4; n=rif(c) if callable(rif) else c-V(rif); s.f(q,m,n,None,tono)
    def arco(s,c,r,a0,a1,n): return [(c[0]+r*math.cos(a0+(a1-a0)*i/n),c[1]+r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
    def parete(s,path,y0,y1,m,chiuso=False,verso=None,tono=1,k=1):
        # muro verticale lungo punti (x,z); verso: punto interno (la faccia guarda via da li')
        P=list(path)+([path[0]] if chiuso else []); c=verso or (sum(p[0] for p in path)/len(path),sum(p[1] for p in path)/len(path))
        for a,b in zip(P,P[1:]):
            n=V((-(b[1]-a[1]),0,b[0]-a[0])); mm=V(((a[0]+b[0])/2-c[0],0,(a[1]+b[1])/2-c[1])); n=n if n.dot(mm)>0 else -n
            L=math.dist(a,b); kk=1 if s.lod else max(1,round(L/2.6)); hh=1 if s.lod or y1-y0<3 else max(1,round((y1-y0)/3)); 
            for i in range(kk):
                p,q=[(a[0]+(b[0]-a[0])*t/kk,a[1]+(b[1]-a[1])*t/kk) for t in (i,i+1)]
                for j in range(hh): u,w=y0+(y1-y0)*j/hh,y0+(y1-y0)*(j+1)/hh; s.f([(p[0],u,p[1]),(q[0],u,q[1]),(q[0],w,q[1]),(p[0],w,p[1])],m,n,None,tono)
    def blocco(s,poly,y0,y1,m,sopra=None,sotto=False,bordo=0,mb=None):
        s.parete(giro_(poly),y0,y1,m,True)
        if sopra: s.piano(poly,y1-(.0 if not bordo else .35),sopra,passo=4)
        if sotto: s.piano(poly,y0,m,su=False,passo=4)
    def coperchio(s,poly,y,m,spes=.35,larg=.3):
        # parapetto: bordo superiore largo larg e faccia interna fino al tetto
        n=len(poly); c=(sum(p[0] for p in poly)/n,sum(p[1] for p in poly)/n); I=rientra(poly,larg)
        for i in range(n):
            j=(i+1)%n; a,b,d,e=poly[i],poly[j],I[j],I[i]; s.f([(a[0],y,a[1]),(b[0],y,b[1]),(d[0],y,d[1]),(e[0],y,e[1])],m,SU)
            if not s.lod: s.f([(e[0],y,e[1]),(d[0],y,d[1]),(d[0],y-spes,d[1]),(e[0],y-spes,e[1])],m,V((c[0]-e[0],0,c[1]-e[1])))
        return I
def giro_(p):
    a=sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))); return list(p) if a<0 else list(p)[::-1]
def rientra(poly,d):
    n=len(poly); a=sum(poly[i][0]*poly[(i+1)%n][1]-poly[(i+1)%n][0]*poly[i][1] for i in range(n)); sg=1 if a>0 else -1; R=[]
    def lato(i):
        p,q=poly[i],poly[(i+1)%n]; L=math.dist(p,q); return (-(q[1]-p[1])/L*sg,(q[0]-p[0])/L*sg)
    for i in range(n):
        n1,n2=lato(i-1),lato(i); m=(n1[0]+n2[0],n1[1]+n2[1]); k=2/max(m[0]**2+m[1]**2,.4); R.append((poly[i][0]+m[0]*k*d,poly[i][1]+m[1]*k*d))
    return R
def produci_mondo(luogo,costruisci,pos,rot,quota,terra,impronta,extra=None,lung=5.):
    pulisci(); B0=None
    class D(dict):
        def __missing__(s,k): s[k]=materiale(k,luogo); return s[k]
    mm=D()
    for l,n in ((0,'vicino'),(1,'lontano')):
        B=Mura(l,pos,rot,quota); costruisci(B); consegna(B,n,luogo,(0,0),terra-quota,sporco=False,lung=lung,mat=mm); B0=B0 or B
    q=lambda v:round(v,2); W=lambda p:B0.L(p)
    ur=[{'c':[q((a+b)/2),q((e+f)/2),q((c+d)/2)],'m':[q((b-a)/2),q((f-e)/2),q((d-c)/2)]} for a,b,c,d,e,f in B0.boxL]
    po=[]
    for p in B0.porte: v=W(p['p']); po.append(dict(p,p=[q(v.x),q(v.y),q(v.z)],verso=round((p['verso']-rot+pi)%(2*pi)-pi,3)))
    me=dict(pos=[round(v,2) for v in pos],rot=round(rot,4),quota=quota,impronta=impronta,urti=ur,porte=po,luci=[[q(c) for c in W(l)] for l in B0.luci],piani=[dict(y=q(y),r=[q(a),q(c),q(b),q(d)]) for a,b,c,d,y in B0.pianiL]); me.update(extra or {}); scrivi(luogo,me); print('urti',len(ur),'piani',len(B0.pianiL),'porte',po)
def _sottile(s,a,b,k,y0,y1,passo=.9): # muretto o parapetto per gli urti, spesso k, a cavallo della linea a-b
    L=math.dist(a,b); n=(-(b[1]-a[1])/L*k/2,(b[0]-a[0])/L*k/2); s.solido([(a[0]+n[0],a[1]+n[1]),(b[0]+n[0],b[1]+n[1]),(b[0]-n[0],b[1]-n[1]),(a[0]-n[0],a[1]-n[1])],y0,y1,passo)
Mura.sottile=_sottile
def _rampa(s,a0,b0,a1,b1,y0,y1,dy=.07): # scala da salire: dal lato basso a0-b0 (quota y0) al lato alto a1-b1 (quota y1), a fettine alte dy (il giocatore non sale scatti piu' alti in un passo solo)
    n=max(1,math.ceil((y1-y0)/dy)); m=lambda p,q,t:(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)
    for k in range(n): t,u=k/n,(k+1)/n; s.calpesta([m(a0,a1,t),m(b0,b1,t),m(b0,b1,u),m(a0,a1,u)],y0+(y1-y0)*(k+1)/n,9)
Mura.rampa=_rampa
