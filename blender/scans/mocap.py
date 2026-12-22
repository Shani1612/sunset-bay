# the recorded movements: Microsoft Rocketbox's motion-capture clips (MIT) -> SCAN_WORK/mocap/<clip>.npz: the world
# rotation and place of every joint, glTF axes (y up, facing +z). Usage: python mocap.py FBX...
import bpy,sys,os,numpy as np
from mathutils import Matrix
W=os.environ['SCAN_WORK'];os.makedirs(W+'/mocap',exist_ok=True)
B={'pelvis':'Pelvis','spine01':'Spine','spine02':'Spine1','spine03':'Spine2','neck':'Neck','head':'Head'}
for g in 'LR':
    B.update({'clavicle_'+g:g+' Clavicle','upperarm_'+g:g+' UpperArm','lowerarm_'+g:g+' Forearm','hand_'+g:g+' Hand','thigh_'+g:g+' Thigh','calf_'+g:g+' Calf','foot_'+g:g+' Foot','toes_'+g:g+' Toe0','toesend_'+g:g+' Toe0Nub'})
    for i,f in enumerate(('thumb','index','middle','ring','pinky')):
        for k,s in enumerate(('','1','2','Nub')):B[f'{f}0{k+1}_{g}']=f'{g} Finger{i}{s}'
Y=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
for p in sys.argv[1:]:
    n=os.path.basename(p).split('.')[0]
    if os.path.exists(W+f'/mocap/{n}.npz'):continue
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=p);sc=bpy.context.scene
    a=max((o for o in bpy.data.objects if o.type=='ARMATURE'),key=lambda o:len(o.data.bones));K=[k for k in B if 'Bip01 '+B[k] in a.pose.bones]
    f0=int(min(x.frame_range[0] for x in bpy.data.actions));f1=int(max(x.frame_range[1] for x in bpy.data.actions));R=[];P=[]
    for f in range(f0,f1+1):
        sc.frame_set(f);M=[Y@a.matrix_world@a.pose.bones['Bip01 '+B[k]].matrix for k in K]
        P.append([m.translation[:] for m in M]);R.append([np.array(m.to_3x3().normalized()) for m in M])
    np.savez_compressed(W+f'/mocap/{n}.npz',names=K,R=np.array(R,np.float32),P=np.array(P,np.float32),fps=sc.render.fps);print(n,len(R),len(K))
