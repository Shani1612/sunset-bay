# the street people's bodies: one base mesh (MPFB) in several builds and faces per sex -> bodies.npz: each shape's
# vertices with its joints warped back onto the base's skeleton, the weights, faces, UVs and named groups
import sys,os,bpy,json,numpy as np,addon_utils
SRCD=os.path.dirname(os.path.abspath(__file__));W=os.environ.get('PEOPLE_WORK',SRCD);T=W+'/dl/mpfb2/src/mpfb/data/targets/'
bpy.ops.wm.read_factory_settings(use_empty=True);addon_utils.enable('bl_ext.user_default.mpfb',default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
from bl_ext.user_default.mpfb.services.targetservice import TargetService as TS
RM=dict(asian=.1,caucasian=.75,african=.15)
# (the lids a little lower than MakeHuman's wide stare)
EYE_=[('*eyes/eye-height2-decr',.35),('*eyes/eye-height1-decr',.25),('*eyes/eye-height3-decr',.25),('expression/units/caucasian/eye-left-closure',.05),('expression/units/caucasian/eye-right-closure',.05)]
FACE={'M':EYE_+[('head/head-oval',.25),('nose/nose-scale-depth-incr',.28),('*cheek/cheek-bones-incr',.3),('chin/chin-prominent-incr',.3),('chin/chin-bones-incr',.3),('eyebrows/eyebrows-trans-forward',.25),('eyebrows/eyebrows-trans-down',.12),('*cheek/cheek-volume-decr',.2)],
  'F':EYE_+[('head/head-oval',.35),('nose/nose-scale-depth-incr',.12),('nose/nose-scale-horiz-decr',.35),('*cheek/cheek-bones-incr',.35),('chin/chin-width-decr',.45),('chin/chin-bones-decr',.35),('mouth/mouth-lowerlip-volume-incr',.35),('mouth/mouth-upperlip-volume-incr',.3),('eyebrows/eyebrows-trans-up',.15),('*eyes/eye-scale-incr',.12)]}
def side(p):
    if p[0]!='*':return [p]
    a,b=p[1:].split('/');return [a+'/l-'+b,a+'/r-'+b]
B={'M':dict(gender=1.,age=.5,muscle=.58,weight=.48,proportions=.65,height=.52),'F':dict(gender=0.,age=.5,muscle=.45,weight=.45,proportions=.7,height=.52,cupsize=.5,firmness=.6)}
# name: (macro changes, race, more targets, the head only)
SH={'M':{'base':({},RM,[],0),'slim':(dict(weight=.12,muscle=.42),RM,[],0),'heavy':(dict(weight=.98,muscle=.45),RM,[('stomach/stomach-tone-decr',.6)],0),'musc':(dict(muscle=.98,weight=.6),RM,[],0)},
    'F':{'base':({},RM,[],0),'slim':(dict(weight=.12,muscle=.4),RM,[],0),'heavy':(dict(weight=.95,muscle=.4,cupsize=.65),RM,[],0),'musc':(dict(weight=.6,cupsize=.8,muscle=.55),RM,[('hip/hip-scale-horiz-incr',.35)],0)}}
for s in 'MF':
    SH[s].update(old=(dict(age=.86),RM,[],1),afr=({},dict(asian=0,caucasian=.1,african=.9),[],1),asi=({},dict(asian=.95,caucasian=.05,african=0),[],1),
      fa=({},RM,[('head/head-square',.6),('nose/nose-scale-horiz-incr',.5),('nose/nose-hump-incr',.4),('chin/chin-width-incr',.5),('eyebrows/eyebrows-trans-down',.5),('mouth/mouth-scale-horiz-incr',.35)],1),
      fb=({},RM,[('head/head-rectangular',.5),('nose/nose-scale-vert-incr',.4),('chin/chin-height-incr',.4),('*cheek/cheek-volume-decr',.5),('mouth/mouth-lowerlip-volume-incr',.4),('eyebrows/eyebrows-angle-up',.4)],1),
      fc=({},RM,[('head/head-round',.6),('nose/nose-scale-depth-decr',.3),('nose/nose-point-up',.4),('*cheek/cheek-volume-incr',.5),('mouth/mouth-scale-horiz-decr',.3),('chin/chin-prominent-decr',.3)],1))
# (the women's own three faces)
SH['F'].update(fa=({},RM,[('chin/chin-triangle',.5),('*cheek/cheek-volume-decr',.35),('nose/nose-scale-vert-incr',.3),('mouth/mouth-scale-horiz-incr',.4),('eyebrows/eyebrows-angle-up',.45)],1),
  fb=({},RM,[('head/head-rectangular',.4),('nose/nose-hump-incr',.4),('mouth/mouth-upperlip-volume-incr',.5),('chin/chin-height-incr',.35),('*eyes/eye-corner2-up',.45)],1))
MAP={'Hips':'pelvis','Spine':'spine01','Spine1':'spine02','Spine2':'spine03','Neck':'neck','Head':'head'}
for s,g in (('Left','L'),('Right','R')):
    MAP.update({s+'Shoulder':'clavicle_'+g,s+'Arm':'upperarm_'+g,s+'ForeArm':'lowerarm_'+g,s+'Hand':'hand_'+g,s+'UpLeg':'thigh_'+g,s+'Leg':'calf_'+g,s+'Foot':'foot_'+g,s+'ToeBase':'toes_'+g})
    for f in ('Thumb','Index','Middle','Ring','Pinky'):
        for i in (1,2,3):MAP[s+'Hand'+f+str(i)]='%s0%d_%s'%(f.lower(),i,g)
BN=list(MAP.values());O={}
def one(sex,mc,race,tg):
    m=TS.get_default_macro_info_dict();m.update(B[sex]);m.update(mc);m['race']=race
    h=H.create_human(macro_detail_dict=m,detailed_helpers=True)
    for p,w in FACE[sex]+tg:
        for q in side(p):
            f=T+q+'.target.gz'
            if not os.path.exists(f):print('NO TARGET',q);continue
            TS.load_target(h,f,weight=w)
    TS.bake_targets(h);co=np.zeros(len(h.data.vertices)*3);h.data.vertices.foreach_get('co',co);co=co.reshape(-1,3)
    rig=H.add_builtin_rig(h,'mixamo');J=np.array([next(b for b in rig.data.bones if b.name.split(':')[-1]==k).head_local[:] for k in MAP]);return h,rig,co,J
for sex in 'MF':
    for k,(mc,race,tg,ho) in SH[sex].items():
        h,rig,co,J=one(sex,mc,race,tg)
        if k=='base':
            n=len(co);gi={g.index:g.name for g in h.vertex_groups};wt=np.zeros((n,len(BN)),np.float32);G={}
            for v in h.data.vertices:
                for g in v.groups:
                    nm=gi[g.group];q=MAP.get(nm.split(':')[-1])
                    if q:wt[v.index,BN.index(q)]+=g.weight
                    elif g.weight>0:G.setdefault(nm,[]).append(v.index)
            wt/=np.maximum(wt.sum(1,keepdims=True),1e-6);O[sex+'_w']=wt;O[sex+'_J']=J;b0=co;J0=J
            if sex=='M':
                me=h.data;O['faces']=np.array([list(p.vertices)+([-1]*(4-len(p.vertices))) for p in me.polygons]);uv=np.zeros(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)
                O['fuv']=np.array([[uv[i] for i in p.loop_indices]+[[0,0]]*(4-len(p.vertices)) for p in me.polygons])
                O['groups']=json.dumps({g:v for g,v in G.items() if not g.startswith('joint')});print([g for g in G if not g.startswith('joint')])
        else:
            dj=J-J0;w=O[sex+'_w'];d=co-b0-w@dj
            if ho:
                z=b0[:,2];nk=J0[BN.index('neck')][2];t=np.clip((z-nk-.02)/.05,0,1);d*=(t*t*(3-2*t))[:,None]
            co=b0+d
        O[sex+'_'+k]=co.astype(np.float32);print(sex,k,round(float(np.abs(co-b0).max())*1000),'mm, joints',round(float(np.abs(J-J0).max())*1000))
        for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
O['bones']=json.dumps(BN);np.savez(W+'/bodies.npz',**O)
