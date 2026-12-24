import sys,glob
from PIL import Image,ImageDraw
D='foto_utente/'
out=sys.argv[1]; ids=sys.argv[2].split(',');w=int(sys.argv[3]) if len(sys.argv)>3 else 900;c=int(sys.argv[4]) if len(sys.argv)>4 else 2
im=[]
for i in ids:
    a=Image.open(glob.glob(D+i+'_*.jpg')[0]).convert('RGB').crop((0,60,1440,1000));a=a.resize((w,int(w*940/1440)));ImageDraw.Draw(a).text((5,5),i,fill='red',font_size=28);im.append(a)
h=im[0].height;r=-(-len(im)//c);f=Image.new('RGB',(w*c,h*r))
for k,a in enumerate(im): f.paste(a,(k%c*w,k//c*h))
f.save(out,quality=88)
