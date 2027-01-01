# what people wear and carry besides clothes: cap, kippa, glasses, sunglasses, backpack, cross-body bag, watch, headphones, a phone (numpy and Pillow).
#   PW=work python3 acc.py        -> acc_{M,F}.npz (points, faces, uv per corner, weights; head things in the sculpt's head space), tx/acc_{d,m,n}.png
# Everything is measured off the body it sits on: the skull's own radius, the ears' tops, the shirt's surface.
import os,sys,numpy as np
from scipy.spatial import cKDTree
import scipy.ndimage as ND
from PIL import Image
import body as Y,bones as BN,fit
W=os.environ['PW']+'/';nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12);NB=BN.NAMES[1:]
# the picture's parts (u0,v0,u1,v1)
R=dict(crown=(.01,.01,.49,.24),brim=(.01,.26,.49,.39),panel=(.01,.42,.49,.99),strap=(.51,.01,.99,.11),plastic=(.53,.16,.58,.21),lens=(.64,.16,.69,.21),kip=(.52,.52,.98,.98),watch=(.52,.27,.72,.47),belt=(.76,.16,.98,.28),buckle=(.78,.34,.94,.44))
def uv(r,u,v):a=R[r];return np.stack([a[0]+(a[2]-a[0])*u,a[1]+(a[3]-a[1])*v],-1)
class Mesh:
    def __init__(m):m.P=[];m.F=[];m.U=[];m.n=0
    def grid(m,P,U,loop=False):      # P (a,b,3), U (a,b,2); loop: the b direction closes (U then has b+1 columns)
        a,b,_=P.shape;i=np.arange(a*b).reshape(a,b)+m.n;i=np.concatenate([i,i[:,:1]],1) if loop else i;q=lambda X:np.stack([X[:-1,:-1],X[:-1,1:],X[1:,1:],X[1:,:-1]],2).reshape(-1,4,*X.shape[2:]);f=q(i);u=q(U)
        for t in((0,1,2),(0,2,3)):m.F.append(f[:,t]);m.U.append(u[:,t])
        m.P.append(P.reshape(-1,3));m.n+=a*b
    def tube(m,C,r,reg='plastic',k=5,closed=False,flat=1.):      # a thin rod along C
        T=nz(np.roll(C,-1,0)-np.roll(C,1,0)) if closed else nz(np.gradient(C,axis=0));up=np.array([0,0,1.]);A=nz(np.cross(T,up)+1e-6);B=np.cross(A,T);t=np.arange(k)/k*2*np.pi;P=C[:,None]+r*(np.cos(t)[None,:,None]*A[:,None]+flat*np.sin(t)[None,:,None]*B[:,None])
        if closed:P=np.concatenate([P,P[:1]])
        m.grid(P,np.broadcast_to(uv(reg,np.array(.5),np.array(.5)),(len(P),k+1,2)),loop=True)
    def out(m):return dict(P=np.concatenate(m.P),F=np.concatenate(m.F),U=np.concatenate(m.U))
class Head:
    def __init__(h,s):
        import hair;h.h=hair.Head(s);h.s=s;h.c=h.h.c;K=h.h.V[h.h.skull];d=K-h.c;h.r=np.linalg.norm(d,axis=1);h.t=cKDTree(d/h.r[:,None])
    def rad(h,U):d,i=h.t.query(nz(U),14);w=1/(d+.05)**2;return (h.r[i]*w).sum(-1)/w.sum(-1)
    EL=([0,40,80,110,180],[25,19,6,2,-4])
    def edge(h,az):return np.interp(np.abs(np.degrees(az)),*h.EL)      # (the cap's edge, as an angle up from the head's middle)
    def dirs(h,az,el):return np.stack([np.sin(az)*np.cos(el),-np.cos(az)*np.cos(el),np.sin(el)],-1)
    KAX=nz(np.array([0,.52,.86]));KR=.80      # (the kippa: where it sits, and how wide, in radians)
    def flat(h,X,kind):      # hair pressed down under a hat
        d=X-h.c;r=np.linalg.norm(d,axis=1);u=d/r[:,None];to=h.rad(u)
        if kind=='cap':az=np.arctan2(u[:,0],-u[:,1]);k=np.clip((np.degrees(np.arcsin(u[:,2]))-h.edge(az)+5)/6,0,1);to=to+.0025
        else:a=np.arccos(np.clip(u@h.KAX,-1,1));k=np.clip((h.KR+.10-a)/.14,0,1);to=to+.007
        return X+u*(np.minimum(0,to-r)*k)[:,None]
