"""Alberi, muri, siepi e campi veri dalla carta regionale + OpenStreetMap. Scrive verde.pkl"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from comune import *; import pickle,random,shapely,time
from shapely.ops import polygonize,linemerge
from shapely.strtree import STRtree
from collections import Counter,defaultdict
t0=time.time(); rn=random.Random(3); fin,BU,PO=pickle.load(open(LAV+'suolo.pkl','rb')); nd,W=osm(); archi,_=pickle.load(open(LAV+'archi.pkl','rb'))
C3=ctr(3);C4=ctr(4); L4=defaultdict(list)
for f in C4: L4[f['attributes']['DESCR']]+=linee(f)
stra=shapely.union_all([fin[k] for k in('asfalto','basole','cordolo','marciapiede','piazza','vialetto','campo')]); occ=shapely.union_all([stra,BU]).buffer(.15); shapely.prepare(occ)
ferr=[LineString([nd[n] for n in r]) for t,r in W if t.get('railway')=='rail']; FE=shapely.union_all(ferr).buffer(5.5); shapely.prepare(FE)
# campi: facce fra limiti di coltura, muri, strade
RIQ=box(-1290,-1490,1490,2690)
lin=[l for k in('limite di coltura','muro a secco','muro in calce','muro sostegno','strada asf.','strada asf. con muro','strada non asf. rappresentabile','bordo strada pertinenziale non asf.','limite bosco','strada non asf. rapp. muro','rete metallica') for l in L4[k]]+[a['l'] for a in archi]+[RIQ.exterior]
nod=shapely.union_all([l.simplify(.3) for l in lin],grid_size=.5); facce=[p for p in polygonize(nod) if p.area>120]
SIM={'simbolo uliveto':'uliveto','simbolo vigneto':'vigneto','simbolo frutteto':'frutteto','simbolo seminativo':'seminativo','simbolo incolto':'incolto','simbolo macchia mediterranea':'macchia','simbolo quercia-olmo':'bosco','simbolo pino':'pineta'}
pun=[(m(f['geometry']['x'],f['geometry']['y']),SIM[f['attributes']['DESCR']]) for f in C3 if f['attributes']['DESCR'] in SIM]; TF=STRtree(facce); vo=defaultdict(Counter)
for (x,z),k in pun:
    q=Point(x,z)
    for j in TF.query(q):
        if facce[j].contains(q): vo[j][k]+=1
nat=[(Polygon([nd[n] for n in r]).buffer(0),{'scrub':'macchia','wood':'bosco','heath':'macchia','grassland':'incolto','bare_rock':'roccia'}.get(t.get('natural')) or {'forest':'pineta' if t.get('leaf_type')=='needleleaved' else 'bosco','quarry':'cava'}.get(t.get('landuse'))) for t,r in W if r[0]==r[-1] and len(r)>3 and (t.get('natural') or t.get('landuse'))]; nat=[(p,k) for p,k in nat if k and not p.is_empty]
cl=[None]*len(facce)
for j,c in vo.items(): cl[j]=c.most_common(1)[0][0]
for j,p in enumerate(facce):
    if cl[j]: continue
    q=p.representative_point(); r=[k for g,k in nat if g.contains(q)]; cl[j]=r[0] if r else None
cen=np.array([p.representative_point().coords[0] for p in facce]); con=[j for j in range(len(facce)) if cl[j]]
for j,p in enumerate(facce):
    if cl[j] is None:
        if p.area>60000: cl[j]='incolto'; continue
        d=np.hypot(*(cen[con]-cen[j]).T); k=con[int(d.argmin())]; cl[j]=cl[k] if d.min()<260 and cl[k] in('uliveto','frutteto','incolto','macchia') and rn.random()<.75 else 'incolto'
print('facce',len(facce),Counter(cl),round(time.time()-t0,1),'s')
# raster delle classi naturali sulla maglia di 5 m
import rasterio.features as rf; from rasterio.transform import from_origin
KL=['incolto','uliveto','vigneto','frutteto','seminativo','macchia','bosco','pineta','roccia','cava']; d=np.load(LAV+'dtm.npz'); H=d['H']; S=5.; nz,nx=H.shape; tr=rasterio.Affine(S,0,-1300-S/2,0,S,-1500-S/2) if False else __import__('rasterio').Affine(S,0,-1302.5,0,S,-1502.5)
R=rf.rasterize([(p,KL.index(c)) for p,c in sorted(zip(facce,cl),key=lambda q:-q[0].area)],out_shape=(nz,nx),transform=tr,fill=0,dtype='uint8')
for g,k in nat:
    if k in('macchia','bosco','pineta','roccia','cava') and g.area>500: M=rf.rasterize([(g,1)],out_shape=(nz,nx),transform=tr,fill=0,dtype='uint8').astype(bool); R[M&np.isin(R,[0,5,6,7,8])]=KL.index(k)
gz,gx=np.gradient(H,S); pend=np.hypot(gx,gz); R[(pend>.62)]=KL.index('roccia')
# colture a filari: poligono, direzione, passo (gli alberi li pianta il gioco)
camp=[]; occA=pezzi(occ); occT=STRtree(occA)
def vicini(p,r): 
    b=p.buffer(r+1).bounds; bb=box(*b); L=[occA[j].intersection(bb) if occA[j].area>2e4 else occA[j] for j in occT.query(p.buffer(r))]; return shapely.union_all(L).buffer(r,quad_segs=2) if L else Polygon()
for p,c in zip(facce,cl):
    if c not in('uliveto','vigneto','frutteto'): continue
    q=p.difference(vicini(p,2.2)).buffer(-1.6).simplify(.6)
    for x in pezzi(q):
        if x.area<160: continue
        e=np.array(x.minimum_rotated_rectangle.exterior.coords); s=np.hypot(*np.diff(e,axis=0).T); i=int(s[:2].argmax()); a=math.atan2(*(e[i+1]-e[i])); ps={'uliveto':(6.2,5.4) if rn.random()<.55 else (9,8.4),'vigneto':(2.6,2.0),'frutteto':(5,4)}[c]
        camp.append((c,round(a,3),*ps,[(round(u,1),round(v,1)) for u,v in x.exterior.coords[:-1]]))
print('campi coltivati',len(camp),Counter(c[0] for c in camp),round(time.time()-t0,1),'s',flush=True)
# alberi singoli e filari
al=[];gr=set()
def albero(sp,x,z,s=1.):
    if shapely.contains_xy(BU,x,z) or shapely.contains_xy(FE,x,z): return
    k=(int(x/2.2),int(z/2.2))
    if k in gr: return
    gr.add(k); al.append((sp,round(x,1),round(z,1),round(s*rn.uniform(.82,1.2),2)))
strT=STRtree([p for p in pezzi(fin['asfalto'])+pezzi(fin['basole'])]); SP=pezzi(fin['asfalto'])+pezzi(fin['basole'])
instr=shapely.union_all([fin['asfalto'],fin['basole']]).buffer(-.2); shapely.prepare(instr); PAE=box(-430,-640,420,440)
fil=[l for l in L4['alberi in filari']]+[LineString([nd[n] for n in r]) for t,r in W if t.get('natural')=='tree_row']
for l in fil:
    n=max(1,int(l.length/6.5)); sp=rn.choice(['leccio','leccio','pino_domestico','oleandro']) if PAE.intersects(l) else rn.choice(['cipresso','pino_domestico','leccio','ulivo'])
    for i in range(n+1):
        p=l.interpolate(min(l.length,i*l.length/n)); 
        if not shapely.contains_xy(instr,p.x,p.y): albero(sp,p.x,p.y)
for f in C3:
    if f['attributes']['DESCR']!='albero isolato': continue
    x,z=m(f['geometry']['x'],f['geometry']['y'])
    if shapely.contains_xy(instr,x,z): continue
    urb=PAE.contains(Point(x,z)); albero(rn.choices(['leccio','pino_domestico','ulivo','palma','agrume','cipresso','fico_dindia','oleandro'],[26,22,22,7,12,5,2,6] if urb else [14,16,46,1,8,5,6,2])[0],x,z)
# bosco e pineta e macchia: densita, li semina il gioco dal raster
# siepi/oleandri del viale e del sagrato
for x,z0,z1 in((-223,-455,-392),(-190,-452,-388)):
    for z in np.arange(z0,z1,7): albero('leccio',x+(z+420)*-.06,z,.8)
print('alberi',len(al),Counter(a[0] for a in al),round(time.time()-t0,1),'s',flush=True)
# muri
mu=[]; TIP={'muro in calce':0,'muro a secco':1,'muro sostegno':2,'rete metallica':3,'siepe':4,'strada asf. con muro':0,'strada non asf. rapp. muro':1,'strada asf. con muro di sostegno':2}
occ2=shapely.union_all([fin[k] for k in('asfalto','basole','cordolo','marciapiede','piazza','vialetto','sterrato')]+[BU]).buffer(.12,quad_segs=1); shapely.prepare(occ2); o2=pezzi(occ2); T2=STRtree(o2)
def vic2(l):
    bb=box(*l.buffer(.5).bounds); L=[o2[j].intersection(bb) for j in T2.query(l)]; return shapely.union_all(L) if L else Polygon()
for k,t in TIP.items():
    g=linemerge(shapely.union_all([l.simplify(.15) for l in L4[k]])) if L4[k] else None
    if g is None: continue
    for l in (g.geoms if hasattr(g,'geoms') else [g]):
        q=l.difference(vic2(l)) if shapely.intersects(occ2,l) else l
        for x in (q.geoms if hasattr(q,'geoms') else [q]):
            if x.geom_type=='LineString' and x.length>1.6 and x.intersects(RIQ): mu.append((t,round([rn.uniform(1.1,1.9),rn.uniform(.9,1.25),rn.uniform(.9,1.3),1.7,1.4][t],2),[(round(a,2),round(b,2)) for a,b in x.simplify(.12).coords]))
print('muri',len(mu),Counter(q[0] for q in mu),'punti',sum(len(q[2]) for q in mu),round(time.time()-t0,1),'s')
FEr=[[(round(x,1),round(z,1)) for x,z in l.coords] for l in ferr]
pickle.dump(dict(raster=R,classi=KL,campi=camp,alberi=al,muri=mu,ferrovia=FEr),open(LAV+'verde.pkl','wb'))
