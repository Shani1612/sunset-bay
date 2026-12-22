# the man's face. The proportions start from the 468 measured points of an average face (MediaPipe's canonical face, Apache 2.0);
# all of the form is made here: his own features, lids with a rim, lips that part, nostrils, folds. Units: cm, x to his left, y up, z forward
from sdf import *
import scipy.sparse as sp
FO=V(0,1.747,.060);FS=.0108571;world=lambda p:np.asarray(p)*FS+FO;local=lambda p:(np.asarray(p)-FO)/FS
EYE=V(3.17,2.62,2.58);ER=1.24                                                  # (the eyeball)
ER_=[33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246];EL_=[263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466]
LI=[78,95,88,178,87,14,317,402,318,324,308,415,310,311,312,13,82,81,80,191];LO=[61,146,91,181,84,17,314,405,321,375,291,409,270,269,267,0,37,39,40,185];LM=[62,96,89,179,86,15,316,403,319,325,292,407,272,271,268,12,38,41,42,183]
OVAL=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
def obj():
    v,f=[],[]
    for l in open(W+'/canonical_face_model.obj'):
        s=l.split()
        if s and s[0]=='v':v.append([float(x) for x in s[1:4]])
        elif s and s[0]=='f':f.append([int(x.split('/')[0])-1 for x in s[1:4]])
    return np.array(v),np.array(f)
def loop(n,f):
    """Loop's subdivision as a matrix"""
    E={};ed=[]
    for t in f:
        for k in range(3):
            a,b,c=t[k],t[(k+1)%3],t[(k+2)%3];E.setdefault((min(a,b),max(a,b)),[]).append(c)
    ix={e:n+i for i,e in enumerate(E)};R=[];nb=[[] for _ in range(n)];bd=[[] for _ in range(n)]
    for (a,b),o in E.items():
        nb[a].append(b);nb[b].append(a);i=ix[(a,b)]
        if len(o)==2:R+=[(i,a,.375),(i,b,.375),(i,o[0],.125),(i,o[1],.125)]
        else:R+=[(i,a,.5),(i,b,.5)];bd[a].append(b);bd[b].append(a)
    for i in range(n):
        if bd[i]:R+=[(i,i,.75)]+[(i,j,.25/len(bd[i])) for j in bd[i]]
        elif nb[i]:
            k=len(nb[i]);b=3/16 if k==3 else 3/(8*k);R+=[(i,i,1-k*b)]+[(i,j,b) for j in nb[i]]
        else:R+=[(i,i,1)]
    r=np.array(R);M=sp.csr_matrix((r[:,2],(r[:,0].astype(int),r[:,1].astype(int))),(n+len(E),n));g=lambda a,b:ix[(min(a,b),max(a,b))];F=[]
    for a,b,c in f:x,y,z=g(a,b),g(b,c),g(c,a);F+=[(a,x,z),(x,b,y),(z,y,c),(x,y,z)]
    return M,np.array(F)
def seg(p,L):
    """distance in front view to a line of points, and how far along it"""
    from scipy.interpolate import CubicSpline as CS
    L=np.asarray(L,float);L=CS(np.arange(len(L)),L)(np.linspace(0,len(L)-1,24)) if len(L)>2 else L;q=p[:,:2];d=np.full(len(q),9.);u=np.zeros(len(q));n=len(L)-1
    for i in range(n):
        a,e=L[i],L[i+1]-L[i];t=np.clip((q-a)@e/(e@e),0,1);r=np.linalg.norm(q-a-t[:,None]*e,axis=1);m=r<d;d[m]=r[m];u[m]=(i+t[m])/n
    return d,u
g=lambda d,w:np.exp(-(d/w)**2)
def trim(p):
    """the head narrowed: the cheeks a little, the jaw more (the average face is wider than his); nothing below the neck"""
    p=np.array(p,float);x,y,z=p.T;a=np.interp(y,[-14,-11,-9,-7,-4.5,-1.5,1.5,4.5,8,12],[0,.35,.75,1.05,1.20,.90,.62,.50,.40,.25]);t=np.clip((np.abs(x)-np.interp(y,[-4.5,.2],[1.6,4.3]))/np.interp(y,[-4.5,.2],[4.6,2.3]),0,1);p[:,0]=x-np.sign(x)*a*t*t*(3-2*t);return p