def cap(h):
    m=Mesh();n=36;a=np.linspace(-np.pi,np.pi,n+1)[:-1];k=9;T=np.linspace(0,1,k);e=np.radians(h.edge(a));el=e[None]+(np.pi/2-e[None])*(T[:,None]**.9);D=h.dirs(np.broadcast_to(a,el.shape),el);r=h.rad(D.reshape(-1,3)).reshape(el.shape);r=ND.gaussian_filter(r,(1,1.5),mode=('nearest','wrap'))
    f=np.clip(np.cos(a),0,1)[None];r=r+.0085+.010*np.sin(T[:,None]*np.pi)*(.5+.9*f);P=h.c+D*r[...,None];P[-1]=P[-1].mean(0)+[0,0,.001];u=np.linspace(0,1,n+1);m.grid(P,uv('crown',np.broadcast_to(u,(k,n+1)),np.broadcast_to(1-T[:,None],(k,n+1))),loop=True)
    g=np.array([0,0,.0025]);      # (the inner band, so that no hole shows from below)
    I=h.c+D[:2]*(r[:2]-np.array([[.004],[.006]]))[...,None];m.grid(np.stack([P[0],I[0],I[1]]),np.broadcast_to(uv('brim',np.array(.5),np.array(.06)),(3,n+1,2)),loop=True)
    w=np.radians(64);b=np.linspace(-w,w,19);el=np.radians(h.edge(b));D=h.dirs(b,el+.03);E=h.c+D*(h.rad(D)+.0085)[:,None];s=np.linspace(0,1,6)[:,None];q=(b/w)[None];ln=.070*np.sqrt(np.clip(1-.97*q**2,0,1))+.002
    P=np.stack([E[None,:,0]*(1+.05*s),E[None,:,1]-ln*s,E[None,:,2]-ln*s*.16-.016*q**2*s-.004*s**2],-1);U=uv('brim',np.broadcast_to((q+1)/2,P.shape[:2]),np.broadcast_to(s,P.shape[:2]));m.grid(P,U);m.grid((P-g)[:,::-1],U[:,::-1]);m.grid(np.stack([P[-1],P[-1]-g]),U[-2:])
    return m.out()
def kippa(h):
    m=Mesh();n=28;k=6;ax=h.KAX;e1=np.array([1.,0,0]);e2=np.cross(ax,e1);t=np.arange(n)/n*2*np.pi;s=np.linspace(1,0,k)[:,None];a=s*h.KR;D=np.cos(a)[...,None]*ax+np.sin(a)[...,None]*(np.cos(t)[None,:,None]*e1+np.sin(t)[None,:,None]*e2);r=h.rad(D.reshape(-1,3)).reshape(D.shape[:2]);r=ND.gaussian_filter(r,(1,2),mode=('nearest','wrap'))
    P=h.c+D*(r+.0115-.003*s**4)[...,None];P[-1]=P[-1].mean(0);tt=np.r_[t,2*np.pi];U=uv('kip',.5+.5*s*np.cos(tt)[None],.5+.5*s*np.sin(tt)[None]);m.grid(P,U,loop=True);Q=h.c+D[:1]*(r[:1]+.006)[...,None];m.grid(np.concatenate([Q,P[:1]]),np.repeat(U[:1],2,0),loop=True);return m.out()
