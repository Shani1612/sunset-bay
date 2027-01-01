# the eye: a ball with real loops at the pupil, the iris and its dark rim, a hollow iris, and a clear cornea over it (numpy and Pillow)
#   eye() -> white+iris (points, faces, uv), cornea (points, faces); radius 1, looks along -y ; texture(path): the iris is grey,
#   so that each person's colour can be laid over it
import numpy as np
IR=.495;PU=.19      # iris and pupil, as parts of the ball's radius (a 12 mm ball: 5.9 mm, 2.3 mm)
def rings(rs,y,n=28):
    a=np.arange(n)/n*2*np.pi;P=[np.stack([r*np.cos(a),np.full(n,h),r*np.sin(a)],1) for r,h in zip(rs,y)];c=len(rs)*n
    F=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(len(rs)-1) for j in range(n)];F+=[[c,(j+1)%n,j] for j in range(n)]
    return np.concatenate(P+[[[0,y[0],0]]]),F
def eye(n=28):
    s=np.sin(np.radians([32,35,42,52,66,84,104]));b=-np.cos(np.radians([32,35,42,52,66,84,104]))      # (the white from the rim back)
    r=np.r_[.08,PU,PU+.012,.34,IR-.03,IR,s];y=np.r_[-.765,-.765,-.775,-.79,-.82,-.845,b];V,F=rings(r,y,n)
    m=len(V)-1;ring=np.r_[np.repeat(np.arange(len(r)),n)];rad=np.r_[r[ring],0];k=np.r_[ring,0]
    # the picture: the iris takes the middle, the white what is round it (by the angle from the front)
    ang=np.degrees(np.arccos(np.clip(-V[:,1]/np.linalg.norm(V,axis=1),-1,1)));d=np.where(k<=5,rad/IR*.25,.25+(ang-29)/75*.25);a=np.arctan2(V[:,2],V[:,0]);uv=np.stack([.5+np.cos(a)*d,.5+np.sin(a)*d],1);uv[m]=.5
    t=np.radians([6,14,22,29,34,38]);h=np.r_[1.045,1.038,1.024,1.008,1.0025,.996];C,G=rings(np.sin(t)*h,-np.cos(t)*h,n);C[-1]=[0,-1.046,0];return (V,F,uv),(C,G)
def texture(path,n=512,seed=3):
    from PIL import Image
    g=np.random.default_rng(seed);y,x=(np.mgrid[0:n,0:n]+.5)/n-.5;r=np.hypot(x,y)*4;a=np.arctan2(-y,x);t=(a/(2*np.pi))%1      # r: 1 at the iris' edge, 2 at the back
    def noise(k,p=0):v=g.random(k);q=(t*k+p)%k;i=q.astype(int);f=q-i;f=f*f*(3-2*f);return v[i%k]*(1-f)+v[(i+1)%k]*f
    fib=.45*noise(150,r*2.2)+.35*noise(83,-r*3)+.2*noise(260,r);fib=(fib-.5)*1.5
    u=np.clip((r-PU/IR)/(1-PU/IR),0,1);lum=.50+fib*.55*(.35+u)+.20*np.exp(-((u-.22)/.10)**2)*(.6+noise(40))-.10*np.exp(-((u-.42)/.06)**2)
    lum*=1-.72*np.clip((u-.80)/.2,0,1)**1.6;lum*=np.clip((r-PU/IR*.94)/.05,0,1)*.97+.03
    iris=np.stack([lum]*3,-1)
    veins=np.zeros((n,n))
    for _ in range(46):      # (thin veins that come from the corners and the back)
        a0=g.choice([0,np.pi])+g.normal(0,.55);w=g.uniform(.006,.014);p=a0+np.cumsum(g.normal(0,.013,64));R=np.linspace(2.05,g.uniform(1.2,1.6),64);pa=np.interp(r,R[::-1],p[::-1]);dd=np.abs((a-pa+np.pi)%(2*np.pi)-np.pi)*r
        veins=np.maximum(veins,np.exp(-(dd/w)**2)*np.clip((r-R[-1])/.35,0,1)*g.uniform(.3,.9))
    white=np.stack([.74-.13*np.clip(r-1.1,0,1),.68-.20*np.clip(r-1.1,0,1),.63-.20*np.clip(r-1.1,0,1)],-1)*(1-veins[...,None]*np.array([.10,.38,.38]))
    k=np.clip((r-.93)/.13,0,1)[...,None];k=k*k*(3-2*k);rgb=iris*(1-k)+white*k;mask=(1-k[...,0])*np.clip((r-PU/IR)/.05,0,1)
    Image.fromarray((np.clip(np.dstack([rgb,mask]),0,1)*255).astype(np.uint8),'RGBA').save(path)
IRIS=dict(dark=(.20,.105,.05),brown=(.42,.22,.10),hazel=(.50,.38,.18),green=(.38,.45,.27),blue=(.36,.50,.62),grey=(.46,.50,.52))
if __name__=='__main__':
    import os;W=os.environ['PW']+'/';texture(W+'eye.png');(V,F,uv),(C,G)=eye();print('eye',len(F),'faces, cornea',len(G));import json;json.dump(dict(V=V.tolist(),F=F,uv=uv.tolist(),C=C.tolist(),G=G),open(W+'eye.json','w'))
