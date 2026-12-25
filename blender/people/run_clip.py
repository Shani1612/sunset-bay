# a real person's run (CMU motion capture, free to use: mocap.cs.cmu.edu) put into a model's Run clip:
#   run_clip.py REC.bvh START LENGTH file.glb ...     (START, LENGTH: one stride, in the recording's frames)
# Every bone turns as the runner's turned from the recording's T pose; a limb is first brought from the model's rest
# to that T pose. The stride's ends are made to meet, the hips keep their rise and sway, the feet stand on the ground.
import sys,json,struct,numpy as np,bvh
MAP=dict(pelvis='Hips',spine01='LowerBack',spine02='Spine',spine03='Spine1',neck='Neck1',head='Head')
for g,s in(('L','Left'),('R','Right')):
    MAP.update({'clavicle_'+g:s+'Shoulder','upperarm_'+g:s+'Arm','lowerarm_'+g:s+'ForeArm','hand_'+g:s+'Hand','thigh_'+g:s+'UpLeg','calf_'+g:s+'Leg','foot_'+g:s+'Foot','toes_'+g:s+'ToeBase'})
NEXT=dict(upperarm='lowerarm',lowerarm='hand',thigh='calf',calf='foot');SRC=dict(Arm='ForeArm',ForeArm='Hand',UpLeg='Leg',Leg='Foot')
K=28;OUT=6.0           # keys in the stride; the arms this much further from the body (deg)
def q2m(q):
    x,y,z,w=np.moveaxis(np.asarray(q,float),-1,0);n=x*x+y*y+z*z+w*w;s=2/n
    return np.moveaxis(np.array([[1-s*(y*y+z*z),s*(x*y-z*w),s*(x*z+y*w)],[s*(x*y+z*w),1-s*(x*x+z*z),s*(y*z-x*w)],[s*(x*z-y*w),s*(y*z+x*w),1-s*(x*x+y*y)]]),(0,1),(-2,-1))
def m2q(M):
    M=np.asarray(M);A=np.zeros(M.shape[:-2]+(4,4));m=lambda i,j:M[...,i,j]
    A[...,0,0]=m(0,0)-m(1,1)-m(2,2);A[...,1,1]=m(1,1)-m(0,0)-m(2,2);A[...,2,2]=m(2,2)-m(0,0)-m(1,1);A[...,3,3]=m(0,0)+m(1,1)+m(2,2)
    A[...,0,1]=A[...,1,0]=m(1,0)+m(0,1);A[...,0,2]=A[...,2,0]=m(2,0)+m(0,2);A[...,1,2]=A[...,2,1]=m(2,1)+m(1,2)
    A[...,0,3]=A[...,3,0]=m(2,1)-m(1,2);A[...,1,3]=A[...,3,1]=m(0,2)-m(2,0);A[...,2,3]=A[...,3,2]=m(1,0)-m(0,1)
    return np.linalg.eigh(A)[1][...,:,-1]
def aim(a,b):          # the least turn that takes a to b
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b;S=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+S+S@S/(1+c)
def axis(v,d):
    a=np.radians(d);v=v/np.linalg.norm(v);S=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+np.sin(a)*S+(1-np.cos(a))*S@S