def cage():
    v,f=obj();v=v-[0,0,0]
    def push(c,d,r,both=1):
        for s in ((1,-1) if both else (1,)):
            q=np.asarray(c,float)*[s,1,1];w=np.exp(-(((v-q)/r)**2).sum(1));v[:]=v+w[:,None]*np.asarray(d,float)*[s,1,1]
    # a man's: square jaw and chin, brow ridge, straight nose with a narrower tip, flatter cheeks
    push((5.7,-6.4,-.5),(.35,-.15,.25),2.2);push((2.2,-9,3.6),(.35,-.05,.1),1.6);push((0,-8.6,4.9),(0,0,.25),1.8,0);push((2.6,4.35,4.6),(0,-.22,.30),1.5);push((0,4.6,5.4),(0,0,.18),1.3,0)
    push((0,1.2,6.3),(0,0,.12),1.0,0);push((0,3.0,5.1),(0,0,.28),.8,0);push((0,-.5,7.5),(0,.1,.05),1,0);push((4.6,-1.2,3.6),(-.12,0,-.28),2.0);push((1.7,-1,5),(.12,0,0),.7)
    # the eyes: 30 x 10.5 mm, the outer corner 1.5 mm higher
    for R,s in ((ER_,-1),(EL_,1)):
        c=v[R].mean(0);q=v[R]-c;q[:,0]*=1.10;up=q[:,1]>0;q[:,1]*=np.where(up,1.55,1.28);q[:,1]+=.05*q[:,0]*s;v[R]=c+q
        E=EYE*[s,1,1];w=v[R]-E;r=np.linalg.norm(w,axis=1);tgt=ER+.17;xy=np.hypot(w[:,0],w[:,1]);z=np.sqrt(np.maximum(tgt**2-xy**2,.36));v[R,2]=E[2]+np.where(xy<tgt-.05,z,np.maximum(z,.55))
    # the lids' crease (upper), and the skin round the eye laid on the ball
    for (cr,s) in (((247,30,29,27,28,56,190),-1),((467,260,259,257,258,286,414),1)):
        c=v[[ER_,EL_][s>0]].mean(0)
        for k,i in enumerate(cr):v[i,1]+=.20*np.sin((k+.6)/7.2*np.pi);E=EYE*[s,1,1];d=v[i]-E;v[i]=E+d/np.linalg.norm(d)*max(ER+.24,min(np.linalg.norm(d),ER+.42))
    # the lips closed: the inner lines meet
    for a,b in zip(LI[1:10],LI[19:10:-1]):
        m=(v[a]+v[b])/2;m[1]=-4.22-.0*abs(m[0])+.03*np.cos(m[0]*1.6);d=v[a,1]-v[b,1]
        v[a]=[v[a,0],m[1]-.02,m[2]+.10];v[b]=[v[b,0],m[1]+.02,m[2]+.14]
    for i in (78,308):v[i,1]=-4.27
    for i in (61,291):v[i,1]=-4.29
    for i,t in zip(LM,range(20)):
        if t in(0,10):v[i,1]=-4.28
    v=trim(v)*1.;v[ER_+EL_]=v[ER_+EL_]*1.
    f=np.array([t for t in f if not(all(a in ER_ for a in t) or all(a in EL_ for a in t) or all(a in LI for a in t))])
    return v,f
