# the man's skin: baked from the clay and painted -> tex/skin_{d,n,r}.png (colour, bumps, roughness). Everything is drawn here: no photograph
import sys,time,cv2;from sdf import *
import face as F,body
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates,gaussian_filter
rng=np.random.default_rng(7);os.makedirs(W+'/tex',exist_ok=True)
sst=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));g=lambda d,w:np.exp(-(d/w)**2)
def raster(uv,f,A,S):
    """per-corner uv (faces,3,2), per-point A -> image, face index (-1: none)"""
    im=np.zeros((S,S,A.shape[1]),np.float32);ix=np.full((S,S),-1,np.int32);p=uv*[S,-S]+[0,S]-.5
    for k,(q,t) in enumerate(zip(p,f)):
        lo=np.maximum(np.floor(q.min(0)).astype(int)-1,0);hi=np.minimum(np.ceil(q.max(0)).astype(int)+2,S);d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if (hi<=lo).any() or abs(d)<1e-9:continue
        y,x=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]];a=((q[1,1]-q[2,1])*(x-q[2,0])+(q[2,0]-q[1,0])*(y-q[2,1]))/d;b=((q[2,1]-q[0,1])*(x-q[2,0])+(q[0,0]-q[2,0])*(y-q[2,1]))/d;c=1-a-b;e=-.8/max(1.,np.sqrt(abs(d)));m=(a>=e)&(b>=e)&(c>=e);o=(a>=0)&(b>=0)&(c>=0);m&=o|(ix[lo[1]:hi[1],lo[0]:hi[0]]<0);yy,xx=y[m],x[m]
        im[yy,xx]=a[m][:,None]*A[t[0]]+b[m][:,None]*A[t[1]]+c[m][:,None]*A[t[2]];ix[yy,xx]=k
    return im,ix
_G={}
def noise(p,s,seed=0):
    """smooth noise in space, -1..1, features of size s"""
    if seed not in _G:_G[seed]=np.random.default_rng(seed+99).uniform(-1,1,(32,32,32)).astype(np.float32)
    return map_coordinates(_G[seed],((p/s+seed*3.7)%32).reshape(-1,3).T,order=1,mode='grid-wrap').reshape(p.shape[:-1])
fbm=lambda p,s,n=4,seed=0:sum(noise(p,s/2**i,seed+i)*.5**i for i in range(n))/1.6
def scalp(p):
    """how far inside the hair a point is (cm; under 0: outside), p in face space"""
    th=np.degrees(np.arctan2(np.abs(p[...,0]),p[...,2]+3.6));y=np.interp(th,[0,12,24,34,46,56,63,69,75,80,86,95,106,116,126,140,155,180],[7.9,8.0,8.35,8.5,7.6,6.2,5.0,3.0,.3,-.2,2.6,3.9,3.9,2.6,.2,-3.0,-4.3,-4.6]);return p[...,1]-y
def beard(p):
    """0..1 where his beard grows"""
    x,y,z=np.abs(p[...,0]),p[...,1],p[...,2];ck=np.interp(x,[0,2.0,3.0,3.8,4.8,5.8,6.6,7.1],[-2.35,-2.6,-3.0,-3.9,-3.6,-2.6,-1.2,.6]);a=sst(ck-y,-.15,.55);nk=np.interp(z,[-4,-1,2,4],[-7.2,-9.2,-10.6,-11]);a=a*sst(y-nk,-.5,.7)*sst(z,-3.4,-2.6);a*=1-.75*g(np.hypot(x-1.35,(y+5.9)*.8),.55)*(z>2);return a*np.where((y>-3.4)&(x<.28)&(z>4),.35,1)
