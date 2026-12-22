# sculpting with distance fields: rounded shapes along the bones, joined softly (numpy); the clay of body.py and head.py
# Space: the game's skeleton (assets/people/M.glb: 1.90 tall, y up, z forward, x to his left). cm() is a real centimetre of a man 1.75 tall
import os,sys,json,struct,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));W=os.environ.get('MAN_WORK',HERE+'/work');ROOT=HERE+'/../..'
cm=lambda v:np.asarray(v,float)*.0108571
V=lambda *a:np.array(a,float)
def smin(a,b,k):
    h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k):return -smin(-a,-b,k)
unit=lambda v:v/np.linalg.norm(v)
class Shape:       # (f(points)->distance, a box round it)
    def __init__(s,f,lo,hi,k=0,op='u'):s.f,s.lo,s.hi,s.k,s.op=f,np.asarray(lo,float),np.asarray(hi,float),k,op
def cone(a,b,ra,rb,k=.01,op='u'):
    a,b=np.asarray(a,float),np.asarray(b,float);d=b-a;L=d@d+1e-12;l=np.sqrt(L);s=(rb-ra)/l
    def f(p):
        q=p-a;t=q@d/l;r=np.sqrt(np.maximum((q*q).sum(1)-t*t,0));t2=np.clip(t+r*s/np.sqrt(max(1e-6,1-s*s)),0,l);return np.hypot(r,t-t2)-(ra+s*t2)
    m=max(ra,rb);return Shape(f,np.minimum(a,b)-m,np.maximum(a,b)+m,k,op)
def ell(c,r,R=None,k=.01,op='u'):
    """an ellipsoid; R: rows are its axes"""
    c,r=np.asarray(c,float),np.asarray(r,float);R=np.eye(3) if R is None else np.asarray(R,float)
    def f(p):
        q=(p-c)@R.T;a=np.linalg.norm(q/r,axis=1);b=np.linalg.norm(q/(r*r),axis=1);return np.where(b>1e-9,a*(a-1)/np.maximum(b,1e-9),-r.min())
    e=np.sqrt(((R*r[:,None])**2).sum(0));return Shape(f,c-e,c+e,k,op)
def frame(y,z):
    """axes with y along the first and z towards the second"""
    y=unit(np.asarray(y,float));z=np.asarray(z,float);z=unit(z-y*(z@y));return np.array([np.cross(y,z),y,z])
def loft(path,secs,up=(0,0,1),k=.01,op='u',n=2.):
    """sections along a line of points: secs rows [t in 0..1 of the length, half width -, half width +, depth back, depth front, shift x, shift z]"""
    P=np.asarray(path,float);sg=np.linalg.norm(np.diff(P,axis=0),axis=1);T=np.r_[0,np.cumsum(sg)];L=T[-1];S=np.asarray(secs,float);from scipy.interpolate import PchipInterpolator as PC
    # (a fine polyline, so that a bend is round)
    ft=np.linspace(0,L,48);C=np.stack([PC(T,P[:,j])(ft) if len(P)>2 else np.interp(ft,T,P[:,j]) for j in range(3)],1);D=np.gradient(C,axis=0);D/=np.linalg.norm(D,axis=1,keepdims=True)
    F=[frame(d,up) for d in D];X=np.array([f[0] for f in F]);Z=np.array([f[2] for f in F]);I=[PC(S[:,0]*L,S[:,j],extrapolate=False) for j in range(1,7)]
    from scipy.spatial import cKDTree
    tr=cKDTree(C)
    def f(p):
        _,i=tr.query(p);i2=np.clip(np.where(((p-C[i])*D[i]).sum(1)>0,i+1,i-1),0,47);e=C[i2]-C[i];u=np.clip(((p-C[i])*e).sum(1)/np.maximum((e*e).sum(1),1e-12),0,1)[:,None]
        c=C[i]+e*u;x=X[i]*(1-u)+X[i2]*u;z=Z[i]*(1-u)+Z[i2]*u;t=ft[i]*(1-u[:,0])+ft[i2]*u[:,0];w0,w1,d0,d1,sx,sz=[np.nan_to_num(g(np.clip(t,S[0,0]*L,S[-1,0]*L))) for g in I]
        q=p-c;a=(q*x).sum(1)-sx;b=(q*z).sum(1)-sz;dd=np.where(i==0,((p-C[0])*D[0]).sum(1),np.where(i==47,((p-C[47])*D[47]).sum(1),0));wa=np.where(a>0,w1,w0);wb=np.where(b>0,d1,d0)
        u_=np.abs(a)/wa;v_=np.abs(b)/wb;r=(u_**n+v_**n)**(1/n)+1e-9;g=np.hypot((u_/r)**(n-1)/wa,(v_/r)**(n-1)/wb);d=(r-1)/np.maximum(g,1e-6);d=np.maximum(d,-np.minimum(wa,wb))
        out=((i==0)&(dd<0))|((i==47)&(dd>0));return np.where(out,np.hypot(np.maximum(d,0),dd)+np.minimum(d,0),d)
    m=S[:,1:5].max()+np.abs(S[:,5:]).max();return Shape(f,C.min(0)-m,C.max(0)+m,k,op)
