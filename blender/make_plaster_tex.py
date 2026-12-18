# Sunset Bay: Tel Aviv's wall plaster, a detail texture the building shader multiplies by each building's colour.
# Rough sprayed plaster ("shpritz"): fine grain, trowel patches a touch lighter or darker, hairline cracks, damp
# blotches and old repairs. Grey around 0.8 (the shader divides by that, so the colour stays the building's own).
# Tiles seamlessly; 512 px for 2 m. Writes city/assets/tex/tlvplaster_{albedo,normal}.jpg
import numpy as np
from PIL import Image, ImageFilter
N=512; rng=np.random.default_rng(31)
yy,xx=np.mgrid[0:N,0:N].astype(np.float32)

def fbm(cells,oct=4,seed=0):
    """tiling value noise: `cells` lattice cells across the tile at the first octave"""
    r=np.random.default_rng(seed);out=np.zeros((N,N),np.float32);amp=1;tot=0
    for o in range(oct):
        g=cells*2**o;L=r.random((g,g)).astype(np.float32)
        fx=xx/N*g;fy=yy/N*g;ix=np.floor(fx).astype(int);iy=np.floor(fy).astype(int);tx=fx-ix;ty=fy-iy
        tx=tx*tx*(3-2*tx);ty=ty*ty*(3-2*ty)
        a=L[iy%g,ix%g];b=L[iy%g,(ix+1)%g];c=L[(iy+1)%g,ix%g];d=L[(iy+1)%g,(ix+1)%g]
        out+=amp*((a*(1-tx)+b*tx)*(1-ty)+(c*(1-tx)+d*tx)*ty);tot+=amp;amp*=0.5
    return out/tot

grain=fbm(128,3,1)                       # the spray's grain, a few mm
blob=fbm(6,4,2)                          # trowel patches
damp=np.clip((fbm(4,4,3)-0.58)*3,0,1)    # damp blotches
rep=np.clip((fbm(5,2,4)-0.66)*8,0,1)     # old repairs: a smoother, lighter patch
# hairline cracks: thin lines where a ridged noise is near 0.5
cr=fbm(10,4,5);crack=np.clip(1-np.abs(cr-0.5)/0.008,0,1)*np.clip((fbm(8,2,6)-0.55)*6,0,1)
L=0.80+0.05*(blob-0.5)+0.10*(grain-0.5)*(1-rep)-0.07*damp+0.03*rep-0.22*crack
L+=(rng.random((N,N))<0.02)*0.05-(rng.random((N,N))<0.02)*0.05
img=(np.clip(np.stack([L,L,L*0.995],-1),0,1)*255).astype(np.uint8)
Image.fromarray(img).filter(ImageFilter.GaussianBlur(0.4)).save('city/assets/tex/tlvplaster_albedo.jpg',quality=90)

H=grain*(1-rep)*1.0+blob*0.6-crack*0.6+(rng.random((N,N))-0.5)*0.15
dx=(np.roll(H,-1,1)-np.roll(H,1,1))*2.0;dy=(np.roll(H,-1,0)-np.roll(H,1,0))*2.0
n=np.stack([-dx,dy,np.ones_like(H)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
Image.fromarray(((n*0.5+0.5)*255).astype(np.uint8)).save('city/assets/tex/tlvplaster_normal.jpg',quality=92)
print('plaster', N, 'px for 2 m; mean', float(L.mean()))
