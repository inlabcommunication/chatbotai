# Quote delle curve, pezzo per pezzo: programma lineare a soluzione intera (differenze <= 1 livello fra curve vicine, 0 fra pezzi che continuano)
import sys; sys.path.insert(0,'/opt/lavoro/mondo')
from comune import *; import pickle,time
from collections import defaultdict
from shapely.strtree import STRtree
from scipy.optimize import linprog
from scipy.spatial import cKDTree
import scipy.sparse as sp
from vedi_terreno_f import quote
t0=time.time(); P=np.load('quote.npy'); L=[];Dr=[]
for f in ctr(6):
    for l in linee(f):
        if l.length>2: L.append(l); Dr.append('direttrice' in f['attributes']['DESCR'] or f['attributes']['LAYER']=='INV26210')
N=len(L); Dr=np.array(Dr); tree=STRtree(L)
def raggio(p,d,R):
    s=LineString([p,(p[0]+d[0]*R,p[1]+d[1]*R)]); b=(R,None); pp=Point(p)
    for j in tree.query(s):
        q=s.intersection(L[j])
        if not q.is_empty:
            r=q.distance(pp)
            if r<b[0]: b=(r,j)
    return b[1]
vic=defaultdict(float); pt=[]
for i,l in enumerate(L):
    n=max(1,int(l.length/10)); w=[]
    for k in range(n):
        s=(k+.5)/n*l.length; p=l.interpolate(s); q=l.interpolate(min(l.length,s+1)); o=l.interpolate(max(0,s-1)); dx,dz=q.x-o.x,q.y-o.y; r=math.hypot(dx,dz) or 1; nx,nz=-dz/r,dx/r; w.append((p.x,p.y))
        for sg in (1,-1):
            j=raggio((p.x+nx*sg*.05,p.y+nz*sg*.05),(nx*sg,nz*sg),130)
            if j is not None and j!=i: vic[(min(i,j),max(i,j))]+=1
    pt.append(w)
E=np.array([c for l in L for c in (l.coords[0],l.coords[-1])]); kd=cKDTree(E)
def verso(e):
    c=np.array(L[e//2].coords); q=c if e%2==0 else c[::-1]; k=1
    while k<len(q)-1 and np.hypot(*(q[k]-q[0]))<4: k+=1
    v=q[0]-q[k]; return v/(np.hypot(*v) or 1)
VS=[verso(e) for e in range(len(E))]; cont={}
for a,b in kd.query_pairs(4.0):
    if a//2!=b//2:
        ds=np.hypot(*(E[a]-E[b])); an=(1-float(VS[a]@VS[b]))/2
        if an>.6 and Dr[a//2]==Dr[b//2]: k=(min(a//2,b//2),max(a//2,b//2)); cont[k]=max(cont.get(k,0),8*an/(1+ds))
sp_=[]
for x,z,h in P:
    v=set(j for j in (raggio((x,z),(math.cos(a*math.pi/8),math.sin(a*math.pi/8)),130) for a in range(16)) if j is not None); sp_+=[(j,h,1/len(v)) for j in v]
Tm=np.array([np.median(quote(*np.array(p).T)) for p in pt])
def risolvi(extra):
    V=list(vic.items()); K=list(cont.items()); nv,nk,ns,ne=len(V),len(K),len(sp_),len(extra); M=N+nv+nk+ns+N+ne; c=np.zeros(M); R=[];C=[];D=[];ub=[]
    def riga(co,b):
        for j,v in co: R.append(len(ub));C.append(j);D.append(v)
        ub.append(b)
    for q,((a,b),n) in enumerate(V): c[N+q]=min(n,15)*.7; riga([(a,1),(b,-1),(N+q,-1)],1); riga([(b,1),(a,-1),(N+q,-1)],1)
    for q,((a,b),w) in enumerate(K): c[N+nv+q]=w*1.5; riga([(a,1),(b,-1),(N+nv+q,-1)],0); riga([(b,1),(a,-1),(N+nv+q,-1)],0)
    for q,(g,h,w) in enumerate(sp_): j=N+nv+nk+q; c[j]=5*w; riga([(g,1),(j,-1)],math.floor(h/5)+1); riga([(g,-1),(j,-1)],-(math.ceil(h/5)-1))
    for g in range(N): j=N+nv+nk+ns+g; c[j]=.004*min(len(pt[g]),20); t=round(Tm[g]/5); riga([(g,1),(j,-1)],t); riga([(g,-1),(j,-1)],-t)
    for q,(g,t,w) in enumerate(extra): j=N+nv+nk+ns+N+q; c[j]=w; riga([(g,1),(j,-1)],t); riga([(g,-1),(j,-1)],-t)
    r=linprog(c,A_ub=sp.csr_matrix((D,(R,C)),shape=(len(ub),M)),b_ub=ub,bounds=[(0,60)]*N+[(0,None)]*(M-N),method='highs-ds'); return np.round(r.x[:N]),r.fun
k,f=risolvi([]); print('prima',round(f,1),round(time.time()-t0,1),'s; direttrici ok',(k[Dr]%5==0).mean().round(3))
for giro in range(3):
    k,f=risolvi([(g,5*round(k[g]/5),1.5) for g in np.where(Dr)[0]]); print('giro',giro,round(f,1),'direttrici ok',(k[Dr]%5==0).mean().round(3),round(time.time()-t0,1),'s')
z=k*5; m_=[(i,j,n,z[i],z[j]) for (i,j),n in vic.items() if abs(z[i]-z[j])>5]; print('coppie incoerenti',len(m_),'di',len(vic),'peso',sum(x[2] for x in m_)); print('ordinarie finite su multipli di 25:',(z[~Dr]%25==0).sum(),'di',(~Dr).sum())
print('punti incoerenti',sum(abs(z[g]-h)>5 for g,h,w in sp_),'su',len(sp_)); pickle.dump((L,z,pt),open('curve_quote.pkl','wb'))
from PIL import Image,ImageDraw; import colorsys
s=.42; x0,z0,x1,z1=-1300,-1500,1500,2700; im=Image.new('RGB',(int((x1-x0)*s),int((z1-z0)*s)),'white'); d=ImageDraw.Draw(im)
for i,l in enumerate(L):
    co=tuple(int(255*v) for v in colorsys.hsv_to_rgb(((z[i]-50)/75)%1,1,.8)); d.line([((x-x0)*s,(y-z0)*s) for x,y in l.coords],fill=co,width=2)
    if l.length>120 and i%2==0: p=l.interpolate(.5,normalized=True); d.text(((p.x-x0)*s,(p.y-z0)*s),str(int(z[i])),fill=co)
im.save('/tmp/gta/curve.png')