def glasses(h,shades):
    m=Mesh();J=h.h.J;V=h.h.V;ey=J['eye_L'];ears=V[Y.reg(4,5)];ears=ears[ears[:,0]>0];a_,b_=(.0265,.0215) if shades else (.0250,.0205);ex=2.6 if shades else 3.2;t=np.arange(32)/32*2*np.pi;S_=lambda v:np.sign(v)*np.abs(v)**(2/ex)
    cx=ey[0]+.0015;y0=ey[1]-.0285;skin=cKDTree(V)
    for sg in(1,-1):
        x=cx+a_*S_(np.cos(t));z=ey[2]-.0025+b_*S_(np.sin(t))*(1-.10*(np.cos(t)<0));wrap=lambda x:y0+.9*np.clip(x-.012,0,1)**2*4.2;C=np.stack([sg*x,wrap(x),z],1);m.tube(C,.0019 if shades else .0015,k=6,closed=True)
        if shades:
            q=np.linspace(1,0,4)[:,None];P=np.stack([sg*(cx+(x-cx)*q),wrap(cx+(x-cx)*q)-.0012*(1-q**2),(ey[2]-.0025)+(z-ey[2]+.0025)*q],-1);m.grid(P,np.broadcast_to(uv('lens',np.array(.5),np.array(.5)),(4,33,2)),loop=True)
        # (the arm: from the rim's corner to the ear's top and down behind it, never through the temple)
        top=ears[ears[:,2]>ears[:,2].max()-.006].mean(0);rt=ears[:,0].min();A=np.array([[cx+a_+.001,wrap(cx+a_),ey[2]+.008],[cx+a_+.0045,wrap(cx+a_)+.004,ey[2]+.008],[rt+.004,(ey[1]+top[1])/2,ey[2]+.0075],[rt+.0045,top[1]-.008,top[2]+.0015],[rt+.0035,top[1]+.012,top[2]-.004],[rt+.001,top[1]+.021,top[2]-.024]])
        s=np.linspace(0,len(A)-1,20);from scipy.interpolate import PchipInterpolator;C=PchipInterpolator(np.arange(len(A)),A)(s);d,i=skin.query(C);gap=((C-V[i])*h.h.N[i]).sum(1);C[3:,0]+=np.clip(.0025-gap[3:],0,.008);C[:,0]=np.r_[C[:3,0],ND.gaussian_filter1d(C[3:,0],1.2)];m.tube(C*[sg,1,1],.0014,k=5,flat=1.7)
    x=np.linspace(-1,1,9);bx=cx-a_;m.tube(np.stack([x*bx,y0-.0012*(1-x**2)+0*x,ey[2]+.005+.004*(1-x**2)],1),.0016,k=5);return m.out()
def headphones(h):      # the band over the crown, a cushion and a cup on each ear
    m=Mesh();V=h.h.V;E=V[Y.reg(4,5)];E=E[E[:,0]>0];ec=E.mean(0);xo=np.percentile(E[:,0],97);t=np.linspace(-1,1,25);ax=nz(np.array([0,ec[1]-h.c[1],ec[2]-h.c[2]]));el=np.radians(-4+94*(1-np.abs(t)**1.25))
    D=np.stack([np.sign(t)*np.cos(el),0*t+.10*np.sin(el),np.sin(el)],1);r=h.rad(D)+.017;C=h.c+nz(D)*r[:,None];k=np.clip((np.abs(t)-.62)/.38,0,1)[:,None];k=k*k*(3-2*k);tip=np.stack([np.sign(t)*(xo+.010),0*t+ec[1],0*t+ec[2]+.010],1);C=C*(1-k)+tip*k;C=ND.gaussian_filter1d(C,1.1,axis=0,mode='nearest');m.tube(C,.0042,k=6,flat=2.1)
    a=np.arange(18)/18*2*np.pi
    for sg in(1,-1):
        for prof in(((-.016,.90),(-.010,1.04),(.000,1.04),(.003,.95)),((.003,.86),(.006,.90),(.016,.84),(.021,.62),(.022,.0))):
            P=np.stack([np.stack([np.full(18,sg*(xo+x)),ec[1]+.031*f*np.cos(a),ec[2]+.037*f*np.sin(a)],1) for x,f in prof]);P=P if sg>0 else P[:,::-1];m.grid(P,np.broadcast_to(uv('plastic',np.array(.5),np.array(.5)),(len(P),19,2)),loop=True)
    return m.out()
