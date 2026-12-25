# sovrappone i triangoli (visti dall'alto) alla foto: controllo di posizione
import json,struct,math,numpy as np
from PIL import Image,ImageDraw
Q={'masseria':(578,2220,.1),'chiesa_madre':(-250,-460,.1),'castello':(-250,-535,.1),'padel':(90,-560,.1),'viadotto':(-560,-300,.25),'locomotiva':(-215,-250,.15),'stazione':(-215,-250,.15),'chiesa_rosario':(15,-10,.1),'comune':(15,-325,.1)}
F={'chiesa_madre':'chiesa','padel':'padel2','viadotto':'viadotto2','locomotiva':'loco','stazione':'loco','chiesa_rosario':'rosario2'}
R=[]
for n,(x0,z0,p) in Q.items():
    im=Image.open(f'/opt/lavoro/luoghi/foto/{F.get(n,n)}.jpg').convert('RGB'); d=ImageDraw.Draw(im,'RGBA'); b=open(f'/opt/lavoro/luoghi/glb/{n}.glb','rb').read(); k=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+k]); B=b[28+k:]; me=json.load(open(f'/opt/lavoro/luoghi/glb/{n}.meta.json')); r=me['rot'];ox,oz=me['pos']; N=j['nodes']
    lo=[x for x in N if x.get('name')=='lontano'][0]
    for c in lo['children']:
        for q in j['meshes'][N[c]['mesh']]['primitives']:
            def leggi(i,t,c_): a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; return np.frombuffer(B,t,a['count']*(c_ if a['type']=='VEC3' else 1),v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c_)
            P=leggi(q['attributes']['POSITION'],'<f4',3); a=j['accessors'][q['indices']]; I=leggi(q['indices'],{5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']],3)
            X=ox+P[:,0]*math.cos(r)+P[:,2]*math.sin(r); Z=oz-P[:,0]*math.sin(r)+P[:,2]*math.cos(r)
            for t in I:
                if P[t,1].min()<1.2 and n not in('viadotto','locomotiva','padel'): continue
                s=[((X[i]-x0)/p,(Z[i]-z0)/p) for i in t]; d.line(s+[s[0]],fill=(255,0,0,110))
    im.thumbnail((620,620)); R.append(im)
s=Image.new('RGB',(1860,1700)); 
for i,im in enumerate(R): s.paste(im,(i%3*620,i//3*565))
s.save('/opt/lavoro/luoghi/sopra.jpg',quality=85)
