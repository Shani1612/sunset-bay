# muscle on a finished model, without building it again: bulk.py file.glb [amount]
# The skin and the clothes are moved by the same function of where they are on the body (round the arm's bones, over the
# chest and the back), so nothing comes through. Normals follow. Once per file (asset.extras.bulk).
import sys,json,struct,numpy as np
path=sys.argv[1];AMT=float(sys.argv[2]) if len(sys.argv)>2 else 1.
b=open(path,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);BIN=bytearray(b[28+n:]);N=J['nodes']
if J['asset'].get('extras',{}).get('bulk'):sys.exit('done before')
CT={5126:np.float32,5123:np.uint16,5121:np.uint8,5125:np.uint32};NC={'VEC4':4,'VEC3':3,'VEC2':2,'SCALAR':1,'MAT4':16}
def rd(k):
    a=J['accessors'][k];v=J['bufferViews'][a['bufferView']];c=NC[a['type']];dt=np.dtype(CT[a['componentType']]);o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride') or dt.itemsize*c
    i=(o+np.arange(a['count'])[:,None]*st+np.arange(dt.itemsize*c));x=np.frombuffer(np.frombuffer(bytes(BIN),np.uint8)[i].tobytes(),dt).reshape(-1,c);return x
def wr(k,x):
    a=J['accessors'][k];v=J['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride') or x.shape[1]*4
    x=x.astype('<f4')
    for i in range(len(x)):BIN[o+i*st:o+i*st+x.shape[1]*4]=x[i].tobytes()
    if 'min' in a:a['min']=[float(q) for q in x.min(0)];a['max']=[float(q) for q in x.max(0)]
sk=J['skins'][0];IB=rd(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float);JN=[N[j]['name'] for j in sk['joints']];pos={k:np.linalg.inv(m)[:3,3] for k,m in zip(JN,IB)}
X=np.eye(3)
if abs((pos['head']-pos['pelvis'])[2])>abs((pos['head']-pos['pelvis'])[1]):X=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
pos={k:X@p for k,p in pos.items()};col=lambda pre:[i for i,x in enumerate(JN) if x.startswith(pre)]
bump=lambda x,c,w:np.exp(-((x-c)/w)**2)
sm=lambda a,c,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(c-a),0,1))
AH=np.array([0,0,1.])
def warp(p,W):
    d=np.zeros_like(p);x0=pos['spine02'][0]
    for g,s in(('L',1),('R',-1)):
        s=np.sign(pos['upperarm_'+g][0]-x0)
        for a,e,wp,kf in(('upperarm_','lowerarm_','upperarm_',lambda t,f:.10*sm(.05,.45,t)+.19*bump(t,.58,.25)*(1+.35*np.abs(f))),('lowerarm_','hand_','lowerarm_',lambda t,f:.27*bump(t,.24,.30)+.10*(1-sm(.55,1.,t)))):
            A,E=pos[a+g],pos[e+g];u=E-A;l=np.linalg.norm(u);u/=l;q=p-A;t=q@u/l;r=q-np.outer(q@u,u);rn=np.linalg.norm(r,axis=1)+1e-9;fr=AH-u*(AH@u);fr/=np.linalg.norm(fr);f=(r@fr)/rn
            w=W[:,col(wp+g)].sum(1);k=kf(t,f)*w
            d+=r*k[:,None]
        # the shoulder's cap out and up, the chest and the lats
        S=pos['upperarm_'+g];q=p-S;arm=W[:,col('upperarm_'+g)+col('clavicle_'+g)].sum(1);tors=W[:,col('spine')+col('clavicle_')].sum(1)
        side=(p[:,0]-x0)*s;H=pos['neck'][1]-pos['spine01'][1];hh=(p[:,1]-pos['spine01'][1])/H;half=abs(S[0]-x0);zc=pos['spine03'][2]
        d[:,0]+=s*.003*bump(np.linalg.norm(q-np.array([s*.02,-.01,0]),axis=1),0,.085)*np.minimum(1,arm+tors)
        fwd=sm(0.,.08,p[:,2]-zc);back=sm(0.,.08,zc-p[:,2]+.02)
        on=(side>0)*1.
        d[:,2]+=on*tors*fwd*.017*bump(side,half*.52,half*.42)*bump(hh,.72,.17)
        d[:,2]-=on*tors*back*.009*bump(side,half*.55,half*.45)*bump(hh,.70,.28)
        d[:,0]+=s*on*tors*.013*sm(half*.3,half*.85,side)*bump(hh,.62,.28)
        d[:,1]+=on*tors*.009*bump(side,half*.45,half*.28)*sm(.86,1.,hh)*(1-sm(1.,1.25,hh))      # trapezius
        # the thighs a little
        A,E=pos['thigh_'+g],pos['calf_'+g];u=(E-A)/np.linalg.norm(E-A);t=(p-A)@u/np.linalg.norm(E-A);r=(p-A)-np.outer((p-A)@u,u);d+=r*(W[:,col('thigh_'+g)].sum(1)*.06*bump(t,.45,.35))[:,None]
    nk=W[:,col('neck')].sum(1);c=pos['neck'];r=p-c;r[:,1]=0;u=(p[:,1]-c[1])/(pos['head'][1]-c[1]);d+=r*(nk*.10*(1-sm(.6,1.1,u)))[:,None]
    return d*AMT
def vn(p,I):
    T=I.reshape(-1,3);f=np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]]);o=np.zeros_like(p)
    for k in range(3):np.add.at(o,T[:,k],f)
    # (seams: the same place, one normal)
    _,g=np.unique(np.round(p,5),axis=0,return_inverse=True);g=g.ravel();s=np.zeros((g.max()+1,3));np.add.at(s,g,o);o=s[g];return o/(np.linalg.norm(o,axis=1)[:,None]+1e-12)
done=set()
for m in J['meshes']:
    for pr in m['primitives']:
        A=pr['attributes']
        if A['POSITION'] in done or 'JOINTS_0' not in A:continue
        done.add(A['POSITION']);p=rd(A['POSITION']).astype(float)@X.T;j=rd(A['JOINTS_0']).astype(int);w=rd(A['WEIGHTS_0']).astype(float)
        if J['accessors'][A['WEIGHTS_0']]['componentType']!=5126:w/=w.sum(1)[:,None]
        W=np.zeros((len(p),len(JN)));[np.add.at(W,(np.arange(len(p)),j[:,k]),w[:,k]) for k in range(4)]
        d=warp(p,W);q=p+d;I=rd(pr['indices']).ravel().astype(int);no=rd(A['NORMAL']).astype(float)@X.T;no=no+vn(q,I)-vn(p,I);no/=np.linalg.norm(no,axis=1)[:,None]+1e-12
        print(m['name'],'most',(np.linalg.norm(d,axis=1).max()*1000).round(1),'mm')
        if np.abs(d).max()<1e-5:continue
        wr(A['POSITION'],q@X);wr(A['NORMAL'],no@X)
J['asset'].setdefault('extras',{})['bulk']=AMT;js=json.dumps(J,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(BIN))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(BIN),0x4E4942)+bytes(BIN))
