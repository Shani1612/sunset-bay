# Sunset Bay: Tel Aviv's sidewalk pavers (from the user's photo): grey concrete pavers 20 x 20 cm (square) in running bond
# (each row shifted half a paver), dark joints of grit about 7 mm, each paver a slightly different grey with darker
# stains, fine speckle and worn, rounded edges. Tiles seamlessly; 1024 px for 1.2 m (4 pavers across, 6 rows).
# Writes city/assets/tex/pavers_{albedo,normal}.jpg
import numpy as np
from PIL import Image, ImageFilter
N=1024; rng=np.random.default_rng(79)
PX=N/1.2                                    # px per metre
PW,PH=0.20*PX,0.20*PX                       # a paver, px (6 x 6 in the tile)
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

# which paver, and the distance to its edge
row=np.floor(yy/PH).astype(int);shift=(row%2)*0.5*PW
col=np.floor((xx+shift)/PW).astype(int)
u=(xx+shift)-col*PW;v=yy-row*PH
edge=np.minimum(np.minimum(u,PW-u),np.minimum(v,PH-v))          # px to the paver's edge
nrow=int(round(N/PH));ncol=int(round(N/PW))
pid=(row%nrow)*ncol+(col%ncol)   # (the paver across the seam the same one each side)
# (a small irregularity per paver: its joint a little wider or narrower on each side)
J=3.0+1.2*fbm(24,2,5)                                             # half the joint, px
stone=np.clip((edge-J)/5.0,0,1)                                   # 0 in the joint, 1 a few px in
bevel=np.clip((edge-J)/9.0,0,1)**0.6

# colour: each paver its own grey (a little warm or cool), stains, speckle
h=lambda k,s:((np.sin(pid*12.9898+k*78.233)*43758.5453)%1)
base=0.47+0.07*(h(1,0)-0.5)+0.03*(h(2,0)-0.5)
warm=0.012*(h(3,0)-0.5)
stain=fbm(10,4,1);stain=np.clip((stain-0.55)*3,0,1)*0.10
blot=fbm(40,3,2);blot=np.clip((blot-0.62)*4,0,1)*0.06
speck=(rng.random((N,N))<0.04)*rng.random((N,N))*0.10-(rng.random((N,N))<0.03)*0.08
grain=(fbm(160,2,3)-0.5)*0.06
g=base-stain-blot+grain+speck
g=g*(0.88+0.12*bevel)                                             # (the worn edges a little darker)
grit=0.20+0.06*fbm(200,2,4)+(rng.random((N,N))<0.15)*0.08          # the joints: dark grit, a few pale grains
L=g*stone+grit*(1-stone)
rgb=np.stack([L+warm+0.004,L+0.006,L+0.012-warm],-1)
img=(np.clip(rgb,0,1)**(1/1.0)*255).astype(np.uint8)
Image.fromarray(img).filter(ImageFilter.GaussianBlur(0.5)).save('city/assets/tex/pavers_albedo.jpg',quality=90)

# normal: height = the paver's top with rounded edges, the joint down, fine roughness on top
H=bevel*1.0+(fbm(120,3,6)-0.5)*0.08*stone+(rng.random((N,N))-0.5)*0.03*stone
dx=(np.roll(H,-1,1)-np.roll(H,1,1))*3.0;dy=(np.roll(H,-1,0)-np.roll(H,1,0))*3.0
n=np.stack([-dx,dy,np.ones_like(H)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
Image.fromarray(((n*0.5+0.5)*255).astype(np.uint8)).save('city/assets/tex/pavers_normal.jpg',quality=92)
print('pavers', N, 'px for 1.2 m;', nrow, 'rows of', ncol)
