# the bodies as arrays: a mix of shapes, the spec's proportions, a pose. Used by every later stage (numpy only)
import os,sys,json,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import bones as BN
W=os.environ['PW']+'/';B=np.load(W+'base.npz');JJ=json.load(open(W+'joints.json'));_S=np.load(W+'shapes.npz') if os.path.exists(W+'shapes.npz') else {};_W=np.load(W+'weights.npz')
F=B['faces'];FS=B['fs'];WB,WW=_W['b'],_W['w'];SHAPES=sorted({k[2:] for k in (_S.files if _S else []) if k[:2]=='M_'});I=BN.NAMES.index
KIDS={b:[i for i,p in enumerate(BN.PAR) if p==BN.NAMES.index(b)] for b in BN.NAMES}
_K={}
def key(s,n):
    k=s+'_'+n
    if k not in _K:_K[k]=_S[k]
    return _K[k]
def reg(*k):a=np.unique(F[np.isin(FS,k)]);return a[a>=0]
def heads(s):
    J=JJ[s];return np.array([J[b[2]] if b[2] else (0,0,0) for b in BN.B],float)
# the spec: each sex's standing proportions from the sculpt's (along the bone, across it)
PROP={'M':{'thigh':(1.13,1.005),'calf':(1.12,1.005),'head':(.985,.985),'spine':(.975,1),'hand':(.965,.97)},'F':{'thigh':(1.13,1),'calf':(1.125,1),'head':(1.02,1.02),'spine':(.985,1),'hand':(.915,.94)}}
MIX={'M':{'lip_up':.35,'lip_low':.25,'full':.15,'soft':.4,'waist_w':.95,'hip_w':.05},'F':{'lip_up':.45,'lip_low':.3,'full':.15,'soft':.25,'waist_w':1.0,'hip_w':.85}}
SIZE={'M':.988,'F':.946}      # (the sculpts are athletes: a little softer, as people in a street)
def lips(s,V1):
    """the sculpt's mouth stands a little open: how each point moves so that the two lips meet along their line (metres)"""
    V=B['V'+s].astype(float);seam=np.intersect1d(reg(7),reg(17));xm=np.abs(V[seam,0]).max();zm=V[seam,2].mean();
    jw=(WW*(WB==I('jaw'))).sum(1)
    near=(np.abs(V[:,0])<xm*1.02)&(np.abs(V[:,2]-zm)<.012)&(V[:,1]<V[seam,1].max()+.002);up=near&np.isin(np.arange(len(V)),reg(17));lo=near&np.isin(np.arange(len(V)),reg(22));V=V1;xm=np.abs(V[seam,0]).max()      # (which points: on the sculpt; where: after the shapes)
    X=np.linspace(-xm,xm,25);g=[]
    for x in X:
        a=V[up&(np.abs(V[:,0]-x)<.0045)];b=V[lo&(np.abs(V[:,0]-x)<.0045)];g.append((a[:,2].min(),b[:,2].max()) if len(a) and len(b) else (np.nan,)*2)
    g=np.array(g);ok=~np.isnan(g[:,0]);U,D=(np.interp(X,X[ok],g[ok,i]) for i in(0,1));k=np.ones(5)/5;U,D=(np.convolve(np.pad(q,2,'edge'),k,'valid') for q in(U,D))
    u,d=np.interp(V[:,0],X,U),np.interp(V[:,0],X,D);gap=np.clip(u-d+.0011,0,.007)*np.clip((xm*1.10-np.abs(V[:,0]))/(xm*.14),0,1);low=np.clip(jw*2-.5,0,1)
    f=np.where(low>.5,np.exp(-(np.clip(d-V[:,2],0,1)/.0085)**2),np.exp(-(np.clip(V[:,2]-u,0,1)/.0075)**2))*(V[:,1]<V[seam,1].max()+.02)
    o=np.zeros_like(V);o[:,2]=gap*f*(low*.56-(1-low)*.48);return o
LID={'M':(14,7),'F':(14,6)}      # (degrees: the upper lid hangs lower than in the sculpt and the lower stands higher, so that both touch the iris)
def propor(V,H,P):
    """scales whole bones: P name (or start of a name): (along, across)"""
    n=len(BN.NAMES);R=np.zeros((n,3));R[:]=H;out=np.zeros_like(V);M=[None]*n
    for i,b in enumerate(BN.B):
        p=BN.PAR[i];pr=next((v for k,v in P.items() if b[0].startswith(k)),(1,1));base=b[0][:-2] if b[0][-2:] in('_L','_R') else b[0]
        if b[0][:3] in('jaw','eye','lid'):pr=next((v for k,v in P.items() if k=='head'),(1,1))
        if any(b[0].startswith(f) for f in BN.F5):pr=P.get('hand',(1,1))
        kid=next((c for c in KIDS[b[0]]),None);d=(H[kid]-H[i]) if kid is not None else np.array([0,0,1.]);d=d/(np.linalg.norm(d)+1e-9) if b[0]!='head' else np.array([0,0,1.])
        M[i]=np.eye(3)*pr[1]+np.outer(d,d)*(pr[0]-pr[1])
        if p>=0:R[i]=R[p]+M[p]@(H[i]-H[p])
    for k in range(4):
        b=WB[:,k];out+=WW[:,k:k+1]*(np.einsum('vij,vj->vi',np.stack(M)[b],V-H[b])+R[b])
    return out,R
