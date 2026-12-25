# The fights' movements, cut from free recordings into one small file for the game (city/combat.js reads it):
#   fight_clips.py WORK OUT.json.txt      (WORK: cmu/*.bvh and ual1.glb, ual2.glb; where they come from: COMBAT_LOG.md)
# CMU motion capture (mocap.cs.cmu.edu, free for any use) and Quaternius' Universal Animation Library 1 and 2 (CC0).
# Each bone is kept as its turn from the recording's T pose, in the world, 30 a second; the game brings it to each
# body. The hips' place is in leg lengths. A clip faces +z: a blow's own direction, or where the person looks at its end.
import sys,json,struct,base64,numpy as np,bvh,fight_rig
from run_clip import q2m,m2q
W,OUT=sys.argv[1:3];FPS=30
BONES=['pelvis','spine01','spine02','spine03','neck','head']+[b+s for s in('_L','_R') for b in('clavicle','upperarm','lowerarm','hand','thigh','calf','foot','toes')]
CM=dict(pelvis='Hips',spine01='LowerBack',spine02='Spine',spine03='Spine1',neck='Neck1',head='Head');U1=dict(pelvis='DEF-hips',spine01='DEF-spine.001',spine02='DEF-spine.002',spine03='DEF-spine.003',neck='DEF-neck',head='DEF-head');U2=dict(pelvis='pelvis',spine01='spine_01',spine02='spine_02',spine03='spine_03',neck='neck_01',head='Head')
for g,s in(('L','Left'),('R','Right')):
    CM.update({'clavicle_'+g:s+'Shoulder','upperarm_'+g:s+'Arm','lowerarm_'+g:s+'ForeArm','hand_'+g:s+'Hand','thigh_'+g:s+'UpLeg','calf_'+g:s+'Leg','foot_'+g:s+'Foot','toes_'+g:s+'ToeBase'})
    U1.update({k+'_'+g:'DEF-'+v+'.'+g for k,v in dict(clavicle='shoulder',upperarm='upper_arm',lowerarm='forearm',hand='hand',thigh='thigh',calf='shin',foot='foot',toes='toe').items()})
    U2.update({k+'_'+g:v+'_'+g.lower() for k,v in dict(clavicle='clavicle',upperarm='upperarm',lowerarm='lowerarm',hand='hand',thigh='thigh',calf='calf',foot='foot',toes='ball').items()})
LIMB=[(b+s,n+s) for s in('_L','_R') for b,n in(('upperarm','lowerarm'),('lowerarm','hand'),('thigh','calf'),('calf','foot'),('foot','toes'))]
class Glb:
    def __init__(s,f):
        b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];s.J=json.loads(b[20:20+n]);s.B=b[28+n:];s.N=s.J['nodes'];s.ix={x.get('name'):i for i,x in enumerate(s.N)};s.par={c:i for i,x in enumerate(s.N) for c in x.get('children',[])}
    def rd(s,k):
        a=s.J['accessors'][k];v=s.J['bufferViews'][a['bufferView']];c={'VEC4':4,'VEC3':3,'SCALAR':1}[a['type']];return np.frombuffer(s.B,np.float32,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c).astype(float)
    def clip(s,name,names):
        A=next(a for a in s.J['animations'] if a['name']==name);T=max(s.J['accessors'][q['input']]['max'][0] for q in A['samplers']);n=max(2,round(T*FPS)+1);t=np.arange(n)/FPS;L={}
        for c in A['channels']:
            q=A['samplers'][c['sampler']];x=s.rd(q['input'])[:,0];y=s.rd(q['output']);p=c['target']['path']
            if p=='rotation':
                for i in range(1,len(y)):
                    if y[i]@y[i-1]<0:y[i]*=-1
            v=np.stack([np.interp(t,x,y[:,k]) for k in range(y.shape[1])],1)
            if p=='rotation':v/=np.linalg.norm(v,axis=1)[:,None]
            L[c['target']['node'],p]=v
        M={}
        def g(i):
            if i in M:return M[i]
            r=L.get((i,'rotation'));r=q2m(r if r is not None else np.tile(np.array(s.N[i].get('rotation',[0,0,0,1]),float),(n,1)));p=L.get((i,'translation'));p=p if p is not None else np.tile(np.array(s.N[i].get('translation',[0,0,0]),float),(n,1))
            sc=np.array(s.N[i].get('scale',[1,1,1]),float)[0]
            if i in s.par:R,P,S=g(s.par[i]);M[i]=(R@r,P+S*np.einsum('nij,nj->ni',R,p),S*sc)
            else:M[i]=(r,p,sc)
            return M[i]
        Q=[g(s.ix[k]) for k in names];return np.stack([q[0] for q in Q],1),np.stack([q[1] for q in Q],1)
