import json,gzip,glob,sqlite3,os
from multiprocessing import Pool
def leggi(f):
    r=[]
    for uid,a in json.load(gzip.open(f)).items():
        g=(a.get('archives') or {}).get('glb') or {}
        th=((a.get('thumbnails') or {}).get('images') or [{}]); th=sorted(th,key=lambda t:abs((t.get('width') or 0)-640))[0].get('url','') if th else ''
        r.append((uid,a.get('name') or '',(a.get('user') or {}).get('username',''),a.get('license') or '',a.get('faceCount') or 0,a.get('vertexCount') or 0,a.get('likeCount') or 0,a.get('viewCount') or 0,a.get('animationCount') or 0,' '.join(t.get('name','') for t in a.get('tags') or []),' '.join(c.get('name','') for c in a.get('categories') or []),(a.get('description') or '')[:900],g.get('size') or 0,g.get('textureCount') or 0,th,os.path.basename(f)[:7],a.get('viewerUrl') or ''))
    return r
if __name__=='__main__':
    db='/opt/lavoro/obj/catalogo.db'
    if os.path.exists(db): os.remove(db)
    c=sqlite3.connect(db); c.execute('create table m(uid text primary key,nome,autore,licenza,facce int,vertici int,like int,visite int,anim int,tag,cat,descr,glb int,texture int,anteprima,blocco,pagina)'.replace('like int','piace int'))
    with Pool(4) as p:
        for r in p.imap_unordered(leggi,sorted(glob.glob('/opt/lavoro/obj/meta/*.json.gz'))): c.executemany('insert or ignore into m values('+','.join('?'*17)+')',r)
    c.commit(); print(c.execute('select count(*) from m').fetchone(), c.execute('select licenza,count(*) from m group by 1').fetchall())
