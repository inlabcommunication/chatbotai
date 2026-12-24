# Scarica gli oggetti della Carta Tecnica Regionale (SIT Puglia) nell'area del gioco, a riquadri
import json,math,subprocess,sys,collections,urllib.parse
from concurrent.futures import ThreadPoolExecutor
LON0,LAT0=16.9765,40.6090; KX,KZ=111320*math.cos(math.radians(LAT0)),110950
def ll(x,z): return LON0+x/KX,LAT0-z/KZ
B='https://webapps.sit.puglia.it/arcgis/rest/services/Background/CTR2008/MapServer'
def q(a):
    lay,x0,z0,d=a; lo0,la1=ll(x0,z0); lo1,la0=ll(x0+d,z0+d)
    u=f"{B}/{lay}/query?"+urllib.parse.urlencode(dict(where='1=1',geometry=f'{lo0},{la0},{lo1},{la1}',geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,outFields='*',returnGeometry='true',returnZ='true',f='json'))
    for _ in range(3):
        r=subprocess.run(['curl','-sS','-m','60',u],capture_output=True)
        try: d=json.loads(r.stdout); return lay,d
        except Exception: pass
    return lay,{'error':1}
if __name__=='__main__':
    x0,z0,x1,z1,d=-1300,-1500,1500,2700,350
    job=[(l,x,z,d) for l in (3,4,5,6) for x in range(x0,x1,d) for z in range(z0,z1,d)]
    ris=collections.defaultdict(dict); err=0; pieni=0
    with ThreadPoolExecutor(8) as p:
        for lay,r in p.map(q,job):
            if 'features' not in r: err+=1; continue
            pieni+=bool(r.get('exceededTransferLimit'))
            for f in r['features']: ris[lay][f['attributes'].get('OBJECTID')]=f
    print('errori',err,'riquadri troppo pieni',pieni,{k:len(v) for k,v in ris.items()})
    for k,v in ris.items():
        json.dump(list(v.values()),open(f'/opt/lavoro/geo/sit/ctr{k}.json','w'))
        c=collections.Counter((f['attributes'].get('LAYER'),f['attributes'].get('DESCR')) for f in v.values()); print(k,c.most_common(45))
        f=next(iter(v.values())); print(json.dumps(f)[:400])
