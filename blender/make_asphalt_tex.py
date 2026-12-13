# Sunset Bay: the roads' asphalt texture (v58d): dark, coarse, open-graded asphalt: a black binder, the aggregate's
# stones 4-12 mm across in greys (a few pale quartz chips), sand between them, pores. Tiles seamlessly; 1024 px for
# 3 m (the game repeats it twice in its 6 m UV tiles). Writes city/assets/tex/asphalt_light_{albedo,normal}.jpg
import numpy as np, sys
from PIL import Image
N=1024; rng=np.random.default_rng(58)
yy,xx=np.mgrid[0:N,0:N].astype(np.float32)

def worley(cell, jit=0.9):
    """F1, F2 and the nearest point's id on a jittered grid of `cell` px (tiling)."""
    g=N//cell; P=(rng.random((g,g,2))*jit+(1-jit)/2)
    ix=(xx//cell).astype(int); iy=(yy//cell).astype(int)
    f1=np.full((N,N),1e9,np.float32); f2=np.full((N,N),1e9,np.float32); idn=np.zeros((N,N),np.int64)
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            cx=(ix+dx)%g; cy=(iy+dy)%g
            px=(ix+dx+P[cy,cx,0])*cell; py=(iy+dy+P[cy,cx,1])*cell
            # an irregular (angular) stone: the distance scaled by a per-stone direction stretch
            a=(cy*g+cx).astype(np.float32)
            ang=np.sin(a*12.9898)*43758.5453; ang=(ang-np.floor(ang))*np.pi
            ex=xx-px; ey=yy-py
            u=ex*np.cos(ang)+ey*np.sin(ang); v=-ex*np.sin(ang)+ey*np.cos(ang)
            st=1.0+0.6*((np.sin(a*7.13)*1e4)%1)
            d=np.maximum(np.abs(u)*st+np.abs(v)*0.35, np.abs(v)+np.abs(u)*0.35)/1.2   # (an octagon-ish chip)
            m=d<f1; f2=np.where(m,f1,np.minimum(f2,d)); idn=np.where(m,cy*g+cx,idn); f1=np.where(m,d,f1)
    return f1,f2,idn

def fbm(scale,oct=4):
    out=np.zeros((N,N),np.float32); amp=1; tot=0
    for o in range(oct):
        g=scale*2**o; G=rng.random((g,g)).astype(np.float32)
        fx=xx*g/N; fy=yy*g/N; x0=np.floor(fx).astype(int); y0=np.floor(fy).astype(int); tx=fx-x0; ty=fy-y0
        tx=tx*tx*(3-2*tx); ty=ty*ty*(3-2*ty)
        a=G[y0%g,x0%g]; b=G[y0%g,(x0+1)%g]; c=G[(y0+1)%g,x0%g]; d=G[(y0+1)%g,(x0+1)%g]
        out+=amp*((a*(1-tx)+b*tx)*(1-ty)+(c*(1-tx)+d*tx)*ty); tot+=amp; amp*=0.5
    return out/tot

h=np.zeros((N,N),np.float32); alb=np.zeros((N,N),np.float32)
binder=0.085+0.02*fbm(16)
alb[:]=binder
# sand and fines in the binder
alb+=0.035*(rng.random((N,N)).astype(np.float32)-0.5)
for cell,size,cov,tone in ((8,3.4,0.92,(0.15,0.3)),(4,1.7,0.85,(0.14,0.28))):
    f1,f2,idn=worley(cell)
    r=(np.sin(idn*78.233)*43758.5453)%1; r2=(np.sin(idn*39.425)*24634.6345)%1
    rad=size*(0.6+0.7*r2)
    present=((np.sin(idn*3.17)*9631.7)%1)<cov
    stone=np.clip((rad-f1)/0.8,0,1)*present
    t=tone[0]+(tone[1]-tone[0])*r
    t=np.where(((np.sin(idn*5.71)*7712.3)%1)<0.025,0.36+0.1*r,t)      # (pale quartz chips)
    t=t*(0.85+0.3*np.clip(1-f1/np.maximum(rad,0.1),0,1))              # (a stone's polished top a shade lighter)
    alb=alb*(1-stone)+t*stone
    h=np.maximum(h,stone*(0.6+0.4*np.clip(1-f1/np.maximum(rad,0.1),0,1))*(0.7+0.3*r2))
# pores: dark pits between the stones
pore=(rng.random((N,N))<0.012)&(h<0.05)
alb[pore]*=0.45; h[pore]=-0.4
from PIL import ImageFilter
# tone over a metre or so: some stretches greyer, some blacker
alb*=0.9+0.2*fbm(4,3)
alb*=1.55      # (the game's materials darken it further; about 26% grey in sRGB here)
alb=np.clip(alb,0,1)
# a warm-neutral grey, in sRGB
rgb=np.stack([alb*1.0,alb*1.0,alb*1.04],-1)
img=Image.fromarray((np.clip(rgb,0,1)**(1/1.0)*255).astype(np.uint8))
img.save('city/assets/tex/asphalt_light_albedo.jpg',quality=88)
# normal from the height (wrapping)
hh=h*2.2
dx=(np.roll(hh,-1,1)-np.roll(hh,1,1))*0.5; dy=(np.roll(hh,-1,0)-np.roll(hh,1,0))*0.5
n=np.stack([-dx,dy,np.ones_like(dx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
Image.fromarray(((n*0.5+0.5)*255).astype(np.uint8)).save('city/assets/tex/asphalt_light_normal.jpg',quality=80)
print('mean',float(alb.mean()))
