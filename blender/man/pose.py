# his proportions and the way he stands. refit(): the skeleton's shoulders raised, the arms shortened, the neck longer and
# slimmer, with every skinned point carried along. stand(): a recorded idle re-posed: weight on one leg, arms loose, fingers curled
from sdf import *
from cloth import RW,PAR,NM,J
from scipy.spatial.transform import Rotation as Ro
SHO=.016;ARMS=.945;NECK=(.016,.026);SLIM=.93        # shoulders up; arms' length; neck joint and head up (rig units: 1.0857 a real metre); neck's girth
def refit(parts):
    old={k:RW[k][:3,3].copy() for k in NM};new={}
    def desc(k,a):
        while k:
            if k==a:return True
            k=PAR[k]
        return False
    sc={}
    for k in NM:
        q=old[k].copy();s=V(1,1,1)
        if desc(k,'head'):q[1]+=NECK[1]
        elif k=='neck':q[1]+=NECK[0];s=V(SLIM,1,SLIM)
        for S in('_L','_R'):
            if k=='clavicle'+S:q[1]+=SHO*.45
            if desc(k,'upperarm'+S):o=old['upperarm'+S];q=o+V(0,SHO,0)+(q-o)*ARMS;s=V(1,1,1)*(ARMS if k!='upperarm'+S else 1)
        new[k]=q;sc[k]=s
    A=np.zeros((len(NM),3,4))
    for i,k in enumerate(NM):
        D=np.diag(sc[k]);
        if k.startswith('upperarm'):       # (shorter along the bone only)
            a=unit(old['lowerarm'+k[-2:]]-old[k]);D=np.eye(3)-(1-ARMS)*np.outer(a,a)
        elif k.startswith('lowerarm'):a=unit(old['hand'+k[-2:]]-old[k]);D=np.eye(3)*.985-(.985-ARMS)*np.outer(a,a)
        A[i,:,:3]=D;A[i,:,3]=new[k]-D@old[k]
    seen=set()
    for p in parts:
        if id(p) in seen:continue
        seen.add(id(p));w=p['w']/p['w'].sum(1,keepdims=True);M=(A[p['i']]*w[...,None,None]).sum(1);p['v']=np.einsum('nij,nj->ni',M[:,:,:3],p['v'])+M[:,:,3]
    for k in NM:RW[k][:3,3]=new[k];J[k]=new[k].copy()
rot=lambda M:M[:3,:3]/np.linalg.norm(M[:3,:3],axis=0)
class FK:
    """a clip as world rotations and joint places, frame by frame"""
    def __init__(s,nn,q,p):
        s.ix={k:i for i,k in enumerate(nn)};n=len(q);s.R={};s.L={};s.P={};s.n=n
        for k in NM:
            Pk=PAR[k];l=(rot(RW[Pk]).T if Pk else np.eye(3))@rot(RW[k]);s.L[k]=Ro.from_quat(q[:,s.ix[k]]) if k in s.ix and k!='root' else Ro.from_matrix(np.repeat(l[None],n,0))
        s.pel=p*RW['pelvis'][1,3];s.go()
    def go(s):
        for k in NM:
            Pk=PAR[k];s.R[k]=s.R[Pk]*s.L[k] if Pk else s.L[k]
            if k=='pelvis':s.P[k]=s.pel
            elif Pk:s.P[k]=s.P[Pk]+s.R[Pk].apply(rot(RW[Pk]).T@(RW[k][:3,3]-RW[Pk][:3,3]))
            else:s.P[k]=np.repeat(RW[k][:3,3][None],s.n,0)
    def put(s,k,W):s.L[k]=s.R[PAR[k]].inv()*W;s.go()         # (bone k turned to the world rotation W)
    def turn(s,k,T):s.put(k,T*s.R[k])
    def q(s,q):
        for k in NM:
            if k in s.ix and k!='root':q[:,s.ix[k]]=s.L[k].as_quat()
        return q
def basis(a,b):
    """right-handed frames (n,3,3): along a, b made square to it"""
    a,b=np.atleast_2d(a),np.atleast_2d(b);a=a/np.linalg.norm(a,axis=1,keepdims=True);b=b-a*(a*b).sum(1,keepdims=True);b/=np.linalg.norm(b,axis=1,keepdims=True);return np.stack([a,b,np.cross(a,b)],-1)
