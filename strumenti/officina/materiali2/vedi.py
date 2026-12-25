import sys
from PIL import Image,ImageDraw
M='/home/user/chatbotai/game/risorse/materiali/'; L=[('lastre',3.2),('masselli',2),('mattoncini',2),('cubetti',1.7),('conci',2.2),('mattoni',1.8),('piastre',2.6),('tufo',2)]
S=Image.new('RGB',(4*500,2*500))
for i,(n,l) in enumerate(L):
    im=Image.open(M+n+'_c.webp').convert('RGB'); T=Image.new('RGB',(2048,2048)); [T.paste(im,(a,b)) for a in(0,1024) for b in(0,1024)]
    p=int(3/l*1024); p=min(p,2048); im=T.crop((0,0,p,p)).resize((496,496),3); ImageDraw.Draw(im).text((5,5),f'{n} {p/1024*l:.1f}m',fill=(255,0,0)); S.paste(im,(i%4*500,i//4*500))
S.save('/opt/lavoro/materiali2/colori.jpg',quality=88)
