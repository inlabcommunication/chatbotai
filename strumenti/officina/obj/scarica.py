#!/usr/bin/env python3
"""Scarica i GLB da Objaverse:  scarica.py uid [uid ...]  -> /opt/lavoro/obj/glb/<uid>.glb"""
import sys,gzip,json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
P='/opt/lavoro/obj/percorsi.json'
if not os.path.exists(P):
    d=gzip.open('/opt/lavoro/obj/percorsi.json.gz').read(); open(P+'.%d'%os.getpid(),'wb').write(d); os.replace(P+'.%d'%os.getpid(),P)
m=json.load(open(P)); D='/opt/lavoro/obj/glb'; os.makedirs(D,exist_ok=True)
def g(u):
    f=f'{D}/{u}.glb'
    if os.path.exists(f): return u,'gia presente',os.path.getsize(f)
    r=subprocess.run(['curl','-sS','-f','-L','--retry','3','-m','280','-o',f+'.p','https://huggingface.co/datasets/allenai/objaverse/resolve/main/'+m[u]],capture_output=True,text=True)
    if r.returncode: return u,'ERRORE '+r.stderr[-100:],0
    os.replace(f+'.p',f); return u,'ok',os.path.getsize(f)
with ThreadPoolExecutor(6) as p:
    for r in p.map(g,[u for u in sys.argv[1:] if u in m]): print(*r)
