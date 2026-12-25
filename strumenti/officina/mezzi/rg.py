import json,struct,sys,math,numpy as np
b=open('/opt/lavoro/mezzi/out/sportiva.glb','rb').read(); L=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+L]); B=b[28+L:]
def acc(i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; t={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]
    return np.frombuffer(B,t,a['count']*n,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
def ray(o,d):
    H=[]
    for n in j['nodes']:
        if 'mesh' not in n or n['name'][:5]in('sagom','gomma'): continue
        t0=np.array(n.get('translation',[0,0,0]))
        if n.get('rotation') : continue
        for p in j['meshes'][n['mesh']]['primitives']:
            P=acc(p['attributes']['POSITION'])+t0; U=acc(p['attributes']['TEXCOORD_0']); F=acc(p['indices']).reshape(-1,3).astype(int); a,b_,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]; e1,e2=b_-a,c-a; h=np.cross(d,e2); det=(e1*h).sum(1)+1e-15; s=o-a; u=(s*h).sum(1)/det; q=np.cross(s,e1); v=(d*q).sum(1)/det; t=(e2*q).sum(1)/det
            for i in np.where((u>=0)&(v>=0)&(u+v<=1)&(t>0)&(t<8))[0]: H.append((round(float(t[i]),3),n['name'],j['materials'][p['material']]['name'],P[F[i]].round(2).tolist(),(U[F[i]]*1024).round().tolist(),round(float(det[i]),5)))
    return sorted(H)[:5]
o=np.array([.36,1.0,-.35]); f=np.array([.2,.75,1.5])-o; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f); T=math.tan(math.radians(32.5))
for px,py in((205,50),(225,70),(195,110)):
    x=(px/720*2-1)*T*720/460; y=(1-py/460*2)*T
    print(px,py); [print('  ',h) for h in ray(o,f+x*r+y*u)]