def lips(p,poly):
    q=np.stack([p[...,0],p[...,1]],-1).reshape(-1,2).astype(np.float32);import matplotlib.path as mp
    ins=mp.Path(poly).contains_points(q);L=np.r_[poly,poly[:1]];d=np.full(len(q),9.);near=(np.abs(q[:,0])<3.6)&(q[:,1]<-2)&(q[:,1]>-6.6)
    for a,b in zip(L[:-1],L[1:]):e=b-a;t=np.clip((q[near]-a)@e/max(e@e,1e-9),0,1);d[near]=np.minimum(d[near],np.linalg.norm(q[near]-a-t[:,None]*e,axis=1))
    return (np.where(ins,d,-d)*1.).reshape(p.shape[:-1])
def _run(R):return _go(R)
def bake(Z,S):
    """each texel's place, the clay's normal there and how hollow it is"""
    import bpy;from mathutils.bvhtree import BVHTree as B;v,f,uv=Z['v'],Z['f'],Z['uv'];n=F.normals(v,f);P,ix=raster(uv,f,np.c_[v,n],S);H=np.load(W+'/high.npz');T={}
    for k in 'hab':
        vv,ff=H[k+'v'],H[k+'f'];nn=F.normals(vv,ff)
        T[k]=(B.FromPolygons(vv.tolist(),ff.tolist()),vv,ff,nn)
    m=ix>=0;from dress import keep;far_=~keep(Z)[ix[m]];p=P[m][:,:3];nl=P[m][:,3:];nl/=np.linalg.norm(nl,axis=1,keepdims=True);out=nl.copy();pos=p.copy();ax=np.abs(p[:,0]);hd=(p[:,1]>1.61)&(ax<.112);ha=(ax>.385)&(p[:,1]>1.01)&(p[:,1]<1.34)
    for k,q in (('h',hd),('a',ha),('b',~hd&~ha)):
        t,vv,ff,nn=T[k];I=np.nonzero(q&~far_)[0];s=np.where(p[I,0]<0,-1,1) if k=='a' else np.ones(len(I));r=p[I]*np.c_[s,np.ones(len(I)),np.ones(len(I))];h=nl[I]*np.c_[s,np.ones(len(I)),np.ones(len(I))]
        def go(R):
          O=[]
          for i in R:
            a,b=r[i].tolist(),h[i].tolist()
            c,_,j,d=t.ray_cast([a[0]+b[0]*.006,a[1]+b[1]*.006,a[2]+b[2]*.006],[-b[0],-b[1],-b[2]],.014)
            if j is None:c,_,j,d=t.find_nearest(a)
            x=ff[j];A,B_,C=vv[x[0]],vv[x[1]],vv[x[2]];e0,e1,e2=B_-A,C-A,np.array(c)-A;d00,d01,d11,d20,d21=e0@e0,e0@e1,e1@e1,e2@e0,e2@e1;D=d00*d11-d01*d01
            if abs(D)<1e-22:continue
            u=(d11*d20-d01*d21)/D;w=(d00*d21-d01*d20)/D;N=nn[x[0]]*(1-u-w)+nn[x[1]]*u+nn[x[2]]*w;N=N/np.linalg.norm(N)
            if N@np.array(b)>.05:O.append((i,*(N*[s[i],1,1]),*(np.array(c)*[s[i],1,1])))
          return np.array(O)
        import multiprocessing as mp;global _go;_go=go
        with mp.get_context('fork').Pool(4) as Q:
            for O in Q.map(_run,np.array_split(np.arange(len(I)),16)):
                if len(O):j=I[O[:,0].astype(int)];out[j]=O[:,1:4];pos[j]=O[:,4:]
    np.savez(W+'/bake.npz',m=m,ix=ix,p=pos.astype(np.float32),n=out.astype(np.float32),nl=nl.astype(np.float32));return
