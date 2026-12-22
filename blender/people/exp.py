# hum2.blend -> out/hum.glb on the game's rig: its bones get the game's own rest axes at the new body's joints, so the
# game's clips fit as they are (grafted, not resampled; the hips' height scaled)
import math,bpy,sys,os,json,struct,numpy as np
from mathutils import Matrix,Vector,Quaternion
SRCD=os.path.dirname(os.path.abspath(__file__));HERE=os.environ.get('PEOPLE_WORK',SRCD);SRC=HERE+'/player_src.glb';OUT=HERE+'/out/hum.glb';os.makedirs(HERE+'/out',exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=HERE+'/hum2.blend');sc=bpy.context.scene
pre=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=SRC);src=[o for o in bpy.data.objects if o not in pre]
S=next(o for o in src if o.type=='ARMATURE');SH=max((S.matrix_world.inverted()@o.matrix_world@v.co).z for o in src if o.type=='MESH' and o.name.startswith('LOD0') for v in o.data.vertices)
SR={b.name:b.matrix_local.copy() for b in S.data.bones};SP={b.name:(b.parent.name if b.parent else None) for b in S.data.bones}
for o in src:bpy.data.objects.remove(o,do_unlink=True)
for x in list(bpy.data.actions):bpy.data.actions.remove(x)
MAP={'Hips':'pelvis','Spine':'spine01','Spine1':'spine02','Spine2':'spine03','Neck':'neck','Head':'head'}
for s,g in (('Left','L'),('Right','R')):
    MAP.update({s+'Shoulder':'clavicle_'+g,s+'Arm':'upperarm_'+g,s+'ForeArm':'lowerarm_'+g,s+'Hand':'hand_'+g,s+'UpLeg':'thigh_'+g,s+'Leg':'calf_'+g,s+'Foot':'foot_'+g,s+'ToeBase':'toes_'+g})
    for f in ('Thumb','Index','Middle','Ring','Pinky'):
        for i in (1,2,3):MAP[s+'Hand'+f+str(i)]='%s0%d_%s'%(f.lower(),i,g)
rig=bpy.data.objects['Rig'];P={o.name[2:]:o for o in bpy.data.objects if o.name.startswith('P_') and o.name!='P_brows'}     # (the brows are on the skin)
top=max(v.co.z for v in P['skin'].data.vertices);K=SH/top;print('scale',K,'src height',SH)
bpy.context.view_layer.objects.active=rig
for b in rig.data.bones:
    n=b.name.split(':')[-1]
    if n in MAP:b.name=MAP[n]
for o in P.values():
    for g in o.vertex_groups:
        n=g.name.split(':')[-1]
        if n in MAP:g.name=MAP[n]
    M=Matrix.Scale(K,4)
    if o.data.shape_keys:
        for kb in o.data.shape_keys.key_blocks:
            for d in kb.data:d.co=d.co*K
    for v in o.data.vertices:v.co=v.co*K
UH={b.name:b.head_local*K for b in rig.data.bones};SPH={n:m.translation.copy() for n,m in SR.items()}
CH={'pelvis':'spine01','spine01':'spine02','spine02':'spine03','spine03':'neck','neck':'head'}
for g in 'LR':
    CH.update({'clavicle_'+g:'upperarm_'+g,'upperarm_'+g:'lowerarm_'+g,'lowerarm_'+g:'hand_'+g,'hand_'+g:'middle01_'+g,'thigh_'+g:'calf_'+g,'calf_'+g:'foot_'+g,'foot_'+g:'toes_'+g})
    for f in ('thumb','index','middle','ring','pinky'):CH.update({f+'01_'+g:f+'02_'+g,f+'02_'+g:f+'03_'+g})
C={};DROP=11
def solve(n):
    if n in C:return C[n]
    p=SP[n];cp=solve(p) if p else Quaternion()
    if n=='root':C[n]=Quaternion();return C[n]
    if n[:5]=='hand_':                                   # the palm's whole frame
        g=n[-1]
        def fr(H):
            a=(H['middle01_'+g]-H[n]).normalized();b=(H['pinky01_'+g]-H['index01_'+g]);b=(b-a*b.dot(a)).normalized();return Matrix((a,b,a.cross(b))).transposed()
        C[n]=(fr(UH)@fr(SPH).transposed()).to_quaternion();return C[n]
    if n in ('pelvis','spine01','spine02','spine03','neck','head') or n[:8]=='clavicle':C[n]=Quaternion((0,1,0),math.radians(DROP)*(-1 if n[-1]=='L' else 1)) if n[:4]=='clav' else Quaternion();return C[n]      # (its own posture)
    if n in ('pelvis','head') or n[:4]=='toes' or n not in CH:C[n]=cp if n!='pelvis' else Quaternion();return C[n]
    c=CH[n];ds=cp@((SPH[c]-SPH[n]).normalized());du=(UH[c]-UH[n]).normalized();C[n]=ds.rotation_difference(du)@cp;return C[n]
UH['root']=Vector((0,0,0))
bpy.ops.object.mode_set(mode='EDIT');eb=rig.data.edit_bones
r=eb.new('root');r.head=(0,0,0);r.tail=(0,.1,0);eb['pelvis'].parent=r
for b in eb:b.use_connect=False
for b in eb:
    n=b.name;q=(solve(n)@SR[n].to_quaternion());m=q.to_matrix().to_4x4();m.translation=UH[n];b.length=.05;b.matrix=m
bpy.ops.object.mode_set(mode='OBJECT')
ph=UH['pelvis'].z/SPH['pelvis'].z;print('hips',ph)
# the fingertips' balls
W=rig.data.bones;sk=P['skin'];TIP={}
gi={g.index:g.name for g in sk.vertex_groups};dom={}
for v in sk.data.vertices:
    if v.groups:
        g=max(v.groups,key=lambda g:g.weight);dom.setdefault(gi[g.group],[]).append(v.co.copy())
