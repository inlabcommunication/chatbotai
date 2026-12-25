"""Completa le case: piani, quote, stile, colore, tetto, muri a vista verso i vicini. Scrive case.pkl"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from comune import *; import pickle,random,shapely
from shapely.strtree import STRtree
from collections import defaultdict,Counter
U=pickle.load(open(LAV+'case0.pkl','rb')); archi,_=pickle.load(open(LAV+'archi.pkl','rb')); rn=random.Random(11)
VIE=STRtree([a['l'] for a in archi]); PRINC=('Antonio Gramsci','Via Roma','Repubblica','Vittoria','Piazza','Marconi','De Gasperi','Garibaldi','Umberto','Dante','Cavour')
bl=defaultdict(list)
for i,u in enumerate(U): u['id']=i; bl[u['b']].append(u)
def piani_da(h): return max(1,min(5,round((h-.9)/3.3)))
for b,l in bl.items():
    z=l[0]['zona']; mis=[u['ho'] for u in l if u['ho'] is not None and u['ho']>2.2]; med=float(np.median(mis)) if len(mis)>=2 else None; area=sum(u['p'].area for u in l)
    condo=z in('nuovo','sud') and area>420 and rn.random()<(.62 if z=='nuovo' else .38); pc=max(3,min(5,(piani_da(med)+rn.choice([0,1])) if med else rn.choice([3,3,4,4,5]))); tinta=rn.random(); stC=rn.choice(['anni70','anni70','moderno'])
    for u in l:
        t=u['tipo']; h=u['ho']
        if t in('baracca','tettoia','serra'): u.update(piani=1,pt=rn.uniform(2.4,3.),stile=t,tetto='lamiera',par=0,tinta=rn.random()); continue
        if t=='capannone': u.update(piani=1,pt=rn.uniform(5.5,7.5),stile='capannone',tetto='lamiera',par=.6,tinta=rn.random()); continue
        if t=='rudere': u.update(piani=1,pt=rn.uniform(3,4),stile='antico',tetto='coppi',par=.3,tinta=.9); continue
        if t=='speciale': u.update(piani=2,pt=4.5,stile='antico',tetto='piano',par=.8,tinta=.1); continue
        if condo: n=pc; st=stC; ti=tinta
        else:
            if h is not None and h>2.2: n=piani_da(h)
            elif med is not None and rn.random()<.6: n=piani_da(med+rn.uniform(-2.2,1.6))
            else: n=rn.choices([1,2,3,4],dict(storico=[32,56,12,0],griglia=[18,58,22,2],nuovo=[8,48,34,10],sud=[12,50,30,8],campagna=[58,40,2,0])[z])[0]
            if z=='storico': n=min(n,3)
            if z=='campagna': n=min(n,2)
            st=rn.choices(['antico','anni50','anni70','moderno','rurale'],dict(storico=[74,20,6,0,0],griglia=[34,42,18,6,0],nuovo=[2,16,48,34,0],sud=[8,34,40,18,0],campagna=[6,10,24,18,42])[z])[0]; ti=rn.random()
        u.update(piani=n,stile=st,tinta=ti,pt=rn.uniform(3.6,4.3) if st=='antico' else rn.uniform(3.2,3.7),pi=rn.uniform(3.2,3.7) if st=='antico' else rn.uniform(3.0,3.2),par=rn.choice([.35,.5,.9]) if st=='antico' else rn.uniform(.85,1.05),tetto='coppi' if (st in('antico','rurale') and rn.random()<(.16 if z!='campagna' else .4)) or (z=='nuovo' and n<=2 and rn.random()<.3) else 'piano')
        if condo: u['pt']=3.4;u['pi']=3.1;u['par']=1.
for u in U:
    c=np.array(u['p'].exterior.coords); q=quota(c[:,0],c[:,1]); st=[f for f in u['fronti'] if f[2]==2]
    qs=np.concatenate([quota([f[0][0],f[1][0]],[f[0][1],f[1][1]]) for f in st]) if st else q
    u['y']=float(qs.max()-min(.25,(qs.max()-qs.min())*.5)); u['ymin']=float(min(q.min(),qs.min()))-.3; u['h']=u['pt']+(u['piani']-1)*u.get('pi',3.1); u['top']=u['y']+u['h']+u['par']
# nei condomini il tetto e' allo stesso livello
for b,l in bl.items():
    if len(l)>1 and len({(u['piani'],u['pt']) for u in l})==1 and l[0]['stile'] in('anni70','moderno'):
        t=max(u['y'] for u in l)
        if t-min(u['y'] for u in l)<2.2:
            for u in l: u['top']+=t-u['y']; u['h']+=t-u['y']; u['pt']+=t-u['y']
T=STRtree([u['p'] for u in U]); tot=0
for u in U:
    L=[]
    for a,b,k in u['fronti']:
        a=np.array(a);b=np.array(b); l=np.hypot(*(b-a)); t=(b-a)/l; n=np.array([t[1],-t[0]]); mm=(a+b)/2
        if u['p'].contains(Point(*(mm+n*.12))): n=-n
        if k: L.append((k+1,u['ymin'])); continue
        v=None
        for j in T.query(Point(*(mm+n*.35))):
            if U[j] is not u and U[j]['p'].contains(Point(*(mm+n*.35))): v=U[j]
        if v is None: L.append((2,u['ymin'])); continue
        L.append((0,0) if v['top']>=u['top']-.05 else (1,v['top']-v['par']-.02))
    u['lati']=L
    for (a,b,k) in u['fronti']:
        if k==2:
            j=VIE.nearest(Point((a[0]+b[0])/2,(a[1]+b[1])/2)); nome=archi[j]['t'].get('name','') or ''
            u['via']=nome; u['princ']=any(q in nome for q in PRINC) or archi[j]['t']['highway'] in('tertiary','secondary')
pickle.dump(U,open(LAV+'case.pkl','wb'))
print(Counter((u['zona'],u['piani']) for u in U if u['tipo']=='casa').most_common(20)); print(Counter(u['stile'] for u in U),'lati',Counter(k for u in U for k,_ in u['lati']))
