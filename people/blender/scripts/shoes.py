# footwear built round the real foot of each body: trainers, leather shoes, sandals, flip-flops, with their pictures (numpy, scipy)
#   PW=work python3 shoes.py     -> work/cl_{M,F}_{sneakers,leather,sandals,flips}.npz, work/tx/..
import os,numpy as np
from PIL import Image
from scipy import ndimage as ND
from scipy.spatial import cKDTree,ConvexHull
import body as Y
W=os.environ['PW']+'/';nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12);I=Y.I;S=1024
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
class Mesh:
    def __init__(m):m.P=[];m.F=[];m.U=[]
    def grid(m,P,uv,mask=None,flip=False):    # P (a,b,3), uv (a,b,2); mask of the faces kept
        a,b=P.shape[:2];o=len(m.P);m.P+=list(P.reshape(-1,3));U=uv.reshape(-1,2)
        for i in range(a-1):
            for j in range(b-1):
                if mask is not None and not mask[i,j]:continue
                q=[i*b+j,(i+1)*b+j,(i+1)*b+j+1,i*b+j+1];q=q[::-1] if flip else q;m.F.append([o+k for k in q]);m.U.append([U[k] for k in q])
class Foot:
    def __init__(f,V,H,S_):
        p=V[(V[:,2]<.17)&((V[:,0]>0)==(S_=='L'))];lo=p[p[:,2]<.05];c=lo[:,:2].mean(0);_,_,vt=np.linalg.svd(lo[:,:2]-c);d=vt[0];d=d if d[1]<0 else -d;n=np.array([-d[1],d[0]]);n=n if n[0]*(1 if S_=='L' else -1)>0 else -n      # (d to the toes, n outwards)
        t=(lo[:,:2]-c)@d;f.o=c+d*t.min();f.d,f.n=d,n;f.L=np.ptp(t);f.q=np.stack([(p[:,:2]-f.o)@d,(p[:,:2]-f.o)@n,p[:,2]],1);f.T=cKDTree(f.q[:,:2]);f.S=S_
    def world(f,Q):return np.concatenate([f.o+Q[...,0:1]*f.d+Q[...,1:2]*f.n,Q[...,2:3]],-1)
    def rad(f,us,th,ease):    # the slices' hulls seen from inside: how far the skin is at every angle
        R=np.zeros((len(us),len(th)));f.c=[];D=np.stack([np.cos(th),np.sin(th)],1)
        for i,u in enumerate(us):
            m=np.abs(f.q[:,0]-np.clip(u,.012,f.L-.016))<.011;s=f.q[m][:,1:];c=np.array([(s[:,0][s[:,1]<.05].min()+s[:,0][s[:,1]<.05].max())/2,.022]);f.c.append(c);h=ConvexHull(s).equations;b=-(h[:,:2]@c+h[:,2]);k=h[:,:2]@D.T;R[i]=np.where(k>1e-6,b[:,None]/np.maximum(k,1e-6),9).min(0)+ease
        f.c=ND.gaussian_filter1d(np.array(f.c),1.5,axis=0,mode='nearest');return ND.gaussian_filter(R,(1.3,1.0),mode='nearest')
def outline(f,grow,n=44):    # the sole's edge: the foot's print, filled and rounded
    p=f.q[f.q[:,2]<.045][:,:2];c=np.array([f.L*.5,0]);a=np.linspace(0,2*np.pi,n,endpoint=False);D=np.stack([np.cos(a),np.sin(a)],1);r=((p-c)@D.T).max(0);h=ConvexHull(p).equations;b=-(h[:,:2]@c+h[:,2]);k=h[:,:2]@D.T;r=np.where(k>1e-6,b[:,None]/np.maximum(k,1e-6),9).min(0);r=ND.gaussian_filter1d(r,1.,mode='wrap')+grow;return c+D*r[:,None],a
