#!/usr/bin/env python3
"""Cerca modelli 3D liberi (Objaverse/Sketchfab, solo CC0 e CC-BY).  uso: cerca.py "parole nel nome|tag" [--max N] [--facce MIN MAX] [--ordina piace|visite] [--descr]"""
import sqlite3,argparse,re
a=argparse.ArgumentParser(); a.add_argument('q'); a.add_argument('--max',type=int,default=25); a.add_argument('--facce',type=int,nargs=2,default=[0,10**9]); a.add_argument('--ordina',default='piace'); a.add_argument('--descr',action='store_true'); a.add_argument('--solonome',action='store_true')
o=a.parse_args(); c=sqlite3.connect('file:/opt/lavoro/obj/catalogo.db?mode=ro',uri=True); c.create_function('regexp',2,lambda p,s:1 if s and re.search(p,s,re.I) else 0)
dove="regexp(?,nome)" if o.solonome else "regexp(?,nome||' '||tag)"
for r in c.execute(f"select uid,nome,autore,licenza,facce,piace,visite,glb,texture,anteprima,descr,pagina from m where licenza in ('by','cc0') and facce between ? and ? and {dove} order by {'piace' if o.ordina=='piace' else 'visite'} desc limit ?",(o.facce[0],o.facce[1],o.q,o.max)):
    print(r[0],'|',r[1][:60],'|',r[2],'|',r[3],'| facce',r[4],'| like',r[5],'| glb %.1fMB'%(r[7]/1e6),'| tex',r[8]); 
    if o.descr: print('    ',re.sub(r'\s+',' ',r[10])[:300])
