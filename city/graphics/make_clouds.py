# The sky's clouds from two HDRIs, one picture: R how much cloud, G its light, B an overcast deck. Run from the repo root: python3 city/graphics/make_clouds.py DIR
import sys,os;import hdr,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
S=sys.argv[1]+'/'      # where the two 4K .hdr files of Poly Haven are (CC0): kloofendal_48d_partly_cloudy_puresky, overcast_soil_puresky
def load(k):
    c=S+k+'.npy'
    if not os.path.exists(c):np.save(c,hdr.read(S+k+'.hdr')[:1024])
    return np.load(c)
A=load('kloofendal_48d_partly_cloudy_puresky');O=load('overcast_soil_puresky')
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
rb=A[...,0]/np.maximum(A[...,2],1e-4);L=A@np.array([.3,.59,.11])
el=(1-(np.arange(1024)+.5)/1024)[:,None]     # 1 zenith .. 0 horizon
lo=np.percentile(rb,12,axis=1)[:,None];lo=gf(lo,(24,0));print('rb low',[round(float(lo[i,0]),2) for i in range(0,1024,128)])
al=ss(lo+.1,lo+.1+(.98-lo)*.62,rb)*ss(.0,.10,el)
base=np.percentile(L,20,axis=1)[:,None]
lum=np.clip((L/(np.percentile(L[al>.6],96)))**.6,0,1)
Lo=O@np.array([.3,.59,.11]);ov=np.clip(Lo/np.percentile(Lo,99.5),0,1)**.8
print('alpha mean',al.mean(),'lum in cloud',lum[al>.6].mean(),'ov',ov.mean())
im=(np.stack([al,lum*np.clip(gf(al,3)*1.5,0,1),ov],-1)*255).astype('u1')
out='city/assets/graphics';os.makedirs(out,exist_ok=True)
Image.fromarray(im).save(out+'/clouds.jpg',quality=80,subsampling=0)
Image.fromarray(im).resize((2048,512),Image.LANCZOS).save(out+'/clouds_s.jpg',quality=78,subsampling=0)
