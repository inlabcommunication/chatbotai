# muri della carta vicino ai luoghi: serve a vedere quali restano fuori dalle impronte
import json,base64,zlib,struct,math
d=json.load(open('/home/user/chatbotai/game/risorse/mondo/verde.json')); r=zlib.decompress(base64.b64decode(d['dati']),-15); T={'u8':'B','u16':'H','i32':'i'}
V={k:struct.unpack_from('<%d%s'%(v['n'],T[v['t']]),r,v['o']) for k,v in d['vie'].items()}; sc=d['meta']['scala']; I=json.load(open('/home/user/chatbotai/game/risorse/luoghi/indice.json'))
def din(x,z,p):
    q=False;j=len(p)-1
    for i in range(len(p)):
        a,b=p[i],p[j]
        if (a[1]>z)!=(b[1]>z) and x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0]: q=not q
        j=i
    return q
x=z=k=0
for t,h,n in zip(V['mt'],V['mh'],V['mn']):
    P=[]
    for _ in range(n): x+=V['mx'][k]; z+=V['mz'][k]; k+=1; P.append((x*sc,z*sc))
    for a,b in zip(P,P[1:]):
        m=((a[0]+b[0])/2,(a[1]+b[1])/2)
        for nome,(x0,z0,x1,z1) in dict(comune=(38,-325,104,-267),materna=(300,-400,366,-352),poste=(104,-310,130,-278),stazione=(-128,-234,-88,-214)).items():
            if x0<m[0]<x1 and z0<m[1]<z1: print(nome,d['meta']['muri'][t],'h',h,[round(v,1) for v in a+b],'TOLTO' if din(*m,I[nome]['impronta']) else '')
