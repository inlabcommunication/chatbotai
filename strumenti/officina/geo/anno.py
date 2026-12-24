import json,math,subprocess,collections,urllib.parse
from concurrent.futures import ThreadPoolExecutor
LON0,LAT0=16.9765,40.6090; KX,KZ=111320*math.cos(math.radians(LAT0)),110950
def ll(x,z): return LON0+x/KX,LAT0-z/KZ
B='https://webapps.sit.puglia.it/arcgis/rest/services/Background/CTR2008/MapServer'
def q(a):
    x0,z0,d=a; lo0,la1=ll(x0,z0); lo1,la0=ll(x0+d,z0+d)
    u=f"{B}/1/query?"+urllib.parse.urlencode(dict(where='1=1',geometry=f'{lo0},{la0},{lo1},{la1}',geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,outFields='OBJECTID,TEXTSTRING,LAYER,ANGLE,XOFFSET,YOFFSET,LYRCOLOR',returnGeometry='true',f='json'))
    for _ in range(3):
        r=subprocess.run(['curl','-sS','-m','50',u],capture_output=True)
        try: return json.loads(r.stdout)
        except Exception: pass
    return {'error':'vuoto'}
if __name__=='__main__':
    x0,z0,x1,z1,d=-1300,-1500,1500,2700,350
    ris={}; err=[]; pieni=0
    with ThreadPoolExecutor(8) as p:
        for r in p.map(q,[(x,z,d) for x in range(x0,x1,d) for z in range(z0,z1,d)]):
            if 'features' not in r: err.append(str(r)[:200]); continue
            pieni+=bool(r.get('exceededTransferLimit'))
            for f in r['features']: ris[f['attributes']['OBJECTID']]=f
    print('errori',len(err),err[:1],'pieni',pieni,len(ris)); json.dump(list(ris.values()),open('/opt/lavoro/geo/sit/ctr1.json','w'))
    c=collections.Counter(f['attributes'].get('LAYER') for f in ris.values()); print(c.most_common(40))
    v=collections.defaultdict(list)
    for f in ris.values(): v[f['attributes'].get('LAYER')].append(f['attributes'].get('TEXTSTRING'))
    for k in v: print(k,v[k][:18])
