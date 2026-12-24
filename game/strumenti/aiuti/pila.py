# pila.py uscita.jpg larghezza file… : mette le immagini una sopra l'altra
import sys
from PIL import Image
w=int(sys.argv[2]); L=[]
for f in sys.argv[3:]:
    i=Image.open(f).convert('RGB'); L.append(i.resize((w,int(i.height*w/i.width))))
o=Image.new('RGB',(w,sum(i.height for i in L))); y=0
for i in L: o.paste(i,(0,y)); y+=i.height
o.save(sys.argv[1],quality=85); print(o.size)
