# the joints of an unrigged scan, from its views (mediapipe), brought together in 3D -> SCAN_WORK/prep/<name>_j.json, and a check picture
import cv2,sys,json,os,numpy as np,mediapipe as mp
from prepviews import VY,W
PL={'nose':0,'ear_L':7,'ear_R':8,'upperarm_L':11,'upperarm_R':12,'lowerarm_L':13,'lowerarm_R':14,'hand_L':15,'hand_R':16,'thigh_L':23,'thigh_R':24,'calf_L':25,'calf_R':26,'foot_L':27,'foot_R':28,'heel_L':29,'heel_R':30,'toes_L':31,'toes_R':32}
HL={0:'wrist'};[HL.update({1+i*4+k:f'{f}0{k+1}'}) for i,f in enumerate(('thumb','index','middle','ring','pinky')) for k in range(4)]
def tri(ob):
    """ob: (yaw, u, v, weight): the place seen at u along the view's right and v up"""
    a=np.array([[np.cos(np.radians(y)),np.sin(np.radians(y))*1.] for y,*_ in ob]);u=np.array([o[1] for o in ob]);v=np.array([o[2] for o in ob]);w=np.array([o[3] for o in ob])
    for _ in range(12):
        x=np.linalg.lstsq(a*w[:,None],u*w,rcond=None)[0];y=(v*w).sum()/w.sum();r=np.hypot(a@x-u,v-y);w=np.array([o[3] for o in ob])/(1+(r/.02)**2)
    return [x[0],y,-x[1]],float((r*w).sum()/w.sum())
def px(p,S=1.9):return (p[0]-.5)*S*768/1024,.9+(.5-p[1])*S
P=mp.solutions.pose.Pose(static_image_mode=True,model_complexity=1,min_detection_confidence=.3);Hd=mp.solutions.hands.Hands(static_image_mode=True,max_num_hands=1,model_complexity=1,min_detection_confidence=.35)
for n in sys.argv[1:]:
    O={};IM={}
    for y in VY:
        im=cv2.cvtColor(cv2.imread(W+f'/prep/{n}/{y}.png'),cv2.COLOR_BGR2RGB);IM[y]=im;r=P.process(im)
        if not r.pose_landmarks:continue
        for k,i in PL.items():
            l=r.pose_landmarks.landmark[i];u,v=px((l.x,l.y));O.setdefault(k,[]).append((y,u,v,max(.03,l.visibility)**2))
    J={};E={}
    for k,o in O.items():J[k],E[k]=tri(o)
    # the fingers: the hand found in crops round the wrist
    F={}
    for g in 'LR':
        ob={}
        for y in VY:
            a=np.radians(y);w=np.array(J['hand_'+g]);e=np.array(J['lowerarm_'+g]);c=w+(w-e)*.3;u=c[0]*np.cos(a)-c[2]*np.sin(a);X=int((u/(1.9*.75)+.5)*768);Y=int((.5-(c[1]-.9)/1.9)*1024);R=85;im=cv2.copyMakeBorder(IM[y],R,R,R,R,cv2.BORDER_REPLICATE);cr=im[max(0,Y):Y+2*R,max(0,X):X+2*R]
            if cr.shape[0]<2*R or cr.shape[1]<2*R:continue
            r=Hd.process(cv2.resize(cr,(680,680),interpolation=cv2.INTER_CUBIC))
            if not r.multi_hand_landmarks:continue
            s=r.multi_handedness[0].classification[0].score
            for i,l in enumerate(r.multi_hand_landmarks[0].landmark):
                q=((X-R+l.x*2*R)/768,(Y-R+l.y*2*R)/1024);ob.setdefault(HL[i],[]).append((y,*px(q),s))
        m=len(ob.get('middle01',[]))
        if m>=2:
            r={k:tri(v) for k,v in ob.items()};F[g]={k:v[0] for k,v in r.items()};E['fing_'+g]=float(np.mean([v[1] for v in r.values()]));F[g]['n']=m
    json.dump(dict(J=J,F=F,E=E),open(W+f'/prep/{n}_j.json','w'));print(n,'worst',sorted(((round(v*1000),k) for k,v in E.items()),reverse=True)[:5],'hands',{g:F[g]['n'] for g in F})
    out=[]
    for y in (0,55,-55):
        im=IM[y].copy();a=np.radians(y);T=lambda p:(int(((p[0]*np.cos(a)-p[2]*np.sin(a))/(1.9*.75)+.5)*768),int((.5-(p[1]-.9)/1.9)*1024))
        for g in 'LR':
            for A,B in (('upperarm','lowerarm'),('lowerarm','hand'),('thigh','calf'),('calf','foot'),('foot','heel'),('foot','toes')):cv2.line(im,T(J[A+'_'+g]),T(J[B+'_'+g]),(255,0,0) if g=='L' else (0,160,0),2)
            for k,p in F.get(g,{}).items():
                if k!='n':cv2.circle(im,T(p),2,(255,0,255),-1)
        out.append(im[:,134:634])
    cv2.imwrite(W+f'/prep/{n}_j.png',cv2.cvtColor(np.hstack(out),cv2.COLOR_RGB2BGR))
