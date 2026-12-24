import sys; sys.path.insert(0,'/opt/lavoro/mondo')
from comune import *; import pickle
from scipy.optimize import milp,LinearConstraint,Bounds
import scipy.sparse as sp
from vedi_terreno_f import quote
L,G,vic,sq,tin,dire=pickle.load(open('curve.pkl','rb')); P=np.load('quote.npy'); N=G.max()+1
Dir=np.zeros(N,bool)
for l,g,d in zip(L,G,dire): Dir[g]|=d
Tm=np.array([np.median(quote(*np.array(tin[g]).T)) for g in range(N)])
V=[(a,b,min(n,20)) for (a,b),n in vic.items() if a!=b]
# un punto quotato vincola solo se vede poche curve; peso minore a punti molto vicini a una curva di scarpata
S=[(g,h,1/len(v)) for v,(x,z,h) in zip(sq,P) for g in v]
nv,ns=len(V),len(S); D_=[g for g in range(N) if Dir[g]]; nd=len(D_); M=N+nv+ns+N+nd; c=np.zeros(M); R=[];C=[];D=[];ub=[]; r=0
def riga(co,b):
    global r
    for j,v in co: R.append(r);C.append(j);D.append(v)
    ub.append(b); r+=1
for k,(a,b,n) in enumerate(V):
    c[N+k]=n*.6; riga([(a,1),(b,-1),(N+k,-1)],1.); riga([(b,1),(a,-1),(N+k,-1)],1.)
for k,(g,h,w) in enumerate(S):
    c[N+nv+k]=4*w; riga([(g,1),(N+nv+k,-1)],h/5+1.); riga([(g,-1),(N+nv+k,-1)],-h/5+1.)
for g in range(N):
    j=N+nv+ns+g; c[j]=.02; riga([(g,1),(j,-1)],Tm[g]/5); riga([(g,-1),(j,-1)],-Tm[g]/5)
for i,g in enumerate(D_): # direttrici: multipli di 25
    j=N+nv+ns+N+i; riga([(g,1),(j,-5)],0); riga([(g,-1),(j,5)],0)
A=sp.csr_matrix((D,(R,C)),shape=(r,M)); it=np.zeros(M); it[:N]=1; it[M-nd:]=1
q=milp(c,constraints=LinearConstraint(A,-np.inf,ub),integrality=it,bounds=Bounds(np.zeros(M),np.full(M,200.)),options={'time_limit':50,'mip_rel_gap':.003})
k=np.round(q.x[:N])*5; print(q.status,q.message[:60],round(q.fun,2))
viol=[(int(a),int(b),n,k[a],k[b]) for a,b,n in V if abs(k[a]-k[b])>5]; print('coppie incoerenti',len(viol),[tuple(float(x) for x in v) for v in viol][:20])
bad=[(int(g),h,k[g]) for g,h,w in S if abs(k[g]-h)>5.6]; print('punti incoerenti',len(bad),'su',len(S)); np.save('livelli.npy',k)
from PIL import Image,ImageDraw; import colorsys
s=1.0; x0,z0,x1,z1=-800,-800,300,400; im=Image.new('RGB',(int((x1-x0)*s),int((z1-z0)*s)),'white'); d=ImageDraw.Draw(im)
for l,g in zip(L,G):
    co=tuple(int(255*v) for v in colorsys.hsv_to_rgb(((k[g]-50)/75)%1,1,.8)); d.line([((x-x0)*s,(y-z0)*s) for x,y in l.coords],fill=co,width=2)
    p=l.interpolate(.5,normalized=True); d.text(((p.x-x0)*s,(p.y-z0)*s),str(int(k[g])),fill=co) if l.length>60 else None
for x,y,h in P: d.text(((x-x0)*s,(y-z0)*s),f'[{h:.0f}]',fill='black')
im.save('/tmp/gta/curve.png')

import collections
print('curve',N,'con quota sospetta:',[(int(a),int(b),n,k[a],k[b]) for a,b,n in V if abs(k[a]-k[b])>5 and n>=8][:20])
