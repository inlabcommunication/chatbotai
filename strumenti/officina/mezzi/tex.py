import sys,json,struct,io
from PIL import Image,ImageDraw
o=sys.argv[1]; T=[]
for a in sys.argv[2:]:
    n,p=a.split('=',1); b=open(p,'rb').read(); l=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+l]); B=b[20+l+8:]
    for i,im in enumerate(j.get('images',[])):
        v=j['bufferViews'][im['bufferView']]; m=Image.open(io.BytesIO(B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])); T.append((f'{n}{i} {m.size[0]} {m.mode}',m.convert('RGB').resize((300,300))))
W=6; F=Image.new('RGB',(W*304,(len(T)+W-1)//W*304))
for i,(n,m) in enumerate(T): ImageDraw.Draw(m).text((4,4),n,fill=(255,0,255)); F.paste(m,(i%W*304,i//W*304))
F.save(o,quality=88)
