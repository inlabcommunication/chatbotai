import sys
from PIL import Image,ImageDraw
o=sys.argv[1]; W=int(sys.argv[2]); n=sys.argv[3:]
r=[]
for x in n:
    im=[Image.open(f'{x}.{i}.png').convert('RGB') for i in range(4)]; w,h=im[0].size; k=W/4/w
    f=Image.new('RGB',(W,int(h*k)))
    for i,m in enumerate(im): f.paste(m.resize((int(w*k),int(h*k))),(int(i*w*k),0))
    ImageDraw.Draw(f).text((5,5),x,fill=(255,0,0)); r.append(f)
F=Image.new('RGB',(W,sum(f.height for f in r))); y=0
for f in r: F.paste(f,(0,y)); y+=f.height
F.save(o,quality=88)
