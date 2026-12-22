# the wardrobe: every swappable part of the street people (body, tops, bottoms, shoes, hair, beard, hats, glasses, bags)
# fitted to each sex's base mesh in every build -> parts_<sex>.npz (three levels of detail; which faces each garment hides)
import os,sys,re,json,math,glob,numpy as np,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SRCD=os.path.dirname(os.path.abspath(__file__));WK=os.environ.get('PEOPLE_WORK',SRCD);D=WK+'/dl/mhx/opt/makehuman/data/'
Z=np.load(WK+'/bodies.npz');BN=json.loads(str(Z['bones']));GR=json.loads(str(Z['groups']));SHAPES=['base','slim','heavy','musc','old','afr','asi','fa','fb','fc'];nS=len(SHAPES)
SEX=sys.argv[-1];S=np.stack([Z[SEX+'_'+k] for k in SHAPES]).astype(np.float64);BW=Z[SEX+'_w'].astype(np.float64);J={b:v for b,v in zip(BN,Z[SEX+'_J'])};bi={b:i for i,b in enumerate(BN)}
def tile(i,j,n=4):return (i/n,j/n,1/n)
TL={'A':tile(0,0),'B':tile(1,0),'C':tile(2,0),'D':tile(3,0),'E':tile(0,1),'F':tile(1,1),'G':tile(2,1),'H':tile(3,1),'I':tile(0,2),'P':tile(1,3),'Q':tile(2,3),'R':tile(3,3),
    'sneak':tile(2,4,8),'leath':tile(3,4,8),'misc':tile(2,5,8),'misc2':tile(3,5,8),'short01':tile(4,4,8),'short02':tile(5,4,8),'afro01':tile(4,5,8),'long01':tile(5,5,8),'bob01':tile(6,4,8),'bob02':tile(7,4,8),
    'braid01':tile(6,5,8),'ponytail01':tile(7,5,8),'short04':tile(0,6,8),'short03':tile(1,6,8),'beard':tile(0,7,8),'sand':tile(1,7,8),'eye':tile(2,14,16),'lash':tile(3,14,16)}
# fabrics (the detail texture's cells) and their real width in metres
CELL=dict(jersey=0,denim=1,poplin=2,pique=3,fleece=4,leather=5,skin=6,linen=7);CW=dict(jersey=.13,denim=.10,poplin=.14,pique=.14,fleece=.14,leather=.2,skin=.05,linen=.14)
class M:      # P [shapes,v,3], W [v,bones], F faces (3 or 4 corners), U their uvs (0..1 in the tile, v down)
    def __init__(s,P,W,F,U):s.P,s.W,s.F,s.U=P,W,F,U
    def sub(s,keep):
        F=[f for f,k in zip(s.F,keep) if k];U=[u for u,k in zip(s.U,keep) if k];us=np.unique([i for f in F for i in f]);r=-np.ones(s.P.shape[1],int);r[us]=np.arange(len(us))
        return M(s.P[:,us],s.W[us],[[int(r[i]) for i in f] for f in F],U)
    def tri(s):
        F,U=[],[]
        for f,u in zip(s.F,s.U):
            for i in range(1,len(f)-1):F.append([f[0],f[i],f[i+1]]);U.append([u[0],u[i],u[i+1]])
        return M(s.P,s.W,F,U)
    def nor(s,k=0):
        p=s.P[k];n=np.zeros_like(p);f=np.array([list(q)+[q[0]]*(4-len(q)) for q in s.F]);a=np.cross(p[f[:,2]]-p[f[:,0]],p[f[:,3]]-p[f[:,1]])
        t=f[:,3]==f[:,0];a[t]=np.cross(p[f[t,1]]-p[f[t,0]],p[f[t,2]]-p[f[t,0]])
        for i in range(4):
            q=np.ones(len(f),bool) if i<3 else ~t;np.add.at(n,f[q,i],a[q])
        return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
    def push(s,d):             # d: metres along the normal (a number, or one per vertex)
        s.P=np.stack([s.P[k]+s.nor(k)*(d if np.isscalar(d) else np.asarray(d)[:,None]) for k in range(nS)]);return s
    def clip(s,f):             # keeps f>0, cutting the triangles
        t=s.tri();P=[t.P[:,i] for i in range(t.P.shape[1])];W=list(t.W);F,U=[],[];mk={}
        def cut(a,b,ua,ub):
            w=f[a]/(f[a]-f[b]);k=(min(a,b),max(a,b))
            if k not in mk:mk[k]=len(P);P.append(P[a]*(1-w)+P[b]*w);W.append(W[a]*(1-w)+W[b]*w)
            return mk[k],[ua[0]*(1-w)+ub[0]*w,ua[1]*(1-w)+ub[1]*w]
        for q,u in zip(t.F,t.U):
            o,ou=[],[]
            for i in range(3):
                a,b=q[i],q[(i+1)%3]
                if f[a]>0:o.append(a);ou.append(u[i])
                if (f[a]>0)!=(f[b]>0):
                    v,uv=cut(a,b,u[i],u[(i+1)%3]);o.append(v);ou.append(uv)
            if len(o)>=3:F.append(o);U.append(ou)
        r=M(np.stack(P,1),np.stack(W),F,U);return r.sub([1]*len(F)).tri()
    def rim(s,t):              # the cloth's thickness at its openings
        E={}
        for f,u in zip(s.F,s.U):
            for i in range(len(f)):
                a,b=f[i],f[(i+1)%len(f)];E.setdefault((min(a,b),max(a,b)),[]).append((a,b,u[i],u[(i+1)%len(f)]))
        ed=[v[0] for v in E.values() if len(v)==1];vs=sorted({i for a,b,_,_ in ed for i in (a,b)});n0=s.P.shape[1];ix={v:n0+k for k,v in enumerate(vs)}
        s.P=np.concatenate([s.P,np.stack([s.P[k][vs]-s.nor(k)[vs]*t for k in range(nS)])],1);s.W=np.concatenate([s.W,s.W[vs]])
        for a,b,ua,ub in ed:s.F.append([b,a,ix[a],ix[b]]);s.U.append([ub,ua,ua,ub])
        return s