def up(a,S):return cv2.resize(a,(S,S),interpolation=cv2.INTER_LINEAR)
def strokes(im,Z,pts,tri,bar,dr,ln,al,S,col=1.,th=1):
    """short hairs drawn in the texture: from points on faces, along directions in space"""
    v,f,uv=Z['v'],Z['f'],Z['uv'];P=v[f[tri]];U=uv[tri]*[S,-S]+[0,S];e1,e2=P[:,1]-P[:,0],P[:,2]-P[:,0];n=np.cross(e1,e2);n/=np.linalg.norm(n,axis=1,keepdims=True);d=dr-n*(dr*n).sum(1)[:,None]
    a11,a12,a22=(e1*e1).sum(1),(e1*e2).sum(1),(e2*e2).sum(1);b1,b2=(d*e1).sum(1),(d*e2).sum(1);D=a11*a22-a12**2;s=(a22*b1-a12*b2)/D;t=(a11*b2-a12*b1)/D;duv=(U[:,1]-U[:,0])*s[:,None]+(U[:,2]-U[:,0])*t[:,None];u0=(U*bar[...,None]).sum(1)
    for a,d_,l,k in zip(u0,duv,ln,al):
        b=a+d_*l;c=(a+b)/2+(np.random.default_rng(int(a[0]*77)).normal(0,.6,2));L=np.array([a,c,b]);lay=(L*16).astype(int);x0,y0=np.maximum(np.floor(L.min(0)).astype(int)-2,0);x1,y1=np.minimum(np.ceil(L.max(0)).astype(int)+3,S)
        if x1-x0<2 or y1-y0<2 or x1-x0>120 or y1-y0>120:continue
        w=np.zeros((y1-y0,x1-x0),np.uint8);cv2.polylines(w,[lay-np.array([x0,y0])*16],False,255,th,cv2.LINE_AA,4);r=im[y0:y1,x0:x1];np.maximum(r,w.astype(np.float32)/255*k,out=r)
def sample(Z,dens,n):
    """n places on the skin, by a density (0..1) of face space"""
    v,f=Z['v'],Z['f'];P=v[f];ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1);c=F.local(P.mean(1));w=ar*dens(c);k=rng.choice(len(f),n,p=w/w.sum());b=rng.dirichlet([1,1,1],n);p=F.local((P[k]*b[...,None]).sum(1));keep=rng.random(n)<np.clip(dens(p)/np.maximum(dens(c[k]),1e-3),0,1);return k[keep],b[keep],p[keep]
