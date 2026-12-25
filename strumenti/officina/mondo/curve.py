# Assegna la quota alle curve di livello della carta (arrivano senza numero) e ricostruisce il terreno vero, gravina compresa
import sys; sys.path.insert(0,'/opt/lavoro/mondo')
from comune import *
from vedi_terreno_f import quote
from shapely.strtree import STRtree
from shapely import intersection
import scipy.sparse as sp, time
from scipy.optimize import linprog
from collections import defaultdict
P=np.load('quote.npy'); t0=time.time()
L=[]; dire=[]
for f in ctr(6):
    for l in linee(f):
        if l.length>3: L.append(l); dire.append('direttrice' in f['attributes']['DESCR'] or f['attributes']['LAYER']=='INV26210')
# unisco i pezzi che si toccano (stesso livello): estremi entro 1.5 m
from scipy.spatial import cKDTree
E=np.array([c for l in L for c in (l.coords[0],l.coords[-1])]); kd=cKDTree(E); par=list(range(len(L)))
def radice(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
def versoest(e): # direzione uscente dall'estremo
    c=np.array(L[e//2].coords); q=c if e%2==0 else c[::-1]; k=1
    while k<len(q)-1 and np.hypot(*(q[k]-q[0]))<3: k+=1
    v=q[0]-q[k]; return v/(np.hypot(*v) or 1)
cop=[]
for a,b in kd.query_pairs(3.0):
    if a//2==b//2: continue
    ds=np.hypot(*(E[a]-E[b])); an=float(versoest(a)@versoest(b)) # -1 = continua dritta
    if an<-.35 or ds<.02: cop.append((ds*2+(1+an)*2,a,b))
usati=set()
for _,a,b in sorted(cop):
    if a in usati or b in usati: continue
    usati|={a,b}; par[radice(a//2)]=radice(b//2)
gr=[radice(i) for i in range(len(L))]; idx={g:k for k,g in enumerate(sorted(set(gr)))}; G=np.array([idx[g] for g in gr]); N=len(idx); print('pezzi',len(L),'curve',N)
tree=STRtree(L); vic=defaultdict(int); tin=defaultdict(list)
def primo(p,d,R,mio):
    s=LineString([p,(p[0]+d[0]*R,p[1]+d[1]*R)]); best=(R,None)
    for j in tree.query(s):
        if mio is not None and G[j]==mio: continue
        q=s.intersection(L[j])
        if q.is_empty: continue
        r=q.distance(Point(p)); 
        if r<best[0]: best=(r,j)
    return best[1],best[0]
for i,l in enumerate(L):
    n=max(2,int(l.length/12))
    for k in range(n):
        s=(k+.5)/n*l.length; p=l.interpolate(s); q=l.interpolate(min(l.length,s+1)); o=l.interpolate(max(0,s-1)); dx,dz=q.x-o.x,q.y-o.y; r=math.hypot(dx,dz) or 1; nx,nz=-dz/r,dx/r; p0=(p.x,p.y); tin[G[i]].append(p0)
        for sg in (1,-1):
            # se il raggio riincontra la mia stessa curva prima dell'altra, mi fermo
            j,dst=primo((p.x+nx*sg*.05,p.y+nz*sg*.05),(nx*sg,nz*sg),110,None)
            if j is not None and G[j]!=G[i]: vic[(min(G[i],G[j]),max(G[i],G[j]))]+=1
print('coppie vicine',len(vic),round(time.time()-t0,1),'s')
# punti quotati: curva visibile piu vicina in 12 direzioni
sq=[]
for x,z,h in P:
    vis=set()
    for a in range(16):
        j,d=primo((x,z),(math.cos(a*math.pi/8),math.sin(a*math.pi/8)),120,None)
        if j is not None: vis.add(G[j])
    sq.append(vis)
Tm=np.zeros(N); Ts=np.zeros(N)
for g,p in tin.items():
    p=np.array(p); q=quote(p[:,0],p[:,1]); Tm[g]=np.median(q); Ts[g]=q.std()
np.savez('curve.npz',Tm=Tm,Ts=Ts,G=G,dire=np.array(dire)); import pickle; pickle.dump((L,G,dict(vic),sq,dict(tin),dire),open('curve.pkl','wb')); print(round(time.time()-t0,1),'s')
