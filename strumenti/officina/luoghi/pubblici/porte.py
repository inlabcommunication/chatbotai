# cammina da 7 m davanti a ogni porta fino alla soglia: gradini sotto 55 cm e nessun urto in mezzo
exec(open('/tmp/gta/off/pubblici/misura.py').read())
I=json.load(open('/home/user/chatbotai/game/risorse/luoghi/indice.json'))
for n in('comune','stazione','poste','materna'):
    m=I[n]; y0=F.terra(*m['pos']); r=m['rot']; c,s=math.cos(r),math.sin(r)
    def alt(x,z,y):
        X,Z=m['pos'][0]+x*c+z*s,m['pos'][1]-x*s+z*c; h=F.terra(X,Z)-y0
        for p in m['piani']:
            a,b,d,e=p['r']
            if min(a,d)<=x<=max(a,d) and min(b,e)<=z<=max(b,e) and h<p['y']<=y+.55: h=p['y']
        return h
    for p in m['porte']:
        v=p['verso']; y=alt(p['p'][0]+math.sin(v)*7,p['p'][2]+math.cos(v)*7,9); H=[]; B=[]
        for k in range(35):
            d=7-k*.2; x,z=p['p'][0]+math.sin(v)*d,p['p'][2]+math.cos(v)*d; y=alt(x,z,y); H.append(round(y,2))
            for u in m['urti']:
                if abs(x-u['c'][0])<u['m'][0]+.25 and abs(z-u['c'][2])<u['m'][2]+.25 and u['c'][1]-u['m'][1]<y+1 and u['c'][1]+u['m'][1]>y+.4 and d>.45: B.append(round(d,1))
        print(n,p['p'],'mondo',round(m['pos'][0]+p['p'][0]*c+p['p'][2]*s,2),round(m['pos'][1]-p['p'][0]*s+p['p'][2]*c,2),'porta y',p['p'][1],'arrivo',H[-1],'salti',max(abs(a-b) for a,b in zip(H,H[1:])),'urti a',B)
