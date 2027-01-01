# one person's skin as Blender pictures, from the neutral maps (numpy, Pillow): the same sums the game's shader does
import os,numpy as np
from PIL import Image
import skin
W=os.environ['PW']+'/';_I={}
def im(f):
    if f not in _I:_I[f]=np.asarray(Image.open(W+f),np.float32)/255
    return _I[f]
HAIR=dict(black=(.020,.015,.013),dark=(.046,.029,.020),brown=(.105,.060,.033),light=(.21,.125,.066),blond=(.42,.28,.145),red=(.24,.080,.030),grey=(.32,.31,.30),white=(.62,.61,.59))
def make(s,mel,name,hair=(.03,.019,.013),stub=.5,old=0,blood=.50,scalp=1.,size=2048):
    c,m=im(f'skin_{s}_c.png'),im(f'skin_{s}_m.png');n=im(f'skin_{s}_n.png')*(1-old)+im(f'skin_{s}_o.png')*old if old else im(f'skin_{s}_n.png');h=np.array(hair);a=skin.tone(c,mel,blood);a*=1-old*.10*(c[...,2:3]*2-.8)
    k=m[...,0:1]*stub*.62;a=a*(1-k)+(h*.55+a*.16)*k;k=np.clip(m[...,1:2]*scalp*1.25,0,.96);a=a*(1-k)+(h*.9+a*.06)*k;k=np.clip(m[...,2:3]*1.15,0,.93);a=a*(1-k)+(h*.75+a*.03)*k
    a=np.clip(a,0,1);g=np.where(a<.0031308,a*12.92,1.055*a**(1/2.4)-.055);Image.fromarray((g*255).astype(np.uint8)).resize((size,size)).save(W+f'r/{name}_c.png')
    x,y=n[...,0]*2-1,n[...,1]*2-1;z=np.sqrt(np.clip(1-x*x-y*y,.02,1));Image.fromarray((np.dstack([n[...,:2],z*.5+.5])*255).astype(np.uint8)).save(W+f'r/{name}_n.png');Image.fromarray((np.clip(n[...,2]-.06*(1-mel)*0,0,1)*255).astype(np.uint8)).save(W+f'r/{name}_r.png')
    return dict(c=W+f'r/{name}_c.png',n=W+f'r/{name}_n.png',r=W+f'r/{name}_r.png')