class Clay:
    def __init__(s):s.L=[]
    def add(s,*q):s.L+=q;return s
    def mirror(s,*q):         # (the same on both sides)
        for a in q:s.L+=[a,Shape(lambda p,f=a.f:f(p*[-1,1,1]),[-a.hi[0],a.lo[1],a.lo[2]],[-a.lo[0],a.hi[1],a.hi[2]],a.k,a.op)]
        return s
    def __call__(s,p):
        p=np.asarray(p,float);out=np.empty(len(p))
        for i in range(0,len(p),400000):
            q=p[i:i+400000];d=np.full(len(q),.08);lo,hi=q.min(0),q.max(0)
            for a in s.L:
                m=a.k+.03
                if (a.lo-m>hi).any() or (a.hi+m<lo).any():continue
                w=((q>a.lo-m)&(q<a.hi+m)).all(1)
                if not w.any():continue
                v=a.f(q[w]);d[w]=smin(d[w],v,max(a.k,1e-5)) if a.op=='u' else smax(d[w],-v,max(a.k,1e-5))
            out[i:i+400000]=d
        return out
    def on(s,o,d,far=.4):
        """the outermost point of the surface on a ray from outside: o, towards d"""
        d=unit(np.asarray(d,float));t=np.linspace(0,far,600);v=s(np.asarray(o,float)+t[:,None]*d);i=np.argmax(v<0);assert v[i]<0,('missed',o,d);t0,t1=t[i-1],t[i];a,b=v[i-1],v[i];return np.asarray(o,float)+d*(t0+(t1-t0)*a/(a-b))
    def grad(s,p,e=.0008):
        g=np.stack([s(p+np.eye(3)[j]*e)-s(p-np.eye(3)[j]*e) for j in range(3)],1);return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
    def mesh(s,lo,hi,h,b=24):
        """the surface as triangles: only blocks near it are worked out"""
        from skimage.measure import marching_cubes as MC
        lo,hi=np.asarray(lo,float),np.asarray(hi,float);n=((np.ceil((hi-lo)/h).astype(int)+b-1)//b)*b+1;G=np.full(n,.05,np.float32);B=np.stack(np.meshgrid(*[np.arange(0,m-1,b) for m in n],indexing='ij'),-1).reshape(-1,3)
        c=s(lo+(B+b/2)*h);B=B[np.abs(c)<b*h*.95+.012];o=np.stack(np.meshgrid(*[np.arange(b+1)]*3,indexing='ij'),-1).reshape(-1,3)
        cin=s(lo+(np.stack(np.meshgrid(*[np.arange(0,m-1,b) for m in n],indexing='ij'),-1).reshape(-1,3)+b/2)*h)
        for q in np.stack(np.meshgrid(*[np.arange(0,m-1,b) for m in n],indexing='ij'),-1).reshape(-1,3)[cin<=-(b*h*.95+.012)]:G[q[0]:q[0]+b+1,q[1]:q[1]+b+1,q[2]:q[2]+b+1]=-.05
        for q in B:G[q[0]:q[0]+b+1,q[1]:q[1]+b+1,q[2]:q[2]+b+1]=s(lo+(q+o)*h).reshape(b+1,b+1,b+1)
        v,f,_,_=MC(G,0,spacing=(h,h,h));return v+lo,f
def rig():
    """the game's skeleton: names, parents, rest world matrices (4x4)"""
    b=open(ROOT+'/city/assets/people/M.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);N=J['nodes'];par={c:i for i,x in enumerate(N) for c in x.get('children',[])}
    def loc(x):
        q=x.get('rotation',[0,0,0,1]);a,b_,c,d=q;M=np.eye(4);M[:3,:3]=np.array([[1-2*(b_*b_+c*c),2*(a*b_-c*d),2*(a*c+b_*d)],[2*(a*b_+c*d),1-2*(a*a+c*c),2*(b_*c-a*d)],[2*(a*c-b_*d),2*(b_*c+a*d),1-2*(a*a+b_*b_)]])*np.array(x.get('scale',[1,1,1]));M[:3,3]=x.get('translation',[0,0,0]);return M
    G={}
    def w(i):
        if i not in G:G[i]=(w(par[i]) if i in par else np.eye(4))@loc(N[i])
        return G[i]
    js=J['skins'][0]['joints'];return [N[i]['name'] for i in js],{N[i]['name']:N[par[i]]['name'] if i in par else None for i in js},{N[i]['name']:w(i) for i in js}
