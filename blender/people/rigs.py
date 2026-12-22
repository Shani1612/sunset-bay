# the skeletons: MPFB's joints with the game's own bone axes, the game's clips grafted, relaxed hands -> out/<sex>.glb
import math,bpy,sys,os,json,struct,numpy as np
from mathutils import Matrix,Vector,Quaternion
SRCD=os.path.dirname(os.path.abspath(__file__));WK=os.environ.get('PEOPLE_WORK',SRCD);SEX=sys.argv[-1];NPC=SRCD+'/../../city/assets/npc/';SID={'M':'m_u1','F':'f_u2'}[SEX];SRC=NPC+SID+'.glb';OUT=WK+'/out/'+SEX+'.glb';os.makedirs(WK+'/out',exist_ok=True)
Z=np.load(WK+'/bodies.npz');BN=json.loads(str(Z['bones']));top=lambda s:Z[s+'_base'][json.loads(str(Z['groups']))['body']][:,2].max();K=1.9/float(top('M'));zf=float(Z[SEX+'_base'][json.loads(str(Z['groups']))['body']][:,2].min())*K
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;bpy.ops.import_scene.gltf(filepath=SRC);S=next(o for o in bpy.data.objects if o.type=='ARMATURE')
SR={b.name:b.matrix_local.copy() for b in S.data.bones};SP={b.name:(b.parent.name if b.parent else None) for b in S.data.bones}
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
for x in list(bpy.data.actions):bpy.data.actions.remove(x)
UH={n:Vector(v)*K-Vector((0,0,zf)) for n,v in zip(BN,Z[SEX+'_J'])};SPH={n:m.translation.copy() for n,m in SR.items()}
CH={}
for g in 'LR':
    CH.update({'upperarm_'+g:'lowerarm_'+g,'lowerarm_'+g:'hand_'+g,'thigh_'+g:'calf_'+g,'calf_'+g:'foot_'+g,'foot_'+g:'toes_'+g})
    for f in('thumb','index','middle','ring','pinky'):CH.update({f+'01_'+g:f+'02_'+g,f+'02_'+g:f+'03_'+g})
C={};DROP={'M':11,'F':9}[SEX]
def solve(n):
    if n in C:return C[n]
    p=SP[n];cp=solve(p) if p else Quaternion()
    if n[:5]=='hand_':
        g=n[-1]
        def fr(H):a=(H['middle01_'+g]-H[n]).normalized();b=(H['pinky01_'+g]-H['index01_'+g]);b=(b-a*b.dot(a)).normalized();return Matrix((a,b,a.cross(b))).transposed()
        C[n]=(fr(UH)@fr(SPH).transposed()).to_quaternion();return C[n]
    if n[:4]=='clav':C[n]=Quaternion((0,1,0),math.radians(DROP)*(-1 if n[-1]=='L' else 1));return C[n]
    if n in('root','pelvis','spine01','spine02','spine03','neck','head'):C[n]=Quaternion();return C[n]
    if n not in CH:C[n]=cp;return C[n]
    c=CH[n];ds=cp@((SPH[c]-SPH[n]).normalized());du=(UH[c]-UH[n]).normalized();C[n]=ds.rotation_difference(du)@cp;return C[n]
UH['root']=Vector((0,0,0));A_=bpy.data.armatures.new('Rig');rig=bpy.data.objects.new('Rig',A_);sc.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
for n in SR:
    if n not in UH:continue
    b=A_.edit_bones.new(n);b.head=(0,0,0);b.tail=(0,.05,0);m=(solve(n)@SR[n].to_quaternion()).to_matrix().to_4x4();m.translation=UH[n];b.length=.05;b.matrix=m
for n in SR:
    if n in UH and SP[n] in UH:A_.edit_bones[n].parent=A_.edit_bones[SP[n]];A_.edit_bones[n].use_connect=False
bpy.ops.object.mode_set(mode='OBJECT');ph=UH['pelvis'].z/SPH['pelvis'].z;print(SEX,'hips',ph,'missing',[n for n in SR if n not in UH])
me=bpy.data.meshes.new('LOD0_body');me.from_pydata([(0,0,1),(.001,0,1),(0,0,1.001)],[],[(0,1,2)]);o=bpy.data.objects.new('LOD0_body',me);sc.collection.objects.link(o);g=o.vertex_groups.new(name='pelvis');g.add([0,1,2],1,'REPLACE')
for n in SR:
    if n in UH and n!='pelvis':o.vertex_groups.new(name=n)
