import sys
from PIL import Image
o,c,*F=sys.argv[1:]; c=int(c); I=[Image.open(f'/opt/lavoro/luoghi/{f}.png').convert('RGB') for f in F]; w,h=I[0].size; s=Image.new('RGB',(c*w,-(-len(I)//c)*h))
for i,k in enumerate(I): s.paste(k,(i%c*w,i//c*h))
s.save(f'/opt/lavoro/luoghi/{o}.jpg',quality=88)
