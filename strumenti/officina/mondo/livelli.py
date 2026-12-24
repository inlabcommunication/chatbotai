import sys; sys.path.insert(0,'/opt/lavoro/mondo')
from comune import *; import pickle
from scipy.optimize import linprog
import scipy.sparse as sp
from vedi_terreno_f import quote
L,G,vic,sq,tin,dire=pickle.load(open('curve.pkl','rb')); P=np.load('quote.npy'); N=G.max()+1
lung=np.zeros(N); 
for l,g in zip(L,G): lung[g]+=l.length
Dir=np.zeros(N,bool)
for g,d in zip(G,dire): Dir[g]|=d
Tm=np.array([np.median(quote(*np.array(tin[g]).T)) for g in range(N)])
print('curve lunghe',(lung>300).sum(),'direttrici',Dir.sum())
# minimizzo |z_a-z_b| oltre 5 fra vicine (peso n), distanza dai punti quotati oltre 5, e poca fiducia nel vecchio rilievo
# variabili: z(N), s_vic, s_sp, s_tin
V=[(a,b,min(n,30)) for (a,b),n in vic.items() if a!=b]; S=[(g,h) for v,(x,z,h) in zip(sq,P) for g in v]
nv,ns=len(V),len(S); M=N+nv+ns+N; c=np.zeros(M); R=[];C=[];D=[];ub=[]; r=0
def riga(co,b):
    global r
    for j,v in co: R.append(r);C.append(j);D.append(v)
    ub.append(b); r+=1
for k,(a,b,n) in enumerate(V):
    c[N+k]=n*3; riga([(a,1),(b,-1),(N+k,-1)],5.); riga([(b,1),(a,-1),(N+k,-1)],5.)
for k,(g,h) in enumerate(S):
    c[N+nv+k]=4; riga([(g,1),(N+nv+k,-1)],h+5.); riga([(g,-1),(N+nv+k,-1)],-h+5.)
for g in range(N):
    j=N+nv+ns+g; c[j]=.02; riga([(g,1),(j,-1)],Tm[g]); riga([(g,-1),(j,-1)],-Tm[g])
A=sp.csr_matrix((D,(R,C)),shape=(r,M)); q=linprog(c,A_ub=A,b_ub=ub,bounds=[(0,300)]*N+[(0,None)]*(M-N),method='highs'); z=q.x[:N]; k=np.round(z/5)*5
print(q.status,'scarto da multipli di 5:',np.abs(z-k).mean().round(2))
viol=[(a,b,n,k[a],k[b]) for a,b,n in V if abs(k[a]-k[b])>5]; print('coppie incoerenti',len(viol),viol[:12])
bad=[(g,h,k[g]) for g,h in S if abs(k[g]-h)>5.01]; print('punti incoerenti',len(bad),'su',len(S),bad[:20])
print('direttrici: resto mod 25',np.unique(np.round(k[Dir])%25,return_counts=True)); np.save('livelli.npy',k)
from PIL import Image,ImageDraw
s=.5; x0,z0,x1,z1=-1300,-1500,1500,2700; im=Image.new('RGB',(int((x1-x0)*s),int((z1-z0)*s)),'white'); d=ImageDraw.Draw(im); import colorsys
for l,g in zip(L,G):
    c=tuple(int(255*v) for v in colorsys.hsv_to_rgb(((k[g]-50)/160*1.0)%1,1,.8)); d.line([((x-x0)*s,(y-z0)*s) for x,y in l.coords],fill=c,width=2)
for x,y,h in P: d.text(((x-x0)*s,(y-z0)*s),str(int(h)),fill='black')
im.crop((0,0,1400,1100)).save('/tmp/gta/curve.png')
