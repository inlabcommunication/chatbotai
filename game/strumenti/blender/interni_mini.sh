#!/bin/bash
# Foglio delle anteprime di Poly Haven: interni_mini.sh uscita.jpg id...
o=$1; shift; cd /opt/lavoro/interni/mini
for i in "$@"; do [ -s $i.png ] || echo $i; done | xargs -r -P 8 -I{} curl -s "https://cdn.polyhaven.com/asset_img/thumbs/{}.png?width=256&height=256" -o {}.png
/tmp/claude-0/s/284494415429/scratchpad/ov/bin/python -I - "$o" "$@" <<'P'
import sys
from PIL import Image,ImageDraw
n=sys.argv[2:];C=10;L=170
f=Image.new('RGB',(C*L,-(-len(n)//C)*L),'#667');d=ImageDraw.Draw(f)
for i,k in enumerate(n):
    try: m=Image.open(k+'.png').convert('RGBA').resize((L,L))
    except Exception: continue
    f.paste(m,(i%C*L,i//C*L),m); d.text((i%C*L+3,i//C*L+2),k,fill='#ff0')
f.save(sys.argv[1])
P
