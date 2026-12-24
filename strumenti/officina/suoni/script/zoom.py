import sys;sys.path.insert(0,'/opt/lavoro/suoni/script')
from foglio import *
from motori import traccia
out=sys.argv[1];im=Image.new('RGB',(1500,250*len(sys.argv[2:])));d=ImageDraw.Draw(im)
for n,a in enumerate(sys.argv[2:]):
    i,lo,hi=a.split(',');x=leggi(f'/opt/lavoro/suoni/grezzi/{i}.wav' if '/' not in i else i);im.paste(Image.fromarray(spett(x,32000,1500,240,800).astype('uint8')).convert('RGB'),(0,250*n))
    if float(lo):
        t,f=traccia(x,float(lo),float(hi))
        for T,v in zip(t,f):d.point([(T/(len(x)/32000)*1500,250*n+240-v/800*240+k) for k in(0,1)],fill=(255,60,60))
    d.text((3,250*n+2),i,fill=(255,255,0))
im.save(out,quality=85)
