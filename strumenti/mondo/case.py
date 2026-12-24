"""Divide gli isolati in case vere (fronti di 6-12 m), con altezze stimate dalle ombre. Scrive /opt/lavoro/mondo/case.pkl
unita: dict(p=poligono, tipo, piani, h (gronda), fronti=[(a,b,strada?)], zona, id)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from comune import *; import pickle,time,random,shapely
from shapely.strtree import STRtree
from shapely.geometry import MultiPoint
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ombre.py')).read().split("if __name__=='__main__':")[0].split('B,BU,cor=')[0])
t0=time.time(); B,BU0,cor=pickle.load(open(LAV+'edifici.pkl','rb')); fin,BU,PO=pickle.load(open(LAV+'suolo.pkl','rb')); shapely.prepare(BU)
strada=shapely.union_all([fin['asfalto'],fin['basole'],fin['piazza'],fin['marciapiede']]); vicstr=strada.buffer(3.2); shapely.prepare(vicstr)
AZ=math.radians(23); SX,SZ=math.sin(AZ),-math.cos(AZ); TAN=1.13
def altezza(a,b,n):
    """altezza (m) dall'ombra davanti al fronte a-b con normale uscente n; None se il fronte e' al sole"""
    k=n[0]*SX+n[1]*SZ
    if k<.3: return None
    a=np.array(a);b=np.array(b);n=np.array(n); l=np.hypot(*(b-a)); ds=np.arange(0,13,.25); R=[]
    for s in np.arange(min(1.,l/2),l,1.):
        q=a+(b-a)*s/l; P=q[None]+n[None]*ds[:,None]; x,z=P[:,0],P[:,1]
        if not(x0+1<x.min() and x.max()<x0+L*len(X)-1 and z0+1<z.min() and z.max()<z0+L*len(Z)-1): return None
        dentro=shapely.contains_xy(BU,x,z); fine=np.argmax(dentro[3:])+3 if dentro[3:].any() else len(ds)
        v=camp(lum,x,z)[:fine]; g=camp(verde,x,z)[:fine]
        if len(v)<8 or g[:min(len(g),20)].mean()>.035: continue
        w=np.where(v[2:]>.545)[0]
        if len(w) and w[0]<2: R.append(0.); continue
        R.append(ds[w[0]+2] if len(w) else ds[len(v)-1])
    if len(R)<2: return None
    return float(np.median(R))/k*TAN
rn=random.Random(7)
Z_=[('storico',Polygon([(-345,-570),(-163,-570),(-163,-228),(-345,-228)])),('griglia',Polygon([(-163,-570),(60,-570),(60,-228),(-163,-228)])),('nuovo',Polygon([(60,-640),(460,-640),(460,-60),(60,-60)])),('sud',Polygon([(-420,-228),(330,-228),(330,440),(-420,440)]))]
def zona(p):
    c=p.centroid
    for n,q in Z_:
        if q.contains(c): return n
    return 'campagna'
LARG=dict(storico=(5.2,7.6),griglia=(6.,9.),nuovo=(9.,14.),sud=(7.5,12.),campagna=(9.,14.))
tipi=[(poli(f),f['attributes']['DESCR']) for f in ctr(5)]; tipi=[(p,d) for p,d in tipi if p is not None and not p.is_empty]; TT=STRtree([p for p,d in tipi])
nd,W=osm(); ot=[(Polygon([nd[n] for n in r]).buffer(0),t['building']) for t,r in W if 'building' in t and len(r)>3]; TO=STRtree([p for p,d in ot])
def tipo(p):
    c=p.representative_point(); r=set()
    for T_,l in ((TT,tipi),(TO,ot)):
        for j in T_.query(c):
            if l[j][0].contains(c): r.add(l[j][1])
    if r&{'baracca','shed'}: return 'baracca'
    if r&{'tettoia','roof'}: return 'tettoia'
    if r&{'serra','greenhouse'}: return 'serra'
    if r&{'capannone','industrial'}: return 'capannone'
    if r&{'chiesa','church','castello','cappella cimitero','train_station'}: return 'speciale'
    if 'edificio diroccato' in r: return 'rudere'
    return 'casa'
unita=[]
def spezza(p,z):
    """taglia l'isolato: punti di taglio lungo il bordo, poi Voronoi dei fronti"""
    p=Polygon(p.exterior.simplify(.35).coords,[i.simplify(.35).coords for i in p.interiors if Polygon(i).area>4]).buffer(0)
    if p.geom_type!='Polygon': p=max(p.geoms,key=lambda q:q.area)
    r=p.exterior; c=np.array(r.coords)[:-1]; n=len(c); seg=np.hypot(*(np.roll(c,-1,0)-c).T); tot=seg.sum(); cum=np.concatenate([[0],np.cumsum(seg)]); lo,hi=LARG[z]
    # spigoli veri
    d=(np.roll(c,-1,0)-c)/seg[:,None]; ang=np.array([abs(math.atan2(d[i-1][0]*d[i][1]-d[i-1][1]*d[i][0],d[i-1]@d[i])) for i in range(n)]); sp=[i for i in range(n) if ang[i]>.6]
    if len(sp)<2: return [p]
    tagli=[]
    for q in range(len(sp)):
        a=cum[sp[q]]; b=cum[sp[(q+1)%len(sp)]]; l=(b-a)%tot or tot
        if l<lo*1.55: continue
        if l<lo*2.6: tagli.append((a+l*rn.uniform(.44,.56))%tot); continue
        w=rn.uniform(lo,hi); k=max(2,round(l/((lo+hi)/2))); pr=np.array([rn.uniform(.82,1.18) for _ in range(k)]); pr=np.cumsum(pr)/pr.sum()*l
        tagli+=[(a+x)%tot for x in pr[:-1]]
    if len(tagli)<2: return [p]
    tagli=sorted(tagli); S=np.arange(.35,tot,.7); et=np.searchsorted(tagli,S)%len(tagli); pt=[r.interpolate(s) for s in S]; m_=np.array([(q.x,q.y) for q in pt])
    vor=shapely.voronoi_polygons(MultiPoint(m_),extend_to=p.buffer(5)); ce=pezzi(vor); tr=STRtree(ce); gr={}
    for i,q in enumerate(pt):
        for j in tr.query(q):
            if ce[j].contains(q): gr.setdefault(int(et[i]),[]).append(ce[j]); break
    out=[]
    for g in gr.values(): 
        for q in pezzi(shapely.union_all(g).intersection(p)): out.append(q)
    out=[q for q in out if q.area>.5]
    try: out=[q for g in shapely.coverage_simplify(out,.6) for q in pezzi(g)]
    except Exception as e: pass
    # le schegge si uniscono al vicino con piu bordo in comune
    out.sort(key=lambda q:q.area)
    while len(out)>1 and out[0].area<22:
        q=out.pop(0); j=max(range(len(out)),key=lambda j:q.boundary.intersection(out[j].buffer(.05)).length); u=q.union(out[j].buffer(.02)); out[j]=max(pezzi(u),key=lambda v:v.area); out.sort(key=lambda q:q.area)
    return out
