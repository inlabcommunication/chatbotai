import sys; from PIL import Image
o,*F=sys.argv[1:]; I=[Image.open(f) for f in F]; W=1500; I=[i.resize((W,round(i.height*W/i.width))) for i in I]; s=Image.new('RGB',(W,sum(i.height for i in I))); y=0
for i in I: s.paste(i,(0,y)); y+=i.height
s.save(o,quality=88); print(s.size)