def phone():      # a slab 72 x 150 x 8 mm, round corners: its middle at 0, the screen to +z; uv: the screen 0..1, the body below 0
    a=np.arange(24)/24*2*np.pi;S_=lambda v:np.sign(v)*np.abs(v)**(2/7.);o=np.stack([S_(np.cos(a)),S_(np.sin(a))],1);P=[];U=[]
    for s,z,u in((.0,.0040,1),(.94,.0040,1),(.94,.0040,0),(1,.0030,0),(1,-.0030,0),(.94,-.0040,0),(0,-.0040,0)):p=o*[.036,.075]*s if s<1 else o*[.036,.075];P.append(np.c_[p,np.full(24,z)]);U.append((o*s/.94*.5+.5) if u else np.full((24,2),-.5))
    F=[]
    for r in range(6):
        if r==1:continue
        for i in range(24):j=(i+1)%24;A,B,C,D=r*24+i,r*24+j,r*24+24+j,r*24+24+i;F+=[[A,D,C],[A,C,B]]
    return dict(P=np.concatenate(P).round(5).ravel().tolist(),U=np.concatenate(U).round(3).ravel().tolist(),F=np.array(F).ravel().tolist())
# ---- on the body: V the shared rest body, its shirt's surface
class Body:
    def __init__(b,s):
        Z=np.load(W+f'people_{s}.npz');b.V,b.H=Z['V'],Z['H'];V=b.V;z=np.load(W+f'cl_{s}_tee.npz');P=z['P'];F=z['F'];tor=Y.reg(1,19,18);low=tor[V[tor,2]<P[:,2].min()+.01];bf=Y.F
        N=np.zeros_like(P);k=np.cross(P[F[:,2]]-P[F[:,0]],P[F[:,3]]-P[F[:,1]])
        for i in range(4):np.add.at(N,F[:,i],k)
        nb=np.zeros_like(V);k=np.cross(V[bf[:,1]]-V[bf[:,0]],V[bf[:,2]]-V[bf[:,0]])
        for i in range(3):np.add.at(nb,bf[:,i],k)
        ar=b.J('upperarm_L')[0];kp=(np.abs(P[:,0])<ar+.01)&(P[:,2]<b.J('neck')[2]-.01);b.S=np.concatenate([P[kp],V[low]+nz(nb[low])*.014]);b.N=np.concatenate([nz(N)[kp],nz(nb[low])]);b.t=cKDTree(b.S);b.tor=tor;b.L=[(b.t,b.S,b.N)]
        for q in('shirts','tank','sweat'):      # (and the other tops: a strap lies over whichever stands out most)
            z=np.load(W+f'cl_{s}_{q}.npz');P,F=z['P'],z['F'];N=np.zeros_like(P);k=np.cross(P[F[:,2]]-P[F[:,0]],P[F[:,3]]-P[F[:,1]])
            for i in range(4):np.add.at(N,F[:,i],k)
            kp=(np.abs(P[:,0])<ar+.01)&(P[:,2]<b.J('neck')[2]-.01);b.L.append((cKDTree(P[kp]),P[kp],nz(N)[kp]))
        X=np.zeros((len(V),len(BN.NAMES)));np.add.at(X,(np.repeat(np.arange(len(V)),4),Y.WB.ravel()),Y.WW.ravel());X=X[:,1:];ok=np.array([n[:5] in('spine','pelvi','neck','clavi') for n in NB]);X=X*ok;X[:,NB.index('pelvis')]+=1e-4;b.W=X/X.sum(1,keepdims=True);b.tv=cKDTree(V[tor])
    def J(b,n):return b.H[BN.NAMES.index(n)]
    def on(b,Q,off,it=4):      # a path laid on the shirt
        C=Q.copy()
        for k in range(it):
            g=[]
            for T,S_,N_ in b.L:d,i=T.query(C,8);w=1/(d+.008)**2;w/=w.sum(1,keepdims=True);n=nz((N_[i]*w[...,None]).sum(1));p=(S_[i]*w[...,None]).sum(1);g.append((np.where(d[:,0]<.07,((C-p)*n).sum(1),9.),n))
            G=np.stack([x[0] for x in g]);q=G.argmin(0);n=np.stack([x[1] for x in g])[q,np.arange(len(C))];g0=G.min(0);C=C-n*np.where(g0<9,g0-off,0)[:,None]
            C=ND.gaussian_filter1d(C,1.6 if k<it-1 else .9,axis=0,mode='nearest')
        return C+n*.002,nz(ND.gaussian_filter1d(n,2.2,axis=0,mode='nearest'))
    def wt(b,P):d,i=b.tv.query(P,10);w=1/(d+.01);return (b.W[b.tor[i]]*w[...,None]).sum(1)/w.sum(1,keepdims=True)
    def rigid(b,n,**k):w=np.zeros(len(NB));[w.__setitem__(NB.index(q),v) for q,v in k.items()];return np.tile(w,(n,1))
