# stage 1: the two sculpted bodies (Blender Studio, CC0) -> base.npz
#   the man and the woman share one topology (10,582 points), one UV and one set of labelled regions ("face sets", down to
#   each finger bone and nail); the joints are the middles of the loops between those regions.
# run: PW=work blender -b --python base.py
import bpy,glob,os,json,numpy as np
from collections import defaultdict
W=os.environ['PW']+'/'
with bpy.data.libraries.load(glob.glob(W+'hbm/*/human_base_meshes_bundle.blend')[0]) as (a,b):
    b.objects=[n for n in a.objects if n.startswith(('GEO-body_male_realistic','GEO-body_female_realistic'))]
O={o.name:o for o in b.objects if o};out={}
for s,n in (('M','male'),('F','female')):
    o=O[f'GEO-body_{n}_realistic']
    for x in [o]+[O[f'GEO-body_{n}_realistic.eye.{S}'] for S in 'LR']:bpy.context.collection.objects.link(x)
    o.location=(0,0,0);d=o.data
    m=o.modifiers[0];m.levels=m.render_levels=m.total_levels;bpy.context.view_layer.update()
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;nb=len(d.vertices)
    co=np.empty(len(e.vertices)*3,np.float32);e.vertices.foreach_get('co',co);co=co.reshape(-1,3)
    # (the coarse points stay first when a mesh is subdivided: taken on the finest surface)
    raw=np.array([v.co for v in d.vertices]);print(s,'levels',m.total_levels,len(co),'moved',np.abs(co[:nb]-raw).max())
    V=co[:nb].copy()
    if s=='M':
        Q=[list(p.vertices) for p in d.polygons];out['faces']=np.array([q if len(q)==4 else q+[-1] for q in Q]);key=[frozenset(q) for q in Q]
        out['uv']=np.array([l.uv for l in d.uv_layers[0].data],np.float32);fs=np.array([x.value for x in d.attributes['.sculpt_face_set'].data]);out['fs']=fs;out['loops']=np.array([p.loop_start for p in d.polygons])
    else:print('same topology:',[frozenset(p.vertices) for p in d.polygons]==key)
    z=V[:,2].min();V[:,2]-=z;out['V'+s]=V;out['hi'+s]=co-[0,0,z]
    for S in 'LR':
        x=O[f'GEO-body_{n}_realistic.eye.{S}'];M=np.array(x.matrix_world);P=np.array([v.co for v in x.data.vertices]);P=P@M[:3,:3].T+M[:3,3]-[0,0,z]
        out[f'eye{s}{S}']=(P.max(0)+P.min(0))/2;out[f'eyeR{s}{S}']=np.ptp(P,0)/2
        if S=='L':out['eye'+s]=P.astype(np.float32);out['eyeF']=np.array([(list(p.vertices)+[-1])[:4] for p in x.data.polygons]);out['eyeUV']=np.array([l.uv for l in x.data.uv_layers[0].data],np.float32);out['eyeLoops']=np.array([p.loop_start for p in x.data.polygons])
# the loops between regions
E=defaultdict(set);F=out['faces']
for i,q in enumerate(F):
    q=[v for v in q if v>=0]
    for k in range(len(q)):E[frozenset((q[k],q[k-1]))].add(int(fs[i]))
L=defaultdict(set)
for ek,t in E.items():
    if len(t)==2:L[tuple(sorted(t))]|=set(ek)