for g in 'LR':
    for f in ('thumb','index','middle','ring','pinky'):
        n=f+'03_'+g;d=(UH[n]-UH[f+'02_'+g]).normalized();V=dom[n];e=max((v-UH[n]).dot(d) for v in V);r=.0072 if f!='thumb' else .0095
        nb=[v for v in V if (v-UH[n]).dot(d)>e-2.2*r];c=sum(nb,Vector())/len(nb);c+=d*((e-r)-(c-UH[n]).dot(d));l=W[n].matrix_local.inverted()@c;TIP[n]=([round(x,5) for x in l],r)
# levels of detail
def lim(o):
    bpy.context.view_layer.objects.active=o
    for x in bpy.context.view_layer.objects:x.select_set(x is o)
    bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL',limit=4);bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL',lock_active=False)
out=[]
for k,o in P.items():
    if len(o.vertex_groups)>1:lim(o)
    o.name='LOD0_'+k;o.data.name=o.name;out.append(o)
# lighter textures; plain alpha for the export
for i in bpy.data.images:
    if i.size[0]:
        s=2048 if 'skin' in i.name and '_r' not in i.name else 1024
        if 'strand' in i.name:i.scale(1024,512)
        elif i.size[0]>s:i.scale(s,s)
for x in bpy.context.view_layer.objects:x.select_set(x is rig or x in out)
bpy.ops.export_scene.gltf(filepath=OUT,use_selection=True,export_format='GLB',export_animations=False,export_skins=True,export_morph=True,export_morph_normal=False,export_image_format='AUTO',export_yup=True,export_apply=False)
# ---- graft the clips
def rd(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+n]),bytearray(b[28+n:])
A,ab=rd(SRC);J,jb=rd(OUT);ix={n['name']:i for i,n in enumerate(J['nodes'])};rs={n['name']:n for n in A['nodes']}
def acc(i,k=None):
    a=A['accessors'][i];bv=A['bufferViews'][a['bufferView']];nc={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']];o=bv.get('byteOffset',0)+a.get('byteOffset',0);d=np.frombuffer(bytes(ab[o:o+a['count']*nc*4]),np.float32).reshape(-1,nc).copy()
    if k:d=k(d)
    while len(jb)%4:jb.append(0)
    J['bufferViews'].append({'buffer':0,'byteOffset':len(jb),'byteLength':d.nbytes});jb.extend(d.tobytes());c={kk:vv for kk,vv in a.items() if kk in('componentType','count','type')};c['bufferView']=len(J['bufferViews'])-1
    if a['type']=='SCALAR' or k:c['min']=[float(x) for x in d.min(0)];c['max']=[float(x) for x in d.max(0)]
    J['accessors'].append(c);return len(J['accessors'])-1
from relax import relaxed
import re;FT=re.compile(r'^(thumb|index|middle|ring|pinky)0\d_[LR]$');GRIP={'Jab','Cross','Guard','Phone','SitPhone','Drive','DriveL','DriveR'};RX=relaxed(J,ix);RR=relaxed(J,ix,16)
def put(d,ty):
    while len(jb)%4:jb.append(0)
    J['bufferViews'].append({'buffer':0,'byteOffset':len(jb),'byteLength':d.nbytes});jb.extend(d.tobytes());c=dict(componentType=5126,count=len(d),type=ty,bufferView=len(J['bufferViews'])-1)
    if ty=='SCALAR':c['min']=c['max']=[0.0]
    J['accessors'].append(c);return len(J['accessors'])-1
t1=put(np.zeros((1,1),np.float32),'SCALAR');HQ=[{n:put(np.array([q],np.float32),'VEC4') for n,q in x.items()} for x in (RX,RR)]
J['animations']=[];seen={}
for a in A['animations']:
    N={'name':a['name'],'channels':[],'samplers':[]}
    for c in a['channels']:
        n=A['nodes'][c['target']['node']]['name'];pt=c['target']['path']
        if n not in ix or not(pt=='rotation' or (n=='pelvis' and pt=='translation')):continue
        if FT.match(n) and a['name'] not in GRIP:continue
        s=a['samplers'][c['sampler']]
        if s['input'] not in seen:seen[s['input']]=acc(s['input'])
        N['samplers'].append({'input':seen[s['input']],'interpolation':s.get('interpolation','LINEAR'),'output':acc(s['output'],(lambda d:d*ph) if pt=='translation' else None)})
        N['channels'].append({'sampler':len(N['samplers'])-1,'target':{'node':ix[n],'path':pt}})
    if a['name'] not in GRIP:
        for n,q in HQ[a['name']=='Run'].items():N['samplers'].append({'input':t1,'interpolation':'LINEAR','output':q});N['channels'].append({'sampler':len(N['samplers'])-1,'target':{'node':ix[n],'path':'rotation'}})
    J['animations'].append(N)
for n,(t,r) in TIP.items():J['nodes'][ix[n]].setdefault('extras',{}).update(tip=t,tipR=r)
J['asset'].setdefault('extras',{})['hands']=1
while len(jb)%4:jb.append(0)
J['buffers'][0]['byteLength']=len(jb);js=json.dumps(J,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
open(OUT,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(jb))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(jb),0x4E4942)+bytes(jb))
print('wrote',os.path.getsize(OUT)/1e6,'MB',{m['name']:sum(J['accessors'][p['indices']]['count']//3 for p in m['primitives']) for m in J['meshes']});print([(m['name'],m.get('alphaMode'),m.get('alphaCutoff')) for m in J['materials']])
