import sys; sys.path.insert(0,'/home/user/chatbotai/game/strumenti/blender')
from mezzi_base import *
def lista(n,u,g,l,rx,mn,box=None,mx=1e9):
    p=carica(u,float(g),float(l)); print('##',n); R=[]
    for c in np.unique(p.cp):
        k=p.cp==c; o=p.nob[p.ob[k][0]]; m=p.nma[p.ma[k][0]]
        if not(mn<=k.sum()<=mx) or not re.search(rx,o+' '+m): continue
        q=p.v[p.f[k]].reshape(-1,3); a,b=q.min(0),q.max(0); e=(a+b)/2
        if box and not all(box[2*i]<=e[i]<=box[2*i+1] for i in range(3)): continue
        R.append((o[:18],k.sum(),' '.join('%.2f:%.2f'%(x,y) for x,y in zip(a,b))))
    for r in R: print(*r)
V=(.2,.55,-1.0,-.2,.5,1.2)
lista('util','f57b',90,3.84,'interior',20,V); lista('media','055f',90,4.2,'INTERIOR',20,V); lista('berl','7fd6',90,4.66,'void',12,V); lista('suv','2866',90,4.34,'void',12,V); lista('toro','888e',0,4.84,'Body',12,V); 
lista('furg badge','8a65',0,5,'exterior_(chrome|metal|black)',4,(-.12,.12,-3,3,.3,2))
lista('moto','15e6',0,2.35,'.',90)
lista('vespa','eada',180,1.77,'.',60)