def add(*ms):
    P,W,F,U,n=[],[],[],[],0
    for m in ms:P.append(m.P);W.append(m.W);F+=[[i+n for i in f] for f in m.F];U+=m.U;n+=m.P.shape[1]
    return M(np.concatenate(P,1),np.concatenate(W),F,U)
def mh(p,keep=None):            # a MakeHuman piece, on every shape
    q=glob.glob(D+p+'/*.mhclo');q=[x for x in q if 'cocked' not in x][0];sc={};V=[];on=0;ob=None
    for l in open(q):
        s=l.split()
        if not s:
            if V:break
            continue
        if s[0] in('x_scale','y_scale','z_scale'):sc[s[0][0]]=(int(s[1]),int(s[2]),float(s[3]))
        if s[0]=='obj_file':ob=s[1]
        if s[0]=='verts':on=1;continue
        if on:
            if not re.match(r'^-?\d+$',s[0]):
                if V:break
                continue
            V.append((int(s[0]),0,0,1.,0.,0.,0.,0.,0.) if len(s)==1 else tuple(map(int,s[:3]))+tuple(map(float,s[3:9])))
    V=np.array(V);ix=V[:,:3].astype(int);w=V[:,3:6];o=V[:,6:9];P=[]
    for k in range(nS):
        c=S[k];f=lambda a,ax:abs(c[a[0]][ax]-c[a[1]][ax])*10/a[2]
        s3=np.array([f(sc['x'],0),f(sc['z'],1),f(sc['y'],2)]) if sc else np.ones(3)
        P.append((c[ix]*w[:,:,None]).sum(1)+np.stack([o[:,0],-o[:,2],o[:,1]],1)*s3*.1)
    F,U,vt=[],[],[]
    for l in open(os.path.dirname(q)+'/'+ob):
        if l[:3]=='vt ':a=l.split();vt.append((float(a[1]),1-float(a[2])))
        elif l[:2]=='f ':
            a=[x.split('/') for x in l.split()[1:]];F.append([int(x[0])-1 for x in a]);U.append([vt[int(x[1])-1] for x in a])
    m=M(np.stack(P),(BW[ix]*w[:,:,None]).sum(1),F,U)
    if keep:m=m.sub([keep(*np.mean(u,0)) for u in U])
    return m
# ---- the body itself
fc=Z['faces'];isb=np.zeros(S.shape[1],bool);isb[GR['body']]=1
bf=[i for i,f in enumerate(fc) if all(isb[j] for j in f if j>=0)]
BODY=M(S,BW,[[int(j) for j in fc[i] if j>=0] for i in bf],[[(float(u[0]),1-float(u[1])) for u in Z['fuv'][i][:(4 if fc[i][3]>=0 else 3)]] for i in bf]).sub([1]*len(bf))
grp={}
us=np.unique([int(j) for i in bf for j in fc[i] if j>=0]);r=-np.ones(S.shape[1],int);r[us]=np.arange(len(us))
for g in('lips','scalp','ears'):grp[g]=np.array([r[i] for i in GR[g]])
b0=BODY.P[0];bn=BODY.nor();lip=b0[grp['lips']].mean(0);EL=S[0][GR['helper-l-eye']].mean(0);ER=S[0][GR['helper-r-eye']].mean(0)
if EL[0]<0:EL,ER=ER,EL
bvb=BVHTree.FromPolygons([Vector(v) for v in b0],BODY.F)
def near(p):return int(np.argmin(((b0-p)**2).sum(1)))
def body_like(P0,F,U,W=None,rigid=None):     # new geometry in the base's space: follows the nearest skin in every build
    ix=np.array([near(p) for p in P0]) if rigid is None else np.full(len(P0),rigid);d=BODY.P[:,ix]-BODY.P[0][ix]
    if rigid is not None:pass
    w=BODY.W[ix] if W is None else np.tile(W,(len(P0),1));return M(P0[None]+d,w,F,U)
def upper(m,up=1):            # a suit's shirt (up) or its trousers, by its loose pieces
    n=m.P.shape[1];r=list(range(n))
    def f(i):
        while r[i]!=i:r[i]=r[r[i]];i=r[i]
        return i
    for q in m.F:
        for i in q[1:]:r[f(i)]=f(q[0])
    c=np.array([f(i) for i in range(n)]);z=m.P[0][:,2];t={k:z[c==k].max()>J['thigh_L'][2]+.25 or z[c==k].min()>J['thigh_L'][2]+.06 for k in set(c.tolist())}
    return m.sub([t[c[q[0]]]==bool(up) for q in m.F])
def bw(**k):
    w=np.zeros(len(BN))
    for a,v in k.items():w[bi[a]]=v
    return w
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def cast(o,d,mx=1.):
    h=bvb.ray_cast(Vector(o)+Vector(d)*mx,-Vector(d),mx);return np.array(h[0]) if h[0] else None
Pd={}                          # name -> (mesh, dict(tile, cell, slot, kind))
def part(n,m,kind,tile_,cell,**k):Pd[n]=(m,dict(kind=kind,tile=tile_,cell=cell,**k));return m
def cp(m):return M(m.P.copy(),m.W.copy(),[list(f) for f in m.F],[list(u) for u in m.U])
UA=J['upperarm_L'];HIP=J['thigh_L'];KN=J['calf_L'];AN=J['foot_L'];NK=J['neck']
top6=lambda x,y:y<.425
# ---- tops
TEE=mh('clothes/male_casualsuit06',top6)
def drape(m,k=1.):             # room at the waist: the cloth hangs off the chest
    z=m.P[0][:,2];return m.push(.004+.006*k*sm(UA[2]-.12,HIP[2]+.05,z)*(1-m.W[:,[bi['upperarm_L'],bi['upperarm_R']]].sum(1)))
TEE=drape(TEE,1. if SEX=='M' else .6)
part('tee',cp(TEE).rim(.004),'top','A','jersey')
part('print1',cp(TEE).rim(.004),'top','B','jersey');part('print2',cp(TEE).rim(.004),'top','C','jersey');part('stripes',cp(TEE).rim(.004),'top','D','jersey')
def loop(m,pick):              # an opening's ring of vertices in order
    E={}
    for f in m.F:
        for i in range(len(f)):
            a,b=f[i],f[(i+1)%len(f)];k=(min(a,b),max(a,b));E[k]=None if k in E else (a,b)
    nx={v[0]:v[1] for v in E.values() if v};L=[]
    while nx:
        a=next(iter(nx));q=[]
        while a in nx:q.append(a);a=nx.pop(a)
        L.append(q)
    return max(L,key=lambda q:pick(m.P[0][q]))
