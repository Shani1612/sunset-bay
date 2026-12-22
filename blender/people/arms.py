# the arms a little nearer the body, standing and walking: arms.py file.glb ... (the clips came from a wider body)
import sys,json,struct,numpy as np
from relax import qm,rot,ax
DEG=dict(Idle=5.5,Walk=3.5,Talk=2.5,Look=5,Phone=2)      # towards the body
BACK=dict(Idle=(11,9),Look=(9,7),Walk=(3,0))             # and back: at the shoulder, at the elbow
for p in sys.argv[1:]:
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=bytearray(b[28+n:]);N=J['nodes'];ix={x['name']:i for i,x in enumerate(N)};par={c:i for i,x in enumerate(N) for c in x.get('children',[])}
    if J['asset'].get('extras',{}).get('arms'):print(p,'done before');continue
    def arr(i):
        a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];return np.frombuffer(B,np.float32,a['count']*4,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,4)
    out=set()
    for a in J['animations']:
        if a['name'] not in DEG:continue
        ch={c['target']['node']:a['samplers'][c['sampler']]['output'] for c in a['channels'] if c['target']['path']=='rotation'}
        for g,s in(('L',-1),('R',1)):
            for bone in('upperarm_','lowerarm_'):
                i=ix[bone+g];q=(0,0,0,1);k=par[i];C=[]
                bk=BACK.get(a['name'],(0,0))[bone[0]=='l'];sd=s*DEG[a['name']]*(bone[0]=='u')
                if ch[i] in out or not(bk or sd):continue
                while k is not None:C.append(k);k=par.get(k)
                for k in reversed(C):q=qm(q,tuple(map(float,arr(ch[k]).mean(0) if k in ch and k!=C[-1] else N[k].get('rotation',[0,0,0,1]))))
                m=sum(x*x for x in q)**.5;q=tuple(x/m for x in q);iq=(-q[0],-q[1],-q[2],q[3]);D=qm(ax(rot(iq,(1,0,0)),bk),ax(rot(iq,(0,0,1)),sd));w=arr(ch[i]);out.add(ch[i]);w[:]=np.array([qm(D,tuple(map(float,r))) for r in w],np.float32)
    J['asset'].setdefault('extras',{})['arms']=1;js=json.dumps(J,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
    open(p,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(B))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(B),0x4E4942)+bytes(B));print(p,'ok')
