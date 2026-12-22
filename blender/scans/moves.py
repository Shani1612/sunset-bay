# all the clips' rotations, shared by everyone of a sex: city/assets/people/moves_{M,F}.bin: [u32 header length][JSON][int16 quaternions]
from lib import *
import re
KEEP=['Run','Sit','SitPhone','Drive','DriveL','DriveR','Lounge','Tread','Lie','Phone','Guard','Jab','Cross','HitHead','HitBody','FallBack','GetUp'];FT=re.compile(r'^(thumb|index|middle|ring|pinky)0\d_')
R=rigs()
for X in 'MF':
    r=R[X];C=np.load(W+f'/clips_{X}.npz');H={};B=bytearray();times=[]
    def add(n,t,tr):
        o=len(B)
        for k,q in tr:B.extend(np.round(q*32767).astype('<i2').tobytes())
        H[n]=dict(t=[round(float(x),4) for x in t],b=[k for k,_ in tr],o=o)
    for n in C.files:
        if not n.endswith('_q'):continue
        c=n[:-2];q=C[n];add(c,C[c+'_t'],[(k,q[:,i]) for i,k in enumerate(r.N) if k!='root' and not FT.match(k)])
        if c.startswith('Idle'):H[c]['rest']={k:[round(float(x),4) for x in q[0,i]] for i,k in enumerate(r.N) if FT.match(k)}
    for n in KEEP:
        a=r.C[n];t=a[('pelvis','t')][0];L=[]
        for (k,p),(tt,v) in a.items():
            if p!='r' or k=='root' or FT.match(k) and n not in('Jab','Cross','Guard','Phone','SitPhone'):continue
            v=v.copy()
            for i in range(1,len(v)):v[i]*=1 if v[i]@v[i-1]>=0 else -1
            L.append((k,np.stack([np.interp(t,tt,v[:,j]) for j in range(4)],1) if len(v)!=len(t) else v))
        add(n,t,L)
    j=json.dumps(H,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(HERE+f'/../../city/assets/people/moves_{X}.bin','wb').write(struct.pack('<I',len(j))+j+bytes(B));print(X,len(H),'clips KB',(len(j)+len(B))//1024)