def rims(v,f):
    """the lids' edge (2 mm to the ball), and the lips' inside, as more rings of the cage"""
    v=list(v);f=list(map(list,f));n0=len(v);info={}
    ed={};
    for t in f:
        for k in range(3):ed[(t[k],t[(k+1)%3])]=1
    def ring(R,fn,name):
        P=np.array([v[i] for i in R]);Q=fn(P,R);b=len(v);v.extend(list(Q));n=len(R);rv=(R[0],R[1]) in ed
        for k in range(n):
            a,c,A,C=R[k],R[(k+1)%n],b+k,b+(k+1)%n;f.extend([[c,a,A],[c,A,C]] if rv else [[a,c,C],[a,C,A]])
        q=list(range(b,b+n));info[name]=q;return q
    for R,s,nm in ((ER_,-1,'R'),(EL_,1,'L')):
        E=EYE*[s,1,1];c=np.array([v[i] for i in R]).mean(0)
        def a(P,R_,k=.03,t=.0):
            d=P-E;r=np.linalg.norm(d,axis=1,keepdims=True);Q=E+d/r*np.minimum(r,ER+k);Q[:,:2]+=(c[:2]-Q[:,:2])*np.array([.02,.05]);return Q
        r1=ring(R,lambda P,q:a(P,q),'lid1'+nm);ring(r1,lambda P,q:E+(P-E)*[1.05,1.5,1]-[0,0,.42],'lid2'+nm)
    m1=ring(LI,lambda P,q:P*[.97,1,1]+[0,0,-.42]+np.c_[np.zeros(20),[0]+[-.03]*9+[0]+[.03]*9,np.zeros(20)],'lip1')
    m2=ring(m1,lambda P,q:P*[.95,1,1]+[0,0,-.5]+np.c_[np.zeros(20),[0]+[-.9]*9+[0]+[.9]*9,np.zeros(20)],'lip2')
    ring(m2,lambda P,q:P*[.95,1.0,1]+[0,0,-2.2],'lip3')
    return np.array(v),np.array(f),info
def shapes(v,f,info):
    """movements of the cage: blinks, a smile, and the mouth's shapes for speech (A open, O round, E wide, M pressed)"""
    S={};near=lambda c,r:np.exp(-(((v-np.asarray(c,float))/r)**2).sum(1))
    for s,nm,R,cr,cr2 in ((-1,'R',ER_,(247,30,29,27,28,56,190),(113,225,224,223,222,221,189)),(1,'L',EL_,(467,260,259,257,258,286,414),(342,445,444,443,442,441,413))):
        D=np.zeros_like(v);E=EYE*[s,1,1];lo=dict(zip(R[9:],R[7:0:-1]))       # (upper lid's point -> the lower's facing it)
        l1=dict(zip(R,info['lid1'+nm]));l2=dict(zip(R,info['lid2'+nm]))
        for a,b in lo.items():
            t=v[b]*.86+v[a]*.14;t=t.copy();t[1]-=.02;d=t-E;t=E+d/np.linalg.norm(d)*np.linalg.norm(v[a]-E);D[a]=t-v[a]+[0,0,.02]
            q=v[l1[b]]*.86+v[l1[a]]*.14;d=q-E;q=E+d/np.linalg.norm(d)*(ER+.05);D[l1[a]]=q-v[l1[a]];D[l2[a]]=D[l1[a]]*.6;D[b]=[0,.09*np.sin(np.pi*(v[b,0]-v[R[0],0])/(v[R[8],0]-v[R[0],0])),0];D[l1[b]]=D[b]
        for i in cr:
            k=.55;d=v[i]+[0,-.75*k,0]-E;D[i]=E+d/np.linalg.norm(d)*(ER+.25)-v[i]
        for i in cr2:D[i]=[0,-.12,0]
        S['Blink_'+nm]=D
    up=lambda i:LI.index(i)>10
    def mouth(fn):
        D=np.zeros_like(v);
        for i in range(len(v)):D[i]=fn(v[i])
        return D
    U=set(LI[11:]+LM[11:]+LO[11:]);Lw=set(LI[1:10]+LM[1:10]+LO[1:10]);
    for nm in('lip1','lip2','lip3'):Lw|=set(info[nm][1:10]);U|=set(info[nm][11:])
    side=np.array([1 if i in U else -1 if i in Lw else 0 for i in range(len(v))])
    y=v[:,1];x=v[:,0];z=v[:,2];mw=np.exp(-((x/3.6)**2+((y+4.3)/2.4)**2))*(z>1);low=np.where(side==1,0,np.where(side==-1,1,1/(1+np.exp((y+4.45)/.28))))*np.clip((z+3)/3.5,0,1)**.8*np.exp(-np.maximum(0,np.abs(x)-4)/2.2)
    def jaw(a):
        """the jaw turned about the hinge by a degrees"""
        a=np.radians(a);c=V(0,.6,-2.0);q=v-c;Q=np.stack([q[:,0],q[:,1]*np.cos(a)-q[:,2]*np.sin(a),q[:,1]*np.sin(a)+q[:,2]*np.cos(a)],1)+c;return (Q-v)*low[:,None]
    cor=lambda r=1.1:np.exp(-(((np.abs(x)-2.5)/r)**2+((y+4.3)/r)**2))*(z>1.5)
    c=cor(1.35);D=np.zeros_like(v);D[:,0]+=np.sign(x)*c*.62;D[:,1]+=c*.52;D[:,2]-=c*.42;ck=np.exp(-(((np.abs(x)-4.1)/1.6)**2+((y+.6)/1.5)**2))*(z>0);D[:,1]+=ck*.32;D[:,2]+=ck*.22;D[:,1]+=mw*.05;D[:,2]-=mw*.12
    for R in (ER_,EL_):
        for i in R[1:8]:D[i,1]+=.09
    S['Smile']=D
    S['A']=jaw(9.5);D=jaw(5);D[:,0]-=x*mw*.42;D[:,2]+=mw*.38;S['O']=D;D=jaw(3.5);D[:,0]+=np.sign(x)*c*.38;D[:,2]-=c*.2;D+=np.c_[0*x,np.where(side==1,.10,0),0*x];S['E']=D
    D=np.zeros_like(v);D[:,2]-=mw*np.where(side!=0,.16,.05);D[:,1]+=np.where(side==1,-.05,np.where(side==-1,.05,0));S['M']=D
    D=np.zeros_like(v);b=np.exp(-(((np.abs(x)-2.8)/2.2)**2+((y-4.6)/1.0)**2))*(z>2);D[:,1]+=b*.42;S['Brows']=D
    return S