def paint(S=2048):
    Z=np.load(W+'/skin.npz');B_=np.load(W+'/bake.npz');S0=B_['m'].shape[0];full=lambda a:(lambda o:(o.__setitem__(B_['m'],a),o)[1])(np.zeros((S0,S0,a.shape[1]),np.float32));t=time.time()
    # (spread over the edges before enlarging)
    def grow(im,m,k=6):
        im=im.copy();m=m.copy()
        for _ in range(k):
            d=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&~m;s=cv2.blur(im*m[...,None],(3,3));c=cv2.blur(m.astype(np.float32),(3,3));im[d]=s[d]/c[d][:,None];m|=d
        return im,m
    P,M=grow(full(B_['p']),B_['m']);N,_=grow(full(B_['n']),B_['m']);Nl,_=grow(full(B_['nl']),B_['m']);P,N,Nl=up(P,S),up(N,S),up(Nl,S);M=up(M.astype(np.float32),S)>.5;N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9
    p=F.local(P).astype(np.float32);x,y,z=np.abs(p[...,0]),p[...,1],p[...,2];head=(P[...,1]>1.60)&(np.abs(P[...,0])<.13);wx=np.abs(P[...,0])
    vf=F.local(Z['v']);lp=lips(np.where(head[...,None]&(z>2)[...,None],p,50),vf[F.LO][:,:2]);lip=sst(lp,-.07,.10)*(z>2)
    # --- colour (sRGB 0..1): the ground tone, blotches, and where blood shows
    c=np.zeros((S,S,3),np.float32)+np.array([.765,.575,.462]);b1=fbm(p,5,4,1);b2=fbm(p,1.1,4,11);b3=fbm(p,.28,3,21)
    red=np.zeros((S,S),np.float32)
    def R(cx,cy,r,a,zz=0):red[:]+=a*g(np.hypot(x-cx,y-cy),r)*(z>zz)*head
    R(0,-.6,1.25,.75,5);R(1.6,-1.0,.7,.5,4);R(3.9,-.6,1.9,.55,1);R(0,-7.6,1.3,.3,2);R(0,-2.6,.6,.25,4);R(2.2,.9,.8,.22,2)
    red+=sst(-np.hypot((y-.6)*.85,z+4.6),-3.6,-2.6)*sst(x,7.0,7.8)*sst(-z,2.6,3.6)*head*.6
    J=body.J;kn=np.array([J[f+k+s]*1. for s in('_L','_R') for f in('index','middle','ring','pinky','thumb') for k in('01','02','03')]);hand=(wx>.50)&(P[...,1]<1.23)&(P[...,1]>.95);dk=np.zeros((S,S),np.float32)+9
    if hand.any():d,_=cKDTree(kn).query(P[hand]);dk[hand]=d
    back=np.zeros((S,S),np.float32);
    for s,sg in(('_L',1),('_R',-1)):
        k=[J[f+'01'+s] for f in('index','pinky')];w=J['hand'+s];n_=unit(np.cross(k[0]-w,k[1]-w))*sg;pb=J['middle03'+s]-J['middle01'+s];n_=n_*-np.sign(n_@pb);q=np.sign(P[...,0])==sg;back=np.where(q,(N*n_).sum(-1),back)
    red+=hand*(g(dk,.011)*.42*sst(back,0,.6)+sst(-back,.0,.6)*.30);red=np.clip(red*(1+.5*b2+.3*b1),0,1.3)
    c*=1+(.055*b1+.075*b2+.075*b3)[...,None]*[.8,1.,1.15];c=c*(1-red[...,None]*[.035,.235,.235])
    pale=hand*sst(-back,.1,.7)*.10;c+=pale[...,None]*[.5,.45,.4]
    sun=head|((wx>.33)&(P[...,1]>.9)&(P[...,1]<1.5));c*=np.where(sun,1,1.05)[...,None];c*=(1-.045*g(y-6.3,2.5)*(z>1)*head)[...,None]*1.
    # freckles, moles, small veins on the back of the hands and forearms
    fr=np.clip(noise(p,.21,31)-.72,0,1)*3.4*sst(noise(p,2.4,32),-.2,.6);c*=(1-.16*np.clip(fr,0,1)*(z>0))[...,None]*[1,1,1]
    for (mx,my,mz,r) in((3.6,-2.0,3.4,.10),(-4.9,1.2,2.2,.085),(2.1,6.6,4.9,.075),(-2.2,-9.9,2.8,.12),(5.3,-9.8,-1,.11)):
        d=np.sqrt((p[...,0]-mx)**2+(y-my)**2+((z-mz)*.6)**2);c*=(1-.55*sst(-d,-r*1.25,-r*.7))[...,None]*[1,1,1]
    vn=1-np.abs(noise(p*[1,.55,1],3.1,41)+.35*noise(p,1.3,42))/.075;vn=np.clip(vn,0,1)*((wx>.36)&(P[...,1]<1.36)&(P[...,1]>1.0))*np.where(hand,sst(back,.2,.7),.8);vn=cv2.GaussianBlur(vn.astype(np.float32),(0,0),2.2);c*=1-vn[...,None]*[.10,.045,.02]
    # round the eyes: thinner, darker; the lids' edge wet and pink
    for s in(1,-1):
        e=np.hypot((p[...,0]-3.2*s)/1.9,(y-2.35)/1.15);k=g(e,.95)*(z>1)*head;c*=1-k[...,None]*[.12,.17,.13];k=g(np.hypot((p[...,0]-2.35*s)/1.0,(y-1.75)/.42),1.)*(z>2)*head;c*=1-k[...,None]*[.10,.12,.05]
        E=F.EYE*[s,1,1];d=np.linalg.norm(p-E,axis=2);k=(sst(-d,-(F.ER+.15),-(F.ER+.08))*(d<2)*(z>2)*head);c=c*(1-k[...,None]*.75)+np.array([.70,.42,.37])*k[...,None]*.75
        ring=vf[F.EL_ if s>0 else F.ER_];o=np.r_[8:16,0:1] if 0 else None;up_=ring[[8]+list(range(9,16))+[0]];dd=cKDTree(np.concatenate([np.linspace(a,b,24) for a,b in zip(up_[:-1],up_[1:])])).query(np.where((head&(z>1.5))[...,None],p,99).reshape(-1,3))[0].reshape(S,S);c*=1-(g(dd,.085)*.55)[...,None]
    # the lips: their colour fades out over their edge; upright lines
    ln=noise(np.stack([p[...,0]*1.,y*.18,z*.2],-1),.13,51)*.6+noise(np.stack([p[...,0],y*.25,z*.2],-1),.055,52)*.4;up_l=sst(y,-4.4,-4.1);lc=np.array([.665,.425,.375])*(1-.10*up_l[...,None])*(1+.085*ln[...,None]+.05*b2[...,None]);inn=sst(lp,.35,.9)*.12;c=c*(1-lip[...,None]*.72)+lc*(1-inn[...,None])*lip[...,None]*.72
    inside=head&(z<4.55)&(x<2.4)&(np.abs(y+4.27)<1.5)&(z>.5)&(N[...,2]<.35)&(lp>-.1);c=np.where(inside[...,None],np.array([.42,.17,.16]),c)
    # hollows: nostrils, the ear's bowl, folds (what light doesn't reach)
    nst=(np.hypot((x-.80)/.44,(y+1.62)/.36)<1)&(z>4.6)&(z<6.4)&(N[...,1]<.2);nst=cv2.GaussianBlur((nst&head).astype(np.float32),(0,0),3.2);c*=1-.62*nst[...,None]*[.9,1,1]
    cv=np.clip((cv2.GaussianBlur(N,(0,0),14)*N).sum(2),0,1);
    # --- hairs: scalp shade, brows, stubble
    sc=sst(scalp(p),-.35,.5)*head;hf=noise(p,.10,61)*.5+.5;c=c*(1-sc[...,None]*(.74+.16*hf[...,None]))+np.array([.135,.095,.072])*sc[...,None]*(.74+.16*hf[...,None])
    bd=np.where(head,beard(p),0)*(1-lip);c=c*(1-bd[...,None]*.34)+np.array([.36,.31,.29])*bd[...,None]*.34
    H=np.zeros((S,S),np.float32)
    def dens(q):return beard(q)*(lips(np.where((q[:,2]>2)[:,None],q,50),vf[F.LO][:,:2])<-.02)*(F.world(q)[:,1]>1.57)
    k,b,q=sample(Z,dens,24000);n=len(k);dr=np.c_[np.sign(q[:,0])*.25*np.clip(np.abs(q[:,0])/3,0,1),-np.ones(n),np.where(q[:,1]<-8.5,.9,0)]+rng.normal(0,.28,(n,3));strokes(H,Z,q,k,b,dr*F.FS,rng.uniform(.10,.24,n),rng.uniform(.18,.5,n)*np.where(k<int(Z['nface']),1,.45),S)
    def brow(q):
        x_,y_=np.abs(q[:,0]),q[:,1];yc=np.interp(x_,[1.35,2.2,3.2,4.2,5.05],[4.33,4.62,4.86,4.80,4.32]);w=np.interp(x_,[1.2,1.7,2.6,3.6,4.6,5.1],[.22,.40,.40,.33,.20,.06]);return g((y_-yc)/w,1.)*sst(x_,1.15,1.6)*(1-sst(x_,4.8,5.2))*(q[:,2]>.5)
    k,b,q=sample(Z,brow,3600);n=len(k);xx=np.clip((np.abs(q[:,0])-1.2)/3.8,0,1);dr=np.c_[np.sign(q[:,0])*(.25+1.1*xx),1.0-1.55*xx,np.zeros(n)]+rng.normal(0,.13,(n,3));strokes(H,Z,q,k,b,dr*F.FS,rng.uniform(.35,.65,n)*(1-.25*xx),rng.uniform(.22,.55,n),S)
    c=c*(1-H[...,None]*.80)+np.array([.10,.072,.058])*H[...,None]*.80
    # the forearms' hairs, lying outward and down
    el,wr=J['lowerarm_L'],J['hand_L'];ax_=unit(wr-el)
    def arm(q):
        w=F.world(q);w=w*np.c_[np.sign(w[:,0]),np.ones(len(w)),np.ones(len(w))];t=((w-el)@ax_)/np.linalg.norm(wr-el);return sst(t,-.12,.25)*(1-sst(t,1.0,1.12))*(w[:,0]>.3)*(.35+.65*sst(noise(q.astype(np.float32),2.2,81),-.4,.5))
    H[:]=0;k,b,q=sample(Z,arm,5200);n=len(k);dr=ax_*np.c_[np.sign(q[:,0]),np.ones(n),np.ones(n)]+np.array([0,-.35,.0])+rng.normal(0,.30,(n,3));strokes(H,Z,q,k,b,dr*F.FS,rng.uniform(.5,1.1,n),rng.uniform(.10,.34,n),S);c=c*(1-H[...,None]*.7)+np.array([.17,.12,.09])*H[...,None]*.7
    # nails
    nail=np.zeros((S,S),np.float32);fg=('index','middle','ring','pinky','thumb')
    for s in('_L','_R'):
        for i,fn in enumerate(fg):
            a,b_=J[fn+'02'+s],J[fn+'03'+s];d=unit(b_-a);ln_=cm([1.95,2.05,2.0,1.75,2.35][i]);q=P-(b_+d*ln_*.62);u=q@d;s_=np.sign(P[...,0])==(1 if s=='_L' else -1);nn=N-d*(N@d)[...,None]
            wr=J['hand'+s];kk=[J[f_+'01'+s] for f_ in('index','pinky')];o=unit(np.cross(kk[0]-wr,kk[1]-wr));o=o*-np.sign(o@(J['middle03'+s]-J['middle01'+s]));
            if fn=='thumb':hs=unit(kk[0]-kk[1])*(1);o=unit(o*.55+hs*.8)
            o=unit(o-d*(o@d));sd=np.cross(d,o);r=cm([.95,1.,.95,.8,1.15][i]);m=np.maximum(np.abs(u)/(r*.62),np.abs(q@sd)/(r*.52));m=np.where((q@o>0)&s_&(np.linalg.norm(q,axis=2)<.02),m,9);nail=np.maximum(nail,sst(-m,-1.12,-.95));tipw=sst(u,r*.44,r*.52)*sst(-m,-1.1,-.98)*s_;c=c*(1-sst(-m,-1.12,-.95)[...,None]*.6)+np.array([.80,.60,.54])*sst(-m,-1.12,-.95)[...,None]*.6;c=c*(1-tipw[...,None]*.5)+np.array([.90,.84,.77])*tipw[...,None]*.5
    # --- the bumps: pores (deeper on the nose and cheeks), a net of fine lines, the lips' lines, stubble
    vv=M&(head|((wx>.33)&(P[...,1]>1.0)));u=np.random.default_rng(3)
    Pv=P[vv];k=np.zeros((S,S),np.float32)
    q=Pv[u.random(len(Pv))<.075];d,_=cKDTree(q).query(Pv,workers=-1);k[vv]=d*1000             # (mm to the nearest pore: about one in 0.35 mm of texture)
    q2=Pv[u.random(len(Pv))<.022];d,_=cKDTree(q2).query(Pv,workers=-1);k2=np.zeros((S,S),np.float32);k2[vv]=d*1000
    po=.55+.75*g(np.hypot(x-2.6,y+.6),2.4)*(z>2)+.7*g(np.hypot(x,y+.4),1.6)*(z>4)+.25*g(y-6,2)*(z>2);po=np.where(head,po,.45)*(1-lip)*(1-nail)
    h=-(np.exp(-(k/.20)**2)*.034+np.exp(-(k2/.28)**2)*.085*(po>.6))*po+.020*noise(p,.085,71)*po+.012*noise(p,.04,72)
    fo=np.where(hand,1-np.abs(noise(p*[1,1,1],.16,73))/.25,0);h-=np.clip(fo,0,1)*.028*(1-nail)
    h+=lip*ln*.05-H*0+H*.035*(bd>0);h=np.where(nail>.5,0,h)
    # (height in mm -> the normal: its slope along the texture, in each face's own frame)
    f,uv,v=Z['f'],Z['uv'],Z['v'];T=v[f];e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0];du1,du2=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0];det=du1[:,0]*du2[:,1]-du2[:,0]*du1[:,1];det=np.where(np.abs(det)<1e-14,1e-14,det);tu=(e1*du2[:,1:]-e2*du1[:,1:])/det[:,None];tv=(e2*du1[:,:1]-e1*du2[:,:1])/det[:,None]
    ix=cv2.resize(B_['ix'].astype(np.float32),(S,S),interpolation=cv2.INTER_NEAREST).astype(int);k_=np.maximum(ix,0);Tu,Tv=tu[k_],tv[k_];lu,lv=np.linalg.norm(Tu,axis=2)+1e-9,np.linalg.norm(Tv,axis=2)+1e-9
    hx=(np.roll(h,-1,1)-np.roll(h,1,1))/2*S*.001/lu;hy=-(np.roll(h,-1,0)-np.roll(h,1,0))/2*S*.001/lv
    Nw=N-(Tu/lu[...,None]*hx[...,None]+Tv/lv[...,None]*hy[...,None])*1.0;Nw/=np.linalg.norm(Nw,axis=2,keepdims=True)+1e-9
    a=np.stack([Tu/lu[...,None],Tv/lv[...,None],Nl/(np.linalg.norm(Nl,axis=2,keepdims=True)+1e-9)],-1);dt=np.linalg.det(a);a[np.abs(dt)<.05]=np.eye(3);tn=np.linalg.solve(a.astype(np.float64),Nw[...,None].astype(np.float64))[...,0];tn[...,2]=np.maximum(tn[...,2],.12);tn/=np.linalg.norm(tn,axis=2,keepdims=True);bad=np.clip((.62-tn[...,2])/.2,0,1)*(np.linalg.norm(N-Nl/(np.linalg.norm(Nl,axis=2,keepdims=True)+1e-9),axis=2)>.35);tn=tn*(1-bad[...,None])+np.array([0,0,1])*bad[...,None];tn[~M]=[0,0,1]
    # --- roughness: oily forehead, nose, chin; dry cheeks; wet lips' line and lids
    ro=np.full((S,S),.56,np.float32)+.05*b2;oil=(g(np.hypot(x,(y-5.6)*.8),2.3)*(z>2)+g(np.hypot(x,(y-.4)*.55),1.2)*(z>4)+.6*g(np.hypot(x,y+7.4),1.0)*(z>3))*head;ro-=.17*np.clip(oil,0,1);ro=ro*(1-lip)+.40*lip;ro=np.where(nail>.4,.36,ro);ro+=bd*.05+sc*.12+np.clip(-h*2.2,0,.12)
    c=np.clip(c,0,1);mean=c[M].mean(0);c[~M]=mean
    def save(n,im):cv2.imwrite(W+f'/tex/{n}.png',(np.clip(im,0,1)*255+.5).astype(np.uint8)[...,::-1] if im.ndim==3 else (np.clip(im,0,1)*255).astype(np.uint8))
    c2,_=grow(c.astype(np.float32),M,5);save('skin_d',np.where((M|(c2!=0).any(-1))[...,None],c2,mean));save('skin_n',tn*.5+.5);save('skin_r',ro);print('painted',round(time.time()-t,1),'s')
if __name__=='__main__':
    t=time.time()
    if 'p' not in sys.argv:bake(np.load(W+'/skin.npz'),2048);print('baked',round(time.time()-t,1),'s')
    paint()
