#!/usr/bin/env python3
"""Foglio provini: foglio.py uscita.jpg uid [uid ...]  (scarica le anteprime e le mette in griglia con numero e uid)"""
import sys,sqlite3,subprocess,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
c=sqlite3.connect('file:/opt/lavoro/obj/catalogo.db?mode=ro',uri=True); D='/opt/lavoro/obj/anteprime'
us=sys.argv[2:]; info={}
for u in us:
    r=c.execute('select nome,autore,licenza,facce,anteprima from m where uid=?',(u,)).fetchone(); info[u]=r
def g(u):
    f=f'{D}/{u}.jpg'
    if not os.path.exists(f) and info[u] and info[u][4]: subprocess.run(['curl','-sS','-f','-m','25','-o',f,info[u][4]],stderr=subprocess.DEVNULL)
    return f
with ThreadPoolExecutor(8) as p: fs=list(p.map(g,us))
W,H,N=330,186,5; R=(len(us)+N-1)//N; im=Image.new('RGB',(W*N,(H+30)*R),'white'); d=ImageDraw.Draw(im)
for i,(u,f) in enumerate(zip(us,fs)):
    x,y=(i%N)*W,(i//N)*(H+30)
    try: im.paste(Image.open(f).convert('RGB').resize((W-4,H)),(x,y))
    except Exception as e: d.text((x+5,y+50),'senza anteprima',fill='red')
    n=info[u] or ('?','?','?',0,''); d.text((x+3,y+H+1),f'{i+1}. {n[0][:44]}',fill='black'); d.text((x+3,y+H+14),f'{u[:12]} {n[1][:16]} {n[2]} {n[3]}f',fill='#555')
im.save(sys.argv[1],quality=85); print(im.size)
