# stage 2: the weights, on the man's mesh (the woman's points are the same): bone heat, then cleaned by the labelled regions -> weights.npz
import bpy,os,sys,json,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import bones as BN
W=os.environ['PW']+'/';B=np.load(W+'base.npz');JJ=json.load(open(W+'joints.json'));F=[[int(v) for v in q if v>=0] for q in B['faces']];fs=B['fs'];R={}
for s in 'MF':
    V=B['V'+s];J={k:np.array(v) for k,v in JJ[s].items()};bpy.ops.wm.read_factory_settings(use_empty=True)
    me=bpy.data.meshes.new('b');me.from_pydata(V.tolist(),[],F);o=bpy.data.objects.new('b',me);bpy.context.collection.objects.link(o)
    A=bpy.data.armatures.new('a');a=bpy.data.objects.new('a',A);bpy.context.collection.objects.link(a);bpy.context.view_layer.objects.active=a;bpy.ops.object.mode_set(mode='EDIT')
    for n,p,h,t in BN.B:
        if h is None or t is None:continue
        b=A.edit_bones.new(n);b.head=J[h];b.tail=J[t]
        if n=='jaw':A.edit_bones.remove(b)
    bpy.ops.object.mode_set(mode='OBJECT')
    for x in (o,a):x.select_set(True)
    bpy.context.view_layer.objects.active=a;bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    X=np.zeros((len(V),len(BN.NAMES)));g={i:BN.NAMES.index(x.name) for i,x in enumerate(o.vertex_groups)}
    for i,v in enumerate(me.vertices):
        for e in v.groups:X[i,g[e.group]]=e.weight
    print(s,'no weight',(X.sum(1)<.01).sum());R[s]=X
X=(R['M']+R['F'])/2
# neighbours
E=np.array(sorted({tuple(sorted((q[k],q[k-1]))) for q in F for k in range(len(q))}));n=len(X);deg=np.bincount(E.ravel(),minlength=n)[:,None]
def smooth(X,k,m=1.):
    for _ in range(k):
        S=np.zeros_like(X);np.add.at(S,E[:,0],X[E[:,1]]);np.add.at(S,E[:,1],X[E[:,0]]);X=X+(S/deg-X)*.5*m
    return X
bad=X.sum(1)<.01
for _ in range(40):
    if not bad.any():break
    S=np.zeros_like(X);np.add.at(S,E[:,0],X[E[:,1]]);np.add.at(S,E[:,1],X[E[:,0]]);X[bad]=(S/deg)[bad];bad=X.sum(1)<.01
X/=X.sum(1,keepdims=True)
# (by region: a finger follows its own bones only, the head has no clavicle, the left leg no right leg)
def pts(k):
    m=np.zeros(n,bool)
    for q,f in zip(F,fs):
        if f in k:m[q]=True
    return m
I=BN.NAMES.index
def only(k,names):
    m=pts(k);a=[I(x) for x in names];Y=np.zeros_like(X[m]);Y[:,a]=X[m][:,a];z=Y.sum(1)<1e-4;Y[z,a[0]]=1;X[m]=Y/Y.sum(1,keepdims=True)
FG={'L':dict(pinky=range(64,68),ring=range(68,72),middle=range(72,76),index=range(76,80),thumb=range(80,84)),'R':dict(pinky=range(100,104),ring=range(96,100),middle=range(92,96),index=range(88,92),thumb=range(84,88))}
for S in 'LR':
    for f,k in FG[S].items():only(list(k),[f'{f}0{i}_{S}' for i in (1,2,3)]+(['hand_'+S] if f!='thumb' else ['hand_'+S]))
    only([9 if S=='L' else 10],['hand_'+S,'lowerarm_'+S]+[f'{f}01_{S}' for f in BN.F5]+[f'{f}02_{S}' for f in ('thumb',)])
    o_='R' if S=='L' else 'L';m=pts([15,24,14] if S=='L' else [16,23,13]);X[np.ix_(m,[I(b+o_) for b in ('thigh_','calf_','foot_','toes_')])]=0
only([2,3,4,5,7,8,22],['head']);h=pts([17]);hz=B['VM'][:,2]>JJ['M']['chin'][2]+.02;m=h&hz;X[m]=0;X[m,I('head')]=1
X/=X.sum(1,keepdims=True);X=smooth(X,3);tips=pts([k for S in 'LR' for r in FG[S].values() for k in r]);
# the jaw: what hangs below the line from the ear's lobe to the corner of the mouth; the upper lids
V=B['VM'].astype(float);J={k:np.array(v) for k,v in JJ['M'].items()};lip=pts([22]);up=pts([7]);seam=pts([7])&pts([17]);mid=V[seam].mean(0)
d=(V-J['jaw'])@np.array([0,-(mid[2]-.0-J['jaw'][2]),(mid[1]-J['jaw'][1])])*-1;ln=np.hypot(mid[1]-J['jaw'][1],mid[2]-J['jaw'][2]);d/=ln      # + below the line
if d[V[:,2].argmin()]<0:d=-d
fr=np.clip((J['jaw'][1]+.012-V[:,1])/.03,0,1);nk=np.clip((V[:,2]-(J['chin'][2]-.035))/.03,0,1);jw=np.clip(d/.014+.5,0,1)*fr*nk*(h|lip|pts([8]))
xm=np.abs(V[seam,0]).max();low=pts([22])&(V[:,2]>mid[2]-.02)&(V[:,1]<V[seam,1].max());jw[low]=np.maximum(jw[low],np.clip((xm*1.05-np.abs(V[low,0]))/(xm*.35),0,1));jw[pts([8])]=1;jw[pts([7])]=0;jk=jw.copy()
up_=pts([17])&(V[:,2]>mid[2]-.004)&(np.abs(V[:,0])<xm*.9)&(V[:,1]<V[seam,1].max());jw[up_]=0;jw=smooth(jw[:,None],3)[:,0];jw[pts([8])&~pts([22])]=1;jw[pts([7])]=0;jw[up_]*=.15;jw[low&(np.abs(V[:,0])<xm*.6)]=1
for S in 'LR':
    ring=B['ring'+S];e=J['eye_'+S];q=V-e;r0=ring==0;xs=q[r0];a_,b_=xs[xs[:,0].argmin()],xs[xs[:,0].argmax()];zc=np.interp(q[:,0],[a_[0],b_[0]],[a_[2],b_[2]])      # (the line between the eye's corners)
    L=np.array([1,1,.97,.72,.38,.12,0,0,0,0])[ring]*np.clip((q[:,2]-zc+.0006)/.0030,0,1);X*=(1-L)[:,None];X[:,I('lid_'+S)]+=L
X[:,I('head')]-=0;X*=(1-jw)[:,None];X[:,I('jaw')]+=jw
# four bones a point
o4=np.argsort(-X,1)[:,:4];w=np.take_along_axis(X,o4,1);w/=w.sum(1,keepdims=True);np.savez(W+'weights.npz',b=o4.astype(np.uint8),w=w.astype(np.float32))
print('bones a point',(X>.01).sum(1).max(),'jaw',(jw>.5).sum(),'lids',[(X[:,I('lid_'+S)]>.3).sum() for S in 'LR'])
