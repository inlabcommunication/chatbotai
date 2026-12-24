import json,math,numpy as np
from shapely.geometry import Polygon,LineString,Point,MultiPolygon,box
from shapely.ops import unary_union
LON0,LAT0=16.9765,40.6090; KX,KZ=111320*math.cos(math.radians(LAT0)),110950
def m(lon,lat): return ((lon-LON0)*KX,(LAT0-lat)*KZ)
S='/opt/lavoro/geo/sit/'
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
