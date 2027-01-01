# the shared skeleton: the 53 bones the game already uses, in its order (clips, fights, tills, bikes and buses find them by name or
# place), then the living face. name: (parent, head joint, tail joint)
F5=['index','middle','pinky','ring','thumb'];B=[('root',None,None,None),('pelvis','root','pelvis','spine01'),('spine01','pelvis','spine01','spine02'),('spine02','spine01','spine02','spine03'),('spine03','spine02','spine03','neck')]
for S in 'LR':
    B+=[('clavicle_'+S,'spine03','clavicle_'+S,'upperarm_'+S),('upperarm_'+S,'clavicle_'+S,'upperarm_'+S,'lowerarm_'+S),('lowerarm_'+S,'upperarm_'+S,'lowerarm_'+S,'hand_'+S),('hand_'+S,'lowerarm_'+S,'hand_'+S,'middle01_'+S)]
    for f in F5:
        for i in (1,2,3):B.append((f'{f}0{i}_{S}','hand_'+S if i==1 else f'{f}0{i-1}_{S}',f'{f}0{i}_{S}',f'{f}0{i+1}_{S}' if i<3 else f'{f}_tip_{S}'))
B+=[('neck','spine03','neck','head'),('head','neck','head','top')]
for S in 'LR':B+=[('thigh_'+S,'pelvis','thigh_'+S,'calf_'+S),('calf_'+S,'thigh_'+S,'calf_'+S,'foot_'+S),('foot_'+S,'calf_'+S,'foot_'+S,'toes_'+S),('toes_'+S,'foot_'+S,'toes_'+S,'toe_tip_'+S)]
BODY=[b[0] for b in B]
B+=[('jaw','head','jaw','chin'),('eye_L','head','eye_L',None),('eye_R','head','eye_R',None),('lid_L','head','lid_L',None),('lid_R','head','lid_R',None)]
NAMES=[b[0] for b in B];PAR=[NAMES.index(b[1]) if b[1] else -1 for b in B]