bl=0
for p in pezzi(BU):
    if p.area<6: continue
    t=tipo(p); z=zona(p)
    if t in('baracca','tettoia','serra','capannone','speciale','rudere') or p.area<95: unita.append(dict(p=p,tipo=t if not(t=='casa' and p.area<16) else 'baracca',zona=z,b=bl)); bl+=1; continue
    fronte=p.exterior.intersection(vicstr).length/p.exterior.length
    pz=spezza(p,z) if (p.area>190 or fronte>.4) else [p]
    unita+=[dict(p=q,tipo='casa',zona=z,b=bl) for q in pz]; bl+=1
print('unita',len(unita),'isolati',bl,round(time.time()-t0,1),'s')
# fronti: lati esterni del blocco; altezza dalle ombre
bordo=BU.boundary; shapely.prepare(bordo); BB=BU.buffer(-.25); shapely.prepare(BB)
for u in unita:
    p=u['p']; c=np.array(p.exterior.coords); c=c[::-1] if shapely.is_ccw(p.exterior) else c; F=[];hs=[]
    for a,b in zip(c[:-1],c[1:]):
        l=np.hypot(*(b-a)); 
        if l<.25: continue
        t=(b-a)/l; n=np.array([t[1],-t[0]]); mm=(a+b)/2
        if p.contains(Point(*(mm+n*.15))): n=-n
        q=mm+n*.6; fuori=not shapely.contains_xy(BU,q[0],q[1]); s=fuori and shapely.contains_xy(vicstr,*(mm+n*.8)); F.append((tuple(a),tuple(b),2 if s else 1 if fuori else 0))
        if fuori and l>3:
            h=altezza(a,b,n)
            if h is not None: hs.append((h,l*(n[0]*SX+n[1]*SZ)))
    u['fronti']=F; u['ho']=float(np.average([h for h,w in hs],weights=[w for h,w in hs])) if hs else None
val_=[u['ho'] for u in unita if u['ho'] is not None and u['tipo']=='casa']; print('altezze misurate',len(val_),np.percentile(val_,[5,25,50,75,95]).round(1))
pickle.dump(unita,open(LAV+'case0.pkl','wb')); print(round(time.time()-t0,1),'s')
