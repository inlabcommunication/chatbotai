import os,glob,re,json
from PIL import Image
D='/opt/lavoro/mpfb/dati'; out={}
for cat in ('clothes','hair','eyebrows','eyelashes','eyes'):
    for n in sorted(os.listdir(f'{D}/{cat}')):
        p=f'{D}/{cat}/{n}'
        objs=glob.glob(p+'/*.obj'); mh=glob.glob(p+'/*.mhclo'); mats=glob.glob(p+'/*.mhmat')
        if not objs: continue
        tri=quad=0; v=0
        for o in objs[:1]:
            for l in open(o,errors='ignore'):
                if l.startswith('v '): v+=1
                elif l.startswith('f '):
                    k=len(l.split())-1; tri+=k-2
        tx=[]
        for m in mats:
            t=open(m,errors='ignore').read()
            d={k:re.findall(r'^'+k+r'\s+(\S.*)$',t,re.M) for k in ('diffuseTexture','normalmapTexture','bumpmapTexture','transparent','alphaToCoverage','backfaceCull','roughness','metallicTexture','roughnessmapTexture','aomapTexture','specularmapTexture','shininess')}
            sizes=[]
            for f in d['diffuseTexture'][:1]+d['normalmapTexture'][:1]:
                q=os.path.join(p,f.strip())
                if os.path.exists(q):
                    try: im=Image.open(q); sizes.append(f'{im.size[0]}x{im.size[1]}{im.mode}')
                    except Exception as e: sizes.append('ERR')
                else: sizes.append('manca')
            tx.append(os.path.basename(m)[:-6]+':D'+('1' if d['diffuseTexture'] else '0')+'N'+('1' if d['normalmapTexture'] else '0')+'B'+('1' if d['bumpmapTexture'] else '0')+' tr='+(d['transparent'][0] if d['transparent'] else '-')+' '+','.join(sizes))
        out[f'{cat}/{n}']=(v,tri,tx)
        print(f'{cat}/{n}: v={v} tri={tri} | '+' ; '.join(tx))