o.parent=rig;o.modifiers.new('A','ARMATURE').object=rig;mt=bpy.data.materials.new('NPC_Mod');me.materials.append(mt)
bpy.context.view_layer.update()
for x in sc.objects:x.select_set(True)
print([(x.name,x.type,x.select_get()) for x in sc.objects])
bpy.ops.export_scene.gltf(filepath=OUT,use_selection=True,export_format='GLB',export_animations=False,export_skins=True,export_def_bones=False,export_yup=True)
# the fingertips
co=Z[SEX+'_base']*K-np.array([0,0,zf]);w=Z[SEX+'_w'];TIP={};W=rig.data.bones;isb=np.zeros(len(co),bool);isb[json.loads(str(Z['groups']))['body']]=1;dm=w.argmax(1)
for g in 'LR':
    for f in('thumb','index','middle','ring','pinky'):
        n=f+'03_'+g;d=(UH[n]-UH[f+'02_'+g]).normalized();V=[Vector(v) for v in co[isb&(dm==BN.index(n))]];e=max((v-UH[n]).dot(d) for v in V);r=.0072 if f!='thumb' else .0095
        nb=[v for v in V if (v-UH[n]).dot(d)>e-2.2*r];c=sum(nb,Vector())/len(nb);c+=d*((e-r)-(c-UH[n]).dot(d));l=W[n].matrix_local.inverted()@c;TIP[n]=([round(x,5) for x in l],r)
def rd(p):b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+n]),bytearray(b[28+n:])
A,ab=rd(SRC);J,jb=rd(OUT);ix={n['name']:i for i,n in enumerate(J['nodes'])}
from relax import relaxed
RX=relaxed(J,ix)
def acc(i,k=None):
    a=A['accessors'][i];bv=A['bufferViews'][a['bufferView']];nc={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']];o=bv.get('byteOffset',0)+a.get('byteOffset',0);assert a['componentType']==5126;d=np.frombuffer(bytes(ab[o:o+a['count']*nc*4]),np.float32).reshape(-1,nc).copy()
    return put(k(d) if k else d,a['type'])
def put(d,ty):
    while len(jb)%4:jb.append(0)
    J['bufferViews'].append({'buffer':0,'byteOffset':len(jb),'byteLength':d.nbytes});jb.extend(d.tobytes());c=dict(componentType=5126,count=len(d),type=ty,bufferView=len(J['bufferViews'])-1)
    if ty!='VEC4':c['min']=[float(x) for x in d.min(0)];c['max']=[float(x) for x in d.max(0)]
    J['accessors'].append(c);return len(J['accessors'])-1
J['animations']=[];seen={};import re;FT=re.compile(r'^(thumb|index|middle|ring|pinky)0\d_[LR]$');KEEP={'Jab','Cross','Guard','Phone','SitPhone'}
t1=put(np.zeros((1,1),np.float32),'SCALAR')
for a in A['animations']:
    N={'name':a['name'],'channels':[],'samplers':[]}
    for c in a['channels']:
        n=A['nodes'][c['target']['node']]['name'];pt=c['target']['path']
        if n not in ix or not(pt=='rotation' or(n=='pelvis' and pt=='translation')):continue
        if FT.match(n) and a['name'] not in KEEP:continue
        s=a['samplers'][c['sampler']]
        if s['input'] not in seen:seen[s['input']]=acc(s['input'])
        N['samplers'].append({'input':seen[s['input']],'interpolation':s.get('interpolation','LINEAR'),'output':acc(s['output'],(lambda d:d*np.float32(ph)) if pt=='translation' else None)});N['channels'].append({'sampler':len(N['samplers'])-1,'target':{'node':ix[n],'path':pt}})
    if a['name']=='Idle':
        for n,q in RX.items():N['samplers'].append({'input':t1,'interpolation':'LINEAR','output':put(np.array([q],np.float32),'VEC4')});N['channels'].append({'sampler':len(N['samplers'])-1,'target':{'node':ix[n],'path':'rotation'}})
    J['animations'].append(N)
for n,(t,r) in TIP.items():J['nodes'][ix[n]].setdefault('extras',{}).update(tip=t,tipR=r)
J['asset'].setdefault('extras',{})['hands']=1
while len(jb)%4:jb.append(0)
J['buffers'][0]['byteLength']=len(jb);js=json.dumps(J,separators=(',',':')).encode();js+=b' '*(-len(js)%4);open(OUT,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(jb))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(jb),0x4E4942)+bytes(jb))
I=json.load(open(SRCD+'/user_people.json'))[SID];q=json.loads(json.dumps(I));h=I['hip'];q['height']=round(float(top(SEX))*K-zf,3);q['hip']=round(h*ph,4)
for k in('walk','run'):q[k]['metres']=I[k]['metres']*ph
for k in('sit_drop','lounge_drop'):q['seat'][k]=round(h*ph-(h-I['seat'][k]),4)
q['mod']=1;q['zf']=zf;q['K']=K;json.dump(q,open(WK+'/out/'+SEX+'.json','w'));print('wrote',os.path.getsize(OUT)/1e6,'MB',[a['name'] for a in J['animations']],q)