def sole(m,f,grow,z0,z1,flare=.0,heel=0.,uv=(.62,.74)):
    O,a=outline(f,grow);n=len(O);O=np.vstack([O,O[:1]]);c=np.array([f.L*.5,0]);rows=[]
    spring=lambda u:.010*ss(.74*f.L,1.03*f.L,u)
    for z,k in((z1,.985),(z1-.002,1.),(z0+.005,1.+flare),(z0,.985+flare)):
        q=c+(O-c)*k;rows.append(np.concatenate([q,(z+(spring(q[:,0]) if z<z1-.004 or True else 0))[:,None]],1))
    R=np.stack(rows);u=np.linspace(0,1,n+1);U=np.stack([np.tile(u,(4,1)),np.tile(np.linspace(uv[0],uv[1],4)[:,None],(1,n+1))],-1);m.grid(f.world(R),U,flip=f.S=='R')
    if heel:      # (a heel's notch is drawn by shade only)
        pass
    for z,fl,vv in((z1,f.S=='L',0),(z0,f.S=='R',1)):      # (the two faces)
        ring=[c+(O-c)*k*(.985 if 1 else 1) for k in(1,.5,.02)];G=np.stack([np.concatenate([q,(z+spring(q[:,0]))[:,None]],1) for q in ring]);U=np.stack([(G[...,0]/f.L*.44+.03+.5*vv),.765+.11+G[...,1]/f.L*.44],-1);m.grid(f.world(G),U,flip=fl)
def upper(m,f,lowcut,ease,tongue=True,N=26,M=9):
    L=f.L;us=np.concatenate([[-.004,.001],np.linspace(.008,L-.014,N-5),[L-.006,L-.001,L+.0038]]);th=np.linspace(-.35,np.pi+.35,61);R=f.rad(us,th,ease);end=np.sqrt(np.clip(1-np.clip((us-(L-.030))/.0345,0,1)**2,.0,1));hl=np.sqrt(np.clip(1-np.clip((.022-us)/.0275,0,1)**2,0,1));k=end*hl
    hc=np.interp(us/L,[-.02,.03,.16,.30,.44],np.array([.082,.080,.058,.060,.085])*lowcut);O_,_=outline(f,.0035,180);op=us/L<.44;P=np.zeros((len(us),2*M+1,3));gap=np.zeros(len(us),bool)
    for i,u in enumerate(us):
        x=R[i]*np.cos(th)*k[i]+f.c[i,0];z=.022+R[i]*np.sin(th)*(.30+.70*k[i]);lo_=[O_[np.abs(O_[:,0]-np.clip(u,O_[:,0].min()+.0012,O_[:,0].max()-.0012))<.0045][:,1]];lo_=(lo_[0].min(),lo_[0].max()) if len(lo_[0]) else (x.min(),x.max());b_=z<.03;k_=ss(.10,.0,np.maximum(z,0))*.9+.1;x=x*(1-k_)+k_*(lo_[0]+(x-x[b_].min())/max(x[b_].max()-x[b_].min(),1e-6)*(lo_[1]-lo_[0]));z=np.maximum(z,-.001);z=np.where((th<.05)|(th>np.pi-.05),-.003,z);z=z*min(1,k[i]*3.);z=np.where(u>L*.75,np.minimum(z,.055),z)
        for side in(0,1):
            j=np.arange(30,-1,-1) if side==0 else np.arange(30,61);j=j[::-1];xx,zz=x[j],z[j]      # (from the sole up to the top)
            if op[i]:
                c=np.argmax(zz>=hc[i]) or len(zz)-1;f_=np.clip((hc[i]-zz[c-1])/max(zz[c]-zz[c-1],1e-6),0,1);xx=np.append(xx[:c],xx[c-1]+(xx[c]-xx[c-1])*f_);zz=np.append(zz[:c],min(hc[i],zz[c]))
            d=np.concatenate([[0],np.cumsum(np.hypot(np.diff(xx),np.diff(zz)))]);t=np.linspace(0,d[-1],M+1);a,b=np.interp(t,d,xx),np.interp(t,d,zz)
            for q in range(M+1):
                col=q if side==0 else 2*M-q
                if side==1 and q==M and not op[i]:continue
                if side==1 and q==M:continue
                P[i,col]=(u,a[q],b[q])
        if op[i]:P[i,M]=P[i,M]
    jj=np.linspace(0,1,2*M+1);U=np.stack([np.tile((us/L*.94+.03)[:,None],(1,2*M+1)),np.tile(jj*.56+.02,(len(us),1))],-1);mask=np.ones((len(us)-1,2*M),bool)
    for i in range(len(us)-1):
        if op[i]:mask[i,M:M+1]=False      # (open at the top: the last column on the inner side is its own edge)
    m.grid(f.world(P),U,mask,flip=f.S=='L')
    if tongue:
        zt=lambda u,v:(lambda d,i:np.max(f.q[i,2],-1))(*f.T.query(np.stack([u,v],-1),6));u=np.linspace(.47*L,.315*L,6);v=np.linspace(-.019,.019,5);A,B=np.meshgrid(u,v,indexing='ij');c=np.interp(A,us,f.c[:,0]);s=np.linspace(0,1,6)[:,None];Z=np.interp(A,[.30*L,.36*L,.42*L,.47*L],[.112,.098,.086,.074])*(.9+.1*lowcut)+.004-(B/.019)**2*.006;m.grid(f.world(np.stack([A,c+B,Z],-1)),np.stack([.86+B*2.2,.80+.08*s+0*B],-1),flip=f.S=='R')
        ei=np.where(op)[0][-1]
        for n,uu in enumerate(np.linspace(.40*L,.56*L,5)):      # (laces)
            b=np.linspace(-.021,.021,7);c=np.interp(uu,us,f.c[:,0]);z=np.interp(uu,[.36*L,.42*L,.47*L,.56*L,.62*L],[.100,.090,.081,.071,.064])*(.93+.07*lowcut)+.0075-(b/.021)**2*.010;q=np.stack([np.stack([uu+w+b*.10*(-1)**n,c+b,z+h],-1) for w,h in((-.0028,-.0012),(0,.0008),(.0028,-.0012))]);m.grid(f.world(q),np.stack([np.tile(np.linspace(.62,.72,7),(3,1)),np.tile(np.linspace(.90,.915,3)[:,None],(1,7))],-1),flip=f.S=='L')