def collar(m,h=.026,out=.010,dip=.028,tileuv=(.76,.5,.2,.1)):
    q=loop(m,lambda p:p[:,2].mean()+len(p)*1e-5-abs(p[:,0].mean())*3);n=len(q);c=m.P[0][q].mean(0);a=np.array([math.atan2(m.P[0][i][0]-c[0],-(m.P[0][i][1]-c[1])) for i in q]);q=[q[i] for i in np.argsort(a)];a=np.sort(a)
    fr=np.exp(-(a/.75)**2);rows=[]
    for dz,ro in ((0,0),(h*.6,.001),(h,.0035),(h*.8,.0095),(-dip*.25,.016),(None,.020)):
        R=[]
        for k in range(nS):
            p=m.P[k][q].copy();cc=p.mean(0);d=p-cc;d[:,2]=0;d/=np.linalg.norm(d,axis=1,keepdims=True);z=np.full(n,dz) if dz is not None else -(dip*(.35+.75*fr))
            p+=d*(ro-.006*(dz is not None and dz>0));p[:,2]+=z;p[:,1]-=fr*(.008 if dz is None else 0);R.append(p)
        rows.append(np.stack(R))
    P=np.concatenate(rows,1);W=np.concatenate([m.W[q]]*6);F,U=[],[];u0,v0,uw,vh=tileuv
    for j in range(5):
        for i in range(n-1):
            F.append([j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i]);U.append([(u0+uw*x/n,v0+vh*y/5) for x,y in((i,j),(i+1,j),(i+1,j+1),(i,j+1))])
    return M(P,W,F,U)
def both(m):                   # seen from both sides
    q=cp(m);q.F=[f[::-1] for f in q.F];q.U=[u[::-1] for u in q.U];return add(m,q)
part('polo',add(cp(TEE).rim(.004),both(collar(TEE))),'top','E','pique')
SW=upper(mh('clothes/male_casualsuit02'));w=SW.W[:,[bi['lowerarm_L'],bi['lowerarm_R'],bi['hand_L'],bi['hand_R']]].sum(1)
z=SW.P[0][:,2];zb=z.min();SW.push(.004+.010*sm(zb+.03,zb+.10,z)*(1-w)+.006*w)
part('sweat',cp(SW).rim(.006),'top','G','fleece');part('sweat2',cp(SW).rim(.006),'top','Q','fleece')
BT=upper(mh('clothes/male_casualsuit03'))
part('shirt',cp(BT).push(.004).rim(.003),'top','F','poplin');part('check',cp(BT).push(.004).rim(.003),'top','P','poplin');part('floral',cp(BT).push(.004).rim(.003),'top','R','linen')
# the vest: the tee cut by its scoop and armholes
T2=mh('clothes/male_casualsuit06',top6).tri();T2=drape(T2,.5)
for _ in range(1):             # (finer triangles, so that the cut runs smoothly)
    pass
p=T2.P[0];x,y,zz=abs(p[:,0]),p[:,1],p[:,2];zt=NK[2]+.0;arm=T2.W[:,[bi['upperarm_L'],bi['upperarm_R']]].sum(1)
zA=UA[2]-.105;fr=y<J['spine03'][1]
xo=np.interp(zz,[zA-.02,zA+.01,zA+.05,zA+.10,UA[2]+.08],[.40,UA[0]-.012,UA[0]-.050,UA[0]-.056,UA[0]-.050]);dn=np.where(fr,.118 if SEX=='M' else .10,.05)
xi=.066*np.sqrt(np.clip((zz-(UA[2]+.055-dn))/(dn),0,1)**.62)-np.where(zz<UA[2]+.055-dn,.03,0)
part('tank',T2.clip(np.minimum(np.minimum(xo-x,x-xi),.55-arm)).rim(.003),'top','A','jersey')
if SEX=='F':
    q=lambda x,y:(y<.42) or (x>.72 and .55<y<.95)
    FT=mh('clothes/female_casualsuit02',lambda x,y:(y<.42 and not(.75<x<.83 and y>.38)) and (y<.40) or (x>.70 and .56<y<.92 and x>.72));part('fitted',FT.push(.003).rim(.003),'top','I','jersey')
    part('blouse',upper(mh('clothes/female_elegantsuit01')).push(.003).rim(.003),'top','H','poplin')
# ---- bottoms
def leg(m):p=m.P[0];return sm(HIP[2]+.02,HIP[2]-.12,p[:,2])
JN=mh('clothes/male_casualsuit06',lambda x,y:y>.425);JN.push(.003+.004*sm(KN[2],AN[2],JN.P[0][:,2]))
part('jeans',cp(JN).rim(.004),'bottom','A','denim')
CH=cp(JN);CH.push(.002+.006*leg(CH)*sm(AN[2]+.02,KN[2],CH.P[0][:,2]));part('chinos',CH.rim(.004),'bottom','B','poplin')
SP=cp(JN);z=SP.P[0][:,2];zh=z.min();SP.push(.004+.011*leg(SP)*sm(zh+.02,zh+.12,z)-.010*(1-sm(zh+.01,zh+.09,z)));part('sweats',SP.rim(.005),'bottom','C','fleece')
SO=cp(JN).tri();z=SO.P[0][:,2];cut=KN[2]+(.055 if SEX=='M' else .13);SO=SO.clip(z-cut);SO.push(.003+.016*leg(SO)*sm(HIP[2],cut,SO.P[0][:,2]));part('shorts',SO.rim(.004),'bottom','D','poplin')
if SEX=='F':
    q=mh('clothes/female_casualsuit02',lambda x,y:.39<y and not(x>.72 and y>.55));part('dshorts',q.push(.004).rim(.003),'bottom','I','denim')
    q=upper(mh('clothes/female_elegantsuit01'),0)
    def skirt(m,flare,long):
        z=m.P[0][:,2];zt,zb=z.max(),z.min();t=np.clip((HIP[2]+.03-z)/(HIP[2]+.03-zb),0,1);c=m.P[0].mean(0)
        for k in range(nS):
            p=m.P[k];r=p-np.array([0,c[1],0]);r[:,2]=0;a=np.arctan2(r[:,0],r[:,1]);p+=r/np.maximum(np.linalg.norm(r,axis=1,keepdims=True),1e-6)*(flare*t*(1+.16*np.sin(a*9)*t))[:,None];p[:,2]-=long*t
        g=sm(-.10,.10,m.P[0][:,0]);k=.80*t**.8;W=np.zeros_like(m.W);W[:,bi['pelvis']]=1-k;W[:,bi['thigh_L']]=k*g;W[:,bi['thigh_R']]=k*(1-g);wa=sm(HIP[2]+.05,HIP[2]+.13,z);m.W=W*(1-wa[:,None])+m.W*wa[:,None];return m
    part('skirt',skirt(cp(q).push(.003),.012,.0).rim(.004),'bottom','H','linen',far=.35);part('flared',skirt(cp(q).push(.004),.075,.10).rim(.004),'bottom','H','poplin',far=.4)
    q=mh('clothes/female_sportsuit01',lambda x,y:y>.42 and x<.72);part('leggings',q.push(.001).rim(.002),'bottom','E','jersey')
