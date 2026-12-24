import sys
from PIL import Image
o,c,*n=sys.argv[1:];c=int(c);w=2000//c;h=int(w*844/1500);s=Image.new('RGB',(w*c,h*((len(n)+c-1)//c)))
for i,x in enumerate(n): s.paste(Image.open(x+'.jpg').resize((w,h),Image.LANCZOS),(i%c*w,i//c*h))
s.save(o,quality=90)