def spline(A,n):from scipy.interpolate import PchipInterpolator as I;A=np.asarray(A,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))];return I(s/s[-1],A)(np.linspace(0,1,n))
def ribbon(m,C,N,w,th=.0028,tile=.10):      # webbing: its face, its edges
    T=nz(np.gradient(C,axis=0));S_=nz(np.cross(T,N));l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]/tile;l=np.abs((l%2)-1);a=np.array([-1,-1,1,1.])*w/2;o=np.array([0,1,1,0])*th;P=C[:,None]+S_[:,None]*a[None,:,None]+N[:,None]*o[None,:,None];m.grid(P,uv('strap',np.broadcast_to(l[:,None],(len(C),4)),np.broadcast_to(np.array([0.,.08,.92,1.]),(len(C),4))))
def box(m,c,sz,ex=4.,nz_=9,na=28,lean=0.,bulge=.25):      # a soft box: sz (wide, deep, high), c its middle; +y its outer side
    w,d,hh=np.array(sz)/2;ph=np.linspace(-1,1,nz_)*np.pi/2;t=np.arange(na)/na*2*np.pi-np.pi/2;S_=lambda v,e:np.sign(v)*np.abs(v)**(2/e);rz=S_(np.cos(ph),3.6);z=S_(np.sin(ph),3.2);P=np.stack([c[0]+w*rz[:,None]*S_(np.cos(t),ex)[None],c[1]+d*rz[:,None]**.7*S_(np.sin(t),ex-1)[None]*(1+bulge*(-z[:,None]*.5)*(np.sin(t)>0)),c[2]+hh*np.broadcast_to(z[:,None],(nz_,na))+lean*0],-1)
    tt=np.r_[t,t[0]+2*np.pi];u=.5+.5*np.sin((np.abs(((tt-np.pi/2+np.pi)%(2*np.pi))-np.pi)/np.pi-.5)*np.pi*.999)*0;a=np.abs(((tt-np.pi/2+np.pi)%(2*np.pi))-np.pi)/np.pi;sg=np.where(np.cos(tt)>=0,1,-1);u=.5+.5*np.clip(a*1.7,0,1)*sg;m.grid(P,uv('panel',np.broadcast_to(u,(nz_,na+1)),np.broadcast_to((1-z[:,None])/2,(nz_,na+1))),loop=True)
def backpack(b):
    m=Mesh();sh=b.J('upperarm_L');top=sh[2]+.015;hh=.43;k=(np.abs(b.S[:,0])<.11)&(b.S[:,2]<top)&(b.S[:,2]>top-hh);y0=np.percentile(b.S[k,1],93);d=.145;box(m,[0,y0+d/2+.002,top-hh/2],(.285,d,hh));n0=m.n
    box(m,[0,y0+d+.018,top-hh*.70],(.215,.055,hh*.42),nz_=6,na=20)
    n1=m.n;zt=top
    for sg in(1,-1):
        A=[[.075,y0+.012,zt-.05],[.085,y0-.03,zt+.02],[.096,b.J('neck')[1]-.02,zt+.05],[.095,-.11,zt-.03],[.100,-.14,zt-.13],[.130,-.10,zt-.235],[.160,-.01,zt-.285],[.130,y0-.01,zt-.33],[.115,y0+.015,zt-.35]];A=np.array(A);A[:,0]*=(sh[0]/.166)**.9;C,N=b.on(spline(A,34),.004);f=np.clip(np.minimum(np.arange(34),33-np.arange(34))/4,0,1)[:,None];C=C*f+spline(A,34)*(1-f);ribbon(m,C*[sg,1,1],N*[sg,1,1]*(1 if 1 else 1),.046,.007)
    o=m.out();n=len(o['P']);w=b.rigid(n,spine03=.62,spine02=.38);w[n1:]=b.wt(o['P'][n1:]);o['W']=w;return o
