import numpy as np,rasterio; from rasterio.warp import transform; from scipy.ndimage import map_coordinates
from comune import LON0,LAT0,KX,KZ
d=rasterio.open('/opt/lavoro/geo/tin/e45015_s10/e45015_s10.tif'); A=d.read(1); T=~d.transform
def quote(X,Z):
    X=np.asarray(X,float);Z=np.asarray(Z,float); lon=LON0+X.ravel()/KX; lat=LAT0-Z.ravel()/KZ; E,N=transform('EPSG:4326',d.crs,lon,lat); E=np.array(E);N=np.array(N); c=T.a*E+T.b*N+T.c; r=T.d*E+T.e*N+T.f
    r0,c0=int(r.min())-3,int(c.min())-3; r1,c1=int(r.max())+4,int(c.max())+4
    return map_coordinates(A[r0:r1,c0:c1].astype(float),[r-.5-r0,c-.5-c0],order=1).reshape(X.shape)
