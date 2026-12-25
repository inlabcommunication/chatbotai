import sys; sys.path.insert(0,'/home/user/chatbotai/game/strumenti/mondo')
from guarda import *
U=pickle.load(open(LAV+'case0.pkl','rb')); from collections import defaultdict
for z in('storico','griglia','nuovo','sud','campagna'):
    v=np.array([u['ho'] for u in U if u['zona']==z and u['tipo']=='casa' and u['ho'] is not None]); print(z,len([1 for u in U if u['zona']==z and u['tipo']=='casa']),len(v),'zeri',(v<1).mean().round(2),'pos',np.percentile(v[v>=1],[10,25,50,75,90]).round(1))
def col(h):
    if h is None: return (150,150,150,200)
    if h<1: return (0,0,0,220)
    k=min(1,max(0,(h-3)/12)); return (int(255*k),int(200*(1-abs(2*k-1))+40),int(255*(1-k)),215)
def dis(d,P):
    for u in U: d.polygon(P(u['p'].exterior.coords),fill=col(u['ho']),outline=(255,255,255,255))
tavola(-340,-560,60,-60,.4,'/tmp/gta/h1.jpg',dis)