# ---- shoes
part('sneakers',mh('clothes/shoes06'),'shoes','sneak','leather');part('leather',mh('clothes/shoes04'),'shoes','leath','leather')
def slab(x0,y0,x1,y1,k):return lambda u,v:(x0+(x1-x0)*u,y0+(y1-y0)*v)
def foot(sgn):
    A=AN*np.array([sgn,1,1]);B=J['toes_L']*np.array([sgn,1,1]);ix=[i for i in range(len(b0)) if b0[i][0]*sgn>0 and b0[i][2]<A[2]*.75];p=b0[ix];zf=p[:,2].min();lo=p[p[:,2]<zf+.045];c=np.array([lo[:,0].mean(),(lo[:,1].min()+lo[:,1].max())/2])
    # the sole: the foot's outline from above, a little wider
    N=36;ys=np.linspace(lo[:,1].min()-.007,lo[:,1].max()+.006,19);L,R=[],[]
    for yy in ys:
        q=lo[abs(lo[:,1]-np.clip(yy,lo[:,1].min()+.012,lo[:,1].max()-.012))<.014];e=min(1,math.sqrt(max(0,1-((yy-c[1])/((ys[-1]-ys[0])/2))**6)));mx=(q[:,0].min()+q[:,0].max())/2;hw=(q[:,0].max()-q[:,0].min())/2+.004;L.append((mx-hw*e,yy));R.append((mx+hw*e,yy))
    for S_ in (L,R):
        a=np.array(S_);a[1:-1,0]=(a[:-2,0]+2*a[1:-1,0]+a[2:,0])/4;S_[:]=[tuple(v) for v in a]
    ring=L+R[::-1];return A,B,zf,c,ring,p
def sole(sgn,th):
    A,B,zf,c,ring,_=foot(sgn);n=len(ring);P,F,U=[],[],[]
    def hz(y):return zf+.0015
    for k,(dz,o) in enumerate(((.001,-.001),(-.004,.001),(-th+.003,.001),(-th,-.002))):
        for (x_,y_) in ring:
            d=np.array([x_-c[0],0.]);d[0]=np.sign(d[0])*o;P.append((x_+d[0],y_,hz(y_)+dz))
    for j in range(3):
        for i in range(n):F.append([j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n][::sgn*-1 if 0 else 1]);U.append([(.02+.9*i/n,.70+.05*j),(.02+.9*i/n,.75+.05*j),(.02+.9*(i+1)/n,.75+.05*j),(.02+.9*(i+1)/n,.70+.05*j)])
    h=n//2
    for off,fl in((0,1),(3*n,0)):
        for i in range(h-1):
            f=[off+i,off+i+1,off+n-2-i,off+n-1-i];u=[((P[j][0]-c[0])/.14*.18+(.12 if fl else .35),(P[j][1]-c[1])/.32*.42+.24) for j in f];F.append(f if fl else f[::-1]);U.append(u if fl else u[::-1])
    P=np.array(P)
    # the winding outward
    def fix(F,U,cc):
        for i,f in enumerate(F):
            nn=np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]]);m=P[f].mean(0)-cc
            if nn@m<0:F[i]=f[::-1];U[i]=U[i][::-1]
    fix(F,U,np.array([c[0],c[1],zf-th/2]));m=body_like(P,F,U);w=BODY.W[[near(q) for q in P]]*0;t=sm(B[1]+.02,B[1]-.03,P[:,1]);s='L' if A[0]>0 else 'R';w[:,bi['foot_'+s]]=1-t;w[:,bi['toes_'+s]]=t;m.W=w;return m
