import sys,os,glob
from PIL import Image,ImageDraw
D='/opt/lavoro/verde/mat/'
ids=sorted(os.listdir(D)); N=10;S=200
F=Image.new('RGB',(N*S,((len(ids)+N-1)//N)*(S+14)),(40,40,40));d=ImageDraw.Draw(F)
for k,i in enumerate(ids):
    x,y=(k%N)*S,(k//N)*(S+14)
    im=Image.open(D+i+'/c.jpg');im.draft('RGB',(400,400));F.paste(im.convert('RGB').resize((S-4,S-4)),(x+2,y+2));d.text((x+3,y+S-1),i,fill=(255,255,0))
F.save(sys.argv[1],quality=85)
