"""Converte un estratto OpenStreetMap (.osm) in src/mappa.json (metri, x=est, z=sud)."""
import sys, json, math, xml.etree.ElementTree as ET
r = ET.parse(sys.argv[1]).getroot()
nodes = {n.get('id'): (float(n.get('lon')), float(n.get('lat'))) for n in r.findall('node')}
LON0, LAT0 = 16.9765, 40.6090
KX, KZ = 111320 * math.cos(math.radians(LAT0)), 110950
def m(c): return [round((c[0] - LON0) * KX, 1), round((LAT0 - c[1]) * KZ, 1)]
out = {'edifici': [], 'strade': [], 'verde': []}
for w in r.findall('way'):
    t = {x.get('k'): x.get('v') for x in w.findall('tag')}
    c = [m(nodes[n.get('ref')]) for n in w.findall('nd') if n.get('ref') in nodes]
    if len(c) < 2: continue
    if 'building' in t:
        lv = t.get('building:levels', '')
        out['edifici'].append({'p': c[:-1], 'h': int(lv) * 3 if lv.isdigit() else 0, 'n': t.get('name')})
    elif 'highway' in t:
        k = t['highway']
        larg = 9 if k in ('motorway', 'trunk', 'primary', 'secondary') else 6.5 if k in ('tertiary', 'residential', 'unclassified') else 3
        out['strade'].append({'p': c, 'w': larg, 'n': t.get('name')})
    elif c[0] == c[-1] and (t.get('leisure') in ('park', 'garden', 'pitch') or t.get('natural') in ('wood', 'scrub') or t.get('landuse') in ('grass', 'forest')):
        out['verde'].append(c[:-1])
json.dump(out, open('src/mappa.json', 'w'), separators=(',', ':'), ensure_ascii=False)
print({k: len(v) for k, v in out.items()})
