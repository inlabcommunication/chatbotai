import json,struct,sys
f=sys.argv[1]; d=open(f,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+n]); r=d[20+n:]
for m in j['materials']:
    if 'rete' in m['name']: m['alphaMode']='BLEND'; m.pop('alphaCutoff',None)   # a maschera le reti spariscono da lontano
b=json.dumps(j).encode(); b+=b' '*(-len(b)%4); open(f,'wb').write(d[:8]+struct.pack('<II',20+len(b)+len(r),len(b))+b'JSON'+b+r)
