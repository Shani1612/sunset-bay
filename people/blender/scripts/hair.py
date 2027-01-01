# the hair: guides grown from the scalp by a style's own flow, then cards over them in layers, and the picture of strands they wear
#   style(name, sex) -> dict(P, F, uv, N, kind...) in the sculpt's space (body.make's first stage moves it with the head's shapes)
#   texture(path): eight strips of strands: red = where there is hair, green = each strand's lightness, blue = depth in the lock
# run: PW=work python hair.py        -> work/hair.npz, hair.png
import os,sys,json,numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import body as Y
W=os.environ['PW']+'/';nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
STRIPS=8
def texture(path,w=256,h=1024,seed=1):
    from PIL import Image
    g=np.random.default_rng(seed);out=np.zeros((h,w*STRIPS,3),np.float32);v=np.linspace(0,1,h)
    #            strands, spread, how far the ends differ, waviness, thickness, curl
    K=[(150,.47,.16,.010,1.7,0),(130,.47,.28,.016,1.6,0),(95,.46,.42,.022,1.5,0),(60,.45,.55,.03,1.4,0),(34,.43,.7,.04,1.3,0),(16,.40,.8,.05,1.25,0),(110,.40,.35,.03,1.6,.055),(60,.38,.6,.05,1.5,.085)]
    for s,(n,sp,ed,wa,th,cu) in enumerate(K):
        A=np.zeros((h,w),np.float32);T=np.zeros_like(A);D=np.zeros_like(A);X=np.arange(w)+.5
        for i in range(n):
            z=(i+1)/n;u0=.5+g.uniform(-1,1)*sp*.98;lk=g.choice([-.28,-.1,.12,.3]);pull=g.uniform(.1,.45)      # (strands draw together towards their lock's tip)
            e=1-ed*g.random()**1.6;f1,f2=g.uniform(.5,1.6),g.uniform(2,4);a=g.uniform(0,6.3,3);x=u0+(0.5+lk-u0)*pull*v**1.6*.8+wa*(np.sin(v*6.28*f1+a[0])+.5*np.sin(v*6.28*f2+a[1]))
            if cu:x=x+cu*np.sin(v*6.28*g.uniform(4.6,5.4)+a[2]*.25)
            t=th*(1-.55*(v/e))*np.clip((e-v)*40,0,1);px=x[:,None]*w;c=np.clip(t[:,None]*.5+.5-np.abs(X[None]-px),0,1);lum=g.normal(.60,.16)*(.72+.5*z);hi=1-np.abs(X[None]-px)/(t[:,None]+.3)*.35
            A=np.maximum(A,c);k=c>.02;T=np.where(k,T*(1-c)+np.clip(lum,.15,1)*hi*c,T);D=np.where(k,D*(1-c)+z*c,D)
        # (the colour goes on a little beyond the strands, so that no dark rim is read when it is shrunk)
        from scipy.ndimage import gaussian_filter as G
        b=G((A>.3).astype(np.float32),(6,3));t_=G(T*(A>.3),(6,3))/np.maximum(b,1e-3);d_=G(D*(A>.3),(6,3))/np.maximum(b,1e-3);k=np.clip(A*2,0,1);out[:,s*w:(s+1)*w]=np.dstack([A,T*k+t_*(1-k),D*k+d_*(1-k)])
    Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save(path)
