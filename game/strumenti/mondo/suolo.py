"""Divide il terreno in poligoni (asfalto, basole, marciapiedi, cordoli, piazze, prati, cortili) senza buchi ne sovrapposizioni.
Scrive /opt/lavoro/mondo/suolo.pkl : {classe: geometria}, cordoli = linee fra strada e marciapiede"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from comune import *; import pickle,time
from shapely.strtree import STRtree
from shapely import set_precision
from shapely.ops import linemerge
import shapely
GS=.01
def val(g):
    if not g.is_valid: g=shapely.make_valid(g)
    if g.geom_type in('Polygon','MultiPolygon'): return g
    p=pezzi(g); return MultiPolygon(p) if p else Polygon()
class Z: # geometria con operazioni robuste su griglia di 1 cm
    pass
_un=unary_union
def unary_union(l): l=[val(g) for g in l if g is not None and not g.is_empty]; return shapely.union_all(l,grid_size=GS) if l else Polygon()
def dif(a,b): return shapely.difference(val(a),val(b),grid_size=GS)
def inter(a,b): return shapely.intersection(val(a),val(b),grid_size=GS)
def uni(*g): return unary_union(g)
t0=time.time(); archi,nuovo=pickle.load(open(LAV+'archi.pkl','rb')); B,BU,cor=pickle.load(open(LAV+'edifici.pkl','rb')); nd,W=osm()
G=.02; pr=lambda g:set_precision(g,G) # griglia di 2 cm: tutto combacia
BU=pr(BU.simplify(.08)); AREA=box(-717,-887,1141,2552)
CENTRO=Polygon([(-330,-565),(-163,-565),(-163,-232),(-300,-228)]) # lastricato chiaro
PONTI=[a for a in archi if a['t'].get('bridge') or a['t'].get('tunnel')]; vie=[a for a in archi if not a['t'].get('tunnel') and not a['t'].get('bridge')]
def classe(a):
    k=a['t']['highway']; s=a['t'].get('surface','')
    if k in('living_street','pedestrian','steps'): return 'basole'
    if k=='track' or s in('gravel','compacted','earth','ground','dirt') : return 'sterrato'
    if k=='path': return 'sterrato'
    if k in('footway','cycleway'): return 'vialetto'
    p=a['l'].interpolate(.5,normalized=True)
    if CENTRO.contains(p) and k in('residential','service','unclassified'): return 'basole'
    return 'asfalto'
forma={}
for a in vie:
    c=a['classe']=classe(a); g=a['l'].buffer(a['c']/2,cap_style='flat',join_style='round',quad_segs=3); e=a['l'].coords
    g=uni(uni(g,Point(e[0]).buffer(a['c']/2,quad_segs=3)),Point(e[-1]).buffer(a['c']/2,quad_segs=3)); forma.setdefault(c,[]).append(g)
F={k:unary_union(v) for k,v in forma.items()}
# raccordo gli angoli degli incroci e tolgo le case
def raccorda(g,r): return g.buffer(r,quad_segs=3).buffer(-r,quad_segs=3)
guid=unary_union([F.get('asfalto'),F.get('basole')]); lim=BU.buffer(.35,join_style='mitre')
guidT=dif(raccorda(guid,2.4),lim)
bas=uni(inter(F['basole'].buffer(.05),guidT),inter(guidT,CENTRO)); asf=dif(guidT,bas)
# aree con nome dalla mappa
def aree(f): 
    r=[]
    for t,ref in W:
        if ref[0]==ref[-1] and len(ref)>3 and f(t): r.append(Polygon([nd[n] for n in ref]).buffer(0))
    return unary_union(r) if r else Polygon()
piazze=aree(lambda t:t.get('highway')=='pedestrian' and t.get('area')=='yes'); prati=aree(lambda t:t.get('leisure') in('park','playground','garden')); posti=aree(lambda t:t.get('amenity') in('parking','fuel')); campi=aree(lambda t:t.get('leisure')=='pitch')
PCH=Polygon([(-229,-463),(-184.5,-459),(-189,-383),(-235,-387)]) # sagrato della chiesa madre (dalla foto aerea)
piazze=uni(piazze,PCH)
strada=uni(dif(guidT,piazze.buffer(-.01)),dif(posti,BU))
asf=uni(dif(asf,piazze),dif(dif(posti,BU),bas)); bas=dif(bas,piazze)
# marciapiedi
mar=unary_union([a['l'].buffer(a['c']/2+a['m'],cap_style='flat',join_style='round',quad_segs=3) for a in vie if a['m']>0 and a['classe'] in('asfalto','basole')])
mar=dif(raccorda(uni(mar,guidT),1.5),guidT); mar=dif(mar,posti)
pieno=unary_union([strada,mar,BU]); buchi=dif(raccorda(pieno,1.7),pieno) # intercapedini strette fra marciapiede e casa
mar=dif(dif(uni(mar,buchi),BU),strada); mar=unary_union([p for p in pezzi(mar.buffer(-.12).buffer(.12,join_style='mitre')) if p.area>1.2])
piazze=dif(dif(piazze,BU),strada)
rial=unary_union([mar,piazze]) # tutto cio che e' rialzato
vial=dif(dif(dif(F.get('vialetto',Polygon()),BU),strada),rial); ster=dif(F.get('sterrato',Polygon()),unary_union([BU,strada,rial,vial]))
prati=dif(prati,unary_union([BU,strada,rial,vial,ster]))
cord=dif(inter(rial,strada.buffer(.2,join_style='mitre')),strada)
mar=dif(mar,cord); piazze=dif(dif(piazze,cord),mar)
# cortili: resti chiusi fra le case
occ=unary_union([BU,strada,mar,piazze,cord,vial,ster,prati,campi]); BV=BU.buffer(.3); vic=dif(BU.buffer(9,quad_segs=2),occ); cort=[];orti=[]
paese=Polygon([(-330,-880),(250,-880),(420,-600),(420,-330),(330,60),(300,330),(-250,440),(-430,120),(-330,-250)])
for p in pezzi(vic):
    q=inter(p,paese)
    for x in pezzi(q):
        if x.area<3: cort.append(x); continue
        c=x.length and x.boundary.intersection(BV).length/x.length; (cort if (c>.5 or x.area<260) else orti).append(x)
cort=unary_union(cort) if cort else Polygon(); orti=unary_union(orti) if orti else Polygon()
S=dict(asfalto=asf,basole=bas,marciapiede=mar,piazza=piazze,cordolo=cord,vialetto=vial,sterrato=ster,prato=prati,cemento=cort,orto=orti,campo=dif(campi,unary_union([BU,strada,rial])))
# precisione e taglio in ordine, cosi non resta alcuna sovrapposizione
fin={};gia=BU
for k in('asfalto','basole','cordolo','marciapiede','piazza','vialetto','sterrato','campo','prato','cemento','orto'):
    g=dif(inter(pr(unary_union(pezzi(S[k])).simplify(.04)),AREA),gia); g=unary_union([p for p in pezzi(pr(g)) if p.area>.25]); fin[k]=g; gia=uni(gia,g)
print({k:(round(g.area),len(pezzi(g)),sum(len(p.exterior.coords)+sum(len(i.coords) for i in p.interiors) for p in pezzi(g))) for k,g in fin.items()},round(time.time()-t0,1),'s')
pickle.dump((fin,BU,PONTI),open(LAV+'suolo.pkl','wb'))