def build(n=3):
    """-> levels: [(vertices,faces)] of 0..n subdivisions, the matrices, the shapes per level"""
    v,f=cage();c,f,info=rims(v,f);Ms=[];F=[f];nn=len(c)
    for k in range(n):M,ff=loop(nn,F[-1]);Ms.append(M);F.append(ff);nn=M.shape[0]
    # (the cage is moved until the smooth surface goes through the points)
    T=c.copy();P=Ms[0];[P:=m@P for m in Ms[1:]];P0=P[:len(c)];b=np.zeros(len(c),bool)
    for _ in range(12):c=c+(T-P0@c)*.8
    S=shapes(c,f,info);L=[c]
    for m in Ms:L.append(m@L[-1])
    SL={k:[d] for k,d in S.items()}
    for k in SL:
        for m in Ms:SL[k].append(m@SL[k][-1])
    return L,F,SL,info
def normals(v,f):
    a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]];n=np.cross(b-a,c-a);N=np.zeros_like(v)
    for k in range(3):np.add.at(N,f[:,k],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def detail(p,N,low=0,f=None):
    """what is carved into the smooth face (cm); low: only what the light mesh can hold"""
    x=np.abs(p[:,0]);q=np.c_[x,p[:,1],p[:,2]];d=np.zeros(len(p));fr=np.clip(N[:,2]*2,0,1);out=p.copy()
    s,u=seg(q,[(1.28,-.15),(1.72,-.35),(2.02,-.95),(1.88,-1.55),(1.5,-1.95)]);d-=.13*g(s,.17)*np.sin(np.pi*np.clip(u*.9+.08,0,1))          # (the wing of the nose)
    d+=.09*g(np.hypot(x-1.42,(q[:,1]+1.1)*.9),.42)*(q[:,2]>4)
    s,u=seg(q,[(2.05,-.75),(2.75,-2.2),(3.25,-3.6),(3.35,-4.6)]);d-=.055*g(s,.24)*np.sin(np.pi*np.clip(u+.06,0,1));s,u=seg(q,[(2.6,-.6),(3.3,-2.0),(3.85,-3.6)]);d+=.05*g(s,.45)*np.sin(np.pi*u)
    s,u=seg(q,[(.30,-2.25),(.42,-2.8),(.58,-3.25)]);d+=.055*g(s,.16);d-=.055*g(x,.2)*g(q[:,1]+2.75,.5)                                   # (the groove under the nose)
    s,u=seg(q,[(1.75,2.0),(2.3,1.45),(3.2,1.15),(4.2,1.35)]);d-=.05*g(s,.28);s,u=seg(q,[(2.2,1.85),(3.1,1.6),(4.1,1.9)]);d+=.035*g(s,.22)         # (under the eye)
    s,u=seg(q,[(1.95,3.05),(2.45,3.52),(3.2,3.72),(3.95,3.55),(4.55,3.05)]);d-=.11*g(s,.085)*np.sin(np.pi*np.clip(u*.94+.05,0,1))**.5;d+=.05*g(s-.22,.18)*(q[:,1]>3.3)     # (the lid's fold)
    s,u=seg(q,[(1.4,4.35),(2.6,4.75),(4.2,4.65)]);d+=.07*g(s,.42)
    for y,a in ((6.1,.016),(7.0,.014)):d-=a*g(q[:,1]-y-.12*np.cos(q[:,0]*.9),.09)*np.clip(1.2-x/4,0,1)
    d-=.03*g(np.hypot(x-.42,(q[:,1]-4.6)*.45),.14)                                                              # (between the brows)
    s,u=seg(q,[(2.5,-4.28),(2.95,-4.42)]);d-=.05*g(s,.2)
    d+=.03*g(s,.0+.5)*0
    out=out+(d*(1 if not low else 1))[:,None]*N
    # nostrils: two hollows up into the nose from below
    c=np.array([.78,-1.62,6.05]);r=q-c;ax=unit(V(.18,.95,.22));e1=unit(V(.62,-.05,.75));e1=unit(e1-ax*(e1@ax));e2=np.cross(ax,e1);a=np.hypot((r@e1)/.62,(r@e2)/.36);st=lambda t,a,b:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1));dn=st(-N[:,1],-.15,.35)*st(-q[:,1],.75,1.15)*st(q[:,1],-2.35,-1.75)*st(q[:,2],4.8,5.5);k=(1-st(a,.35,1.35))*dn;mv=np.c_[np.sign(p[:,0])*ax[0],np.full(len(p),ax[1]),np.full(len(p),-.12)];out=out+mv*(k*.62)[:,None]
    if f is not None:                       # (the hollows' edges evened)
        import scipy.sparse as sp_;A=sp_.coo_matrix((np.ones(len(f)*3),(f.ravel(),np.roll(f,1,1).ravel())),(len(p),len(p)));A=((A+A.T)>0).astype(float).tocsr();A=sp_.diags(1/np.asarray(A.sum(1)).ravel())@A;h=np.exp(-((np.hypot(np.abs(p[:,0])-.8,p[:,1]+1.75)/.75)**4))*(p[:,2]>4.4)
        for _ in range(26):out=out+(A@out-out)*h[:,None]*.6
    return out,d,k