# The library's people stand with the hips tucked and the small of the back leaning 25 degrees backward, the chest then thrown forward: a man
# with a bad back. Their trunk is turned, bone by bone, to a boxer's: from the hips up in one line, a little forward, the chin down.
FIGHT=dict(pelvis=5,spine01=8,spine02=12,spine03=15,neck=11,head=8);REST=dict(pelvis=0,spine01=1,spine02=4,spine03=8,neck=5,head=5)
def pitch(m):return np.degrees(np.arctan2(m[2,1],m[1,1]))
def upright(R,ref,to):
    R=R.copy()
    for b,d in to.items():i=BONES.index(b);R[...,i,:,:]=fight_rig.rot('x',d-pitch(ref[i]))@R[...,i,:,:]
    return R
class Src:                                        # (a T pose, and clips of world turns from it and joints' places)
    def __init__(s,kind,arg):
        s.kind=kind;s.arg=arg
        if kind=='c':
            B=bvh.load(W+'/cmu/%s.bvh'%arg);j=[B['N'].index(CM[b]) for b in BONES];s.P=B['P'][:,j];s.R=B['R'][:,j];s.rate=1/B['dt'];s.T=s.P[0];s.R0=s.R[0]
        else:
            s.g=Glb(W+'/%s.glb'%arg);s.M=U1 if arg=='ual1' else U2
            R,P=s.g.clip('A_TPose',[s.M[b] for b in BONES]);s.T=P[0];s.R0=R[0]
        if kind=='r':r,p=Src('g',arg).cut('Punch_Enter',0);s.rig=fight_rig.Rig(s,BONES,(upright(r[24],r[24],FIGHT),p[24]),r[24]);r,p=Src('g',arg).cut('Idle_Loop',0);s.rig0=fight_rig.Rig(s,BONES,(upright(r[0],r[0],REST),p[0]),r[0])
        I=BONES.index;s.leg=np.linalg.norm(s.T[I('thigh_L')]-s.T[I('calf_L')])+np.linalg.norm(s.T[I('calf_L')]-s.T[I('foot_L')])
        s.dir={a:((s.T[I(b)]-s.T[I(a)])/np.linalg.norm(s.T[I(b)]-s.T[I(a)])).round(4).tolist() for a,b in LIMB}
    def cut(s,a,b):
        if s.kind=='r':return (s.rig0 if a[0]=='R' and a!='Round' else s.rig).clip(*[fight_rig.MOVES[a][i] for i in(3,0)])
        if s.kind=='c':
            n=round((b-a)/s.rate*FPS)+1;at=np.linspace(a+1,b+1,n);i=np.floor(at).astype(int);w=(at-i)[:,None,None];k=np.minimum(i+1,len(s.P)-1);P=s.P[i]*(1-w)+s.P[k]*w
            q=m2q(np.einsum('nqij,qkj->nqik',np.stack([s.R[i],s.R[k]]).reshape(-1,*s.R.shape[1:]),s.R0)).reshape(2,n,len(BONES),4);q[1]*=np.sign((q[0]*q[1]).sum(-1))[...,None]+1e-9;q=q[0]*(1-w)+q[1]*w;return q2m(q/np.linalg.norm(q,axis=-1)[...,None]),P
        R,P=s.g.clip(a,[s.M[x] for x in BONES])
        if b:r2,p2=s.g.clip(b,[s.M[x] for x in BONES]);R,P=np.concatenate([R,r2[1:]]),np.concatenate([P,p2[1:]])        # (a move and its way back)
        return np.einsum('nqij,qkj->nqik',R,s.R0),P
S={}
def src(k,a):
    if (k,a) not in S:S[k,a]=Src(k,a)
    return S[k,a]
def yaw(v):return np.arctan2(v[0],v[2])
def front(P,f):                                   # (where the hips face)
    I=BONES.index;h=P[f,I('thigh_L')]-P[f,I('thigh_R')];return np.array([-h[2],0,h[0]])