def make(s,sh=None,prop=None,mix=True):
    """-> points, bone heads, eyes' centres"""
    V=B['V'+s].astype(float).copy();H=heads(s)
    for n,w in {**(MIX[s] if mix else {}),**{k:v+(MIX[s].get(k,0) if mix else 0) for k,v in (sh or {}).items() if k!='lid'}}.items():V+=key(s,n)*w
    V+=lips(s,V);V+=lips(s,V)*.6
    for S,k in (('L',2),('R',3)):      # (the eyeballs go with their lids)
        r=reg(k);b=B['V'+s][r];d=np.linalg.norm(b-H[I('eye_'+S)],axis=1);r=r[d<np.sort(d)[30]];m=(V[r]-B['V'+s][r]).mean(0)
        for b in ('eye_','lid_'):H[I(b+S)]+=m
    for S in 'LR':
        w=(WW*(WB==I('lid_'+S))).sum(1)[:,None];c=H[I('lid_'+S)];ld=(sh or {}).get('lid',0)
        q=V-c;r=np.linalg.norm(q,axis=1);lw=(np.clip((.021-r)/.006,0,1)*np.clip((-.0005-q[:,2])/.003,0,1)*(q[:,1]<0)*np.isin(np.arange(len(V)),reg(2 if S=='L' else 3,17)))[:,None]
        V+=w*(q@rotm((1,0,0),np.radians(LID[s][0]+ld)).T-q)+lw*(q@rotm((1,0,0),-np.radians(LID[s][1]+ld*.3)).T-q)
    P=dict(PROP[s]);P.update(prop or {});V,H=propor(V,H,P);V*=SIZE[s];H*=SIZE[s];z=V[:,2].min();V[:,2]-=z;H[1:,2]-=z;return V,H
def lashes(s,V,H,seed=5):
    """each lash a thin curved blade of two triangles, rooted on the lids' edge: points, faces, (bone of each point)"""
    g=np.random.default_rng(seed);P=[];F_=[];K=[]
    for S,rg in (('L',2),('R',3)):
        v0=B['V'+s].astype(float);c0=np.array(JJ[s]['eye_'+S]);c=H[I('eye_'+S)];r=reg(rg);q=v0[r]-c0;d=np.linalg.norm(q,axis=1);sg=1 if S=='L' else -1
        for up in (1,-1):
            m=(q[:,1]<-.003)&(q[:,2]*up>-.004)&(d<.0150);rr=r[m];qq=q[m];E=[]
            for b in np.linspace(-.0125,.0125,15):
                k=np.abs(qq[:,0]-b)<.0016
                if k.any():i=np.where(k)[0];E.append(rr[i[np.argmin(qq[i,2]*up-.35*qq[i,1]*-1)]])
            E=list(dict.fromkeys(E));L=V[E];n=(150 if s=='F' else 120) if up>0 else 60;t=np.sort(g.random(n))*(len(L)-1);i=np.minimum(t.astype(int),len(L)-2);root=L[i]+(L[i+1]-L[i])*(t-i)[:,None]
            for o in root:
                u=np.clip((o[0]-c[0])*sg/.012,-1,1);le=((.0088 if s=='F' else .0070) if up>0 else .0042)*(.72+.28*np.clip(u+.55,0,1))*g.uniform(.75,1.1);dr=np.array([sg*(.18+.55*u)+g.normal(0,.10),-1,.18*up+g.normal(0,.06)]);dr/=np.linalg.norm(dr);cu=np.array([0,0,1.])*up
                a=o+np.array([0,-.0004,0]);b_=a+dr*le*.55+cu*le*.16;e=a+dr*le*.88+cu*le*.52;w=np.array([1,0,0])*.00011;j=len(P);P+=[a-w,a+w,b_-w*.8,b_+w*.8,e];F_+=[[j,j+1,j+3],[j,j+3,j+2],[j+2,j+3,j+4]];K+=[I('lid_'+S) if up>0 else I('head')]*5
    return np.array(P),F_,K
def rotm(ax,a):
    ax=np.array(ax,float);ax/=np.linalg.norm(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def pose(V,H,rot):
    """rot: bone -> a world rotation matrix about its head (children follow)"""
    n=len(BN.NAMES);M=[np.eye(3)]*n;T=[np.zeros(3)]*n
    for i,b in enumerate(BN.B):
        p=BN.PAR[i];P,t=(M[p],T[p]) if p>=0 else (np.eye(3),np.zeros(3));r=rot.get(b[0]);h=P@H[i]+t;m=P if r is None else r@P;M[i]=m;T[i]=h-m@H[i]
    M=np.stack(M);T=np.stack(T);o=np.zeros_like(V)
    for k in range(4):b=WB[:,k];o+=WW[:,k:k+1]*(np.einsum('vij,vj->vi',M[b],V)+T[b])
    return o,np.einsum('nij,nj->ni',M,H)+T,M
def joints(V,H,s):    # by name, for measure.py
    J={b:H[i] for i,b in enumerate(BN.NAMES)};v0=B['V'+s]
    for S in 'LR':
        for f in BN.F5:    # (the tips move with the last bone)
            a=np.array(JJ[s][f'{f}_tip_{S}']);J[f'{f}_tip_{S}']=V[np.linalg.norm(v0-a,axis=1).argmin()]
    c=reg(22);J['chin']=V[c[V[c][:,2].argmin()]];p=reg(18);p=p[(np.abs(v0[p,0])<.004)&(v0[p,2]<.9)&(np.abs(v0[p,1]-.0)<.04)];J['crotch']=V[p[V[p][:,2].argmin()]];return J
def stand(V,H):    # the legs together and the arms by the body, as one stands to be measured
    r={}
    for S,g in (('L',1),('R',-1)):
        i,k,f=I('thigh_'+S),I('calf_'+S),I('foot_'+S);d=H[f]-H[i];r['thigh_'+S]=rotm((0,1,0),g*(np.arctan2(abs(d[0]),-d[2])-.02))
    return pose(V,H,r)