def main():
    B=bvh.load(sys.argv[1]);s0,L=int(sys.argv[2]),int(sys.argv[3]);jx={n:i for i,n in enumerate(B['N'])};t=np.linspace(0,1,K+1)
    D=np.einsum('nqij,qkj->nqik',B['R'],B['R'][0]);P=B['P']
    f=P[s0+L,0]-P[s0,0];yaw=np.arctan2(f[0],f[2]);c,s=np.cos(-yaw),np.sin(-yaw);Y=np.array([[c,0,s],[0,1,0],[-s,0,c]])
    at=s0+t*L;i0=np.floor(at).astype(int);w=at-i0
    lerp=lambda X:X[i0]*(1-w.reshape((-1,)+(1,)*(X.ndim-1)))+X[np.minimum(i0+1,len(X)-1)]*w.reshape((-1,)+(1,)*(X.ndim-1))
    DR=q2m(m2q(np.einsum('ij,nqjk->nqik',Y,lerp(D))));HP=np.einsum('ij,nj->ni',Y,lerp(P[:,0]))
    leg=lambda T:np.linalg.norm(T[0,jx['LeftLeg']]-T[0,jx['LeftUpLeg']])+np.linalg.norm(T[0,jx['LeftFoot']]-T[0,jx['LeftLeg']])
    for path in sys.argv[4:]:
        b=open(path,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);BIN=bytearray(b[28+n:]);N=J['nodes'];ix={x['name']:i for i,x in enumerate(N) if 'name' in x};par={c:i for i,x in enumerate(N) for c in x.get('children',[])}
        order=[];
        def walk(i):order.append(i);[walk(c) for c in N[i].get('children',[])]
        top=ix['root']
        while top in par:top=par[top]
        walk(top)
        A=next(a for a in J['animations'] if a['name']=='Run')
        def rd(k):
            a=J['accessors'][k];v=J['bufferViews'][a['bufferView']];c={'VEC4':4,'VEC3':3,'SCALAR':1}[a['type']];return np.frombuffer(BIN,np.float32,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c).copy()
        fixed={}
        for c in A['channels']:
            if c['target']['path']=='rotation':fixed[c['target']['node']]=rd(A['samplers'][c['sampler']]['output'])[0].astype(float)
        # the rest pose from the skin's bind matrices (the nodes may hold another pose)
        sk=J['skins'][0];a=J['accessors'][sk['inverseBindMatrices']];v=J['bufferViews'][a['bufferView']];IB=np.frombuffer(BIN,np.float32,a['count']*16,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,4,4).transpose(0,2,1).copy()
        G={N[j]['name']:np.linalg.inv(m) for j,m in zip(sk['joints'],IB.astype(float))}
        rest={k:q2m(m2q(m[:3,:3]/np.linalg.norm(m[:3,:3],axis=0))) for k,m in G.items()};pos={k:m[:3,3] for k,m in G.items()}
        X=np.eye(3)                    # (bind space -> up y, ahead +z)
        up=pos['head']-pos['pelvis']
        if abs(up[2])>abs(up[1]):X=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
        rest={k:X@m for k,m in rest.items()};pos={k:X@p for k,p in pos.items()}
        W={}
        for tb,sb in MAP.items():
            if tb not in ix:continue
            k,_,g=tb.partition('_');A0=np.eye(3)
            if k in NEXT:
                side='Left' if g=='L' else 'Right';sd=P[0,jx[side+SRC[sb[len(side):]]]]-P[0,jx[sb]];td=pos[NEXT[k]+'_'+g]-pos[tb];A0=aim(td,sd)
            elif k=='hand':
                side='Left' if g=='L' else 'Right';A0=aim(pos[tb]-pos['lowerarm_'+g],P[0,jx[side+'Hand']]-P[0,jx[side+'ForeArm']])
            W[tb]=DR[:,jx[sb]]@A0@rest[tb]
            if k in('upperarm','lowerarm','hand'):W[tb]=axis(np.array([0,0,1.]),(1 if g=='L' else -1)*OUT*(1 if k=='upperarm' else .6))@W[tb]
        # (the eyes level on average: the runner's chin was up)
        F=(np.einsum('nij,jk,k->ni',W['head'],np.linalg.inv(rest['head']),np.array([0,0,1.]))).mean(0);pit=np.degrees(np.arctan2(F[1],F[2]))
        for tb,k in(('neck',.5),('head',1)):W[tb]=axis(np.array([1.,0,0]),pit*k)@W[tb]
        # the nodes' own turns: each bone against its parent, the parents not in the map held as they are
        wr={};loc={}
        gr=lambda i:q2m(N[i].get('rotation',[0,0,0,1]))
        rootfix=None
        for i in order:
            nm=N[i].get('name');pw=wr[par[i]] if i in par else np.tile(np.eye(3),(K+1,1,1))
            if nm in W:
                lo=np.swapaxes(pw,1,2)@W[nm];q=m2q(lo)
                for k in range(1,K+1):
                    if q[k]@q[k-1]<0:q[k]*=-1
                e=q[0]*(1 if q[0]@q[-1]>0 else -1)         # the ends meet: what is missing spread over the stride
                q=q+(t[:,None]-.5)*0+np.outer(t,(e-q[-1]))
                q/=np.linalg.norm(q,axis=1)[:,None];q[-1]=e;loc[i]=q;wr[i]=pw@q2m(q)
            else:wr[i]=pw@(q2m(fixed[i]) if i in fixed else gr(i))
        # the hips: their rise, sway and surge, to this body's size; then down until the lowest foot stands
        sc=(np.linalg.norm(pos['calf_L']-pos['thigh_L'])+np.linalg.norm(pos['foot_L']-pos['calf_L']))/leg(P)
        h=(HP-HP[0])*sc;h-=np.outer(t,h[-1]);v=(np.linalg.norm((P[s0+L,0]-P[s0,0])[[0,2]])*sc);h-=h[:-1].mean(0)
        def fk(hip):
            wp={}
            for i in order:
                if N[i].get('name')=='pelvis':wp[i]=hip.copy()
                elif i in par and par[i] in wp:wp[i]=wp[par[i]]+np.einsum('nij,j->ni',wr[par[i]],np.array(N[i].get('translation',[0,0,0]),float))
            return wp
        wp=fk(h+pos['pelvis']);low=[]
        for g in 'LR':
            fr=rest['foot_'+g];an=pos['foot_'+g]
            for q in((0,-an[1],-.055),(0,-an[1],pos['toes_'+g][2]-an[2])):low.append(wp[ix['foot_'+g]][:,1]+(np.swapaxes(fr,0,1)@np.array(q)@np.swapaxes(wr[ix['foot_'+g]],1,2))[:,1])
        low=np.array(low);hip=h+pos['pelvis'];hip[:,1]-=low.min()+.004
        pi=ix['pelvis'];pr=par[pi];ptr=np.zeros(3)
        k=pr
        lt=np.einsum('nji,nj->ni',wr[pr],hip-np.array(N[pr].get('translation',[0,0,0]),float))
        T=L*B['dt']
        def add(x,ty):
            while len(BIN)%4:BIN.append(0)
            o=len(BIN);BIN.extend(x.astype('<f4').tobytes());J['bufferViews'].append({'buffer':0,'byteOffset':o,'byteLength':x.size*4});a={'bufferView':len(J['bufferViews'])-1,'componentType':5126,'count':len(x),'type':ty}
            if ty=='SCALAR':a.update(min=[float(x.min())],max=[float(x.max())])
            J['accessors'].append(a);return len(J['accessors'])-1
        ti=add((t*T)[:,None].astype(np.float32),'SCALAR');hold=add(np.array([[0.],[T]],np.float32),'SCALAR')
        ch=[]
        for c in A['channels']:
            i=c['target']['node'];pth=c['target']['path']
            if i in loc and pth=='rotation' or i==pi and pth=='translation':continue
            o=A['samplers'][c['sampler']]['output'];x=rd(o)[:1];ch.append((i,pth,hold,add(np.repeat(x,2,0),J['accessors'][o]['type'])))
        for i,q in loc.items():ch.append((i,'rotation',ti,add(q,'VEC4')))
        ch.append((pi,'translation',ti,add(lt,'VEC3')))
        A['samplers']=[{'input':a,'output':o,'interpolation':'LINEAR'} for _,_,a,o in ch];A['channels']=[{'sampler':k,'target':{'node':i,'path':p}} for k,(i,p,_,_) in enumerate(ch)]
        J['asset'].setdefault('extras',{})['run']=[round(v,3),round(T,4)];J['buffers'][0]['byteLength']=len(BIN)
        while len(BIN)%4:BIN.append(0)
        js=json.dumps(J,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
        open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(BIN))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(BIN),0x4E4942)+bytes(BIN))
        print(path,'stride',round(v,3),'m in',round(T,3),'s =',round(v/T,2),'m/s; hips move',np.ptp(hip,0).round(3),'chin',round(pit,1),'low',low.min(1).round(3))
if __name__=='__main__':main()
