import xml.etree.ElementTree as ET, math, json
LAT0,LON0=40.6090,16.9765; KX=111320*math.cos(math.radians(LAT0)); KZ=110950
r=ET.parse('/opt/lavoro/mondo/map.osm').getroot(); N={n.get('id'):((float(n.get('lon'))-LON0)*KX,-(float(n.get('lat'))-LAT0)*KZ) for n in r.iter('node')}
rails=[]
for w in r.iter('way'):
    t={g.get('k'):g.get('v') for g in w.iter('tag')}
    if t.get('railway')=='rail' and t.get('service') is None:
        p=[N[n.get('ref')] for n in w.iter('nd') if n.get('ref') in N]; rails.append((t.get('bridge') or '',[[round(a,1),round(b,1)] for a,b in p]))
json.dump(rails,open('/tmp/claude-0/s/284494415429/scratchpad/rails.json','w'))
for b,p in rails: print(b or 'terra',len(p),p[:3],p[-2:])
