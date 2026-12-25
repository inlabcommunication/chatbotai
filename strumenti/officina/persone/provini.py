import os,glob,json,sys
from PIL import Image,ImageDraw,ImageFont
D='/opt/lavoro/mpfb/dati'
lic={}
for f in glob.glob(D+'/packs/*.json'):
    j=json.load(open(f))
    for k,v in j.items(): lic[k]=(v.get('license'),v.get('author'),os.path.basename(f))
def foglio(cat,nomi,out,cols=8,s=230):
    r=(len(nomi)+cols-1)//cols
    im=Image.new('RGB',(cols*s,r*(s+26)),(40,40,40)); d=ImageDraw.Draw(im)
    for i,n in enumerate(nomi):
        t=glob.glob(f'{D}/{cat}/{n}/*.thumb')
        x,y=(i%cols)*s,(i//cols)*(s+26)
        if t:
            try:
                a=Image.open(t[0]).convert('RGBA'); a.thumbnail((s-4,s-4)); bg=Image.new('RGBA',a.size,(120,120,120,255)); bg.alpha_composite(a); im.paste(bg.convert('RGB'),(x+2,y+2))
            except Exception as e: d.text((x,y+50),str(e)[:30])
        d.text((x+3,y+s),n[:38],fill=(255,255,255)); d.text((x+3,y+s+12),str(lic.get(n,('?',))[0]),fill=(160,255,160))
    im.save(out,quality=85)
cat=sys.argv[1]; nn=sorted(os.listdir(f'{D}/{cat}')); per=int(sys.argv[2]) if len(sys.argv)>2 else 40
for k in range(0,len(nn),per): foglio(cat,nn[k:k+per],f'/opt/lavoro/persone/provini/{cat}_{k//per}.jpg')
print(len(nn), 'mancanti licenza', [n for n in nn if n not in lic][:20])
