import json,sys,subprocess
from PIL import Image,ImageDraw
A=sys.argv[1]
Q={'masseria':(578,2220,678,2290,.1),'chiesa':(-250,-460,-150,-385,.1),'castello':(-250,-535,-155,-445,.1),'padel':(100,-520,180,-440,.1),'viadotto':(-450,-310,-270,-190,.18),'loco':(-215,-250,-65,-180,.15),'comune':(15,-325,90,-250,.1),'rosario':(-25,-15,60,55,.1)}
Q.update({'rosario2':(15,-10,95,60,.1),'viadotto2':(-560,-300,-260,-150,.25),'padel2':(90,-560,190,-480,.1),'padel3':(60,-600,260,-440,.2)})
E=json.load(open('/home/user/chatbotai/game/src/mappa.json'))['edifici']
sel=sys.argv[2:] or Q
for n in sel:
    x0,z0,x1,z1,p=Q[n]
    r=subprocess.run(['python3','/opt/lavoro/geo/orto.py',A,*map(str,(x0,z0,x1,z1,p)),n+'.jpg'],capture_output=True,text=True)
    if r.returncode: print(n,r.stderr[-300:]);continue
    im=Image.open(n+'.jpg');d=ImageDraw.Draw(im)
    for i,e in enumerate(E):
        q=e['p'];cx=sum(a for a,b in q)/len(q);cz=sum(b for a,b in q)/len(q)
        if x0<cx<x1 and z0<cz<z1:
            pp=[((a-x0)/p,(b-z0)/p) for a,b in q];d.line(pp+[pp[0]],fill='red',width=2);d.text(((cx-x0)/p,(cz-z0)/p),str(i),fill='yellow')
            print(n,i,json.dumps(e)[:900])
    for g in range(int(x0//10*10+10),int(x1),10): d.line([((g-x0)/p,0),((g-x0)/p,8)],fill='cyan',width=2); d.text(((g-x0)/p+3,8),str(g),fill='cyan')
    for g in range(int(z0//10*10+10),int(z1),10): d.line([(0,(g-z0)/p),(8,(g-z0)/p)],fill='cyan',width=2); d.text((10,(g-z0)/p-5),str(g),fill='cyan')
    im.save(n+'_s.jpg')
