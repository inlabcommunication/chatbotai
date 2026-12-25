# Terreno a maglia di 5 m dalle curve di livello + punti quotati; fuori dalla carta sfuma nel rilievo TINITALY
import sys; sys.path.insert(0,'/opt/lavoro/mondo')
from comune import *; import pickle,time
from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import gaussian_filter,distance_transform_edt
from vedi_terreno_f import quote
t0=time.time(); L,z,_=pickle.load(open('curve_quote.pkl','rb')); P=np.load('quote.npy')
X0,Z0,X1,Z1,S=-1300,-1500,1500,2700,5.; nx=int((X1-X0)/S)+1; nz=int((Z1-Z0)/S)+1
pt=[]
for l,h in zip(L,z):
    n=max(1,int(l.length/4)); pt+=[(*l.interpolate((i+.5)/n*l.length).coords[0],h) for i in range(n)]
pt=np.array(pt); f0=LinearNDInterpolator(pt[:,:2],pt[:,2]); e=f0(P[:,0],P[:,1])-P[:,2]; ok=np.abs(e)<4.2; print('punti quotati buoni',ok.sum(),'su',len(P),'scarto',np.nanstd(e[ok]).round(2)); np.save('quote_ok.npy',P[ok])
tutti=np.vstack([pt,P[ok]]); gx=X0+S*np.arange(nx); gz=Z0+S*np.arange(nz); GX,GZ=np.meshgrid(gx,gz)
H=LinearNDInterpolator(tutti[:,:2],tutti[:,2])(GX,GZ); T=quote(GX,GZ); vuoti=np.isnan(H); H[vuoti]=T[vuoti]
# vincoli: media dei dati per cella
ix=np.clip(np.round((tutti[:,0]-X0)/S).astype(int),0,nx-1); iz=np.clip(np.round((tutti[:,1]-Z0)/S).astype(int),0,nz-1)
som=np.zeros((nz,nx)); num=np.zeros((nz,nx)); pes=np.ones(len(tutti)); 
# correggo il dato col pendio locale: la cella vuole la quota al suo centro
gzz,gxx=np.gradient(gaussian_filter(H,1),S); dx=gx[ix]-tutti[:,0]; dz=gz[iz]-tutti[:,1]; val=tutti[:,2]+gxx[iz,ix]*dx+gzz[iz,ix]*dz
np.add.at(som,(iz,ix),val); np.add.at(num,(iz,ix),pes); D=num>0; V=np.where(D,som/np.maximum(num,1),0)
for s,n in ((3.,40),(2.,60),(1.2,80)):
    for _ in range(n): H=gaussian_filter(H,s,mode='nearest'); H[D]=V[D]
H=np.where(D,.5*V+.5*gaussian_filter(H,.8),H)
print('fatto',round(time.time()-t0,1),'s  min/max',H.min().round(1),H.max().round(1)); 
q=lambda x,zz:H[int(round((zz-Z0)/S)),int(round((x-X0)/S))]
for n,(x,zz) in dict(origine=(0,0),chiesa=(-206,-424),gravina=(-380,-363),ponte=(-370,-250),stazione=(744,255),masseria=(630,2250),castello=(-202,-490)).items(): print(n,q(x,zz).round(1),end='  ')
np.savez_compressed('dtm.npz',H=H.astype('f4'),X0=X0,Z0=Z0,S=S)
from PIL import Image
g=np.gradient(H,S); n=1/np.sqrt(g[0]**2+g[1]**2+1); s=(g[1]*.6+g[0]*.6+.55)*n; Image.fromarray(np.clip(90+190*s,0,255).astype('uint8')).save('/tmp/gta/rilievo.png')