def strap(pts,wd,th=.0032,uvr=(.02,.88,.9,.08),lift=.0018,ax=None):     # a band over the skin: pts on it, wd the width's direction x width
    P,F,U=[],[],[];n=len(pts)
    for i,(p,nr) in enumerate(pts):
        t=np.array(pts[min(i+1,n-1)][0])-np.array(pts[max(i-1,0)][0]);t/=np.linalg.norm(t)+1e-9;s_=np.cross(nr,t);s_/=np.linalg.norm(s_)+1e-9
        for a,b in((-1,0),(-.8,1),(.8,1),(1,0)):P.append(np.array(p)+s_*a*wd/2+np.array(nr)*(lift+th*b))
    for i in range(n-1):
        for j in range(3):F.append([i*4+j,i*4+j+1,i*4+j+5,i*4+j+4]);U.append([(uvr[0]+uvr[2]*x/n,uvr[1]+uvr[3]*y/3) for x,y in((i,j),(i,j+1),(i+1,j+1),(i+1,j))])
    P=np.array(P);f=F[(n//2)*3+1];nn=np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]])
    if nn@np.array(pts[n//2][1])<0:F=[f[::-1] for f in F];U=[u[::-1] for u in U]
    return body_like(P,F,U)
def smooth(P,k=2):
    P=[(np.array(a),np.array(b)) for a,b in P]
    for _ in range(k):P=[P[0]]+[((P[i-1][0]+2*P[i][0]+P[i+1][0])/4,(P[i-1][1]+P[i][1]*2+P[i+1][1])/4) for i in range(1,len(P)-1)]+[P[-1]]
    return [(a,b/np.linalg.norm(b)) for a,b in P]
def arch(sgn,yy,skew=0,n=13,a0=-12):     # over the foot from side to side at depth yy
    A,B,zf,c,ring,p=foot(sgn);q=p[(abs(p[:,1]-yy)<.012)];o=np.array([(q[:,0].min()+q[:,0].max())/2,yy,zf+.012]);R=[]
    for t in np.linspace(math.radians(a0),math.radians(180-a0),n):
        d=np.array([math.cos(t),0,math.sin(t)]);oo=o+np.array([0,skew*math.cos(t)*sgn,0]);h=bvb.ray_cast(Vector(oo),Vector(d),.12)
        if h[0]:R.append((np.array(h[0]),d))
    return smooth(R)
def sandal(sgn):
    A,B,zf,c,ring,p=foot(sgn);y0,y1=p[:,1].min(),p[:,1].max();L=y1-y0;ms=[sole(sgn,.024),strap(arch(sgn,y0+L*.24,.010),.024),strap(arch(sgn,y0+L*.46,-.012),.022)]
    o=np.array([A[0],A[1],zf+.068]);R=[]
    for t in np.linspace(0,2*math.pi,25):
        d=np.array([math.sin(t),math.cos(t),0]);h=bvb.ray_cast(Vector(o+np.array([0,0,.012*-math.cos(t)])),Vector(d),.12)
        if h[0]:R.append((np.array(h[0]),d))
    ms.append(strap(smooth(R),.016))
    for s2 in(-1,1):          # (the sides, from the ankle's band to the sole)
        o1=np.array([A[0],A[1]+.012,zf+.06]);o2=np.array([A[0],A[1]+.004,zf+.004]);R=[]
        for t in np.linspace(0,1,7):
            h=bvb.ray_cast(Vector(o1*(1-t)+o2*t),Vector((s2,0,0)),.1)
            if h[0]:R.append((np.array(h[0]),np.array([s2,0,0.])))
        if len(R)>3:ms.append(strap(smooth(R),.016))
    return ms
def flip(sgn):
    A,B,zf,c,ring,p=foot(sgn);y0,y1=p[:,1].min(),p[:,1].max();L=y1-y0;q=p[(p[:,1]<y0+.03)];xi=min(q[:,0],key=abs);g=np.array([xi+sgn*.031,y0+.040,zf+.012]);ms=[sole(sgn,.018)]
    for s2 in(-1,1):
        yb=y0+L*.50;q=p[abs(p[:,1]-yb)<.012];xe=(q[:,0].max()+.002) if s2>0 else (q[:,0].min()-.002);R=[]
        for t in np.linspace(0,1,12):
            x_=g[0]*(1-t)+xe*t;y_=g[1]*(1-t)+yb*t;h=bvb.ray_cast(Vector((x_,y_,zf+.14)),Vector((0,0,-1)),.2)
            zz=h[0].z if h[0] else zf+.004;nr=np.array(h[1]) if h[0] else np.array([s2,0,.3]);nr[2]=max(nr[2],.15);R.append((np.array([x_,y_,max(zz,zf+.003)]),nr/np.linalg.norm(nr)))
        R[-1]=(np.array([xe,yb,zf+.001]),np.array([s2,0,.1]));ms.append(strap(smooth(R),.013,.004))
    return ms
part('sandals',add(*sandal(1),*sandal(-1)),'shoes','sand','leather');part('flips',add(*flip(1),*flip(-1)),'shoes','sand','leather')
# ---- hair, lashes, eyes, beard
for h in ('short01','short02','short03','short04','afro01','long01','bob01','bob02','braid01','ponytail01'):part(h,mh('hair/'+h),'hair',h,'none',cards=1)
part('eyes',mh('eyes/low-poly'),'eyes','eye','none');part('lashes',mh('eyelashes/eyelashes01'),'lashes','lash','none',cards=1)
def beardf(p):
    x,y,z=p[:,0],p[:,1],p[:,2];ec=(EL+ER)/2;jaw=sm(lip[2]+.040,lip[2]+.006,z+np.clip((abs(x)-.045)*-1.,0,.03)*.75-np.clip((y-ec[1]-.02)*.9,0,.05))
    mo=np.exp(-((x/.032)**2+((z-(lip[2]+.0125))/.0075)**2)**2)*sm(lip[1]+.045,lip[1]+.02,y);b=np.maximum(jaw,mo)*sm(lip[2]-.085,lip[2]-.060,z)*sm(ec[1]+.10,ec[1]+.075,y);return b
if SEX=='M':
    LV=set(grp['lips'].tolist()+grp['ears'].tolist());b=beardf(b0);b[list(LV)]=0;sh=[]       # (no beard on the lips or the ears)
    kp=[all(b[i]>.22 for i in f) for f in BODY.F];BB=BODY.sub(kp);bb=beardf(BB.P[0])
    for d in(.0015,.0045,.0085):
        q=cp(BB);q.push(d*np.clip(bb*1.3-.15,0,1));q.U=[[(q.P[0][i][0]*4+.5+(q.P[0][i][1])*2.2,-(q.P[0][i][2]-lip[2])*4+.45+d*20) for i in f] for f in q.F];sh.append(q)
    part('beard',add(*sh),'beard','beard','none',cards=1)
# ---- glasses
br=near(np.array([0,EL[1]-.03,EL[2]+.004]));yb=b0[br][1]
def tube(pts,r,closed,sec=5,uv=(.9,.9)):
    P,F=[],[];n=len(pts);pts=np.array(pts)
    for i in range(n):
        t=pts[(i+1)%n]-pts[i-1] if closed else pts[min(i+1,n-1)]-pts[max(i-1,0)];t/=np.linalg.norm(t);a=np.cross(t,[0,0,1.]) if abs(t[2])<.9 else np.cross(t,[0,1.,0]);a/=np.linalg.norm(a);b=np.cross(t,a)
        for k in range(sec):th=2*math.pi*k/sec;P.append(pts[i]+(a*math.cos(th)+b*math.sin(th))*r)
    for i in range(n if closed else n-1):
        for k in range(sec):F.append([i*sec+k,i*sec+(k+1)%sec,((i+1)%n)*sec+(k+1)%sec,((i+1)%n)*sec+k][::-1])
    return np.array(P),F
def glasses(w,h,rnd,r,dark):
    ms=[];yf=yb-.006;W=bw(head=1)
    def g(P,F,uv):ms.append(body_like(np.array(P),F,[[uv]*len(f) for f in F],W,br))
    for e in(EL,ER):
        cx=e[0]*1.03;q=[]
        for t in np.linspace(0,2*math.pi,20,endpoint=False):
            c,s=math.cos(t),math.sin(t);x=abs(c)**rnd*np.sign(c)*w;zq=abs(s)**rnd*np.sign(s)*h;q.append((cx+x,yf+abs(cx+x)**2*2.2,e[2]-.002+zq))
        P,F=tube(q,r,1);g(P,F,(.06,.06))
        if dark:c0=np.mean(q,0);g([c0]+[tuple(v) for v in q],[[0,i+1,(i+1)%20+1] for i in range(20)]+[[0,(i+1)%20+1,i+1] for i in range(20)],(.18,.06))
        xo=cx+np.sign(cx)*w;ey=b0[grp['ears']];ey=ey[ey[:,0]*cx>0];ye=np.percentile(ey[:,1],35);hx=max(abs(b0[(abs(b0[:,2]-e[2])<.012)&(b0[:,1]<ye-.012)&(b0[:,1]>ye-.05)][:,0]))+.0015
        P,F=tube([(xo,yf+abs(xo)**2*2.2,e[2]+.006),(np.sign(cx)*(hx),yf+.03,e[2]+.006),(np.sign(cx)*(hx),ye-.01,e[2]+.006),(np.sign(cx)*(hx-.001),ye+.014,e[2]-.012)],r*.9,0,4);g(P,F,(.06,.06))
    P,F=tube([(ER[0]*1.03+w,yf+.001,EL[2]+.002),(0,yf-.003,EL[2]+.005),(EL[0]*1.03-w,yf+.001,EL[2]+.002)],r,0);g(P,F,(.06,.06));return add(*ms)
part('glasses',glasses(.024,.018,.75,.0014,0),'glasses','short03','none');part('shades',glasses(.026,.021,.7,.0018,1),'glasses','short03','none')
# ---- hats: a crown fitted round the skull
hp=b0[b0[:,2]>EL[2]+.03];hc=np.array([0,(hp[:,1].min()+hp[:,1].max())/2,0]);zr=EL[2]+.042;top=b0[:,2].max();rx=hp[:,0].max()+.010;ry=(hp[:,1].max()-hp[:,1].min())/2+.010;hv=near(np.array([0,hc[1],top]))
def crown(brim):
    N=32;K=7;P,F,U=[],[],[];tilt=lambda y_:-(y_-hc[1])*.16
    for j in range(K+1):
        t=j/K*math.pi/2
        for i in range(N):
            a=2*math.pi*i/N;k=math.cos(t)**.62;y_=hc[1]-ry*k*math.cos(a);P.append((rx*k*math.sin(a),y_,zr+tilt(y_)*(1-j/K)+(top+.012-zr)*math.sin(t)**.9))
    for j in range(K):
        for i in range(N):F.append([j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i]);U.append([(.02+.46*x/N,.96-.44*y/K) for x,y in((i,j),(i+1,j),(i+1,j+1),(i,j+1))])
    ms=[body_like(np.array(P),F,U,bw(head=1),hv)]
    P,F,U=[],[],[]
    if brim=='cap':
        Q=13;R_=5
        for f_,o in((0,0),(1,-.0025)):
            for j in range(R_):
                for i in range(Q):
                    a=(i/(Q-1)-.5)*2*1.12;e=j/(R_-1);l=.066*math.cos(a*.78)**.7*e;y_=hc[1]-ry*math.cos(a);x_=rx*math.sin(a);P.append((x_*(1-.10*e),y_-l,zr+tilt(y_)+.004-.018*e*e-.55*x_*x_*e*4*.6+o))
            for j in range(R_-1):
                for i in range(Q-1):
                    b_=f_*Q*R_;f=[b_+j*Q+i,b_+j*Q+i+1,b_+(j+1)*Q+i+1,b_+(j+1)*Q+i];u=[(.52+.4*x/Q,.94-.3*y/R_) for x,y in((i,j),(i+1,j),(i+1,j+1),(i,j+1))];F.append(f[::-1] if f_==0 else f);U.append(u[::-1] if f_==0 else u)
    else:
        for f_,o in((0,0),(1,-.003)):
            for j in range(3):
                for i in range(N):a=2*math.pi*i/N;e=j/2;P.append(((rx-.001+.052*e)*math.sin(a),hc[1]-(ry-.001+.052*e)*math.cos(a),zr+tilt(hc[1]-ry*math.cos(a))+.004-.030*e+o))
            for j in range(2):
                for i in range(N):
                    b_=f_*3*N;f=[b_+j*N+i,b_+j*N+(i+1)%N,b_+(j+1)*N+(i+1)%N,b_+(j+1)*N+i];u=[(.02+.46*x/N,.50-.1*y) for x,y in((i,j),(i+1,j),(i+1,j+1),(i,j+1))];F.append(f[::-1] if f_==0 else f);U.append(u[::-1] if f_==0 else u)
    ms.append(body_like(np.array(P),F,U,bw(head=1),hv));return add(*ms)
part('cap',crown('cap'),'hat','misc2','poplin');part('bucket',crown('bucket'),'hat','misc2','poplin')
# ---- bags
TT=cp(TEE);TT=TT.sub([TT.W[f][:,[bi['upperarm_L'],bi['upperarm_R']]].sum(1).max()<.75 for f in TT.F]);TT=add(TT,cp(JN));bvt=BVHTree.FromPolygons([Vector(v) for v in TT.P[0]],TT.F)
sp=J['spine03'];tor=b0[(abs(b0[:,0])<.16)&(b0[:,2]>HIP[2]+.02)&(b0[:,2]<UA[2]+.05)];yk=max(tor[(tor[:,2]>sp[2]-.25)&(tor[:,2]<sp[2]+.05)][:,1]);back=near(np.array([0,yk,sp[2]]))
def rbox(c,s,W,rig,uvb,e=.32,taper=0):
    N=16;K=8;P,F,U=[],[],[];sp_=lambda a,k:abs(math.cos(a))**k*np.sign(math.cos(a));ss=lambda a,k:abs(math.sin(a))**k*np.sign(math.sin(a))
    for j in range(K+1):
        ph=-math.pi/2+math.pi*j/K
        for i in range(N):a=2*math.pi*i/N;k=1-taper*(j/K);P.append((c[0]+s[0]/2*sp_(ph,e)*sp_(a,e)*k,c[1]+s[1]/2*sp_(ph,e)*ss(a,e),c[2]+s[2]/2*ss(ph,e)))
    for j in range(K):
        for i in range(N):F.append([j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i]);U.append([(uvb[0]+uvb[2]*x/N,uvb[1]+uvb[3]*(1-y/K)) for x,y in((i,j),(i+1,j),(i+1,j+1),(i,j+1))])
    return body_like(np.array(P),F,U,W,rig)
def ray_t(z0,ang,x0=0,mx=.5):
    o=np.array([x0,sp[1],z0]);d=np.array([math.sin(ang),-math.cos(ang),0]);h=bvb.ray_cast(Vector(o+d*mx),Vector(-d),mx);return (np.array(h[0]),d) if h[0] else None
def overshoulder(s):          # from the pack's top over the shoulder, down the chest and back under the arm
    R=[];xs=s*.088
    for t in np.linspace(0,1,17):
        a=math.radians(150-t*300);o=np.array([xs,sp[1]+.0,UA[2]-.10]);d=np.array([0,math.sin(a) if 0 else math.cos(math.radians(60+t*180)),math.sin(math.radians(60+t*180))]);
        d=np.array([s*.10*(t>.7)*(t-.7)*3,math.cos(math.radians(35+t*190)),math.sin(math.radians(35+t*190))]);h=bvt.ray_cast(Vector(o+d*.5),Vector(-d),.5)
        if h[0]:R.append((np.array(h[0]),d/np.linalg.norm(d)))
    return smooth(R,3)
W_=bw(spine03=.75,spine02=.25);pk=rbox((0,yk+.085,sp[2]-.075),(.29,.17,.42),W_,back,(.04,.05,.42,.42),taper=.12);pk2=rbox((0,yk+.172,sp[2]-.15),(.22,.06,.20),W_,back,(.04,.55,.42,.3))
ST=[strap(overshoulder(s),.045,.006,(.55,.1,.4,.1),.016) for s in(-1,1)]
for q in ST:q.W=q.W*.5+W_*.5
part('backpack',add(pk,pk2,*ST),'bag','misc','linen')
def cross():                  # a band from the left shoulder to the right hip, all the way round
    R=[];c=np.array([0,sp[1]-.005,(UA[2]+.03+HIP[2]+.06)/2]);ax=np.array([UA[0]*.52+HIP[0]*1.75,0,UA[2]+.055-(HIP[2]+.05)]);ax/=np.linalg.norm(ax);c[0]=UA[0]*.52-(ax[0]/ax[2])*(UA[2]+.055-c[2])
    for t in np.linspace(0,2*math.pi,49):
        d=ax*math.cos(t)+np.array([0,-1,0])*math.sin(t);h=bvt.ray_cast(Vector(c+d*.6),Vector(-d),.6)
        if h[0]:R.append((np.array(h[0]),d))
    return smooth(R,5)
C_=cross();SB=strap(C_,.026,.004,(.55,.1,.4,.1),.007);lo=min(C_,key=lambda q:q[0][2])[0];sgn=np.sign(lo[0]);W2=bw(pelvis=.7,spine01=.3)
bg=rbox((lo[0]+sgn*.045,lo[1]-.01,lo[2]-.06),(.085,.27,.20),W2,near(lo),(.04,.05,.42,.42));part('crossbag',add(SB,bg),'bag','misc','linen')
# ---- levels of detail, hidden faces, and out
def dec(m,ratio):
    if ratio>=1:return m
    me=bpy.data.meshes.new('t');me.from_pydata([tuple(v) for v in m.P[0]],[],m.F);u=me.uv_layers.new(name='U');k=0
    fl=[c for q in m.U for c in q];u.data.foreach_set('uv',np.array(fl,np.float32).ravel());o=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(o);md=o.modifiers.new('d','DECIMATE');md.ratio=ratio;md.use_collapse_triangulate=True
    if m is BODY or abs(m.P[0][:,0].mean())<.01:md.use_symmetry=False
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();V=np.array([v.co[:] for v in e.vertices]);F=[list(p.vertices) for p in e.polygons];U=[[tuple(e.uv_layers[0].data[i].uv) for i in p.loop_indices] for p in e.polygons]
    bpy.data.objects.remove(o,do_unlink=True);t=m.tri();bv=BVHTree.FromPolygons([Vector(v) for v in t.P[0]],t.F);Dl=np.zeros((nS,len(V),3));W=np.zeros((len(V),len(BN)))
    for i,v in enumerate(V):
        lo_,_,fi,_=bv.find_nearest(Vector(v));f=t.F[fi];a,b,c=(t.P[0][q] for q in f);v0,v1,v2=b-a,c-a,np.array(lo_)-a;d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1;dn=d00*d11-d01*d01
        if abs(dn)<1e-18:w=np.array([1,0,0.])
        else:p1=(d11*d20-d01*d21)/dn;p2=(d00*d21-d01*d20)/dn;w=np.clip([1-p1-p2,p1,p2],0,1);w/=w.sum()
        Dl[:,i]=np.einsum('k,skj->sj',w,t.P[:,f]-t.P[0][f][None]);W[i]=w@t.W[f]
    return M(V[None]+Dl,W,F,U)
def rat(k,n):
    t={'body':(.62,.17),'top':(.8,.2),'bottom':(.8,.2),'shoes':(.42,.12),'hair':(1,.35),'eyes':(1,.3),'lashes':(1,0),'beard':(.6,.2),'glasses':(1,.3),'hat':(1,.4),'bag':(1,.35)}[k];return t[n]
nms=list(Pd);cov=[n for n in nms if Pd[n][1]['kind'] in('top','bottom','shoes','hat')];bit={n:i for i,n in enumerate(cov)};print('coverers',bit)
OUT={};META={};KEPT={}
def hide(m,kinds):             # a bit per garment that covers a face of m
    p=m.P[0];n=m.nor();B=np.zeros(len(m.F),np.int64);nb=[set() for _ in p]
    for f in m.F:
        for i in f:nb[i].update(f)
    for g in cov:
        q,inf=Pd[g]
        if inf['kind'] not in kinds or q is m:continue
        bv=BV[g];far=inf.get('far',.055);h=np.zeros(len(p),bool);lo,hi=q.P[0].min(0)-.05,q.P[0].max(0)+.05
        for i in range(len(p)):
            if (p[i]<lo).any() or (p[i]>hi).any():continue
            r=bv.ray_cast(Vector(p[i]-n[i]*.012),Vector(n[i]),far)
            h[i]=r[0] is not None
            if not h[i] and far>.1 and p[i][2]<HIP[2]+.05 and p[i][2]>q.P[0][:,2].min()+.03:h[i]=abs(p[i][0])<.22
        if inf['kind']=='hat':h=p[:,2]>zr+.012-(p[:,1]-hc[1])*.16
        e=np.array([all(h[j] for j in nb[i]) for i in range(len(p))]) if inf['kind']!='hat' else h
        for k,f in enumerate(m.F):
            if all(e[i] for i in f):B[k]|=1<<bit[g]
    return B
BV={g:BVHTree.FromPolygons([Vector(v) for v in Pd[g][0].P[0]],Pd[g][0].F) for g in cov}
def emit(n,m,inf,lod):
    m=m.tri();k=inf['kind'];kinds=('top','bottom','shoes') if k=='body' else ('top',) if k=='bottom' else ('hat',) if k=='hair' else ('bottom',) if k=='shoes' else ();B=hide(m,kinds) if kinds else np.zeros(len(m.F),np.int64)
    KEPT[n,lod]=(m,B);OUT.update({f'{n}.{lod}.P':m.P.astype(np.float32),f'{n}.{lod}.W':m.W.astype(np.float32),f'{n}.{lod}.F':np.array(m.F,np.int32),f'{n}.{lod}.U':np.array(m.U,np.float32),f'{n}.{lod}.B':B})
    return len(m.F),round(float((B!=0).mean()),2)
def keeph(m):return m
Pd['body']=(BODY,dict(kind='body',tile=None,cell='skin'))
HD=BODY.P[0][:,2]>NK[2]+.03
def body0():                   # the head whole, the rest thinned
    a=BODY.sub([all(HD[i] for i in f) for f in BODY.F]);return a
for n,(m,inf) in Pd.items():
    META[n]=dict(inf,bit=bit.get(n,-1),cw=CW.get(inf['cell'],1),uv=TL.get(inf['tile'],(0,0,1)))
    r=[]
    for l in(0,1):
        q=rat(inf['kind'],l)
        if q:r.append(emit(n,dec(m,q),inf,l))
    print(n,r)
# ---- the crowd far away: whole outfits as one small mesh, the slot of each face's dye in its u (shirt, trousers, shoes, skin, hair)
SL=dict(top=0,bottom=1,shoes=2,body=3,hair=4)
for q,ps in {'M':{'crowd_a':'tee+jeans+sneakers+short02','crowd_b':'tee+shorts+sneakers+short04','crowd_c':'shirt+chinos+leather+short01'},'F':{'crowd_a':'fitted+jeans+sneakers+long01','crowd_b':'tank+flared+sandals+ponytail01','crowd_c':'tee+shorts+sneakers+bob02'}}[SEX].items():
    ps=ps.split('+');bits=sum(1<<bit[p] for p in ps if p in bit);ms=[]
    for p_ in ps+['body']:
        m,B=KEPT[p_,1];m=m.sub((B&bits)==0);sl=(SL[Pd[p_][1]['kind']]+.5)/8;m.U=[[(sl,.5)]*3 for _ in m.F]
        if p_=='body':m=m.sub([1]*len(m.F))
        want={'body':420,'top':300,'bottom':240,'shoes':90,'hair':190}[Pd[p_][1]['kind']];ms.append(dec(m,min(1,want/len(m.F))))
    m=add(*ms).tri();m.U=[[(round(u[0][0]*8-.5)/8+.0625,.5)]*3 for u in m.U];OUT.update({q+'.0.P':m.P.astype(np.float32),q+'.0.W':m.W.astype(np.float32),q+'.0.F':np.array(m.F,np.int32),q+'.0.U':np.array(m.U,np.float32),q+'.0.B':np.zeros(len(m.F),np.int64)});META[q]=dict(kind='crowd',cell='none',bit=-1,cw=1,uv=(0,0,1));print(q,len(m.F))
LM=dict(lip=lip.tolist(),EL=EL.tolist(),ER=ER.tolist(),NK=NK.tolist(),nose=b0[b0[:,2]>lip[2]+.01][b0[b0[:,2]>lip[2]+.01][:,1].argmin()].tolist(),J={k:v.tolist() for k,v in J.items()},top=float(top),shapes=SHAPES)
bt=BODY.tri();OUT['bodyfull.P']=bt.P[0].astype(np.float32);OUT['bodyfull.F']=np.array(bt.F);OUT['bodyfull.U']=np.array(bt.U,np.float32);OUT['beardf']=beardf(b0).astype(np.float32)
sc_=np.zeros(len(b0));sc_[grp['scalp']]=1;OUT['scalp']=sc_;ea=np.zeros(len(b0));ea[grp['ears']]=1;OUT['earv']=ea;li=np.zeros(len(b0));li[grp['lips']]=1;OUT['lipv']=li
rg=np.random.default_rng(1);dr=rg.normal(size=(72,3));dr/=np.linalg.norm(dr,axis=1,keepdims=True);AO=np.ones(len(b0),np.float32)
for i in range(len(b0)):
    if b0[i][2]<NK[2]-.02:continue
    n=bn[i];o=Vector(b0[i]+n*.0012);h=t=0.
    for d in dr:
        k=d@n
        if k<0:d=d-2*k*n;k=-k
        r_=bvb.ray_cast(o,Vector(d),.09);t+=k
        if r_[0]:h+=k*(1-r_[3]/.09)**.5
    AO[i]=1-h/t
OUT['ao']=AO
OUT['meta']=json.dumps(META);OUT['lm']=json.dumps(LM);np.savez(WK+'/parts_'+SEX+'.npz',**OUT)
