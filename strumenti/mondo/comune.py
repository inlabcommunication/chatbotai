import json,math,numpy as np
from shapely.geometry import Polygon,LineString,Point,MultiPolygon,box
from shapely.ops import unary_union
LON0,LAT0=16.9765,40.6090; KX,KZ=111320*math.cos(math.radians(LAT0)),110950
def m(lon,lat): return ((lon-LON0)*KX,(LAT0-lat)*KZ)
import os; QUI=os.path.dirname(os.path.abspath(__file__)); BASE_DATI=QUI+'/dati/' if os.path.isdir(QUI+'/dati/mondo') else '/opt/lavoro/' # li apre strumenti/lavoro/prepara.sh
S=BASE_DATI+'geo/sit/'
def ctr(n): return json.load(open(f'{S}ctr{n}.json'))
def anelli(f): return [[m(*p[:2]) for p in r] for r in f['geometry']['rings']]
def poli(f):
    r=[x for x in anelli(f) if len(x)>=4]
    if not r: return None
    # anello esterno orario in esri; uso il piu grande come esterno
    ps=[Polygon(x).buffer(0) for x in r]; ps.sort(key=lambda p:-p.area); g=ps[0]
    for q in ps[1:]:
        g=g.difference(q) if g.contains(q.representative_point()) else g.union(q)
    return g if not g.is_empty else None
def linee(f): return [LineString([m(*p[:2]) for p in r]) for r in f['geometry']['paths'] if len(r)>1]
import xml.etree.ElementTree as ET
LAV=BASE_DATI+'mondo/'
_d=None
def quota(x,z):
    """quota (m s.l.m.) dal terreno a maglia di 5 m, bilineare"""
    global _d
    if _d is None: from gravina import rimodella; d=np.load(LAV+'dtm.npz'); _d=(rimodella(d['H'].astype(float),float(d['X0']),float(d['Z0']),float(d['S'])),float(d['X0']),float(d['Z0']),float(d['S']))
    H,X0,Z0,S=_d; from scipy.ndimage import map_coordinates
    x=np.asarray(x,float);z=np.asarray(z,float); return map_coordinates(H,[(z-Z0).ravel()/S,(x-X0).ravel()/S],order=1,mode='nearest').reshape(x.shape)
def osm():
    r=ET.parse(LAV+'map.osm').getroot(); nd={n.get('id'):m(float(n.get('lon')),float(n.get('lat'))) for n in r.findall('node')}; W=[]
    for w in r.findall('way'):
        ref=[n.get('ref') for n in w.findall('nd') if n.get('ref') in nd]
        if len(ref)>1: W.append(({t.get('k'):t.get('v') for t in w.findall('tag')},ref))
    return nd,W
def pezzi(g):
    if g is None or g.is_empty: return []
    if g.geom_type=='Polygon': return [g]
    if not hasattr(g,'geoms'): return [] # una linea rimasta da un taglio
    return [p for p in g.geoms if p.geom_type in('Polygon','MultiPolygon') for p in ([p] if p.geom_type=='Polygon' else p.geoms)]
def edifici():
    """contorni veri delle case: OpenStreetMap/Overture + carta regionale dove mancano, cortili tolti"""
    M=json.load(open(QUI+'/../../src/mappa.json')); A=[Polygon(e['p']).buffer(0) for e in M['edifici']]; U=unary_union([p for p in A if p.area>4])
    ag=[];cor=[]
    for f in ctr(5):
        d=f['attributes']['DESCR']; p=poli(f)
        if p is None: continue
        if d=='atrio (cavedio)': cor.append(p)
        elif d in('edificio civile','capannone','chiesa','edificio diroccato','casello') and p.area>12 and p.intersection(U).area<.25*p.area: ag.append(p)
    return A,ag,unary_union(cor)
