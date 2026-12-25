"""Stima l'altezza degli isolati dalla lunghezza delle ombre nella foto aerea regionale (solo misura: la foto non entra nel gioco)."""
import sys,os,subprocess; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from comune import *; import pickle
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter
D='/opt/lavoro/geo/tasselli/'; os.makedirs(D,exist_ok=True); PX=.25; L=300; X=range(-450,750,L); Z=range(-750,450,L)
def prendi(a):
    x,z=a; f=f'{D}{x}_{z}.jpg'
    if not os.path.exists(f): subprocess.run([sys.executable,'/opt/lavoro/geo/orto.py','2023',str(x),str(z),str(x+L),str(z+L),str(PX),f],capture_output=True)
    return f
with ThreadPoolExecutor(6) as p: list(p.map(prendi,[(x,z) for x in X for z in Z]))
n=int(L/PX); A=np.zeros((len(Z)*n,len(X)*n,3),'f4')
for i,x in enumerate(X):
    for j,z in enumerate(Z): A[j*n:(j+1)*n,i*n:(i+1)*n]=np.asarray(Image.open(f'{D}{x}_{z}.jpg').convert('RGB').resize((n,n)),'f4')/255
lum=A.mean(2); verde=(A[...,1]-(A[...,0]+A[...,2])/2); x0,z0=X[0],Z[0]
camp=lambda M,x,z: map_coordinates(M,[(np.asarray(z)-z0)/PX,(np.asarray(x)-x0)/PX],order=1,mode='nearest')
B,BU,cor=pickle.load(open(LAV+'edifici.pkl','rb')); blocchi=[p for p in pezzi(BU) if p.area>60 and p.centroid.x>x0+20 and p.centroid.x<740 and p.centroid.y>z0+20 and p.centroid.y<430]
import shapely; shapely.prepare(BU)
ds=np.arange(.4,14,.25)
def corsa(p,az):
    """lunghezza d'ombra (m) lungo la direzione az per punti del bordo illuminati di spalle"""
    u=np.array([math.sin(az),-math.cos(az)]); r=[]
    for ring in [p.exterior]:
        c=np.array(ring.coords)
        if ring.is_ccw: c=c[::-1]
        for a,b in zip(c[:-1],c[1:]):
            l=np.hypot(*(b-a)); 
            if l<4: continue
            t=(b-a)/l; nrm=np.array([t[1],-t[0]]) # verso fuori per anello orario in (x,z)
            if not p.buffer(.05).contains(Point(*((a+b)/2-nrm*.3))): nrm=-nrm
            if nrm@u<.75: continue
            for s in np.arange(1.5,l-1.5,1.5):
                q=a+t*s; P=q[None]+u[None]*ds[:,None]; 
                if shapely.contains_xy(BU,P[:14,0],P[:14,1]).any(): continue
                v=camp(lum,P[:,0],P[:,1]); g=camp(verde,P[:,0],P[:,1])
                if g[:20].mean()>.03: continue
                k=np.where(v>.36)[0]; k=k[k>2]
                if v[2:8].mean()>.34: r.append(0.); continue
                r.append(ds[k[0]]*(nrm@u) if len(k) else 14.)
    return r
if __name__=='__main__':
    ris={}
    for g in range(-60,91,15):
        v=[x for p in blocchi[::6] for x in corsa(p,math.radians(g))]; v=np.array(v); ris[g]=(len(v),round(float((v>0).mean()),2),round(float(np.median(v[v>0])) if (v>0).any() else 0,2)); 
    print(ris); print('luminosita strade',np.percentile(lum,[5,25,50,75]))