OUTJ=dict(fps=FPS,bones=BONES,limb=[a for a,_ in LIMB],src={},clips={})
def add(name,kind,arg,a,b=0,hit=None,by=None,face='end',loop=0,key=None,keyat=None,trim=None,warp=None,fist=0,box=0):
    s=src(kind,arg);R,P=s.cut(a,b)
    if box:R=upright(R,R[0],FIGHT)
    I=BONES.index;n=len(R)
    if trim:R,P=R[trim[0]:trim[1]],P[trim[0]:trim[1]];n=len(R)
    if kind=='r' and fight_rig.MOVES[a][1]:hit=round(fight_rig.MOVES[a][1]*FPS)
    if warp:                                      # (its own times brought to better ones: a jab that does not hang in the air)
        f=np.interp(np.arange(round(warp[-1][1]*FPS)+1)/FPS,[w[1] for w in warp],[w[0] for w in warp])*FPS;i=np.minimum(np.floor(f).astype(int),n-2);w=(f-i)[:,None,None];q=m2q(R);A_,B_=q[i],q[i+1]
        B_=B_*np.where((A_*B_).sum(-1)<0,-1,1)[...,None];q=A_*(1-w)+B_*w;R=q2m(q/np.linalg.norm(q,axis=-1)[...,None]);P=P[i]*(1-w)+P[i+1]*w;n=len(R)
    if fist:                                      # (a fist is straight on its forearm)
        for g in('_L','_R'):
            u=s.T[I('hand'+g)]-s.T[I('lowerarm'+g)];u/=np.linalg.norm(u)
            for f in range(n):
                x,y=R[f,I('hand'+g)]@u,R[f,I('lowerarm'+g)]@u;v=np.cross(x,y);c=x@y;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);R[f,I('hand'+g)]=(np.eye(3)+K+K@K/(1+c))@R[f,I('hand'+g)]
    h=None if hit is None else round((hit-a)/s.rate*FPS) if kind=='c' else hit
    if key is not None:r2,p2=s.cut(key-1,key+1);d=p2[-1,I(by)]-p2[-1,0]          # (it faces as this other blow of the recording does)
    elif by:d=P[h,I(by)]-P[h,0]
    elif face=='as':d=np.array([0,0,1.])                                          # (the library's own front)
    else:d=front(P,{'end':-1,'start':0,'mid':n//2}[face] if isinstance(face,str) else face)
    if kind=='c' and False:d=-d
    y=-yaw(d);c,q=np.cos(y),np.sin(y);Y=np.array([[c,0,q],[0,1,0],[-q,0,c]]);R=np.einsum('ij,nqjk->nqik',Y,R);P=np.einsum('ij,nqj->nqi',Y,P)
    fl=P[:,[I('foot_L'),I('foot_R'),I('toes_L'),I('toes_R')],1].min() if kind=='c' else 0
    H=P[:,0].copy();H[:,1]-=0;base=min(s.T[I('toes_L'),1],s.T[I('toes_R'),1]);p=(H-[H[0,0],0,H[0,2]])/s.leg;p[:,1]=(P[:,0,1]-P[:,1:,1].min())/s.leg if False else p[:,1]
    if loop:                                      # (its ends made to meet over the last k frames)
        k=loop;Q=m2q(R)
        for i in range(k):
            w=(i+1)/k;a_=Q[n-k+i];b_=m2q(R[0]) ;b_=b_*np.where((a_*b_).sum(-1)<0,-1,1)[:,None]
            # toward the start's own run-up: the frames before it aren't there, so the first pose
            Q[n-k+i]=(a_*(1-w)+b_*w);p[n-k+i]=p[n-k+i]*(1-w)+np.array([p[-1,0]*0,p[0,1],0])*w
        R=q2m(Q/np.linalg.norm(Q,axis=-1)[...,None])
    Q=m2q(R)
    for i in range(1,n):Q[i]*=np.where((Q[i]*Q[i-1]).sum(-1)<0,-1,1)[:,None]
    k=('g' if kind=='r' else kind)+arg
    if k not in OUTJ['src']:OUTJ['src'][k]=[s.dir[a] for a,_ in LIMB]
    e=lambda x,m:base64.b64encode(np.clip(np.round(x*m),-32767,32767).astype('<i2').tobytes()).decode()
    OUTJ['clips'][name]=dict(s=k,n=n,q=e(Q,32767),p=e(p,8000),**({} if h is None else {'hit':round(h/FPS,3)}),**({'loop':1} if loop else {}))
    print('%-10s %3d frames %.2f s'%(name,n,(n-1)/FPS),'hit',h,'moved',(p[-1]*s.leg/s.leg).round(2)[[0,2]],'hips',p[:,1].min().round(2),p[:,1].max().round(2))
def main():
    import cliplist
    for a in cliplist.CLIPS:add(*a[0],**a[1])
    s=json.dumps(OUTJ,separators=(',',':'));open(OUT,'w').write(s);print(len(s)//1024,'KB')
if __name__=='__main__':main()