def hand(S):
    kn=[J[f+'01'+S] for f in('index','middle','ring','pinky')];hd=unit(np.mean(kn,0)-J['hand'+S]);hs=kn[0]-kn[3];hs=unit(hs-hd*(hs@hd));pl=np.cross(hd,hs);b=J['middle03'+S]-np.mean(kn,0);pl=pl*np.sign(pl@(b-hd*(b@hd)));return hd,hs,pl
CURL=dict(index=(14,24,12),middle=(20,31,16),ring=(27,37,19),pinky=(34,42,22))
def fingers(s,k=1.):
    """each finger bent a little more than the one before it"""
    for S in('_L','_R'):
        hd,hs,pl=hand(S);H=s.R['hand'+S]*Ro.from_matrix(rot(RW['hand'+S])).inv()
        for fi,f in enumerate(CURL):
            t=0
            for n in(1,2,3):
                b=f+f'0{n}'+S;nx=J[f+f'0{n+1}'+S]-J[b] if n<3 else J[b]-J[f+'02'+S];t+=np.radians(CURL[f][n-1]*k);sp=(1.5-fi)*.035*(n<3);d=hd*np.cos(t)+pl*np.sin(t)+hs*sp
                s.put(b,H*Ro.from_matrix((basis(d,hs)@np.swapaxes(basis(nx,hs),1,2))[0]@rot(RW[b])))
        # (the thumb: loose beside the first finger, a little over the palm)
        for n,(x,y,z) in enumerate(((.80,.46,.38),(.91,.30,.28),(.97,.10,.22))):
            b=f'thumb0{n+1}'+S;r_=J[f'thumb0{n+2}'+S]-J[b] if n<2 else J[b]-J['thumb02'+S];d=unit(hd*x+hs*y+pl*z);r_=unit(r_);c=np.cross(r_,d);s.put(b,H*Ro.from_rotvec(unit(c)*np.arctan2(np.linalg.norm(c),r_@d))*Ro.from_matrix(rot(RW[b])))
def leg(s,S,foot,Rf):
    """the thigh and calf turned so the ankle is at foot, the knee kept forward; the foot's own turn Rf"""
    h,k,a=s.P['thigh'+S],s.P['calf'+S],s.P['foot'+S];l1=np.linalg.norm(k-h,axis=1);l2=np.linalg.norm(a-k,axis=1);d=foot-h;D=np.minimum(np.linalg.norm(d,axis=1),(l1+l2)*.9995);u=d/np.linalg.norm(d,axis=1,keepdims=True)
    f=(Rf*Ro.from_matrix(rot(RW['foot'+S])).inv()).apply(unit((J['toes'+S]-J['foot'+S])*V(1,0,1)));f=f-u*(f*u).sum(1,keepdims=True);f/=np.linalg.norm(f,axis=1,keepdims=True);c=((l1**2+D**2-l2**2)/(2*l1*D)).clip(-1,1);kn=h+u*(l1*c)[:,None]+f*(l1*np.sqrt(1-c*c))[:,None]
    fr=unit((J['toes'+S]-J['foot'+S])*V(1,0,1));rk=J['calf'+S]-J['thigh'+S];s.put('thigh'+S,Ro.from_matrix(basis(kn-h,f)@np.swapaxes(basis(rk,fr),1,2)@rot(RW['thigh'+S])));e=h+u*D[:,None]
    ra=J['foot'+S]-J['calf'+S];s.put('calf'+S,Ro.from_matrix(basis(e-kn,f)@np.swapaxes(basis(ra,fr),1,2)@rot(RW['calf'+S])));s.put('foot'+S,Rf)