def crossbag(b):
    m=Mesh();s=b.J('upperarm_L');hp=b.J('thigh_L');zs=s[2]+.05;zb=hp[2]+.035;k=(b.S[:,0]>.05)&(np.abs(b.S[:,2]-zb)<.09);x0=np.percentile(b.S[k,0],96);d=.075
    o_=Mesh();box(o_,[0,0,0],(.235,d,.175),nz_=7,na=24);o=o_.out();P=o['P'];P=np.stack([x0+.012+d/2+P[:,1],-P[:,0]+.005,P[:,2]+zb],1);m.P.append(P);m.F.append(o['F']);m.U.append(o['U']);m.n+=len(P);n1=m.n
    A=np.array([[x0+.045,-.085,zb+.075],[x0-.01,-.125,zb+.14],[.05,-.20,zb+.25],[-.03,-.20,zs-.17],[-.085,-.14,zs-.05],[-.092,-.02,zs+.03],[-.085,.09,zs-.04],[-.03,.17,zs-.17],[.06,.17,zb+.25],[x0-.01,.125,zb+.14],[x0+.045,.09,zb+.075]]);X=spline(A,58);C,N=b.on(X,.003);f=np.clip(np.minimum(np.arange(58),57-np.arange(58))/5,0,1)[:,None];C=C*f+X*(1-f);ribbon(m,C,N,.030,.0026)
    o=m.out();n=len(o['P']);w=b.rigid(n,pelvis=.85,spine01=.15);w[n1:]=b.wt(o['P'][n1:]);t=np.linspace(0,1,58);f=np.repeat(np.clip(np.minimum(t,1-t)/.12,0,1),4)[:,None];w[n1:]=w[n1:]*f+w[:1]*(1-f);o['W']=w;return o
def watch(b):
    m=Mesh();H_=b.J('hand_L');E=b.J('lowerarm_L');ax=nz(E-H_);c=H_+ax*.022;V=b.V[Y.reg(12)] if (b.V[Y.reg(12)][:,0].mean()>0) else b.V[Y.reg(11)];q=(V-c)@ax;K=V[np.abs(q)<.014]-c;up=nz(np.array([.55,-.1,.8])-ax*(np.array([.55,-.1,.8])@ax));sd=np.cross(ax,up);t=np.arange(24)/24*2*np.pi;D=np.cos(t)[:,None]*up+np.sin(t)[:,None]*sd;K=K-ax*(K@ax)[:,None];c2=K.mean(0);r=((K-c2)@D.T).max(0)*.985;C=c+c2+D*(r+.0005)[:,None];w=.019*(.5+.5*np.clip(np.cos(t),0,1))+.007
    P=np.stack([C-ax*w[:,None]/2,C-ax*w[:,None]/2+D*.0028,C+ax*w[:,None]/2+D*.0028,C+ax*w[:,None]/2],1);P=np.concatenate([P,P[:1]]);l=np.linspace(0,1,25)[:,None];m.grid(P,uv('strap',np.broadcast_to(l,(25,4)),np.broadcast_to(np.array([0.,.08,.92,1.]),(25,4))))
    f=c+c2+up*(r[0]+.0025);rr=np.array([.0165,.0165,.0145,.0])[:,None,None];hh=np.array([0,.0075,.0085,.0085])[:,None,None];Q=f+(np.cos(t)[None,:,None]*ax+np.sin(t)[None,:,None]*sd)*rr+up*hh;tt=np.r_[t,2*np.pi];rr=rr[...,0]/.0165*.5;m.grid(Q,uv('watch',.5+rr*np.cos(tt)[None],.5+rr*np.sin(tt)[None]),loop=True)
    o=m.out();n=len(o['P']);o['W']=b.rigid(n,lowerarm_L=.75,hand_L=.25);return o
