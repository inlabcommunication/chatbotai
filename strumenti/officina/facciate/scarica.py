import sys,json,os,urllib.request,concurrent.futures as c
H={'User-Agent':'Mozilla/5.0 asset-fetch'}
def g(u,f):
    if os.path.exists(f): return f
    os.makedirs(os.path.dirname(f),exist_ok=True)
    try: open(f,'wb').write(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60).read()); return f
    except Exception as e: return f'NO {u} {e}'
m=sys.argv[1]; n=sys.argv[2:]
if m=='mini': J=[(f'https://cdn.polyhaven.com/asset_img/thumbs/{k}.png?width=256&height=256',f'mini/{k}.png') if k.islower() else (f'https://acg-media.struffelproductions.com/file/ambientCG-Web/media/thumbnail/256-JPG-FFFFFF/{k}.jpg',f'mini/{k}.png') for k in n]
else:
    J=[]
    for k in n:
        for a,b in(('diff','diff'),('nor_gl','nor_gl'),('rough','rough')): J.append((f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/{k}/{k}_{a}_1k.jpg',f'fonti/{k}/{b}.jpg'))
with c.ThreadPoolExecutor(8) as p:
    for r in p.map(lambda x:g(*x),J):
        if r.startswith('NO'): print(r)
if m=='mini':
    from PIL import Image,ImageDraw
    k=[x for x in n if os.path.exists(f'mini/{x}.png')]; W=7
    s=Image.new('RGB',(W*230,((len(k)+W-1)//W)*245))
    for i,x in enumerate(k):
        im=Image.open(f'mini/{x}.png').convert('RGBA').resize((230,230)); b=Image.new('RGBA',im.size,'#888'); b.alpha_composite(im); s.paste(b.convert('RGB'),(i%W*230,i//W*245)); ImageDraw.Draw(s).text((i%W*230+4,i//W*245+231),x,fill='white')
    s.save('foto/mini.jpg')