def strap(m,f,path,w,lift=.0022,n=14):    # a ribbon over the foot along a path of (u, v): it lies on the skin
    path=np.array(path,float);d=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(path,axis=0).T))]);t=np.linspace(0,d[-1],n);p=np.stack([np.interp(t,d,path[:,0]),np.interp(t,d,path[:,1])],1);p=ND.gaussian_filter1d(p,.8,axis=0,mode='nearest');g=nz(np.gradient(p,axis=0));s=np.stack([-g[:,1],g[:,0]],1);rows=[]
    for k in(-1,-.5,0,.5,1):
        q=p+s*k*w/2;dd,ii=f.T.query(q,8);z=np.where(dd<.014,f.q[ii,2],0).max(1);rows.append(np.concatenate([q,z[:,None]],1))
    R=np.stack(rows);R[...,2]=ND.gaussian_filter(R[...,2],(1.2,.9),mode='nearest')+lift-.0012*np.abs(np.array([-1,-.5,0,.5,1]))[:,None]
    for e in(0,-1):R[:,e,2]=np.minimum(R[:,e,2],.002)
    m.grid(f.world(R),np.stack([np.tile(np.linspace(.03,.50,n),(5,1)),np.tile(np.linspace(.02,.10,5)[:,None],(1,n))],-1),flip=f.S=='L')
def band(m,f,u0,u1,lift=.003):    # a wide strap all over the foot
    us=np.linspace(u0,u1,4)*f.L;th=np.linspace(-.25,np.pi+.25,17);R=f.rad(np.linspace(0,f.L,30),th,lift);P=np.zeros((4,17,3))
    for i,u in enumerate(us):r=np.array([np.interp(u,np.linspace(0,f.L,30),R[:,j]) for j in range(17)]);c=np.interp(u,np.linspace(0,f.L,30),f.c[:,0]);P[i]=np.stack([np.full(17,u),c+r*np.cos(th),np.maximum(.022+r*np.sin(th),-.002)],1)
    m.grid(f.world(P),np.stack([np.tile(np.linspace(.03,.50,17),(4,1)),np.tile(np.linspace(.02,.10,4)[:,None],(1,17))],-1),flip=f.S=='R')
