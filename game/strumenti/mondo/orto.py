# orto.py anno x0 z0 x1 z1 m_per_px uscita.jpg : foto dall'alto del riquadro (metri del gioco). Solo da guardare.
# (il servizio vuole punti quadrati in GRADI: chiedo l'altezza giusta e poi riporto l'immagine a punti quadrati in METRI)
import math,sys,subprocess
from PIL import Image
LON0,LAT0=16.9765,40.6090; KX,KZ=111320*math.cos(math.radians(LAT0)),110950
def ll(x,z): return LON0+x/KX,LAT0-z/KZ
anno,x0,z0,x1,z1,px,out=sys.argv[1],*map(float,sys.argv[2:7]),sys.argv[7]
lo0,la1=ll(x0,z0); lo1,la0=ll(x1,z1); w=round((x1-x0)/px); h=round((z1-z0)/px); hg=max(1,round(w*(la1-la0)/(lo1-lo0)))
u=f"https://webapps.sit.puglia.it/arcgis/rest/services/BaseMaps/Ortofoto{anno}/ImageServer/exportImage?bbox={lo0},{la0},{lo1},{la1}&bboxSR=4326&imageSR=4326&size={w},{hg}&format=jpg&f=image"
subprocess.run(['curl','-sS','-f','-m','90','-o',out+'.tmp',u]); im=Image.open(out+'.tmp').convert('RGB').resize((w,h),Image.LANCZOS); im.save(out,quality=88); subprocess.run(['rm','-f',out+'.tmp']); print(w,h,out)