class Head:
    def __init__(h,s):
        h.s=s;V=Y.B['V'+s].astype(float);h.V=V;h.J={k:np.array(v) for k,v in Y.JJ[s].items()};F=Y.F;n=np.zeros_like(V)
        for a,b,c in((0,1,2),(0,2,3)):
            m=F[:,3]>=0 if c==3 else np.ones(len(F),bool);t=F[m][:,[a,b,c]];k=np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]])
            for i in range(3):np.add.at(n,t[:,i],k)
        h.N=nz(n);J=h.J;h.H=J['top'][2]-J['chin'][2];h.cy=(J['top'][1]+J['head'][1])/2;h.c=np.array([0,h.cy,J['top'][2]-.105]);keep=(V[:,2]>J['chin'][2]-.33)&~np.isin(np.arange(len(V)),Y.reg(2,3,7,8,*range(64,104)))&(np.abs(V[:,0])<.24)
        h.body=np.where(keep)[0];h.tree=cKDTree(V[h.body]);ear=Y.reg(4,5);h.skull=np.setdiff1d(np.where((V[:,2]>J['chin'][2]+.02))[0],ear);h.skull=np.setdiff1d(h.skull,Y.reg(2,3,7,8));h.st=cKDTree(V[h.skull])
    def polar(h,p):return np.degrees(np.arctan2(np.abs(p[:,0]),-(p[:,1]-h.cy))),(p[:,2]-h.J['chin'][2])/h.H
    def line(h,p):      # the hairline: metres inside it (the same numbers as skin.py's)
        az,hz=h.polar(p);HL=([0,18,32,45,56,66,76,84,92,104,118,140,160,180],[.805,.805,.80,.765,.69,.60,.47,.40,.40,.40,.28,.17,.13,.12]) if h.s=='M' else ([0,18,32,45,56,66,76,84,92,104,118,140,160,180],[.79,.79,.775,.735,.67,.58,.49,.45,.43,.40,.27,.15,.11,.10])
        return (hz-np.interp(az,*HL))*h.H
    def roots(h,sp,seed,mask=None,lo=0.):      # points spread evenly over the scalp, about sp apart
        g=np.random.default_rng(seed);F=Y.F;sk=np.zeros(len(h.V),bool);sk[h.skull]=True;q=F[(F[:,3]>=0)];q=q[sk[q].all(1)];V=h.V;a=np.linalg.norm(np.cross(V[q[:,2]]-V[q[:,0]],V[q[:,3]]-V[q[:,1]]),axis=1);n=int(a.sum()/sp**2*9);i=g.choice(len(q),n,p=a/a.sum());u,v=g.random((2,n,1));Q=q[i]
        P=(V[Q[:,0]]*(1-u)+V[Q[:,1]]*u)*(1-v)+(V[Q[:,3]]*(1-u)+V[Q[:,2]]*u)*v;N=nz((h.N[Q[:,0]]*(1-u)+h.N[Q[:,1]]*u)*(1-v)+(h.N[Q[:,3]]*(1-u)+h.N[Q[:,2]]*u)*v);k=h.line(P)>lo
        if mask is not None:k&=mask(P)
        P,N=P[k],N[k];c={};keep=[];s2=(sp*.82)**2
        for i,p in enumerate(P):
            b=tuple((p//sp).astype(int));ok=True
            for dx in(-1,0,1):
                for dy in(-1,0,1):
                    for dz in(-1,0,1):
                        for j in c.get((b[0]+dx,b[1]+dy,b[2]+dz),()):
                            if ((P[j]-p)**2).sum()<s2:ok=False;break
                        if not ok:break
                    if not ok:break
                if not ok:break
            if ok:c.setdefault(b,[]).append(i);keep.append(i)
        return P[keep],N[keep]
    def grow(h,P,N,L,flow,off,lift=.4,stiff=.5,grav=.15,n=10,cloth=.014,hug=0.,seed=0):
        """P, N roots; L lengths; flow(p,n,t,i)->direction; off: how far over the skin each one lies"""
        g=np.random.default_rng(seed);d=nz(N*lift+flow(P,N,0.)*(1-lift*.6)+g.normal(0,.06,P.shape));X=[P+N*.0004];p=P.copy();ws=np.linspace(.30,1.35,n) if n>6 else np.linspace(.8,1.2,n);ws/=ws.sum();neck=h.J['chin'][2]-.045
        for k in range(1,n+1):
            t=ws[:k].sum();st=L[:,None]*ws[k-1];f=flow(p,N,t);d=nz(d*stiff+f*(1-stiff)+np.array([0,0,-1.])*grav*t**.5);q=p+d*st
            j=h.tree.query(q)[1];v=h.V[h.body[j]];m=h.N[h.body[j]];sd=((q-v)*m).sum(1);o=off*np.clip(.45+t*4,0,1)+np.where(v[:,2]<neck,cloth,0);pu=np.clip(o-sd,0,.03)*.85
            if hug:over=np.clip((q[:,2]-(h.J['chin'][2]+.055))/.05,0,1);pu=pu-np.clip(sd-o,0,.05)*hug*over      # (it lies on the head, not in the air)
            q=q+m*pu[:,None];d=nz(q-p);p=q;X.append(p.copy())
        return np.stack(X,1)
def flow_to(h,X):return X
def cards(h,G,w,strip,ncross=1,seed=0,roll=.35,taper=.75,out=None,root_w=.8,v0=0.,v1=1.):
    """a card along every guide (m, k, 3): points, faces, uv, normals. w: widths; strip: which strands"""
    g=np.random.default_rng(seed);m,k,_=G.shape;T=nz(np.gradient(G,axis=1));o=nz(G-(h.c if out is None else out)) if out is None or np.ndim(out)==1 else out;r=g.normal(0,roll,(m,1,1));B=nz(np.cross(T,o));O=np.cross(B,T);S=B*np.cos(r)+O*np.sin(r);C=np.cross(S,T)
    t=np.linspace(0,1,k)[None,:,None];wd=np.asarray(w).reshape(-1,1,1)*np.where(t<.25,root_w+(1-root_w)*t/.25,1-(1-taper)*((t-.25)/.75)**2);nc=ncross+1;u=np.linspace(-.5,.5,nc);P=np.stack([G+S*wd*a+C*wd*(.25-a*a)*.55*(ncross>1) for a in u],2).reshape(-1,3)
    fl=g.random((m,1))<.5;uu=np.where(fl,-u,u)*.96+.5;uv=np.zeros((m,k,nc,2));uv[...,0]=(np.asarray(strip).reshape(-1,1,1)+uu[:,None,:])/STRIPS;uv[...,1]=v0+(v1-v0)*t;uv=uv.reshape(-1,2)
    N=np.stack([nz(C*.45+o*.8+S*a*.5) for a in u],2).reshape(-1,3);b=(np.arange(m)*k*nc)[:,None,None];i=(np.arange(k-1)*nc)[None,:,None];j=np.arange(ncross)[None,None,:];a=(b+i+j).ravel();F=np.stack([a,a+1,a+1+nc,a+nc],1);return P,F,uv,N,np.repeat(np.arange(m),k*nc)
# ---- the styles. Each returns a list of layers of cards (see cards()); +x is the person's left, -y the front
def proj(v,n):return v-(v*n).sum(-1,keepdims=True)*n
def topness(h,P,a=.060,b=.022):return np.clip((P[:,2]-(h.J['top'][2]-a))/(a-b),0,1)
def crop(h,top=.028,side=.010,fwd=1.,lift=.35,seed=1,swirl=.25,sp=(.0122,.0108,.0120),mask=None,w=1.,mess=.05,nap=.006,part=None,back=0.,wv=0.):
    """short hair: forward (or back) from the crown on top, down at the sides, shorter towards the edge"""
    R=[]
    for l,(s_,strip,off) in enumerate(zip(sp,((0,1),(1,2),(2,3,4)),(.0022,.0045,.0065))):
        g=np.random.default_rng(seed*10+l);P,N=h.roots(s_,seed*10+l,mask,lo=-.001);t=topness(h,P);e=np.clip(h.line(P)/.022,.25,1);L=(side+(top-side)*t)*(.72+.36*g.random(len(P)))*np.where(t>.3,1,e);crown=np.array([.010,h.cy+.045,h.J['top'][2]]);a=P-crown;sw=np.cross(nz(a),[0,0,1.])*swirl
        def f(p,n,u,t=t,sw=sw,P=P,N=N):
            up=nz(p-crown)*[.55,1,1]+sw+np.array([0,-fwd,0]) if fwd>0 else np.array([.25,-fwd,.55])+0*p
            if part is not None:up=np.stack([np.sign(P[:,0]-part)*1.,np.full(len(P),-.25+back),np.full(len(P),.25)],1)
            sd=np.stack([0*t,np.where(P[:,1]<h.cy,-.18,.05),-np.ones(len(t))],1);return nz(proj(nz(up)*t[:,None]+sd*(1-t[:,None]),n)+1e-9)
        G=h.grow(P,N,L,f,off+.35*lift*L*t,lift=lift*(.35+.65*t[:,None]),stiff=.45,grav=.05,n=4 if top<.035 else 6 if top<.07 else 9,seed=l);G+=g.normal(0,mess*.06,(len(P),1,3))*np.linspace(0,1,G.shape[1])[None,:,None]*(.3+t[:,None,None])
        if wv:G=wave(G,np.full(len(P),wv),.06,seed+l,np.floor(P[:,0]/.02)*1.7+np.floor(P[:,1]/.03))
        wd=(.0135,.0110,.0085)[l]*w*(.8+.4*g.random(len(P)))*(.72+.28*t)*np.where(h.line(P)<.008,.7,1);st=np.array(strip)[g.integers(0,len(strip),len(P))];st=np.where(h.line(P)<.007,4+(g.random(len(P))<.5),st);v1=np.clip(.25+L/.06,.3,1.);v0=np.clip(1-L/.075,.05,.62)[:,None,None];R.append(cards(h,G,wd,st,1,seed+l,.22+.2*l,taper=.6,v0=v0,v1=1.))
    return R
def wave(G,R_,pitch,seed,lock=None,start=.15):      # the guides wound as curls: lock: curls shared by neighbours
    g=np.random.default_rng(seed);m,k,_=G.shape;T=nz(np.gradient(G,axis=1));s=np.concatenate([np.zeros((m,1)),np.cumsum(np.linalg.norm(np.diff(G,axis=1),axis=2),1)],1);a=nz(np.cross(T,np.array([0,1.,.1])));b=np.cross(T,a);ph=g.uniform(0,6.28,m) if lock is None else lock+g.normal(0,.35,m);di=np.where(g.random(m)<.5,1,-1) if lock is None else 1
    f=(ph[:,None]+(di*np.ones(m))[:,None]*s/pitch*6.28)[...,None];amp=np.clip((s/s[:,-1:]-start)/.35,0,1)[...,None]*np.asarray(R_).reshape(-1,1,1);return G+(a*np.cos(f)+b*np.sin(f))*amp
def long_(h,length=.33,part=.006,wavy=0.,pitch=.10,seed=3,vol=1.,back=.35,sp=(.0135,.0135,.019),strips=((0,1),(1,2),(3,4,5)),wd=(.021,.017,.012),n=14,frame=.9,cut=.02,ears=True,curl_lock=True):
    """long hair from a parting: to the sides, round the face and down, over the shoulders or behind them"""
    R=[]
    for l in range(3):
        g=np.random.default_rng(seed*10+l);P,N=h.roots(sp[l],seed*10+l,lo=-.0005);t=topness(h,P,.075,.02);zz=part+.0022*np.sin(P[:,1]*310);sg=np.where(P[:,0]>zz,1.,-1.);fr=np.clip((h.cy-.015-P[:,1])/.05,0,1)
        # (it ends on a line across the back, longer at the front)
        drop=P[:,2]-(h.J['chin'][2]-(length-.13));L=np.clip(drop,.06,1)*(1+.10*t)+.045*t+.05*fr*t;L*=1-np.abs(g.normal(0,cut+.03*l,len(P)))
        def f(p,n,u,sg=sg,fr=fr,t=t):
            low=np.clip((h.J['top'][2]-.030-p[:,2])/.06,0,1)[:,None];a=np.stack([sg*1.,.25+frame*.55*fr,0*sg+.10],1);face=np.clip((h.J['eye_L'][1]+.060-p[:,1])/.03,0,1)*(p[:,2]>h.J['chin'][2]-.02);b=np.stack([.07*sg*(p[:,2]>h.J['chin'][2]+.06)-.05*sg*(p[:,2]<h.J['chin'][2]),back*.35+face*.9*frame,-np.ones(len(sg))],1);
            # (past the jaw it hangs: in front of the shoulder or behind it, and in towards the neck)
            dn=np.clip((h.J['chin'][2]+.035-p[:,2])/.05,0,1)[:,None];x=np.abs(p[:,0]);ahead=P[:,1]<h.cy-.005;c=np.stack([-sg*np.clip((x-.055)/.05,-.1,1)*.75,np.where(ahead,-.42,.38)*np.clip((x-.03)/.04,0,1)*(p[:,2]>h.J['chin'][2]-.12),-np.ones(len(sg))],1)
            return nz((proj(nz(a)*(1-low)+b*low,n)+b*.12*low)*(1-dn)+nz(c)*dn)
        off=(.003,.0068,.0105)[l]*vol+.004*vol*t;G=h.grow(P,N,L,f,off,lift=.30+.12*vol,stiff=.42,grav=.55,n=n,cloth=.016+.004*l,hug=.8,seed=l)
        if wavy:
            lk=(np.floor(P[:,0]/.028)*2.1+np.floor(P[:,1]/.03)*1.3+np.floor(P[:,2]/.05)*.7) if curl_lock else None;G=wave(G,wavy*(.8+.4*g.random(len(P))),pitch,seed+l,lk)
        st=np.array(strips[l])[g.integers(0,len(strips[l]),len(P))];ed=h.line(P)<.008;R.append(cards(h,G,wd[l]*(.8+.4*g.random(len(P)))*np.where(ed,.65,1),np.where(ed&(l>0),5,st),1,seed+l,.22+.15*l,taper=.55))
    return R
def pulled(h,tie,seed=5,sp=(.0135,.016),off=(.0032,.0055)):      # hair combed tight to a tie
    R=[];tie=np.asarray(tie,float)
    for l in range(2):
        g=np.random.default_rng(seed*10+l);P,N=h.roots(sp[l],seed*10+l,lo=-.0005);k=12;t=np.linspace(0,1,k)[None,:,None];end=tie+g.normal(0,.0055,(len(P),3));G=P[:,None]*(1-t)+end[:,None]*t;q=G.reshape(-1,3);j=h.st.query(q)[1];v=h.V[h.skull[j]];n_=h.N[h.skull[j]];sd=((q-v)*n_).sum(1);tt=np.repeat(t[0,:,0][None],len(P),0).ravel();o=off[l]*np.clip(.35+tt*5,0,1)+.008*np.clip((tt-.75)/.25,0,1);q=q+n_*(o-sd)[:,None]*np.where(tt<.9,1,(1-tt)/.1)[:,None];G=q.reshape(G.shape)
        for _ in range(2):G[:,1:-1]=G[:,1:-1]*.5+.25*(G[:,:-2]+G[:,2:])
        ed=h.line(P)<.007;R.append(cards(h,G,(.0165,.012)[l]*np.where(ed,.7,1),np.where(ed,np.where(g.random(len(P))<.5,4,3),g.integers(0,3,len(P))+l),1,seed+l,.10+.1*l,taper=.45))
    return R
def tail(h,tie,d0,L=.27,n=70,rad=.011,seed=7,wavy=.0,pitch=.11,fan=.25,grav=.55):
    g=np.random.default_rng(seed);tie=np.asarray(tie,float);d0=nz(np.asarray(d0,float));a=nz(np.cross(d0,[1.,0,0]));b=np.cross(d0,a);f=g.uniform(0,6.28,n);r=rad*np.sqrt(g.random(n));o=a*(np.cos(f)*r)[:,None]+b*(np.sin(f)*r)[:,None];P=tie+o;k=13;st=(L*(1-.28*g.random(n)**2)/k)[:,None];d=nz(d0+o/rad*fan);X=[P];p=P
    for i in range(k):
        t=(i+1)/k;d=nz(d*.72+np.array([0,.02,-1.])*grav*.55-o/rad*.06*(t>.5));q=p+d*st;j=h.tree.query(q)[1];v=h.V[h.body[j]];m=h.N[h.body[j]];sd=((q-v)*m).sum(1);q=q+m*np.clip(.018+r-sd,0,.03)[:,None]*.9;p=q;X.append(p)
    G=np.stack(X,1)
    if wavy:G=wave(G,np.full(n,wavy),pitch,seed,f*.3)
    c=G.mean(0)[None];out=nz(G-c+o[:,None]*.5+np.array([0,.002,0]));return [cards(h,G,.019*(.8+.5*g.random(n)),g.choice([0,1,2,3,4],n,p=[.2,.25,.25,.2,.1]),2,seed,.3,taper=.35,out=out)]
def ring(h,c,ax,r=.0115,w=.010):      # the band round a tail: a card closed on itself, the densest strip
    ax=nz(np.asarray(ax,float));a=nz(np.cross(ax,[1.,0,0]));b=np.cross(ax,a);f=np.linspace(0,6.2832,15);G=(np.asarray(c)+r*(np.cos(f)[:,None]*a+np.sin(f)[:,None]*b))[None];return cards(h,G,w,[0],1,0,0.,taper=1.,root_w=1.,out=nz(G-np.asarray(c)))
def braid(h,top,L=.30,seed=9,n=9):
    g=np.random.default_rng(seed);k=34;t=np.linspace(0,1,k);p=np.asarray(top,float)+np.stack([0*t,0*t,-t*L],1)
    for _ in range(4):
        j=h.tree.query(p)[1];v=h.V[h.body[j]];m=h.N[h.body[j]];p=p+m*np.clip(.030-((p-v)*m).sum(1),0,.05)[:,None]
        for _ in range(5):p[1:-1]=p[1:-1]*.5+.25*(p[:-2]+p[2:])
    T=nz(np.gradient(p,axis=0));S=np.array([1.,0,0]);B=np.cross(T,S);R=[];a=.0125*np.interp(t,[0,.15,.85,1],[.8,1,.72,.3])[:,None]
    for q in range(3):
        f=(t*L/.062*6.283+q*2.0944)[:,None];c=p+S*np.sin(f)*a+B*np.sin(2*f)*a*.52;tc=nz(np.gradient(c,axis=0));u=nz(np.cross(tc,B+1e-6));w=np.cross(tc,u);G=[];O=[]
        for i in range(n):ph=i/n*6.283;o=u*np.cos(ph)+w*np.sin(ph);G.append(c+o*a*.55);O.append(o)
        R.append(cards(h,np.stack(G),.0098,np.array([0,1]*n)[:n],1,seed+q,.05,taper=.6,out=np.stack(O)))
    return R
def merge(R):
    P=[];F=[];U=[];N=[];C=[];b=0;c0=0
    for p,f,u,n,c in R:P.append(p);F.append(f+b);U.append(u);N.append(n);C.append(c+c0);b+=len(p);c0+=c.max()+1
    return np.concatenate(P),np.concatenate(F),np.concatenate(U),np.concatenate(N),np.concatenate(C)
def styles(h):
    J=h.J;zt=J['top'][2];cy=h.cy;low=[0,cy+.098,zt-.140];high=[0,cy+.088,zt-.042]
    half=lambda P:(lambda a,z:(a>58)&(z<.66+.10*np.clip((a-90)/60,0,1)))(*h.polar(P))
    S={'buzz':lambda:crop(h,.012,.010,lift=.26,sp=(.0080,.0078,.0100),w=.60,seed=1),
     'crop':lambda:crop(h,.036,.026,lift=.28,sp=(.0102,.0094,.0098),seed=2,w=.72),
     'volume':lambda:crop(h,.058,.027,fwd=-.75,lift=.58,seed=3,mess=.10,sp=(.0120,.0110,.014),w=1.1),
     'medium':lambda:crop(h,.085,.055,fwd=-.8,lift=.42,seed=4,mess=.16,sp=(.0120,.0112,.013),w=1.25,wv=.0035),
     'bob':lambda:long_(h,.150,part=-.014,seed=5,vol=1.15,n=10,cut=.012,frame=.75,back=.15),
     'straight':lambda:long_(h,.36,part=.004,seed=6),
     'wavy':lambda:long_(h,.37,part=-.012,wavy=.0085,pitch=.105,seed=7,vol=1.3,n=20,cut=.03),
     'curly':lambda:long_(h,.265,part=.010,wavy=.0095,pitch=.056,seed=8,vol=2.1,n=34,cut=.07,strips=((6,0),(6,7),(7,7)),wd=(.020,.019,.018),curl_lock=False),
     'afro':lambda:afro(h,.066),
     'shortcurl':lambda:afro(h,.034,seed=12,side=.45),
     'ponytail':lambda:pulled(h,low)+tail(h,np.array(low)+[0,.008,.002],[0,1,-.1],.26)+[ring(h,np.array(low)+[0,.010,0],[0,1,-.2])],
     'highpony':lambda:pulled(h,high,6)+tail(h,np.array(high)+[0,.010,.006],[0,.8,.75],.30,seed=8,wavy=.005)+[ring(h,np.array(high)+[0,.011,.006],[0,.8,.7])],
     'braid':lambda:pulled(h,np.array(low)+[0,-.004,-.03],7)+braid(h,np.array(low)+[0,.002,-.028]),
     'bun':lambda:pulled(h,np.array(high)+[0,.006,-.02],8)+bun(h,np.array(high)+[0,.020,-.012]),
     'halfbald':lambda:crop(h,.016,.016,lift=.25,sp=(.0085,.0082,.0100),w=.66,seed=13,mask=half)}
    if h.s=='M':S['beard']=lambda:beard(h);S['tash']=lambda:beard(h,'tash')
    return S
def bun(h,c,r=.029,n=52,seed=4):
    g=np.random.default_rng(seed);G=[];O=[];c=np.asarray(c,float)
    for i in range(n):
        ax=nz(np.array([g.normal(0,.5),1.,g.normal(.2,.5)]));a=nz(np.cross(ax,g.normal(size=3)));b=np.cross(ax,a);t=np.linspace(0,1,12)*g.uniform(3.2,5.5)+g.uniform(0,6);la=g.uniform(-1.3,1.3);o=(np.cos(t)[:,None]*a+np.sin(t)[:,None]*b)*np.cos(la)+ax*np.sin(la);o=nz(o);G.append(c+o*r*[1.1,.8,1.05]*g.uniform(.93,1.05));O.append(o)
    return [cards(h,np.stack(G),.016,g.integers(0,3,n),1,seed,.1,taper=.7,out=np.stack(O))]
def afro(h,L,seed=9,side=.8):
    R=[]
    for l,(sp,o) in enumerate(((.0135,.55),(.0118,.85),(.0122,1.))):
        g=np.random.default_rng(seed*10+l);P,N=h.roots(sp,seed*10+l,lo=-.001);t=topness(h,P,.11,.03);e=np.clip(h.line(P)/.03,.35,1);l_=L*o*(side+(1-side)*t)*e*(.85+.25*g.random(len(P)));d=nz(N*.9+nz(P-h.c)*.6+g.normal(0,.22,P.shape));k=7;s=np.linspace(0,1,k)[None,:,None];G=P[:,None]+d[:,None]*l_[:,None,None]*s+np.array([0,0,-.10])*l_[:,None,None]*s**2;G=wave(G,.0042*np.minimum(1,l_/.03),.024,seed+l,None,0.)
        R.append(cards(h,G,.017*(.8+.4*g.random(len(P)))*np.clip(l_/.035,.6,1.1),np.where(g.random(len(P))<.6,7,6),1,seed+l,1.5,taper=.9,root_w=.6))
    return R
def beard(h,kind='beard',seed=21):      # the beard and the moustache grow where the skin's own stubble is painted (skin_M_m's red)
    from PIL import Image
    M=np.asarray(Image.open(W+'skin_M_m.png').convert('RGB'),np.float32)[...,0]/255;import scipy.ndimage as ND;M=ND.gaussian_filter(M,5);M/=np.percentile(M[M>.05],80);at=np.load(W+'atlas.npz')['uv'];V=h.V;J=h.J;R=[];lip=J['chin'][2]+(J['eye_L'][2]-J['chin'][2])*.37
    T=[];U=[];hd=np.zeros(len(V),bool);hd[Y.reg(17,22)]=True
    for q,l in zip(Y.F,Y.B['loops']):
        c=[int(v) for v in q if v>=0]
        if hd[c].all():
            for k in range(1,len(c)-1):T.append([c[0],c[k],c[k+1]]);U.append([at[l],at[l+k],at[l+k+1]])
    T=np.array(T);U=np.array(U);ar=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1)
    for l,(sp,off) in enumerate(((.0060,.0010),(.0062,.0022),(.0070,.0034)) if kind=='beard' else ((.0050,.0010),(.0056,.0022))):
        g=np.random.default_rng(seed+l);i=g.choice(len(T),60000,p=ar/ar.sum());b=g.dirichlet([1,1,1],len(i));P=(V[T[i]]*b[...,None]).sum(1);N=nz((h.N[T[i]]*b[...,None]).sum(1));u=(U[i]*b[...,None]).sum(1);px=np.clip((u*M.shape[0]).astype(int),0,M.shape[0]-1);m=M[px[:,1],px[:,0]];mus=(P[:,2]>lip+.001)&(np.abs(P[:,0])<.034)&(P[:,1]<J['eye_L'][1]+.010)
        k=(m>.45+.25*g.random(len(m)))&(mus if kind=='tash' else True);P,N,m,mus=P[k],N[k],m[k],mus[k];c=set();keep=[]
        for j,p in enumerate(P):
            t=tuple((p//(sp*.9)).astype(int))
            if t not in c:c.add(t);keep.append(j)
        P,N,m,mus=P[keep],N[keep],m[keep],mus[keep];dn=np.clip((lip-P[:,2])/.05,0,1)*np.clip((.055-np.abs(P[:,0]))/.03,0,1);L=np.where(mus,.010,(.0085+.012*dn))*np.clip(m,.5,1)*(.8+.4*g.random(len(P)));sx=np.sign(P[:,0]+1e-6)
        fl=lambda p,n,t,sx=sx,mus=mus:nz(proj(np.stack([np.where(mus,sx*1.1,-.15*sx),np.full(len(sx),-.10),-np.ones(len(sx))],1),n)+n*.35)
        G=h.grow(P,N,L,fl,off,lift=.16,stiff=.4,grav=.1,n=2,cloth=0,seed=seed+l);R.append(cards(h,G,.0076*(.8+.4*g.random(len(P))),g.integers(4,6,len(P)),1,seed+l,.25,taper=.8,out=np.repeat(N[:,None],G.shape[1],1),v0=.38,v1=1.))
    return R
if __name__=='__main__':
    import time;texture(W+'hair.png');o=dict(np.load(W+'hair.npz')) if len(sys.argv)>1 and os.path.exists(W+'hair.npz') else {}
    for s in 'MF':
        h=Head(s)
        for n,f in styles(h).items():
            if len(sys.argv)>1 and n not in sys.argv[1:]:continue
            t=time.time();P,F,U,N,C=merge(f())
            for k,a in zip('PFUNC',(P,F,U,N,C)):o[f'{s}_{n}_{k}']=a
            print(s,n,'cards',C.max()+1,'triangles',len(F)*2,round(time.time()-t,1),'s')
    np.savez_compressed(W+'hair.npz',**o)
