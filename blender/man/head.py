# the skull, jaw, ears and nape, on the body's clay; joined to the face along its oval
from sdf import *
import body,face as F
from scipy.spatial import cKDTree
def ear():
    """the left ear, in its own plane: u forward, v up, w out (cm) -> shapes placed on the head"""
    O=V(7.45,.55,-3.55);t=np.radians(14);fl=np.radians(24);up=V(0,np.cos(t),-np.sin(t));fw=V(0,np.sin(t),np.cos(t));out=V(1,0,0);fw=unit(fw*np.cos(fl)-out*np.sin(fl));out=unit(np.cross(up,fw));R=np.array([fw,up,out])
    P=lambda u,v,w=0:F.world(O+R.T@V(u,v,w));c=lambda x:cm(x);q=[]
    from scipy.interpolate import CubicSpline as CS
    def tube(L,k,op='u',m=16):
        L=np.array(L,float);t_=np.linspace(0,len(L)-1,m);D=CS(np.arange(len(L)),L)(t_);return [cone(P(*a[:3]),P(*b[:3]),c(a[3]),c(b[3]),k=k,op=op) for a,b in zip(D[:-1],D[1:])]
    q+=[ell(P(-.55,.55,.25),c([1.35,2.35,.26]),R,k=.008),ell(P(-.05,-1.75,.32),c([.80,1.0,.30]),R,k=.008),ell(P(.35,-.1,-.45),c([1.0,1.9,1.0]),R,k=.012)]
    q+=tube([(.55,.15,.30,.20),(.75,1.2,.45,.24),(.45,2.35,.55,.27),(-.55,2.95,.58,.29),(-1.55,2.45,.62,.29),(-2.0,1.2,.66,.27),(-1.85,-.1,.62,.24),(-1.25,-1.2,.5,.22),(-.7,-1.9,.42,.24)],.0025,m=26)   # the helix
    q+=tube([(-.55,2.0,.42,.16),(-1.1,1.3,.58,.24),(-1.25,.4,.66,.27),(-1.0,-.5,.66,.26),(-.45,-1.05,.62,.25)],.0045,m=14)+tube([(.25,1.75,.40,.16),(-.45,1.45,.50,.18),(-1.05,1.0,.58,.22)],.004,m=8)                      # the antihelix and its leg
    q+=[ell(P(-.15,-.1,.55),c([.72,1.0,.78]),R,k=.0035,op='s'),ell(P(-.1,.85,.6),c([.75,.42,.55]),R,k=.003,op='s'),ell(P(.62,-.28,.45),c([.27,.52,.30]),R,k=.005),ell(P(-.28,-1.12,.55),c([.36,.26,.24]),R,k=.005),ell(P(.18,-.25,.05),c([.33,.42,.6]),R,k=.003,op='s')]
    return q
def clay():
    K=body.clay();w=F.world;c=cm
    K.add(ell(w((0,5.35,-4.45)),c([7.65,8.35,9.55]),k=.02),ell(w((0,3.2,-8.2)),c([6.3,6.3,5.9]),k=.03))
    K.mirror(cone(w((6.0,.3,-3.0)),w((5.35,-4.55,-2.3)),c(1.2),c(1.1),k=.03),cone(w((5.35,-4.55,-2.3)),w((1.9,-8.1,2.9)),c(1.1),c(1.1),k=.025),ell(w((4.9,2.6,-1.5)),c([2.4,4.2,4.2]),k=.03),cone(w((5.2,-3.4,-3.6)),w((2.6,-6.6,-3.5)),c(2.6),c(3.0),k=.04))
    K.add(ell(w((0,-3.6,-1.0)),c([5.2,4.6,4.6]),k=.03),ell(w((0,-7.0,-.6)),c([3.6,1.9,3.2]),k=.035),loft([w((0,-9.5,-5.6)),w((0,-2,-6.6)),w((0,2,-7.2))],[[t]+list(c([a,a,b,b,0,0])) for t,a,b in ((0,4.7,4.0),(.6,5.0,4.4),(1,5.0,4.5))],k=.03))
    K.mirror(*ear());return K
def build(h=.0016,lvl=3):
    """-> the head and body as one surface: verts, faces, and which come from the face's level"""
    K=clay();v,f=K.mesh((-.75,-.012,-.22),(.75,1.92,.48),.0030);v[:,1]=np.maximum(v[:,1],0)
    vh,fh=K.mesh((-.115,1.60,-.14),(.115,1.92,.20),h);return K,(trim(v),f),(trim(vh),fh)
sst=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def fit(vh,L0,OV,n):
    """the skull's skin near the face's edge moved on to it"""
    e=L0[OV];t=cKDTree(vh);d,i=t.query(e);D=e-vh[i];T=cKDTree(vh[i]);dd,k=T.query(vh,k=8);w=np.exp(-(dd/.012)**2)+1e-9;m=(D[k]*w[...,None]).sum(1)/w.sum(1)[:,None];fall=np.exp(-(dd[:,0]/.020)**2)*(1-sst(np.abs(vh[:,0])/F.FS,7.5,8.4)*sst(-F.local(vh)[:,2],2.0,3.4));return vh+m*fall[:,None]
