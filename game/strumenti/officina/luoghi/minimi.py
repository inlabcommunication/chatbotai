import json,subprocess,glob,struct,os
o={}
for f in glob.glob('/opt/lavoro/luoghi/glb/*.glb'):
    d=open(f,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+n]); N=j['nodes']
    for x in N:
        if x.get('name') in('vicino','lontano'): o[os.path.basename(f)[:-4]+x['name']]=min(j['accessors'][p['attributes']['POSITION']]['min'][0] for c in x['children'] for p in j['meshes'][N[c]['mesh']]['primitives'])
json.dump(o,open('/opt/lavoro/luoghi/min.json','w'))