def arm(s,S,ab,back,bend,palm,mv=.6):
    """the arm hung from the shoulder: ab out from the body, back, the elbow's bend, the palm's turn from the thigh (degrees)"""
    sg=1 if S=='_L' else -1;r=np.radians;C=s.R['spine03']*Ro.from_matrix(rot(RW['spine03'])).inv();C=Ro.from_euler('y',C.as_euler('yxz')[:,:1])       # (hangs in the world, turned with the chest)
    a=unit(V(sg*np.sin(r(ab)),-1,-np.sin(r(back))));fr=unit(V(-sg*.30,0,1));fr=unit(fr-a*(fr@a));b=a*np.cos(r(bend))+fr*np.sin(r(bend))
    ax=J['lowerarm'+S]-J['upperarm'+S];fx=J['hand'+S]-J['lowerarm'+S];f0=fx-unit(ax)*(fx@unit(ax));hd,hs,pl=hand(S)
    th=unit(V(-sg*np.sin(r(palm)),0,np.cos(r(palm))));M=lambda x,y,u,v,k:Ro.from_matrix((basis(x,y)@np.swapaxes(basis(u,v),1,2))[0]@rot(RW[k]))
    def set(k,W):
        W=C*W;m=C.inv()*s.R[k];dv=C*(m*m.mean().inv())*C.inv();s.put(k,Ro.from_rotvec(dv.as_rotvec()*mv)*W)
    set('upperarm'+S,M(a,fr,ax,f0,'upperarm'+S));T=M(b,th,fx,hs,'lowerarm'+S)          # (the forearm takes most of the palm's turn)
    # (the elbow's own plane, then two thirds of the way to the palm's)
    E=Ro.from_matrix((basis(b,-(a-b*(a@b)))@np.swapaxes(basis(fx,-(ax-unit(fx)*(ax@unit(fx)))),1,2))[0]@rot(RW['lowerarm'+S]));d=(T*E.inv()).as_rotvec();set('lowerarm'+S,Ro.from_rotvec(d*.62)*E)
    h=unit(b+V(-sg*.10,-.05,-.10));set('hand'+S,M(h,th,hd,hs,'hand'+S))
def stand(name,nn,q,p,t):
    """-> q, p : the weight on his left leg, the other knee loose; breathing"""
    s=FK(nn,q,p);n=s.n;T=t[-1];cyc=max(1,round(T/4.6));br=.5-.5*np.cos(2*np.pi*cyc*t/T)
    # (the feet set down: the standing one under him, the other a little out, forward and turned)
    tgt={}
    for S,x,z,yaw in(('_L',.092,-.012,9),('_R',-.128,.058,-19)):
        q0=Ro.from_matrix(rot(RW['foot'+S]));a0=np.degrees(np.arctan2(*(unit((J['toes'+S]-J['foot'+S])*V(1,0,1))[[0,2]])));tgt[S]=(np.repeat([[x,J['foot'+S][1],z]],n,0),Ro.from_euler('y',np.full((n,1),np.radians(yaw-a0)))*q0)
    sway=s.pel-s.pel.mean(0);s.pel=V(.040,0,.004)+sway*.6;s.pel[:,1]=RW['pelvis'][1,3]-.0135;s.go()
    m=s.R['pelvis'];y=m.mean();s.put('pelvis',(m*y.inv())*Ro.from_euler('yz',[-4,3.6],degrees=True)*Ro.from_matrix(rot(RW['pelvis'])))
    s.go()
    for S in('_L','_R'):leg(s,S,*tgt[S])
    # (the shoulders tip the other way; the head stays nearly level)
    for k,a,x in(('spine01',-2.4,0),('spine02',-2.4,0),('spine03',-1.6,1)):s.turn(k,Ro.from_euler('yz',[1.4,a],degrees=True)*Ro.from_rotvec(np.c_[-np.radians(1.7*x)*br,0*br,0*br]))
    for S,g in(('_L',1),('_R',-1)):s.turn('clavicle'+S,Ro.from_rotvec(np.c_[0*br,0*br,g*np.radians(2.2)*br+g*np.radians(1.0)]))
    s.turn('neck',Ro.from_rotvec(np.c_[np.radians(1.2)*br,0*br,np.full(n,np.radians(1.6))]))
    if name!='Talk':arm(s,'_L',9,3,17,16);arm(s,'_R',11,5,24,24);fingers(s)
    return s.q(q),s.pel/RW['pelvis'][1,3]