def build(s,n):
    V,H=Y.make(s);m=Mesh();hid=np.zeros(len(V),bool);side=[]
    for S_ in 'LR':
        f=Foot(V,H,S_);i0=len(m.P)
        if n=='sneakers':sole(m,f,.0055,-.019,.007,.012);upper(m,f,1.,.0045)
        if n=='leather':sole(m,f,.0035,-.012,.002,.01);upper(m,f,.90,.0035)
        if n=='sandals':sole(m,f,.006,-.020,.0005,.0);band(m,f,.61,.75);band(m,f,.44,.56)
        if n=='flips':
            sole(m,f,.006,-.020,.0005,.0);b=f.q[(f.q[:,0]>f.L*.80)&(f.q[:,2]<.03)];g=(-.25*np.ptp(b[:,1])+b[:,1].mean())
            for e in(-1,1):strap(m,f,[(.83*f.L,g),(.74*f.L,g+e*.008),(.60*f.L,e*.034),(.44*f.L,e*.046)],.013)
        side+=[S_]*(len(m.P)-i0)
    P=np.array(m.P);F=np.array(m.F);uv=np.array(m.U);side=np.array(side);B=np.zeros((len(P),4),int);Wt=np.zeros((len(P),4));src=np.zeros(len(P),int)
    for S_ in 'LR':
        k=side==S_;f=Foot(V,H,S_);a=(H[I('toes_'+S_)][:2]-f.o)@f.d;u=(P[k][:,:2]-f.o)@f.d;t=ss(a-.022,a+.022,u);c=ss(.055,.10,P[k][:,2])*.35*(n in('sneakers','leather'));B[k]=[I('foot_'+S_),I('toes_'+S_),I('calf_'+S_),0];Wt[k]=np.stack([(1-t)*(1-c),t*(1-c),c,0*c],1);r=np.where((V[:,2]<.17)&((V[:,0]>0)==(S_=='L')))[0];src[k]=r[cKDTree(V[r]).query(P[k])[1]]
        if n in('sneakers','leather'):hid[r[V[r,2]<.048]]=True
    np.savez_compressed(W+f'cl_{s}_{n}.npz',P=P,F=F,uv=np.stack([uv[...,0],1-uv[...,1]],-1).reshape(-1,2),b=B,w=Wt,src=src,hide=hid,hemz=0,kind='shoes',fab='leather',lift=-P[:,2].min(),part=np.zeros(len(F)),bd=np.zeros(0,int),V=V,H=H);print(s,n,len(P),len(F),'lift',round(-P[:,2].min(),4))