def lp(V,a,b):return V[sorted(L[tuple(sorted((a,b)))])].mean(0)
def reg(V,k):return V[np.unique(F[np.isin(fs,k)][F[np.isin(fs,k)]>=0])]
# (the man's left is +x; he faces -y)
ARM={'L':(1,21,12,9),'R':(1,20,11,10)};FING={'L':dict(pinky=(64,65,66,67),ring=(68,69,70,71),middle=(72,73,74,75),index=(76,77,78,79),thumb=(80,81,82,83)),'R':dict(pinky=(100,101,102,103),ring=(96,97,98,99),middle=(92,93,94,95),index=(88,89,90,91),thumb=(84,85,86,87))}
LEG={'L':(18,24,15,14,25),'R':(18,23,16,13,26)}
def joints(s):
    V=out['V'+s].astype(float);J={};H=V[:,2].max();k=H/1.69;f=lambda x,y,z:np.array([x,y,z],float)
    hipc=(lp(V,18,23)+lp(V,18,24))/2;torso=reg(V,[1,19,18])
    def mid(z,t=.012):    # (the trunk's front and back at a height)
        p=torso[(np.abs(torso[:,2]-z)<t)&(np.abs(torso[:,0])<.05*k)];return p[:,1].min(),p[:,1].max()
    def sp(z,u):a,b_=mid(z);return f(0,a+(b_-a)*u,z)
    waist=lp(V,18,19)[2];ribs=lp(V,1,19)[2];nk=lp(V,1,17)
    J['pelvis']=sp(waist-.005,.55);J['spine01']=sp(waist+.055*k,.62);J['spine02']=sp(ribs+.045*k,.66);J['spine03']=sp(ribs+.155*k,.68)
    J['neck']=f(0,nk[1]+.022*k,nk[2]+.012);eL=reg(V,[4]);J['head']=f(0,eL[:,1].mean()+.006*k,eL[:,2].min()-.006)
    ch=reg(V,[22]);J['chin']=ch[ch[:,2].argmin()];J['top']=V[V[:,2].argmax()]
    for S,(t,u,l,h) in ARM.items():
        g=1 if S=='L' else -1;c=lp(V,t,u);e=lp(V,u,l);w=lp(V,l,h)
        J['upperarm_'+S]=c+f(g*.010,.002,.022)*k;J['lowerarm_'+S]=e;J['hand_'+S]=w
        J['clavicle_'+S]=f(g*.022*k,(mid(c[2]+.05*k)[0]*.45+J['spine03'][1]*.55),c[2]+.052*k)
        for n,q in FING[S].items():
            a=lp(V,h,q[0]);b_=lp(V,q[0],q[1]);c_=lp(V,q[1],q[2]);tip=reg(V,[q[2]]);ax=(c_-b_)/np.linalg.norm(c_-b_);tp=c_+ax*((tip-c_)@ax).max()
            if n!='thumb':
                d1=(a-w)/np.linalg.norm(a-w);a=a-(b_-a)*.15-d1*.017*k     # (the knuckle is behind the web between the fingers)
            J[n+'01_'+S],J[n+'02_'+S],J[n+'03_'+S],J[n+'_tip_'+S]=a,b_,c_,tp
    for S,(t,a,l,ft,to) in LEG.items():
        g=1 if S=='L' else -1;c=lp(V,t,a);kn=lp(V,a,l);an=lp(V,l,ft)
        J['thigh_'+S]=f(g*abs(c[0])*1.02,c[1]+.004,waist-.055*k);J['calf_'+S]=kn;J['foot_'+S]=an+f(0,-.006,.006)
        b_=lp(V,ft,to);J['toes_'+S]=b_;T=reg(V,[to]);J['toe_tip_'+S]=reg(V,[46 if S=='L' else 36]).mean(0)
        J['eye_'+S]=out[f'eye{s}{S}'];J['lid_'+S]=J['eye_'+S]+f(0,-.0016,-.0030)      # (the lid turns about a point lower than the ball's middle: it has to clear the cornea)
    p18=reg(V,[18]);J['crotch']=f(0,0,p18[np.abs(p18[:,0])<.004][:,2].min());m=reg(V,[7,8]);J['mouth']=m.mean(0);J['jaw']=f(0,eL[:,1].min()-.004,eL[:,2].min()+.012)
    return J
JJ={s:{n:[round(float(x),5) for x in p] for n,p in joints(s).items()} for s in 'MF'}
json.dump(JJ,open(W+'joints.json','w'),indent=1);np.savez(W+'base.npz',**out)
for n in ('pelvis','spine01','spine02','spine03','neck','head','clavicle_L','upperarm_L','lowerarm_L','hand_L','index01_L','index02_L','index_tip_L','thumb01_L','thigh_L','calf_L','foot_L','toes_L','chin','top','crotch','eye_L'):print(n,JJ['M'][n],JJ['F'][n])
# the rings round each eye, from the lid's inner edge (0) out over the lid (1, 2, ...): the lids' weights, lashes and redness use them
Ad=defaultdict(set)
for ek in E:a,b=tuple(ek);Ad[a].add(b);Ad[b].add(a)
for S,r in (('L',2),('R',3)):
    rs=set(np.unique(F[fs==r]).tolist());ring=np.full(len(fs)*2,-1)[:len(out['VM'])];cur={v for v in rs if any(w not in rs for w in Ad[v])};seen=set(rs)
    for i in range(9):
        ring[sorted(cur)]=i;cur={w for v in cur for w in Ad[v]}-seen;seen|=cur
    out['ring'+S]=ring      # (lidring)
    for i in range(9):q=(out['VM'][ring==i]-np.array(JJ['M']['eye_'+S]))*1000;print(S,i,len(q),'z %.1f..%.1f x %.1f..%.1f r %.1f'%(q[:,2].min(),q[:,2].max(),q[:,0].min(),q[:,0].max(),np.linalg.norm(q,axis=1).mean())) if S=='L' else 0
np.savez(W+'base.npz',**out)