if __name__=='__main__':
    L,F,S,info=build(3);v,f=L[3],F[3];N=normals(v,f);print([len(a) for a in L],[len(a) for a in F],list(S));v2,_,_=detail(v,N,0,f)
    np.savez(W+'/f0.npz',v=world(v2),f=f)
    import math;t=np.linspace(0,np.pi,40);a=np.linspace(0,2*np.pi,60);sph=np.array([[math.sin(i)*math.cos(j),math.cos(i),math.sin(i)*math.sin(j)] for i in t for j in a]);sf=np.array([[i*60+j,i*60+(j+1)%60,(i+1)*60+j] for i in range(39) for j in range(60)]+[[i*60+(j+1)%60,(i+1)*60+(j+1)%60,(i+1)*60+j] for i in range(39) for j in range(60)])
    ev=np.r_[sph*ER+EYE,sph*ER+EYE*[-1,1,1]];np.savez(W+'/f_eye.npz',v=world(ev),f=np.r_[sf,sf+len(sph)])
    for i,(nm,w) in enumerate((('Blink_L',1),('Smile',1),('A',1),('O',1))):
        w_=v+S[nm][3]*w+(S['Blink_R'][3] if nm=='Blink_L' else 0);w_,_,_=detail(w_,normals(w_,f));np.savez(W+f'/f{i+1}.npz',v=world(w_),f=f)