def belt(C,D):      # C (n,3) the middle of the waistband's outside, front first, going round; D outward there: a strap 34 mm high, a buckle in front
    m=Mesh();n=len(C);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.concatenate([C,C[:1]]),axis=0),axis=1))]/.16;l=np.abs((l%2)-1);z=np.array([-1,-1,-.86,.86,1,1])*.017;o=np.array([-.004,.0012,.003,.003,.0012,-.004]);P=C[:,None]+np.array([0,0,1.])*z[None,:,None]+D[:,None]*o[None,:,None];U=uv('belt',np.broadcast_to(l[:,None],(n+1,6)),np.broadcast_to(np.array([0,.02,.08,.92,.98,1.]),(n+1,6)));P2=np.concatenate([P,P[:1]]);i0=m.n;m.grid(P2,U)
    c=C[0]+D[0]*.0034;t=np.arange(20)/20*2*np.pi;q=lambda a,b,ex=6.:np.stack([a*np.sign(np.cos(t))*np.abs(np.cos(t))**(2/ex),0*t,b*np.sign(np.sin(t))*np.abs(np.sin(t))**(2/ex)],-1);R_=[c+q(.0225,.0215)+D[0]*y_ for y_ in(-.002,.0028)]+[c+q(.0175,.0165)+D[0]*y_ for y_ in(.0028,-.002)];m.grid(np.stack(R_+R_[:1]),np.broadcast_to(uv('buckle',np.array(.5),np.array(.5)),(5,21,2)),loop=True)
    m.tube(c+np.stack([np.linspace(-.019,.021,5),np.array([.002,.004,.0045,.004,.003])*D[0][1],np.zeros(5)],-1),.0017,'buckle',k=6);tb=m.n
    return dict(m.out(),ring=n)
