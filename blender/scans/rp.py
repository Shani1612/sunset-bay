# the scans that come with a skeleton (Renderpeople): their 89 joints' weights on the game's 53 -> SCAN_WORK/rig/<name>.npz
import sys,re
from lib import *
MAP={'hip':'pelvis','root':'pelvis','rootjoint':'pelvis','spine_01':'spine01','spine_02':'spine02','spine_03':'spine03','neck':'neck','head':'head'}
for g in 'lr':
    G_=g.upper();MAP.update({f'shoulder_{g}':'clavicle_'+G_,f'upperarm_{g}':'upperarm_'+G_,f'upperarm_twist_{g}':'upperarm_'+G_,f'lowerarm_{g}':'lowerarm_'+G_,f'lowerarm_twist_{g}':'lowerarm_'+G_,f'hand_{g}':'hand_'+G_,f'upperleg_{g}':'thigh_'+G_,f'upperleg_twist_{g}':'thigh_'+G_,f'lowerleg_{g}':'calf_'+G_,f'lowerleg_twist_{g}':'calf_'+G_,f'foot_{g}':'foot_'+G_,f'ball_{g}':'toes_'+G_,f'foot_end_{g}':'toes_'+G_})
    for f in('thumb','index','middle','ring','pinky'):
        for k in '123':MAP[f'{f}_0{k}_{g}']=f'{f}0{k}_{G_}'
        MAP[f'{f}_end_{g}']=f'{f}03_{G_}'
def main(n,X):
    r=rigs()[X];g=G(W+f'/dl/{n}/scene.gltf');J=g.J;sk=J['skins'][0];ib=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);P={'root':np.zeros(3)};to=[]
    for k,i in enumerate(sk['joints']):
        nm=re.sub(r'_0\d+$','',J['nodes'][i]['name']) ;nm=re.sub(r'^.*?(?=(root|hip|spine|neck|head|jaw|eye|mouth|shoulder|upperarm|lowerarm|hand|thumb|index|middle|ring|pinky|upperleg|lowerleg|foot|ball))','',nm)
        t=MAP.get(nm,'head');to.append(r.N.index(t))
        if t not in P and MAP.get(nm) and 'twist' not in nm and 'end' not in nm and nm not in('root','rootJoint'):P[t]=np.linalg.inv(ib[k])[:3,3]/100
    miss=[b for b in r.N if b not in P];assert not miss,miss
    V=[];N=[];U=[];I=[];WT=[];b=0
    for pr in J['meshes'][0]['primitives']:
        a=pr['attributes'];v=g.acc(a['POSITION'])/100;V.append(v);N.append(g.acc(a['NORMAL']));U.append(g.acc(a['TEXCOORD_0']));I.append(g.acc(pr['indices']).reshape(-1,3).astype(int)+b);b+=len(v)
        w=np.zeros((len(v),len(r.N)));j=g.acc(a['JOINTS_0']);s=g.acc(a['WEIGHTS_0'])
        for h in range(4):np.add.at(w,(np.arange(len(v)),np.array(to)[j[:,h]]),s[:,h])
        WT.append(w/w.sum(1,keepdims=True))
    V=np.concatenate(V);lo=V[:,1].min();V[:,1]-=lo
    for k in P:
        if k!='root':P[k]=P[k]-[0,lo,0]
    os.makedirs(W+'/rig',exist_ok=True);tx=[g.dir+'/'+i['uri'] for i in J['images']]
    np.savez(W+f'/rig/{n}.npz',v=V,n=np.concatenate(N),uv=np.concatenate(U),i=np.concatenate(I),w=np.concatenate(WT).astype(np.float32),names=r.N,P=np.array([P[k] for k in r.N]),tex=tx[0],nor=tx[1] if len(tx)>1 else '',sex=X)
    print(n,'height',V[:,1].max().round(3),'tris',sum(map(len,I)))
if __name__=='__main__':
    for a in sys.argv[1:]:main(*a.split('='))
