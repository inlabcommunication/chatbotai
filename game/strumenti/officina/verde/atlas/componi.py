from PIL import Image
import numpy as np
from scipy import ndimage
A=Image.open('/opt/lavoro/verde/atlas/foglie.png').convert('RGBA')
for i,n in enumerate(["ulivo_1","ulivo_2","ulivo_3","pino_domestico_1","pino_domestico_2","leccio_1","leccio_2","cipresso_1","palma_1","oleandro_1","agrume_1","fico_dindia_1","siepe_1","bouganvillea_1","cespuglio_1","cespuglio_2"]):
    im=np.asarray(Image.open('/opt/lavoro/verde/atlas/lontani/%s.png'%n).convert('RGBA').resize((256,256),Image.LANCZOS)).copy()
    m=im[...,3]>100
    _,(y,x)=ndimage.distance_transform_edt(~m,return_indices=True)
    im[...,:3]=im[y,x,:3]
    im[...,3]=np.clip((im[...,3].astype(float)-90)*1.9+90,0,255)
    A.paste(Image.fromarray(im,'RGBA'),((i%8)*256,1536+(i//8)*256))
A.save('/opt/lavoro/verde/atlas/foglie_finale.png')
A=Image.open('/opt/lavoro/verde/atlas/foglie2.png').convert('RGBA')
for i,n in enumerate(["pino_aleppo_1","pino_aleppo_2","conifera_1","conifera_2","arancio_1","palla_1","palma_bassa_1","banano_1","salice_1","ulivo_antico_1","yucca_1","oleandro_alto_1"]):
    L=256 if i<4 else 128
    im=np.asarray(Image.open('/opt/lavoro/verde/atlas/lontani/%s.png'%n).convert('RGBA').resize((L,L),Image.LANCZOS)).copy()
    m=im[...,3]>100
    _,(y,x)=ndimage.distance_transform_edt(~m,return_indices=True)
    im[...,:3]=im[y,x,:3]
    im[...,3]=np.clip((im[...,3].astype(float)-90)*1.9+90,0,255)
    A.paste(Image.fromarray(im,'RGBA'),(i*256,512) if i<4 else ((i-4)*128,768))
A.save('/opt/lavoro/verde/atlas/foglie2_finale.png')
