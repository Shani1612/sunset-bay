# shared: GLB reading and writing, rotations, and the game's skeleton with its clips (from assets/people/{M,F}.glb)
import json,struct,os,numpy as np
from scipy.spatial.transform import Rotation as Ro
HERE=os.path.dirname(os.path.abspath(__file__));W=os.environ['SCAN_WORK']
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class G:
    def __init__(s,p):
        if p.endswith('.gltf'):
            s.J=json.load(open(p));d=os.path.dirname(p);s.B=[open(d+'/'+b['uri'],'rb').read() for b in s.J['buffers']];s.dir=d
        else:
            b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];s.J=json.loads(b[20:20+n]);s.B=[b[28+n:]]
    def acc(s,i):
        a=s.J['accessors'][i];v=s.J['bufferViews'][a['bufferView']];t=CT[a['componentType']];nc=NC[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);z=np.dtype(t).itemsize*nc;st=v.get('byteStride',z);b=s.B[v['buffer']]
        d=np.frombuffer(b,t,a['count']*nc,o) if st==z else np.lib.stride_tricks.as_strided(np.frombuffer(b[o:o+st*(a['count']-1)+z],np.uint8),(a['count'],z),(st,1)).copy().view(t)
        d=d.reshape(a['count'],nc);return d.astype(np.float32)/np.iinfo(t).max if a.get('normalized') else d
    def local(s,n):
        if 'matrix' in n:return np.array(n['matrix'],float).reshape(4,4).T
        M=np.eye(4);M[:3,:3]=Ro.from_quat(n.get('rotation',[0,0,0,1])).as_matrix()*np.array(n.get('scale',[1,1,1]));M[:3,3]=n.get('translation',[0,0,0]);return M
    def world(s):
        N=s.J['nodes'];M=[None]*len(N)
        def go(i,p):
            M[i]=p@s.local(N[i])
            for c in N[i].get('children',[]):go(c,M[i])
        for r in s.J['scenes'][s.J.get('scene',0)]['nodes']:go(r,np.eye(4))
        return M
def orth(m):u,_,v=np.linalg.svd(m);return u@v
def between(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);c=np.cross(a,b);s=np.linalg.norm(c)
    return np.eye(3) if s<1e-8 else Ro.from_rotvec(c/s*np.arctan2(s,a@b)).as_matrix()
CH={};TRUNK=('root','pelvis','spine01','spine02','spine03','neck','head')
for g in 'LR':
    CH.update({'clavicle_'+g:'upperarm_'+g,'upperarm_'+g:'lowerarm_'+g,'lowerarm_'+g:'hand_'+g,'thigh_'+g:'calf_'+g,'calf_'+g:'foot_'+g,'foot_'+g:'toes_'+g})
    for f in('thumb','index','middle','ring','pinky'):CH.update({f+'01_'+g:f+'02_'+g,f+'02_'+g:f+'03_'+g})
def solve(N,PA,Pt,Ps,trunk=np.eye(3)):
    """C[bone]: the turn from the bind pose Pt (joint places) to the pose Ps, twist-free down each limb"""
    C={}
    def fr(H,g):
        a=H['middle01_'+g]-H['hand_'+g];a=a/np.linalg.norm(a);b=H['pinky01_'+g]-H['index01_'+g];b=b-a*(a@b);b/=np.linalg.norm(b);return np.stack([a,b,np.cross(a,b)],1)
    for n in N:
        p=PA[n];cp=C[p] if p else np.eye(3)
        if n in TRUNK:C[n]=trunk
        elif n[:5]=='hand_':C[n]=fr(Ps,n[-1])@fr(Pt,n[-1]).T
        elif n[:4] in('foot','toes'):
            g=n[-1];y=lambda H:np.array([H['toes_'+g][0]-H['foot_'+g][0],0,H['toes_'+g][2]-H['foot_'+g][2]]);C[n]=between(y(Pt),y(Ps))
        elif n in CH:C[n]=between(cp@(Pt[CH[n]]-Pt[n]),Ps[CH[n]]-Ps[n])@cp
        else:C[n]=cp
    return C
class Rig:
    """the game's own skeleton: names in order (parents first), parents, bind rotations and places, clips"""
    def __init__(s,p):
        g=s.g=G(p);J=g.J;N=J['nodes'];par={c:i for i,n in enumerate(N) for c in n.get('children',[])};sk=J['skins'][0];ib=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);s.N=[];s.R={};s.P={};s.PA={};s.nd={}
        for i,m in zip(sk['joints'],ib):
            n=N[i]['name'];w=np.linalg.inv(m.astype(float));s.N.append(n);s.R[n]=orth(w[:3,:3]);s.P[n]=w[:3,3];s.PA[n]=N[par[i]]['name'] if par.get(i) in sk['joints'] else None;s.nd[i]=n
        o=[];
        while len(o)<len(s.N):o+=[n for n in s.N if n not in o and(not s.PA[n] or s.PA[n] in o)]
        s.N=o;s.C={}
        for a in J.get('animations',[]):
            c={}
            for ch in a['channels']:
                q=a['samplers'][ch['sampler']];n=s.nd.get(ch['target']['node'])
                if n:c[(n,ch['target']['path'][0])]=(g.acc(q['input'])[:,0],g.acc(q['output']))
            s.C[a['name']]=c
    def fk(s,q,pel):
        """world rotations and places of one frame: q {bone: matrix (local)}, pel the pelvis's local place"""
        R={};P={}
        for n in s.N:
            p=s.PA[n]
            if not p:R[n]=s.R[n];P[n]=s.P[n];continue
            l=s.R[p].T@(s.P[n]-s.P[p]) if n!='pelvis' or pel is None else pel
            R[n]=R[p]@q.get(n,s.R[p].T@s.R[n]);P[n]=P[p]+R[p]@l
        return R,P
def rigs():return {x:Rig(HERE+f'/../../city/assets/people/{x}.glb') for x in 'MF'}
