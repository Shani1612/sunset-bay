# a tiling patch of wind waves (a directional spectrum, random phases): normals in RG, the height in B. python3 city/graphics/make_waves.py
import numpy as np
from PIL import Image
N=512;r=np.random.default_rng(5);f=np.fft.fftfreq(N,1/N);kx,kz=np.meshgrid(f,f);k=np.hypot(kx,kz);k[0,0]=1
a=np.arctan2(kz,kx);w=np.exp(-(3.2/k)**4)/k**3.1*np.exp(-(k/150)**2)*(0.12+np.abs(np.cos((a-0.25)))**4)
h=np.fft.ifft2(np.sqrt(w)*np.exp(2j*np.pi*r.random((N,N)))).real;h/=h.std();h=h+0.22*(np.exp(h*0.55)-1.16)      # (crests sharper than troughs)
h/=h.std();gx=(np.roll(h,-1,1)-np.roll(h,1,1));gz=(np.roll(h,-1,0)-np.roll(h,1,0));s=np.hypot(gx,gz).std();q=np.stack([128-gx/s*26,128-gz/s*26,128+h*34],2)
Image.fromarray(np.clip(q,0,255).astype('u1')).save('city/assets/graphics/waves.jpg',quality=88,subsampling=0)
