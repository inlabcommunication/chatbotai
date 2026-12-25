import sys
from PIL import Image
O=sys.argv[1]; n=sys.argv[2:]; im=[Image.open(f'{O}/{k}.jpg') for k in n]; w,h=im[0].size; c=2
f=Image.new('RGB',(w*c,h*(-(-len(im)//c))))
for i,a in enumerate(im): f.paste(a,(i%c*w,i//c*h))
f.save(O+'/_foglio.jpg',quality=88)