def paint(S=1280):
    y,x=(np.mgrid[0:S,0:S]+.5)/S;h=np.zeros((S,S));a=np.full((S,S,3),.80);dye=np.ones((S,S));ro=np.full((S,S),.86);B=lambda d,w:np.exp(-(d/w)**2);g=np.random.default_rng(6);no=ND.gaussian_filter(g.standard_normal((S,S)),1.);no/=no.std()
    def reg(n,p=.008):q=R[n];k=(x>q[0]-p)&(x<q[2]+p)&(y>q[1]-p)&(y<q[3]+p);return k,(x-q[0])/(q[2]-q[0]),(y-q[1])/(q[3]-q[1])
    def stitch(k,d,w,al):nonlocal h,a;s=B(d,w)*(np.sin(al)>-.35)*k;h+=.0006*s;a*=(1+.10*s)[...,None]
    def seam(k,d,w):nonlocal h,a;s=B(d,w)*k;h-=.0011*s;a*=(1-.32*s)[...,None]
    k,u,v=reg('crown');q=np.abs((u*6)%1-.5)-.5;seam(k,q/6,.0022)
    for o in(-.010,.010):stitch(k,np.abs(((u*6+.5)%1)-.5)/6-abs(o),.0016,y*S*.9)
    stitch(k,v-.93,.006,x*S*.7);r=np.hypot((((u*6)%1)-.5)/6*2.1,(v-.45)*.55);h-=.002*(r<.010)*k;a*=(1-.45*(r<.007)*k)[...,None];k2=k&(v<.06);h+=.0015*k2
    k,u,v=reg('brim')
    for i in range(6):stitch(k,v-.16-i*.14,.010,x*S*.7)
    k,u,v=reg('panel');z=np.hypot((u-.5)/.40,(np.clip(.46-v,0,1))/.34)-1;z=np.where(v>.46,np.abs(u-.5)/.40-1,z);zk=k&(v<.66);t=B(z,.055);a=np.where((zk&(np.abs(z)<.045))[...,None],.16,a);dye=np.where(zk&(np.abs(z)<.045),0,dye);h+=np.where(zk&(np.abs(z)<.022),.0009*np.sign(np.sin((x*1.0+y*1.0)*S*.55)),0);stitch(zk,np.abs(z)-.085,.010,(x+y)*S*.7)
    seam(k,v-.70,.006);stitch(k,v-.72,.004,x*S*.7);lt=k&(np.abs(u-.5)<.06)&(np.abs(v-.57)<.022);a=np.where(lt[...,None],np.array([.34,.22,.13]),a);dye=np.where(lt,0,dye);h+=.0008*lt;h+=k*.0016*ND.gaussian_filter(no,9)*6;a*=(1-.10*k*np.clip(ND.gaussian_filter(no,14)*9,-1,1))[...,None]
    k,u,v=reg('strap');h+=k*.0005*np.sin(v*np.pi*26);stitch(k,np.abs(v-.5)-.36,.03,x*S*.8);a*=(1-.25*k*B(np.abs(v-.5)-.5,.10))[...,None]
    k,_,_=reg('plastic',.03);ro=np.where(k,.22,ro);k,_,_=reg('lens',.03);ro=np.where(k,.06,ro);a=np.where(k[...,None],np.array([.030,.032,.036]),a);dye=np.where(k,0,dye)
    k,u,v=reg('kip',.015);r=np.hypot(u-.5,v-.5)*2;t=np.arctan2(v-.5,u-.5);h+=k*.0009*np.sin(r*np.pi*34+t)*np.abs(np.sin(t*np.round(6+r*60)/1.));a=np.where((k&(np.abs(r-.90)<.045)&(np.sin(t*44)>-.2))[...,None],.60,a);a*=(1-.12*k*(np.sin(r*np.pi*34+t)<-.3))[...,None]
    k,u,v=reg('watch',.015);r=np.hypot(u-.5,v-.5)*2;t=np.arctan2(v-.5,u-.5);a=np.where(k[...,None],np.where(r>.80,.62,.90)[...,None],a);a=np.where((k&(r<.74)&(r>.60)&(np.cos(t*12)>.93))[...,None],.05,a);ha=lambda an,l,w:(np.abs((u-.5)*np.sin(an)-(v-.5)*np.cos(an))<w)&((u-.5)*np.cos(an)+(v-.5)*np.sin(an)>-.02)&((u-.5)*np.cos(an)+(v-.5)*np.sin(an)<l);a=np.where((k&(ha(-.5,.28,.012)|ha(2.4,.19,.016)))[...,None],.06,a);dye=np.where(k,0,dye);ro=np.where(k,.18,ro)
    k,u,v=reg('belt');ro=np.where(k,.52,ro);h+=k*.0007*np.clip(ND.gaussian_filter(no,1.6)*3,-1,1)*.35;stitch(k,np.abs(v-.5)-.36,.022,x*S*.9);a*=(1-.22*k*B(np.abs(v-.5)-.5,.10)-.10*k*np.clip(ND.gaussian_filter(no,9)*6,-1,1))[...,None]
    k,u,v=reg('buckle',.02);ro=np.where(k,.30,ro);a=np.where(k[...,None],np.array([.46,.44,.40]),a);dye=np.where(k,0,dye)
    h+=.00010*no*(ro>.5);h=ND.gaussian_filter(h,.8);gy,gx=np.gradient(h,.0011*.5);nx,ny=-gx*.7,gy*.7;m=np.maximum(np.hypot(nx,ny)/.9,1);srgb=lambda c:np.where(c<.0031308,c*12.92,1.055*np.clip(c,1e-9,1)**(1/2.4)-.055);sv=lambda a_,k:Image.fromarray((np.clip(a_,0,1)*255).astype(np.uint8)).save(W+f'tx/acc_{k}.png');sv(srgb(a),'d');sv(np.dstack([0*h+1,dye,0*h+.8]),'m');sv(np.dstack([nx/m*.5+.5,ny/m*.5+.5,ro]),'n')
if __name__=='__main__':
    paint()
    for s in 'MF':
        h=Head(s);b=Body(s);o={}
        for n,kd,fb,f in(('cap','hat','twill',cap),('kippa','hat','twill',kippa),('glasses','glasses','none',lambda h:glasses(h,0)),('shades','glasses','none',lambda h:glasses(h,1)),('headphones','glasses','none',headphones)):
            q=f(h);w=np.zeros((len(q['P']),len(NB)));w[:,NB.index('head')]=1;o[n]=dict(q,P0=q['P'],P=fit.carry(s,q['P'],b.V),W=w,kind=kd,fab=fb,head=True)
        for n,kd,fb,f in(('backpack','bag','twill',backpack),('crossbag','bag','leather',crossbag),('watch','watch','none',watch)):o[n]=dict(f(b),kind=kd,fab=fb)
        np.savez(W+f'acc_{s}.npz',a=np.array(o,dtype=object));print(s,{k:len(v['F']) for k,v in o.items()})