def trim(v):return F.world(F.trim(F.local(v)))
def boundary(f):
    e={}
    for a,b,c in f:
        for p,q in((a,b),(b,c),(c,a)):e[(p,q)]=1
    nx={p:q for p,q in e if (q,p) not in e};out=[]
    while nx:
        s=next(iter(nx));l=[s];p=nx.pop(s)
        while p!=s and p in nx:l.append(p);p=nx.pop(p)
        out.append(l)
    return sorted(out,key=len,reverse=True)
def stitch(v,A,B):
    """triangles between two closed lines of points (A runs one way, B the other), side by side by their nearness"""
    B=B[::-1];n,m=len(A),len(B);d,k=cKDTree(v[B]).query(v[A]);s=int(np.argmin(d));A=A[s:]+A[:s];k=np.roll(k,-s);B=B[k[0]:]+B[:k[0]];k=(k-k[0])%m
    g=[0]                                                     # (for each of A, how far B has come: never back, never a jump)
    for q in k[1:]:g.append(int(q) if g[-1]<=q<=g[-1]+m*.12 else g[-1])
    g.append(m);f=[];j=0
    for i in range(n):
        a,a2=A[i],A[(i+1)%n];h=(j+g[i+1])//2
        while j<h:f.append([a,B[j%m],B[(j+1)%m]]);j+=1
        f.append([a,B[j%m],a2])
        while j<g[i+1]:f.append([a2,B[j%m],B[(j+1)%m]]);j+=1
    return f
def join(vb,fb,vf,ff,gap=.0022):
    """a hole cut in the head for the face, and the two sewn"""
    bl=boundary(ff);bf=bl[0];e=vf[bf];t=cKDTree(e);C=F.world((0,-.2,-9));
    # (inside the oval, seen from the head's middle: by angle about the axis forward)
    ax=unit(V(0,-.02,1));e1=V(1,0,0);e2=np.cross(ax,e1);ang=lambda p:((lambda q:(np.arctan2(q@e2,q@e1),np.arccos(np.clip(q@ax/np.linalg.norm(q,axis=1),-1,1))))(p-C));ta,tr=ang(e);o=np.argsort(ta);TA=np.r_[ta[o]-2*np.pi,ta[o],ta[o]+2*np.pi];TR=np.tile(tr[o],3)
    a,r=ang(vb);ins=(r<np.interp(a,TA,TR))&(vb[:,2]>np.interp(a,TA,np.tile(e[o][:,2],3))-.002);d,_=t.query(vb);ins&=vb[:,1]>1.60
    kill=ins|(d<gap);keep=~kill[fb].any(1);g=fb[keep]
    # (only the big piece)
    import scipy.sparse as sp;from scipy.sparse.csgraph import connected_components as cc
    n,l=cc(sp.coo_matrix((np.ones(len(g)*2),(np.r_[g[:,0],g[:,1]],np.r_[g[:,1],g[:,2]])),(len(vb),len(vb))),directed=False);big=np.bincount(l[g[:,0]]).argmax();g=g[l[g[:,0]]==big]
    # (no corner hanging by a point)
    for _ in range(4):
        ed={}
        for p in g:
            for k in range(3):q=(min(p[k],p[(k+1)%3]),max(p[k],p[(k+1)%3]));ed[q]=ed.get(q,0)+1
        bad=np.array([sum(ed[(min(p[k],p[(k+1)%3]),max(p[k],p[(k+1)%3]))]==1 for k in range(3))>=2 for p in g]);
        if not bad.any():break
        g=g[~bad]
    bb=[b for b in boundary(g) if vb[b][:,1].min()>1.60][0];n=len(vf);v=np.r_[vf,vb];S=stitch(v,bf,[n+i for i in bb]);f=np.r_[ff,g+n,np.array(S)]
    el=np.linalg.norm(v[np.array(S)]-v[np.roll(S,1,1)],axis=2);print('seam edges mm',np.percentile(el*1000,[50,99,100]).round(1))
    d,_=t.query(v);k=np.exp(-(d/.0065)**2);k[d>.02]=0;k[:n]*=.45;A=sp.coo_matrix((np.ones(len(f)*6),(np.r_[f[:,0],f[:,1],f[:,2],f[:,1],f[:,2],f[:,0]],np.r_[f[:,1],f[:,2],f[:,0],f[:,0],f[:,1],f[:,2]])),(len(v),len(v))).tocsr();A=sp.diags(1/np.maximum(1,A.sum(1).A1 if hasattr(A.sum(1),'A1') else np.asarray(A.sum(1)).ravel()))@A
    for _ in range(40):v=v+(A@v-v)*k[:,None]*.6
    return v,f,len(S)
if __name__=='__main__':
    import time;t=time.time();L,Fs,S,info=F.build(3);vf=L[3];ff=Fs[3];vf2,_,_=F.detail(vf,F.normals(vf,ff),0,ff);vf2=F.world(vf2)
    K=clay();vh,fh=K.mesh((-.115,1.60,-.14),(.115,1.92,.20),.0016);bl=boundary(ff)[0];vh=fit(vh,vf2,bl,0);v,f,n=join(vh,fh,vf2,ff);print(len(v),len(f),'seam',n,round(time.time()-t,1),'s');np.savez(W+'/head.npz',v=v,f=f)
