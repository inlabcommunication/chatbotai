"""Strade, marciapiedi, piazze e rete per il traffico, dai dati veri (OpenStreetMap + carta regionale). Scrive /opt/lavoro/mondo/strade.pkl"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from comune import *; import pickle,time
from shapely.strtree import STRtree
from shapely import set_precision
from collections import defaultdict,Counter
t0=time.time(); nd,W=osm(); A,ag,cor=edifici(); B=[p for p in A+ag if p.area>6]; BU=unary_union(B).difference(cor.buffer(-.3))
muri=[l for f in ctr(4) if f['attributes']['DESCR'] in('muro in calce','muro sostegno','muro a secco','strada asf. con muro','strada asf. con muro di sostegno') for l in linee(f)]
ost=[*pezzi(BU),*muri]; T=STRtree(ost); TB=STRtree(pezzi(BU)); PB=pezzi(BU)
GUIDA={'motorway','primary','secondary','tertiary','residential','unclassified','service','living_street','track'}
MASS={'motorway':10.5,'primary':9.5,'secondary':9,'tertiary':8,'residential':8,'unclassified':6,'service':4.5,'living_street':5.5,'track':3.4,'cycleway':4,'footway':2.2,'path':1.6,'steps':2.2,'pedestrian':4}
def raggio(p,d,R,tr,geo):
    s=LineString([p,(p[0]+d[0]*R,p[1]+d[1]*R)]); b=R; pp=Point(p)
    for j in tr.query(s):
        q=s.intersection(geo[j])
        if not q.is_empty: b=min(b,q.distance(pp))
    return b
vie=[(t,r) for t,r in W if t.get('highway') in MASS and t.get('area')!='yes']
grado=Counter(n for t,r in vie for n in set(r)); est=Counter(n for t,r in vie for n in (r[0],r[-1]))
nodi={n for n in grado if grado[n]>1 or est[n]>0}
archi=[]
for t,r in vie:
    i=0
    for k in range(1,len(r)):
        if r[k] in nodi or k==len(r)-1: archi.append(dict(t=t,ref=r[i:k+1])); i=k
print('archi',len(archi))
# larghezza libera vera e centro strada
spo=defaultdict(list)
for a in archi:
    P=[nd[n] for n in a['ref']]; l=LineString(P); a['l']=l; k=a['t']['highway']; M_=[]
    if l.length<1: a['W']=MASS[k]; a['centri']=P; a['urb']=False; continue
    n=max(3,int(l.length/4)); 
    for i in range(n):
        s=(i+.5)/n*l.length; p=l.interpolate(s); q=l.interpolate(min(l.length,s+.8)); o=l.interpolate(max(0,s-.8)); dx,dz=q.x-o.x,q.y-o.y; h=math.hypot(dx,dz) or 1; nx,nz=-dz/h,dx/h
        M_.append((s,raggio((p.x,p.y),(nx,nz),11,T,ost),raggio((p.x,p.y),(-nx,-nz),11,T,ost),nx,nz))
    M_=np.array(M_); due=(M_[:,1]<10.9)&(M_[:,2]<10.9); a['urb']=due.mean()>.45; L=M_[due] if due.sum()>1 else M_
    a['W']=float(np.percentile(L[:,1]+L[:,2],35)) if a['urb'] else float('nan')
    # spostamento verso il centro dello spazio libero, liscio lungo la via
    def sp(s):
        w=np.exp(-((M_[:,0]-s)/14)**2)*due; 
        if w.sum()<.2: return 0.
        return float(np.clip((w*(M_[:,1]-M_[:,2])).sum()/w.sum()/2,-2.6,2.6))
    s=0; a['sp']=[]
    for i,p in enumerate(P):
        if i: s+=math.dist(P[i-1],p)
        j=int(np.argmin(abs(M_[:,0]-s))); v=sp(s); w=(M_[j,3]*v,M_[j,4]*v); a['sp'].append(w); spo[a['ref'][i]].append((w,M_[j,3],M_[j,4],v))
nuovo={}
for n,L in spo.items(): # minimi quadrati: lo spostamento lungo ogni normale deve essere quello voluto
    N_=np.array([[q[1],q[2]] for q in L]); v=np.array([q[3] for q in L]); s=np.linalg.solve(N_.T@N_+np.eye(2)*.15,N_.T@v); nuovo[n]=(nd[n][0]+float(np.clip(s[0],-3,3)),nd[n][1]+float(np.clip(s[1],-3,3)))
for a in archi:
    P=[nuovo.get(n,nd[n]) for n in a['ref']]; a['l']=LineString(P).simplify(.12); k=a['t']['highway']; mx=MASS[k]
    if a['urb']:
        w=a['W']; m_=1.5 if w>=9.6 else 1.25 if w>=8 else 1.0 if w>=6.6 else .75 if w>=5.4 else 0
        if k in('footway','path','steps','cycleway','pedestrian','track'): m_=0
        c=max(2.4,min(mx,w-2*m_)); a['c']=c; a['m']=m_ if c>=3 else 0
        if m_ and w-2*m_>mx: a['m']=min(2.6,(w-mx)/2)
    else: a['c']=mx-(1. if k in('tertiary','residential') else 0); a['m']=1.3 if k=='residential' else 0
print(Counter(round(a['W']) for a in archi if a['urb']),round(time.time()-t0,1),'s')
pickle.dump((archi,nuovo),open(LAV+'archi.pkl','wb')); pickle.dump((B,BU,cor),open(LAV+'edifici.pkl','wb'))
