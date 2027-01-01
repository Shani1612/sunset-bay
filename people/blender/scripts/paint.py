# the garments' pictures: folds of the cloth solver baked to normals, hems, seams, stitches, pockets, buttons, prints. One square per garment (numpy, scipy)
#   PW=work python3 paint.py M tee jeans ...   -> work/tx/M_tee_{d,m,n}.png
import os,sys,numpy as np
from PIL import Image
from scipy import ndimage as ND
W=os.environ['PW']+'/';nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
SZ=1024
def vn(P,F):
    n=np.zeros_like(P);k=np.cross(P[F[:,2]]-P[F[:,0]],P[F[:,3]]-P[F[:,1]])
    for i in range(4):np.add.at(n,F[:,i],k)
    return nz(n)
def raster(uv,A,n,S=SZ):    # uv (f,4,2), A list of (f,4,c): each quad sampled n x n
    t=(np.arange(n)+.5)/n;a,b=np.meshgrid(t,t);w=np.stack([(1-a)*(1-b),a*(1-b),a*b,(1-a)*b],-1).reshape(-1,4);out=[np.zeros((S*S,x.shape[2]),np.float32) for x in A];cnt=np.zeros(S*S,np.float32)
    C=max(1,400000//(n*n))
    for j in range(0,len(uv),C):
        p=np.einsum('kc,fcd->fkd',w,uv[j:j+C]);ix=np.clip((p*S).astype(int),0,S-1);id_=(ix[...,1]*S+ix[...,0]).ravel();cnt+=np.bincount(id_,minlength=S*S)
        for o,x in zip(out,A):
            v=np.einsum('kc,fcd->fkd',w,x[j:j+C]).reshape(-1,x.shape[2])
            for c in range(x.shape[2]):o[:,c]+=np.bincount(id_,v[:,c],minlength=S*S)
    ok=cnt>0;out=[(o/np.maximum(cnt,1)[:,None]).reshape(S,S,-1) for o in out];return out,ok.reshape(S,S)
def line(uv0,uv1,S=SZ):    # edges drawn
    m=np.zeros((S,S),bool);t=np.linspace(0,1,80)[:,None,None];p=np.clip(((uv0*(1-t)+uv1*t)*S).astype(int),0,S-1).reshape(-1,2);m[p[:,1],p[:,0]]=True;return m
def noise(S,f,seed):
    g=np.random.default_rng(seed).standard_normal((S,S));x=ND.gaussian_filter(g,f,mode='wrap');return x/x.std()
def garment(s,n,pr=None):
    z=np.load(W+f'cl_{s}_{n}.npz');F,uv=z['F'],z['uv'].reshape(-1,4,2).copy();fP,sP,fF=z['fP'],z['sP'],z['fF'];fuv=z['fuv'].reshape(-1,4,2).copy();uv[...,1]=1-uv[...,1];fuv[...,1]=1-fuv[...,1];P=z['P'];H=z['H'];fab=str(z['fab']);kind=str(z['kind']);S=SZ;nc=len(P)
    # coarse frames
    N=vn(P,F);e1=P[F[:,1]]-P[F[:,0]]+P[F[:,2]]-P[F[:,3]];e2=P[F[:,3]]-P[F[:,0]]+P[F[:,2]]-P[F[:,1]];u1=uv[:,1]-uv[:,0]+uv[:,2]-uv[:,3];u2=uv[:,3]-uv[:,0]+uv[:,2]-uv[:,1];dt=u1[:,0]*u2[:,1]-u2[:,0]*u1[:,1];dt=np.where(np.abs(dt)<1e-12,1e-12,dt)[:,None]
    Su=(e1*u2[:,1:2]-e2*u1[:,1:2])/dt;Tv=(e2*u1[:,0:1]-e1*u2[:,0:1])/dt;mpp=np.median(np.linalg.norm(Su,axis=1))/S      # metres a pixel
    (Nc,X,Sm,Tm),ok=raster(uv,[N[F],P[F],np.repeat(Su[:,None],4,1),np.repeat(Tv[:,None],4,1)],40);Nf=vn(sP,fF)
    # how deep a fold is (two scales), on the fine mesh
    E=np.unique(np.sort(np.concatenate([fF[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0);dg=np.maximum(np.bincount(E.ravel(),minlength=len(sP)),1)[:,None]
    def sm(Q,k):
        for _ in range(k):A=np.zeros_like(Q);np.add.at(A,E[:,0],Q[E[:,1]]);np.add.at(A,E[:,1],Q[E[:,0]]);Q=Q*.5+.5*A/dg
        return Q
    q1=sm(sP.copy(),6);q2=sm(q1.copy(),30);dp=((sP-q1)*Nf).sum(1)*260+((sP-q2)*Nf).sum(1)*60;(nf,dpi),okf=raster(fuv,[Nf[fF],dp[fF][...,None]],14)
    ix=ND.distance_transform_edt(~(ok&okf),return_indices=True)[1];fill=lambda a:a[ix[0],ix[1]]
    Nc,X,Sm,Tm,nf,dpi=map(fill,(Nc,X,Sm,Tm,nf,dpi));Nc=nz(Nc);Sn=nz(Sm-Nc*(Sm*Nc).sum(-1,keepdims=True));Tn=nz(Tm-Nc*(Tm*Nc).sum(-1,keepdims=True));nf=nz(nf);dpi=dpi[...,0];tx=(nf*Sn).sum(-1);ty=(nf*Tn).sum(-1);tx,ty=(ND.gaussian_filter(a,1.2) for a in(tx,ty))
    # the edges of the cloth and the seams between its pieces, in metres
    eid=np.sort(np.concatenate([F[:,[i,(i+1)%4]] for i in range(4)]),1);key=eid[:,0]*100000+eid[:,1];U0=np.concatenate([uv[:,i] for i in range(4)]);U1=np.concatenate([uv[:,(i+1)%4] for i in range(4)]);B=np.sort(z['B'],1);isb=np.isin(key,B[:,0]*100000+B[:,1]);o=np.argsort(key,kind='stable');ks=key[o];sd=np.zeros(len(key),bool)
    same=np.where(ks[1:]==ks[:-1])[0]
    for a,b in zip(o[same],o[same+1]):
        if np.abs(np.sort(np.stack([U0[a],U1[a]]),0)-np.sort(np.stack([U0[b],U1[b]]),0)).max()>1e-4:sd[a]=sd[b]=True
    em=np.concatenate([P[F[:,i]]+P[F[:,(i+1)%4]] for i in range(4)])/2;D=lambda m:ND.distance_transform_edt(~line(U0[m],U1[m]))*mpp if m.any() else np.full((S,S),9.)
    J=lambda b:H[__import__('body').I(b)];zt=P[:,2].max();up=em[:,2]>J('thigh_L')[2]+.28;nd=np.linalg.norm(em-J('neck'),axis=1)
    dn=D(isb&up&(nd<.19)) if kind!='bottom' else D(isb&(em[:,2]>J('thigh_L')[2]))
    cut_=np.zeros(len(key),bool)
    if ((z['part']>=100)&(z['part']<900)).any() and kind!='bottom':      # (a sleeve's piece meets the body's: no seam there; the sleeve is set in at the shoulder's own line)
        sv_=(z['part']>=100)&(z['part']<900);nq=len(F)
        for a,b in zip(o[same],o[same+1]):
            if sv_[a%nq]!=sv_[b%nq]:cut_[a]=cut_[b]=True
    dh=D(isb&~(up&(nd<.19)) if kind!='bottom' else isb&(em[:,2]<=J('thigh_L')[2]));ds=D(sd&~cut_);x,y,zz=X[...,0],X[...,1],X[...,2]
    if cut_.any():su=J('upperarm_L');ah=np.abs((np.abs(x)-su[0]-.012)+.10*(zz-su[2]));ds=np.minimum(ds,np.where(zz>su[2]-.17,ah,9.))
    yy,xx=np.mgrid[0:S,0:S]*mpp;h=np.zeros((S,S));alb=np.ones((S,S,3));dye=np.ones((S,S));ro=np.full((S,S),dict(jersey=.86,denim=.84,poplin=.78,twill=.80,fleece=.93,viscose=.66,linen=.88,lycra=.55)[fab])
    bump=lambda d,w:np.exp(-(d/w)**2);step=lambda d,a,w=.0006:1/(1+np.exp(-(d-a)/w))
    dash=lambda u,p=.0032:(np.sin(u/p*2*np.pi)>-.45).astype(float);ang=(xx+yy)*.7071;st=np.zeros((S,S))      # (stitches)
    def stitch(d,at,c=None,w=.0007,only=None):
        nonlocal h,alb,dye,st
        m=bump(d-at,w)*dash(np.where(np.abs(ND.sobel(d,0))>np.abs(ND.sobel(d,1)),xx,yy))*(only if only is not None else 1);h-=.00035*bump(d-at,w*2.2)*(only if only is not None else 1);h+=.0005*m
        if c is not None:k=np.clip(m*1.2,0,1)[...,None];alb=alb*(1-k)+np.array(c)*k;dye=dye*(1-k[...,0])
    fr=(Nc[...,1]<.1)&(y<J('neck')[1]+.02) if kind!='bottom' else Nc[...,1]<0
    th=dict(jersey=.018,denim=.016,poplin=.007,twill=.022,fleece=.050,viscose=.010,linen=.014,lycra=.016)[fab]
    h+=.0010*(1-step(dh,th));gold=(.62,.36,.12)
    if fab=='denim':stitch(dh,th-.002,gold);stitch(ds,.004,gold);stitch(ds,.0095,gold)
    elif fab=='fleece':rb=(np.sin((xx if s else xx)/.0042*2*np.pi)*.00045)*(1-step(dh,th));h+=rb
    else:
        stitch(dh,th-.001)
        if fab=='jersey':stitch(dh,th-.005)
    h-=.0012*bump(ds,.0016);h+=.0004*bump(ds-.004,.003)
    pk=noise(S,5,3);h+=.00035*pk*(bump(ds,.014)+bump(dh-th,.010))      # (the cloth puckers along a seam)
    top=zz.max()
    if kind=='bottom' and fab!='lycra':
        w=.040;wb=1-step(dn,w);h+=.0014*wb;C=gold if fab=='denim' else None;ela=n in('trunks',) or fab in('viscose','linen')
        if ela:h+=.0011*np.sin(x*700+np.where(Nc[...,0]**2>.5,y*700,0))*wb*.8
        else:
            stitch(dn,w-.002,C);stitch(dn,.003,C)
            fy=bump(np.abs(x-.040*np.clip((zz-(top-.20))/.05,0,1)**.5),.0009)*(Nc[...,1]<0)*(zz<top-w)*(zz>top-.20)
            d=np.where((Nc[...,1]<-.2)&(zz<top-w)&(zz>top-.205),np.abs(x-.040*np.sqrt(np.clip((zz-(top-.205))/.045,0,1))),9);stitch(d,0,C)
            d=np.where((Nc[...,1]<-.2)&(zz<top-w)&(zz>top-.20),np.abs(x),9);h-=.0012*bump(d,.0018)
            # the pockets: slanted in front, patches behind
            hw=np.abs(x[ok&(np.abs(zz-top+.06)<.02)]).max()
            pc=np.abs(x)-(hw*.56+.055*np.clip((top-w-zz)/.13,0,1)**(2. if fab=='denim' else 1));d=np.where((Nc[...,1]<.35)&(zz<top-w)&(zz>top-.175),np.abs(pc),9);h-=.0016*bump(d,.0022);h+=.0009*np.where(d<8,step(-pc,0),0)*np.where(zz>top-.175,1,0)*0;stitch(d,.006,C);alb*=(1-.35*bump(d,.0016))[...,None]
            bx=np.maximum(np.abs(np.abs(x)-.083)-.066,np.maximum(zz-(top-.085),(top-.235-.02*(1-np.abs(np.abs(x)-.083)/.066))-zz));bk=(Nc[...,1]>.25);d=np.where(bk,np.abs(bx),9)
            h+=.0011*np.where(bk,step(-bx,0),0);stitch(d+np.where(bx>0,9,0),.004,C);stitch(d+np.where(bx>0,9,0),.0095,C)
            r=np.hypot(x,zz-(top-.020));b=(Nc[...,1]<-.2)*(r<.0085);h+=.0035*b*np.sqrt(np.clip(1-(r/.0085)**2,0,1));k=(b*1.)[...,None];alb=alb*(1-k)+np.array((.46,.34,.20) if fab=='denim' else (.75,.72,.66))*k;dye*=1-b;ro=ro*(1-b)+.35*b
    if fab=='denim':
        # worn pale on the thighs, the seat and the folds' ridges
        kz=J('calf_L')[2];tz=J('thigh_L')[2];w=np.exp(-((zz-(tz-.16))/.16)**2)*.55+np.exp(-((zz-kz)/.10)**2)*.35;w*=np.clip(-Nc[...,1]*1.3,0,1)+np.clip(Nc[...,1],0,1)*np.exp(-((zz-tz-.02)/.09)**2)*.7;w=np.clip(w+.10*noise(S,26,5)*w*2+np.clip(dpi,0,1)*.25+.5*bump(ds,.003)*.5+.35*bump(dh,.004),0,1);alb=alb*.60*(1+.95*w[...,None]*np.array((1,.93,.82))*dye[...,None]);tw=noise(S,(6,.7),7);alb*=(1+.05*tw*dye)[...,None]
    if kind!='bottom' and z['part'].max()<900 and fab in('jersey',):    # the neck's rib
        w=.017;rb=1-step(dn,w);a=np.arctan2(x-J('neck')[0],-(y-J('neck')[1]));h+=.0013*rb+rb*.0005*np.sin(a*150);stitch(dn,w+.002)
    if fab=='viscose' and kind=='dress' or n=='crop':stitch(dn,.007);h+=.0006*(1-step(dn,.008))
    if n=='sweat':w=.022;rb=1-step(dn,w);a=np.arctan2(x,-(y-J('neck')[1]));h+=rb*(.0015+.0007*np.sin(a*110));stitch(dn,w+.002)
    if n in('shirt','shirts'):
        zv=J('neck')[2]-.085;pl=fr&(zz<zv+.03);d=np.where(pl,np.abs(x),9);h+=.0011*(1-step(d,.017));stitch(d,.013)
        h-=.0015*np.where(pl,bump(x-.017,.0012),0)
        for i in range(8):
            r=np.hypot(x,zz-(zv-.02-.088*i));b=pl*(r<.0056);h+=.0022*b*np.sqrt(np.clip(1-(r/.0056)**2,0,1))-.0012*b*(np.hypot(np.abs(x)-.0012,np.abs(zz-(zv-.02-.088*i))-.0012)<.0007);k=(b*.9)[...,None];alb=alb*(1-k)+np.array((.86,.84,.78))*k;dye*=1-b*.85;ro=ro*(1-b)+.3*b;alb*=(1-.35*bump(np.where(pl,r,9)-.0066,.0012))[...,None]
        cx=(.085 if s=='M' else .07);zc=J('spine03')[2]-.01;bx=np.maximum(np.abs(x-cx)-.052,np.maximum(zz-(zc+.06),zc-.065-zz+.12*np.abs(x-cx)*0));d=np.where(fr,np.abs(bx),9);h+=.0008*np.where(fr,step(-bx,0),0)*(s=='M');stitch(d+np.where(bx>0,9,0),.003,only=1. if s=='M' else 0.)
    if n=='jacket':
        fw_=J('hand_L')-J('lowerarm_L');ta=((np.dstack([np.abs(x),y,zz])-J('lowerarm_L'))@fw_)/(fw_@fw_);onarm=np.abs(x)>J('upperarm_L')[0]+.05;za=P[np.abs(P[:,0])<.1][:,2].min();rb=np.where(onarm,ta>.86,zz<za+.055)*1.;rb=ND.gaussian_filter(rb,1.);tt_=np.where(onarm,np.arctan2(y-J('lowerarm_L')[1]-fw_[1]*ta,np.abs(x)-J('lowerarm_L')[0]-fw_[0]*ta)*.042,np.arctan2(x,-(y-J('pelvis')[1]))*.17);h+=rb*(.0011*np.sin(tt_/.0046*2*np.pi)-.0008);alb*=(1-.16*rb)[...,None];ro=ro*(1-rb)+.93*rb
        pl=fr;d=np.where(pl,np.abs(x),9);h+=.0016*(1-step(d,.020));stitch(d,.020);m=(d<.0045)*1.;tk=(np.sin(zz/.0028*2*np.pi)*np.sign(x)>0)*m;h+=.0016*tk-.001*m;k=m[...,None];alb=alb*(1-k)+(.16+.5*tk[...,None])*np.array((1.,.95,.85))*k;dye*=1-m;ro=ro*(1-m)+.35*m
        pc=(np.abs(x)-.105)*.94-(zz-(J('thigh_L')[2]+.07))*.34;d=np.where(pl&(np.abs(zz-J('thigh_L')[2]-.07)<.075),np.abs(pc),9);h-=.002*bump(d,.002);stitch(d,.008);alb*=(1-.45*bump(d,.0018))[...,None];stitch(ds,.005)
    # prints, drawn on the body's own measure so that they run across the seams
    if pr=='stripes':k=(((zz+.01*0)/.034)%1<.42)*1.*(dn>.018);k=ND.gaussian_filter(k,.8)[...,None];alb=alb*(1-k)+np.array((.055,.07,.13))*k;dye*=1-k[...,0]
    if pr=='floral':
        g=np.random.default_rng(11);
        for c,nn,r0 in(((.62,.16,.12),90,.016),((.80,.62,.25),110,.011),((.12,.27,.16),150,.012),((.78,.74,.66),90,.010)):
            for j in range(nn*2):
                i=g.integers(0,S,2)
                if not ok[i[0],i[1]]:continue
                r=int(r0*1.6/mpp)+2;a0,b0=max(0,i[0]-r),max(0,i[1]-r);sl=np.s_[a0:i[0]+r,b0:i[1]+r];dx,dy=(xx[sl]-i[1]*mpp),(yy[sl]-i[0]*mpp);a=np.arctan2(dy,dx)+g.random()*6;rr=np.hypot(dx,dy);p=r0*(.55+.45*np.abs(np.cos(a*2.5))) if c[1]<.2 or c[2]<.3 and c[0]>.5 else r0*(.28+.72*np.abs(np.cos(a))**3)
                k=np.clip((p-rr)/mpp+.5,0,1)[...,None]*.94;alb[sl]=alb[sl]*(1-k)+np.array(c)*(.85+.3*rr[...,None]/r0)*k;dye[sl]*=1-k[...,0]
    if pr=='check':
        a=np.where(np.abs(Nc[...,0])>.75,y,x);k=((a/.030)%1<.5)*.5+((zz/.030)%1<.5)*.5;k=ND.gaussian_filter(k,.7)[...,None];alb=alb*(1-k*.80)+np.array((.82,.80,.76))*k*.80;dye*=1-k[...,0]*.80
    # all of it to pictures
    h=ND.gaussian_filter(h,.7);gy,gx=np.gradient(h,mpp);nx=tx-gx*.95;ny=-ty+gy*.95
    sh=np.clip(1+np.clip(dpi,-1.2,.8)*.30,.55,1.16)*(1-.30*bump(ds,.0016))*(1-.12*bump(dh-th,.0015));c=alb*sh[...,None]*.80
    srgb=lambda a:np.where(a<.0031308,a*12.92,1.055*np.clip(a,1e-9,1)**(1/2.4)-.055);ix=ND.distance_transform_edt(~ok,return_indices=True)[1];g=lambda a:a[ix[0],ix[1]]
    sv=lambda a,k:Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(W+f'tx/{s}_{n}{"_"+pr if pr else ""}_{k}.png')
    sv(g(srgb(np.clip(c,0,1))),'d');sv(g(np.dstack([np.ones((S,S)),dye,np.clip(sh/1.2,0,1)])),'m');m=np.maximum(np.hypot(nx,ny)/.93,1);sv(g(np.dstack([nx/m*.5+.5,ny/m*.5+.5,ro])),'n');print(s,n,pr or '','mm/px',round(mpp*1000,2),flush=True)
if __name__=='__main__':
    os.makedirs(W+'tx',exist_ok=True);s=sys.argv[1]
    for a in sys.argv[2:]:garment(s,*a.split(':'))
