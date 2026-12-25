import sys; sys.path.insert(0,'/home/user/chatbotai/game/strumenti/blender')
from mezzi_base import *
a=sys.argv[sys.argv.index('--')+1:]
for sp in a:
    n,u,g,l,rx,mn=sp.split(','); p=carica(u,float(g),float(l)); print('##',n)
    for c in np.unique(p.cp):
        k=p.cp==c; o=p.nob[p.ob[k][0]]; m=p.nma[p.ma[k][0]]
        if k.sum()<int(mn) or not re.search(rx,o+' '+m): continue
        q=p.v[p.f[k]].reshape(-1,3); print(c,o[-26:].replace('Object_','O'),k.sum(),' '.join('%.2f:%.2f'%(x,y) for x,y in zip(q.min(0),q.max(0))))