def paint(n):
    y,x=np.mgrid[0:S,0:S]/S;h=np.zeros((S,S));a=np.ones((S,S,3))*.80;dye=np.ones((S,S));ro=np.full((S,S),.62 if n!='leather' else .36);B=lambda d,w:np.exp(-(d/w)**2);rng=np.random.default_rng(4);no=ND.gaussian_filter(rng.standard_normal((S,S)),1.1);no/=no.std()
    st=lambda d,o,c=None:None
    so=(y>.61)&(y<.755);ft=(y>.765);col=np.array((.82,.81,.77) if n=='sneakers' else (.035,.028,.024) if n=='leather' else (.34,.24,.15) if n=='sandals' else (.10,.10,.11));a=np.where((so|ft)[...,None],col,a);dye[so|ft]=0
    if n=='flips':dye[so|ft]=.0;a=np.where(ft[...,None],np.array((.16,.16,.18)),a)
    h+=np.where(so,.0009*np.sin((y-.62)/.12*np.pi*2*(4 if n=='sneakers' else 7)),0)*.5;ro[so|ft]=.75
    a=np.where((so&(y<.66))[...,None]&(n=='sneakers'),a*.93,a)
    if n in('sneakers','leather'):
        v=np.abs(y-.30)/.28;u=x      # (v 0 on top, 1 at the sole; u 0 heel, 1 toe)
        def seam(d,c=.55):
            nonlocal h,a
            h+=.0010*(1/(1+np.exp(-d/.0016)))*(y<.6);h-=.0012*B(d,.002)*(y<.6);s=B(d-.007,.0012)*(np.sin((x+y)*S*.9)>-.4)*(y<.6);h+=.0006*s;a*=(1-.35*B(d,.002)*(y<.6))[...,None]
        if n=='sneakers':
            seam(.80-u-.10*(v**2)*-1);seam(np.minimum(u-.47,.72-v)*0+(.20-u)+.05*v);e=(v-.30-.25*np.clip((.66-u)/.3,0,1)*0);seam(np.where((u>.40)&(u<.70),v-.20,.4))
            for i in range(5):
                for q in(-1,1):r=np.hypot(u-(.43+i*.042),(y-(.30+q*.085))*1.);h-=.0025*(r<.0055);k=B(r-.0065,.002)[...,None];a=a*(1-k)+.55*k
            k=((np.abs(u-.50-(v-.5)*.22)<.028)|(np.abs(u-.415-(v-.5)*.22)<.012))&(v>.28)&(v<.90);k=ND.gaussian_filter(k*1.,1.5)[...,None];a=a*(1-k)+np.array((.80,.79,.76))*k;dye*=1-k[...,0]      # (two plain slanted bars: nobody's mark)
            mesh_=(u>.66)&(v<.62)&(y<.6);h+=np.where(mesh_,.0005*np.sin(x*S*.55)*np.sin(y*S*.55),0);ro=np.where(mesh_,.85,ro)
        else:
            seam(.76-u);seam(np.where((u>.40)&(u<.62),v-.22,.4));seam(.17-u);cr=sum(B(u-.66-k_*.022-.02*(v-.5)**2,.004)*np.clip(1-v*1.1,0,1) for k_ in range(4));h-=.0014*cr*(y<.6)
    else:h+=.0006*no*ft+.0006*np.where(y<.11,np.cos((y-.06)/.04*np.pi/2),0);k=(ft&(x<.5));a=np.where(k[...,None],a*(1-.25*np.exp(-(((x-.25)/.19)**2+((y-.875)/.05)**2))[...,None]),a);s=(B(np.abs(y-.06)-.032,.0016)*(np.sin(x*S*.8)>-.3)*(y<.11));h+=.0006*s
    h+=.00012*no;lc=(y>.895)&(y<.92)&(x>.6);a=np.where(lc[...,None],np.array((.84,.83,.80)) if n=='sneakers' else a*.5,a);dye=np.where(lc,0 if n=='sneakers' else 1,dye);h+=np.where(lc,.0004*np.sin(x*S*.9+y*S*.9),0)
    tg=(y>.79)&(y<.89)&(x>.8);a=np.where(tg[...,None],.74,a);dye=np.where(tg,1,dye)
    h=ND.gaussian_filter(h,.8);gy,gx=np.gradient(h,.0011*.55);nx,ny=-gx*.8,gy*.8;m=np.maximum(np.hypot(nx,ny)/.9,1);srgb=lambda c:np.where(c<.0031308,c*12.92,1.055*np.clip(c,1e-9,1)**(1/2.4)-.055)
    sh=np.clip(1-.25*np.exp(-((y-.02)/.03)**2)*(y<.1)-.25*np.exp(-((y-.58)/.03)**2)*(y<.6),.5,1) if n in('sneakers','leather') else 1+0*h
    os.makedirs(W+'tx',exist_ok=True);sv=lambda a_,k:[Image.fromarray((np.clip(a_,0,1)*255).astype(np.uint8)).save(W+f'tx/{s}_{n}_{k}.png') for s in 'MF'];sv(srgb(a*sh[...,None]),'d');sv(np.dstack([0*h+1,dye,0*h+.8]),'m');sv(np.dstack([nx/m*.5+.5,ny/m*.5+.5,ro]),'n')
if __name__=='__main__':
    for n in('sneakers','leather','sandals','flips'):
        paint(n)
        for s in 'MF':build(s,n)
