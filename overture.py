"""Aggiunge a src/mappa.json gli edifici che in OpenStreetMap mancano, da un GeoJSON di Overture Maps.

Uso: overturemaps download --bbox=16.968,40.586,16.990,40.618 -f geojson --type=building -o edifici.geojson
     python3 overture.py edifici.geojson
"""
import sys, json, math
LON0, LAT0 = 16.9765, 40.6090
KX, KZ = 111320 * math.cos(math.radians(LAT0)), 110950
m = json.load(open('src/mappa.json'))
nuovi = 0
for f in json.load(open(sys.argv[1]))['features']:
    if f['properties']['sources'][0]['dataset'] == 'OpenStreetMap' or f['geometry']['type'] != 'Polygon': continue
    p = [[round((x - LON0) * KX, 1), round((LAT0 - y) * KZ, 1)] for x, y in f['geometry']['coordinates'][0][:-1]]
    if len(p) < 3 or any(e['p'] == p for e in m['edifici']): continue
    m['edifici'].append({'p': p, 'h': 0, 'n': None}); nuovi += 1
json.dump(m, open('src/mappa.json', 'w'), separators=(',', ':'), ensure_ascii=False)
print('aggiunti', nuovi, 'totale', len(m['edifici']))
