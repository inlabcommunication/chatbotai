import json,struct,glob,math,os
import numpy as np
for f in sorted(glob.glob('/opt/lavoro/mezzi/out/*.glb')):
    b=open(f,'rb').read(); L=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+L]); B=b[28+L:]; m=json.load(open(f[:-3]+'json'))
    for n in j['nodes']:
        if n['name']=='volante':
            P=[]
            for p in j['meshes'][n['mesh']]['primitives']:
                a=j['accessors'][p['attributes']['POSITION']]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); P.append(np.frombuffer(B,'<f4',a['count']*3,o).reshape(-1,3))
            P=np.concatenate(P); q=n.get('rotation',[0,0,0,1]); u=np.linalg.svd(P[np.linalg.norm(P,axis=1)>.13]-P.mean(0),full_matrices=False)[2][2]
            print(os.path.basename(f),'rotx',round(2*math.atan2(q[0],q[3]),3),'incl',m.get('inclinazioneVolante'),'normale locale',u.round(2),'est',np.ptp(P,0).round(2))
