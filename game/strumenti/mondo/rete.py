"""Rete delle strade per auto e pedoni. Scrive rete.pkl: nodi, archi (percorso, largo, senso, sosta, nome, velocita), marciapiedi e attraversamenti"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from comune import *; import pickle,random,shapely
from shapely.ops import substring
from shapely.strtree import STRtree
from collections import defaultdict,Counter
archi,nuovo=pickle.load(open(LAV+'archi.pkl','rb')); fin,BU,PO=pickle.load(open(LAV+'suolo.pkl','rb')); rn=random.Random(5); shapely.prepare(BU)
AUTO={'motorway','primary','secondary','tertiary','residential','unclassified','living_street','service'}
V=dict(motorway=30,primary=20,secondary=16,tertiary=12,residential=9,unclassified=11,living_street=4,service=5)
E=[a for a in archi if a['t']['highway'] in AUTO and a['l'].length>1 and not a['t'].get('tunnel') and a['t'].get('access')!='private']
# componente principale
g=defaultdict(set)
for a in E: g[a['ref'][0]].add(a['ref'][-1]); g[a['ref'][-1]].add(a['ref'][0])
visti=set();best=set()
for n in g:
    if n in visti: continue
    c={n};s=[n]
    while s:
        for w in g[s.pop()]:
            if w not in c: c.add(w); s.append(w)
    visti|=c
    if len(c)>len(best): best=c
E=[a for a in E if a['ref'][0] in best]; N={n:i for i,n in enumerate(sorted({n for a in E for n in(a['ref'][0],a['ref'][-1])}))}
nodi=[tuple(round(v,2) for v in nuovo[n]) for n in N]; R=[]
for a in E:
    t=a['t']; k=t['highway']; ow={'yes':1,'-1':-1}.get(t.get('oneway'),0) or (1 if k=='motorway' or t.get('junction')=='roundabout' else 0); l=list(a['l'].coords); i,j=N[a['ref'][0]],N[a['ref'][-1]]
    l[0]=nuovo[a['ref'][0]]; l[-1]=nuovo[a['ref'][-1]]
    if ow==-1: l=l[::-1]; i,j=j,i; ow=1
    c=a['c']; so=0
    if a['urb'] and k in('residential','tertiary','living_street') and a['l'].length>24:
        if ow and c>=5.2: so=rn.choice([1,1,-1]) if c<7.4 else 2 # 1 destra, -1 sinistra, 2 entrambi
        elif not ow and c>=7.4: so=rn.choice([1,-1])
    R.append(dict(a=i,b=j,p=[(round(x,2),round(z,2)) for x,z in l],c=round(c,2),m=round(a['m'],2),ow=int(ow),so=so,k=k,v=V[k]*(.8 if ow and k=='residential' else 1),n=t.get('name') or t.get('ref') or '',ponte=bool(t.get('bridge')),cl=a.get('classe','asfalto')))
print('nodi',len(nodi),'archi',len(R),Counter(r['k'] for r in R),'sensi unici',sum(r['ow'] for r in R),'km',round(sum(LineString(r['p']).length for r in R)/1000,1))
# --- pedoni: due corsie per arco (sinistra/destra), tagliate prima dell'incrocio
inc=defaultdict(list)
for i,r in enumerate(R): inc[r['a']].append((i,0)); inc[r['b']].append((i,1))
for a in archi:
    if a['t']['highway'] in('footway','pedestrian','path','cycleway','steps') and a['l'].length>4 and not a['t'].get('tunnel'):
        pass
pn=[];pe=[];lat={}
def nodo(x,z): pn.append((round(x,2),round(z,2))); return len(pn)-1
for i,r in enumerate(R):
    if r['k'] in('motorway','primary') : continue
    l=LineString(r['p']); 
    if l.length<5: continue
    ta=[0,0]
    for e,n in((0,r['a']),(1,r['b'])):
        if len(inc[n])>1: ta[e]=max((R[j]['c']/2+max(.7,R[j]['m']*.6)) for j,_ in inc[n] if j!=i)
    if ta[0]+ta[1]>l.length*.8: s=l.length*.8/(ta[0]+ta[1]); ta=[ta[0]*s,ta[1]*s]
    q=substring(l,ta[0],l.length-ta[1]); off=r['c']/2+(r['m']/2 if r['m'] else -.55)
    for s in(1,-1): # 1 = sinistra guardando da a verso b
        try: o=q.parallel_offset(off,'right' if s>0 else 'left',join_style=2)  # z verso il basso: destra/sinistra scambiate
        except Exception: continue
        if o.is_empty or o.geom_type!='LineString': continue
        c=list(o.simplify(.15).coords)
        if math.dist(c[0],q.coords[0])>math.dist(c[-1],q.coords[0]): c=c[::-1]
        if shapely.intersects(BU,LineString(c)): c=[p for p in c if not shapely.contains_xy(BU,*p)]
        if len(c)<2: continue
        A=nodo(*c[0]);B_=nodo(*c[-1]); pe.append((A,B_,[(round(x,2),round(z,2)) for x,z in c],0,i)); lat[(i,s,0)]=A; lat[(i,s,1)]=B_
def ang(i,e):
    p=R[i]['p']; a,b=(p[0],p[1]) if e==0 else (p[-1],p[-2]); return math.atan2(b[1]-a[1],b[0]-a[0])
zebre=[]
for n,L in inc.items():
    L=sorted(L,key=lambda q:ang(*q)); k=len(L)
    # verso crescente dell'angolo (x verso z): dal lato "dopo" di un arco al lato "prima" del successivo
    def lati(i,e): # nodo sul lato con angolo minore / maggiore, uscendo dall'incrocio
        s=1 if e==0 else -1; return lat.get((i,s,e)),lat.get((i,-s,e))
    for q in range(k):
        i,e=L[q]; sx,dx=lati(i,e)
        if sx is not None and dx is not None and k>1:
            zeb=R[i]['m']>0 and (R[i]['k'] in('tertiary','secondary') or R[i]['c']>=7.) and k>2; pe.append((sx,dx,[pn[sx],pn[dx]],2 if zeb else 1,i))
            if zeb: zebre.append((pn[sx],pn[dx],round(ang(i,e),3),R[i]['c']))
        if k>1:
            j,f=L[(q+1)%k]; a=lati(i,e); b=lati(j,f)
            # fra due archi consecutivi: unisco i due lati piu vicini
            c=[(math.dist(pn[u],pn[v]),u,v) for u in a for v in b if u is not None and v is not None]
            if c:
                d,u,v=min(c)
                if d<14 and not shapely.intersects(BU,LineString([pn[u],pn[v]]).buffer(.01)): pe.append((u,v,[pn[u],pn[v]],0,-1))
print('pedoni: nodi',len(pn),'tratti',len(pe),'zebre',len(zebre))
# --- posti auto lungo la strada
posti=[];zebP=STRtree([Point((a[0]+b[0])/2,(a[1]+b[1])/2) for a,b,_,_ in zebre]) if zebre else None
for i,r in enumerate(R):
    if not r['so']: continue
    l=LineString(r['p']); s=9.
    while s<l.length-9:
        for lato in((1,-1) if r['so']==2 else (r['so'],)):
            p=l.interpolate(s); q=l.interpolate(s+.5); an=math.atan2(q.x-p.x,q.y-p.y); dx,dz=math.sin(an),math.cos(an); of=r['c']/2-1.0
            # a destra guardando avanti: avanti=(sin,cos), destra=(-cos,sin)
            x,z=p.x+(-dz)*of*lato,p.y+dx*of*lato
            if zebP is None or zebP.query(Point(x,z).buffer(6)).size==0: posti.append((round(x,2),round(z,2),round(an if (r['ow'] or lato==1) else an+math.pi,3),i))
        s+=5.6
print('posti auto',len(posti))
pickle.dump(dict(nodi=nodi,archi=R,pn=pn,pe=pe,zebre=zebre,posti=posti),open(LAV+'rete.pkl','wb'))
