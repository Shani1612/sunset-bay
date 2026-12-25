# Moves no free recording has in the same stance (hook, uppercut, overhand, body blow, low kick, high cover): keyed on
# the library's own fighting stance. A key says where the hips, chest, head, fists and feet are, as an offset from the
# stance; elbows and knees are solved, a planted foot stays where it is and turns on its ball. Metres and degrees, he
# faces +z, his left is +x. fight_clips.py stores the result exactly as it stores a recording.
import numpy as np
from scipy.interpolate import PchipInterpolator
FPS=30
def rot(ax,d):
    a=np.radians(d);c,s=np.cos(a),np.sin(a)
    return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
def ypr(y,p,r):return rot('y',y)@rot('x',p)@rot('z',r)
def un(v):return v/(np.linalg.norm(v)+1e-9)
def frame(u,n):n=un(n-u*(n@u));return np.stack([u,n,np.cross(u,n)],1)
def about(u,d):
    a=np.radians(d);K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def slerp(A,B,w):
    if w<=0:return A
    M=A.T@B;c=np.clip((np.trace(M)-1)/2,-1,1);a=np.arccos(c)
    if a<1e-5:return B
    ax=np.array([M[2,1]-M[1,2],M[0,2]-M[2,0],M[1,0]-M[0,1]])/(2*np.sin(a)+1e-9);return A@about(un(ax),np.degrees(a)*w)
class Rig:
    def __init__(s,src,bones,guard,was):      # guard: (turns, places) of the stance, one frame; was: its turns before the back was put straight
        s.T=src.T;s.B=bones;s.I=bones.index;s.G,s.P=guard;s.par={};s.sh=np.zeros(3)
        p=dict(spine01='pelvis',spine02='spine01',spine03='spine02',neck='spine03',head='neck')
        for g in('_L','_R'):
            p.update({'clavicle'+g:'spine03','upperarm'+g:'clavicle'+g,'lowerarm'+g:'upperarm'+g,'hand'+g:'lowerarm'+g,'thigh'+g:'pelvis','calf'+g:'thigh'+g,'foot'+g:'calf'+g,'toes'+g:'foot'+g})
        s.par=p
        G=s.G;a=s.pose({})[1][s.I('spine03')+0];s.G=was;b=s.pose({})[1][s.I('spine03')+0];s.G=G;s.sh=a-b      # (the fists' places below were set for the old trunk: they go with it)
    def off(s,b):return s.T[s.I(b)]-s.T[s.I(s.par[b])]
    def pose(s,k):
        g=lambda n:float(k.get(n,0));I=s.I;G=s.G;D={};X={}
        X['pelvis']=s.P[I('pelvis')]+[g('px'),g('py'),g('pz')];D['pelvis']=ypr(g('pyaw'),g('ppit'),g('prol'))@G[I('pelvis')]
        put=lambda b:X.__setitem__(b,X[s.par[b]]+D[s.par[b]]@s.off(b))
        for b,f in(('spine01',.25),('spine02',.62),('spine03',1.)):
            put(b);D[b]=ypr(*[g('p'+a)*(1-f)+g('c'+a)*f for a in('yaw','pit','rol')])@G[I(b)]
        C=ypr(g('cyaw'),g('cpit'),g('crol'));h=[g('cyaw')*.2+g('hyaw'),g('cpit')*.35+g('hpit'),g('crol')*.4+g('hrol')]
        put('neck');D['neck']=ypr(*[(a+b)/2 for a,b in zip(h,[g('cyaw'),g('cpit'),g('crol')])])@G[I('neck')];put('head');D['head']=ypr(*h)@G[I('head')]
        for sd,sg in(('_L',1),('_R',-1)):
            c=sd[1];w=np.clip(g(c+'w'),0,1);b='clavicle'+sd;put(b);D[b]=C@rot('y',-sg*22*w*g(c+'cl'))@G[I(b)]
            u,l,n='upperarm'+sd,'lowerarm'+sd,'hand'+sd;put(u);A=X[u]
            r=[C@G[I(b)] for b in(u,l,n)]                             # (the arm as it hangs on the chest in the stance)
            H=A+C@(s.P[I(n)]-s.P[I(u)]);E=C@(s.P[I(l)]-s.P[I(u)])
            tg=H*(1-w)+(np.array([g(c+'x'),g(c+'y'),g(c+'z')])+s.sh)*w;pole=un(E)*(1-w)+un(np.array([g(c+'px'),g(c+'py'),g(c+'pz')]))*w
            l1,l2=np.linalg.norm(s.off(l)),np.linalg.norm(s.off(n));v=tg-A;d=min(np.linalg.norm(v),(l1+l2)*.995);v=un(v)
            ca=(l1*l1+d*d-l2*l2)/(2*l1*d);q=un(pole-v*(pole@v));K=v*l1*ca+q*l1*np.sqrt(max(0,1-ca*ca));f=un(v*d-K);U=un(K);N=un(np.cross(U,f))
            u0=un(s.off(l));f0=un(s.off(n));n0=np.array([0,-sg,0.]);Du=frame(U,N)@frame(u0,n0).T;Df=frame(f,N)@frame(f0,n0).T;tw=-sg*g(c+'tw')
            e=np.clip(w*1.6,0,1);D[u]=slerp(r[0],Du,e);put(l);D[l]=slerp(r[1],about(f,tw*.6)@Df,e);put(n)
            hand=about(f,tw)@Df;D[n]=slerp(r[2],hand,e)
        for sd,sg in(('_L',1),('_R',-1)):
            c=sd[1].lower();t,q,f,o='thigh'+sd,'calf'+sd,'foot'+sd,'toes'+sd;put(t);A=X[t];Y=rot('y',g(c+'yaw'))
            toe=s.P[I(o)]+[g(c+'x'),g(c+'y'),g(c+'z')];F=Y@rot('y',0);ax=F@un(np.cross([0,1,0],s.P[I(o)]*[1,0,1]-s.P[I(f)]*[1,0,1]))
            H=about(ax,g(c+'heel'));an=toe+H@Y@(s.P[I(f)]-s.P[I(o)]);kn=Y@un((s.P[I(q)]-(s.P[I(t)]+s.P[I(f)])/2)*[1,.0,1])
            fw=np.clip(g(c+'f'),0,1)                                                                    # (a foot in the air: its own place and knee)
            if fw:an=an*(1-fw)+np.array([g(c+'X'),g(c+'Y'),g(c+'Z')])*fw;kn=un(kn*(1-fw)+un(np.array([g(c+'KX'),g(c+'KY'),g(c+'KZ')]))*fw)
            l1,l2=np.linalg.norm(s.off(q)),np.linalg.norm(s.off(f));v=an-A;d=min(np.linalg.norm(v),(l1+l2)*.997);v=un(v);ca=(l1*l1+d*d-l2*l2)/(2*l1*d);k_=un(kn-v*(kn@v))
            K=v*l1*ca+k_*l1*np.sqrt(max(0,1-ca*ca));S=un(v*d-K);U=un(K);N=un(np.cross(U,S)) if np.linalg.norm(np.cross(U,S))>.02 else un(np.cross(k_,v))
            N=N if N@np.cross(k_,v)>0 else -N;n0=np.array([1.,0,0]);D[t]=frame(U,N)@frame(un(s.off(q)),n0).T;put(q);D[q]=frame(S,N)@frame(un(s.off(f)),n0).T;put(f)
            pl=H@Y@G[I(f)];D[f]=slerp(pl,D[q]@rot('x',g(c+'point')),fw);put(o);D[o]=slerp(H@Y@G[I(o)] if not g(c+'heel') else Y@G[I(o)],D[f],fw)
        return np.stack([D[b] for b in s.B]),np.stack([X[b] for b in s.B])
    def clip(s,keys,T):                        # keys: {time: {channel: value}}; a channel rests at 0 at both ends unless told
        ch={}
        for t,k in sorted(keys.items()):
            for n,v in k.items():ch.setdefault(n,[]).append((t,v))
        fn={}
        for n,a in ch.items():
            W=n in('Lw','Rw') or len(n)>2 or n[0] in 'pc'
            hold=n[0] in 'LRlr' and n not in('Lw','Rw','lf','rf','lyaw','ryaw','lheel','rheel','lx','ly','lz','rx','ry','rz')
            if a[0][0]>0:a.insert(0,(0,a[0][1] if hold else 0))
            if a[-1][0]<T:a.append((T,a[-1][1] if hold else 0))
            fn[n]=PchipInterpolator(*zip(*a))
        n=round(T*FPS)+1;F=[s.pose({k:f(i/FPS) for k,f in fn.items()}) for i in range(n)];return np.stack([f[0] for f in F]),np.stack([f[1] for f in F])
L=lambda x,y,z,px,py,pz,tw=0:dict(Lx=x,Ly=y,Lz=z,Lpx=px,Lpy=py,Lpz=pz,Ltw=tw)
R=lambda x,y,z,px,py,pz,tw=0:dict(Rx=x,Ry=y,Rz=z,Rpx=px,Rpy=py,Rpz=pz,Rtw=tw)
MOVES={
 # the stance itself, alive: the weight goes from foot to foot, the chest breathes, the hands never quite still
 'Guard':(2.0,None,None,{0:{},.27:dict(py=-.022,px=.014,cyaw=3,cpit=1.5),.55:dict(py=-.004,px=.026,pz=.012,cyaw=5,cpit=-1,lheel=5),.82:dict(py=-.024,px=.012,pz=.016,cyaw=1,cpit=2,lheel=0,rheel=5),
  1.12:dict(py=-.006,px=-.012,pz=.004,cyaw=-3,cpit=0,rheel=9),1.4:dict(py=-.026,px=-.022,pz=-.012,cyaw=-5,cpit=2.4,rheel=2),1.7:dict(py=-.006,px=-.008,pz=-.006,cyaw=-2,cpit=.4),2.0:{}}),
 # under a blow: the knees take him down, the head goes round it and comes up on the other side
 'Duck':(.72,None,None,{
  .13:dict(py=-.12,px=.05,cpit=16,crol=-8,pyaw=6,cyaw=10,hpit=-4,rheel=16),
  .26:dict(py=-.215,px=.10,pz=.02,cpit=27,crol=-15,pyaw=10,cyaw=18,hpit=-12,rheel=24,lheel=6),
  .42:dict(py=-.16,px=.0,pz=.03,cpit=22,crol=6,pyaw=-4,cyaw=-10,hpit=-10,rheel=20,lheel=8),
  .56:dict(py=-.06,px=-.05,cpit=8,crol=7,cyaw=-9,hpit=-3,rheel=8,lheel=0)}),
 # the lead hook: he winds the hips the other way, and the arm comes round with the whole trunk
 'Hook':(.80,.267,'hand_L',{
  .12:dict(px=.05,py=-.045,pz=.03,pyaw=10,cyaw=20,cpit=5,crol=-6,Lw=.75,**L(.40,1.24,.16,1,.0,-.3,20)),
  .2:dict(Lw=1,pyaw=-8,cyaw=-8,**L(.42,1.36,.36,1,.25,-.3,20)),
  .267:dict(px=.0,py=-.02,pz=.05,pyaw=-32,cyaw=-48,cpit=4,crol=3,hyaw=8,Lcl=1,Lw=1,lyaw=-38,lheel=24,**L(.06,1.40,.46,1,.15,.1,20)),
  .36:dict(px=-.03,pyaw=-40,cyaw=-64,cpit=6,hyaw=10,Lcl=.8,Lw=1,lyaw=-44,lheel=26,**L(-.22,1.36,.34,1,.0,.5,20)),
  .52:dict(cyaw=-34,pyaw=-20,Lw=.5,lheel=8,lyaw=-20),.68:dict(cyaw=-6,pyaw=-4,py=-.01,Lw=0,lyaw=-3,lheel=0)}),
 # the rear uppercut: down into the knees, and up out of them
 'Upper':(.86,.30,'hand_R',{
  .15:dict(px=-.04,py=-.11,pz=.0,pyaw=-10,cyaw=-22,cpit=14,crol=8,Rw=.9,**R(-.25,1.0,.06,-.4,-.6,-1,-60)),
  .235:dict(py=-.07,cyaw=10,Rw=1,**R(-.16,1.06,.30,-.5,-1,-.3,-80)),
  .30:dict(px=.05,py=.015,pz=.09,pyaw=30,cyaw=38,cpit=-6,crol=-5,Rcl=.7,Rw=1,rheel=34,ryaw=28,rz=.03,**R(-.02,1.40,.42,-.4,-1,.0,-85)),
  .39:dict(py=.025,pyaw=34,cyaw=48,cpit=-10,Rcl=.8,Rw=1,rheel=38,ryaw=32,rz=.03,**R(.04,1.56,.32,-.4,-1,.3,-85)),
  .56:dict(cyaw=22,pyaw=16,Rw=.4,rheel=16,ryaw=14,rz=.01),.74:dict(cyaw=3,pyaw=2,Rw=0,rheel=0,ryaw=0,rz=0)}),
 # the big one: the weight back, then all of it over the front foot, and on past
 'Heavy':(1.10,.40,'hand_R',{
  .20:dict(px=-.05,py=-.06,pz=-.09,pyaw=-16,cyaw=-38,cpit=-4,crol=7,hyaw=8,Rw=.9,lheel=0,**R(-.40,1.34,-.20,-1,.1,-.5,30)),
  .31:dict(pz=.04,pyaw=12,cyaw=0,Rw=1,**R(-.38,1.50,.16,-1,.5,-.2,20)),
  .40:dict(px=.06,py=-.075,pz=.17,pyaw=38,cyaw=56,cpit=15,crol=-10,hyaw=-6,Rcl=1,Rw=1,ryaw=36,rheel=36,rz=.05,**R(.0,1.42,.62,-1,.45,.1,8)),
  .52:dict(px=.08,py=-.11,pz=.20,pyaw=48,cyaw=80,cpit=24,crol=-12,hpit=-4,Rcl=1,Rw=1,ryaw=46,rheel=42,rz=.07,**R(.26,1.16,.52,-1,.2,.5,8)),
  .74:dict(px=.05,py=-.06,pz=.12,pyaw=24,cyaw=34,cpit=12,Rw=.45,ryaw=22,rheel=20,rz=.05),.96:dict(cyaw=4,pyaw=3,pz=.02,Rw=0,ryaw=2,rheel=0,rz=0)}),
 # to the body: the knees bend, the shoulder goes down behind the fist
 'Body':(.80,.25,'hand_R',{
  .10:dict(py=-.08,cyaw=-12,pyaw=-5,cpit=8,Rw=.5,**R(-.26,1.12,.05,-.6,-.6,-.8,0)),
  .25:dict(px=.04,py=-.19,pz=.12,pyaw=34,cyaw=50,cpit=24,crol=-5,hpit=-10,Rcl=1,Rw=1,ryaw=32,rheel=34,rz=.03,**R(.0,1.06,.60,-.8,-.5,.1,10)),
  .32:dict(py=-.2,pyaw=36,cyaw=56,cpit=26,hpit=-10,Rcl=1,Rw=1,ryaw=34,rheel=34,rz=.03,**R(.02,1.05,.60,-.8,-.5,.1,10)),
  .50:dict(py=-.09,cyaw=22,pyaw=16,cpit=10,Rw=.3,ryaw=14,rheel=14,rz=.01),.68:dict(cyaw=3,pyaw=2,Rw=0,py=-.01,ryaw=0,rheel=0,rz=0)}),
 # the low kick: the front foot turns out, the hip goes over, the shin into the thigh
 'KickLow':(1.02,.40,'foot_R',{
  .14:dict(px=.10,py=-.035,pz=.05,pyaw=0,cyaw=-8,lyaw=18,rf=0,rheel=30,**dict(rX=-.24,rY=.22,rZ=-.22,rKX=-.4,rKY=.2,rKZ=1,rpoint=35)),
  .27:dict(px=.15,py=-.02,pz=.06,pyaw=26,prol=6,cyaw=0,lyaw=46,lheel=8,rf=1,rX=-.34,rY=.46,rZ=.06,rKX=-.7,rKY=.3,rKZ=1,Rw=.5,**R(-.40,1.05,.10,-1,-.2,-.4,0)),
  .40:dict(px=.13,py=-.02,pz=.10,pyaw=62,prol=10,ppit=-6,cyaw=30,cpit=-4,crol=6,lyaw=62,lheel=10,rf=1,rX=.02,rY=.52,rZ=.80,rKX=-.9,rKY=.5,rKZ=.4,rpoint=48,Rw=.9,**R(-.46,.92,-.16,-1,-.1,-.6,0)),
  .47:dict(pyaw=68,cyaw=36,rf=1,rX=.12,rY=.50,rZ=.78,rKX=-.9,rKY=.5,rKZ=.5,rpoint=48,Rw=.9,lyaw=62),
  .62:dict(px=.12,pyaw=34,cyaw=12,prol=4,rf=1,rX=-.22,rY=.42,rZ=.22,rKX=-.6,rKY=.2,rKZ=1,rpoint=30,Rw=.5,lyaw=40),
  .80:dict(px=.05,py=-.03,pz=.02,pyaw=6,cyaw=0,rf=0,rX=-.17,rY=.14,rZ=-.2,Rw=0,rheel=16,lyaw=10,lheel=0),.92:dict(pyaw=1,lyaw=0,rheel=0,py=-.01)}),
 # behind his arms: the fists to the temples, the elbows together, the chin down
 'Cover':(.5,None,None,{0:dict(py=-.07,cpit=13,hpit=8,Lw=1,Rw=1,**L(.085,1.40,.19,.25,-1,.45,-70),**R(-.10,1.39,.18,-.25,-1,.45,-70)),.25:dict(py=-.075,cpit=14),.5:dict(py=-.07,cpit=13,hpit=8,Lw=1,Rw=1,**L(.085,1.40,.19,.25,-1,.45,-70),**R(-.10,1.39,.18,-.25,-1,.45,-70))}),
 # --- blows taken, by somebody who stood with his arms down (the feet step by themselves in the game)
 'RHead':(1.0,None,None,{
  .06:dict(hpit=-26,hyaw=6,cpit=-7,pz=-.03),
  .15:dict(hpit=-18,hyaw=10,cpit=-11,cyaw=-14,ppit=-3,pz=-.07,py=-.03,Lw=.45,Rw=.5,**L(.42,1.04,.08,1,-.4,-.5,0),**R(-.42,1.04,.10,-1,-.4,-.5,0)),
  .32:dict(hpit=6,hyaw=4,cpit=6,cyaw=-8,pz=-.05,py=-.06,Lw=.35,Rw=.9,**L(.36,1.04,.12,1,-.5,-.5,0),**R(-.09,1.42,.17,-1,-.7,.2,-40)),
  .55:dict(hpit=12,cpit=12,cyaw=-4,py=-.05,Lw=.2,Rw=.95,**R(-.07,1.42,.16,-1,-.8,.2,-40)),
  .80:dict(hpit=4,cpit=4,py=-.01,Lw=0,Rw=.35)}),
 'RSide':(1.05,None,None,{
  .06:dict(hyaw=30,hrol=10,cyaw=6),
  .16:dict(hyaw=34,hrol=6,hpit=8,cyaw=34,crol=-9,pyaw=14,px=.07,py=-.05,cpit=6,Lw=.6,Rw=.7,**L(.46,1.10,.02,1,-.4,-.6,0),**R(-.20,1.16,.34,-1,-.5,0,0)),
  .36:dict(hyaw=10,hpit=16,cyaw=26,crol=-5,cpit=18,pyaw=10,px=.05,py=-.10,Lw=.35,Rw=.95,**L(.44,1.06,.10,1,-.4,-.6,0),**R(-.05,1.33,.24,-1,-.6,.1,-40)),
  .62:dict(hyaw=-4,hpit=10,cyaw=10,cpit=10,pyaw=4,py=-.05,Lw=.1,Rw=.85,**R(-.08,1.38,.19,-1,-.7,.2,-40)),
  .86:dict(cyaw=2,cpit=3,py=-.01,Lw=0,Rw=.2)}),
 # one more, and another, before he is himself again: the hands are already at his face, the chin down; the head snaps, the
 # shoulders go round with it, and he closes up again (he starts and ends closed up)
 'RHead2':(.72,None,None,{0:dict(cpit=11,hpit=9,py=-.045,Lw=1,Rw=1,**L(.10,1.36,.27,.8,-1,.1,-50),**R(-.12,1.34,.26,-.8,-1,.1,-50)),
  .05:dict(cpit=4,hpit=-12,hyaw=8,pz=-.02),
  .14:dict(cpit=-3,hpit=-9,hyaw=14,cyaw=-17,pyaw=-6,crol=4,pz=-.05,py=-.04,Lw=1,Rw=1,**L(.17,1.31,.27,.8,-1,.1,-50),**R(-.20,1.27,.22,-.8,-1,.1,-50)),
  .34:dict(cpit=13,hpit=11,hyaw=2,cyaw=-9,pyaw=-3,crol=2,pz=-.03,py=-.075,Lw=1,Rw=1,**L(.10,1.36,.27,.8,-1,.1,-50),**R(-.12,1.34,.26,-.8,-1,.1,-50)),
  .72:dict(cpit=11,hpit=9,hyaw=0,py=-.045,cyaw=0,Lw=1,Rw=1,**L(.10,1.36,.27,.8,-1,.1,-50),**R(-.12,1.34,.26,-.8,-1,.1,-50))}),
 'RSide2':(.8,None,None,{0:dict(cpit=11,hpit=9,py=-.045,Lw=1,Rw=1,**L(.10,1.36,.27,.8,-1,.1,-50),**R(-.12,1.34,.26,-.8,-1,.1,-50)),
  .05:dict(hyaw=24,hrol=8,cyaw=8,hpit=4),
  .15:dict(hyaw=27,hrol=6,hpit=8,cyaw=27,crol=-8,pyaw=10,px=.06,py=-.06,cpit=10,Lw=1,Rw=1,**L(.24,1.24,.20,.9,-1,-.1,-50),**R(-.10,1.30,.27,-.8,-1,.1,-50)),
  .40:dict(hyaw=6,hrol=0,hpit=13,cyaw=14,crol=-3,cpit=16,pyaw=5,px=.03,py=-.09,Lw=1,Rw=1,**L(.10,1.36,.27,.8,-1,.1,-50),**R(-.12,1.34,.26,-.8,-1,.1,-50)),
  .80:dict(hyaw=0,hpit=9,cyaw=0,crol=0,cpit=11,pyaw=0,px=0,py=-.045,Lw=1,Rw=1,**L(.10,1.36,.27,.8,-1,.1,-50),**R(-.12,1.34,.26,-.8,-1,.1,-50))}),
 'RGut':(1.25,None,None,{
  .07:dict(cpit=16,ppit=-4,pz=-.08,hpit=-6),
  .18:dict(cpit=40,ppit=8,pz=-.15,py=-.08,hpit=6,cyaw=6,Lw=.95,Rw=.95,**L(-.02,.98,.20,1,-.35,-.1,0),**R(.03,1.04,.21,-1,-.35,-.1,0)),
  .42:dict(cpit=46,ppit=12,pz=-.14,py=-.13,hpit=2,cyaw=4,Lw=1,Rw=1,**L(-.03,.93,.17,1,-.35,-.1,0),**R(.03,.99,.19,-1,-.35,-.1,0)),
  .75:dict(cpit=28,ppit=6,pz=-.06,py=-.08,hpit=-10,Lw=1,Rw=.7,**L(-.03,.97,.15,1,-.35,-.1,0),**R(-.02,1.02,.18,-1,-.35,-.1,0)),
  1.02:dict(cpit=8,py=-.02,Lw=.5,Rw=0)}),
 'RLeg':(.95,None,None,{
  .07:dict(py=-.06,prol=-4,px=.03),
  .18:dict(py=-.17,px=.09,prol=-9,crol=10,cpit=16,cyaw=-12,hpit=4,Lw=.7,Rw=.8,**L(.44,1.06,.18,1,-.3,-.4,0),**R(-.19,.80,.18,-1,.0,-.6,0)),
  .42:dict(py=-.10,px=.07,prol=-5,crol=7,cpit=18,cyaw=-10,Lw=.4,Rw=.95,**L(.40,1.04,.18,1,-.3,-.4,0),**R(-.15,.80,.16,-1,.0,-.6,0)),
  .72:dict(py=-.03,px=.03,cpit=6,Lw=0,Rw=.3)}),
 # shoved: back on his heels, the arms out to keep his balance, then upright and a look
 'RPush':(1.0,None,None,{
  .09:dict(cpit=-10,ppit=-4,hpit=10,cyaw=-16,pyaw=-6,pz=-.03),
  .22:dict(cpit=-6,hpit=10,cyaw=-22,pyaw=-10,py=-.05,pz=-.05,crol=4,Lw=.75,Rw=.6,**L(.46,1.10,.20,1,-.4,-.4,0),**R(-.46,1.04,.06,-1,-.4,-.5,0)),
  .42:dict(cpit=9,hpit=0,cyaw=-12,pyaw=-6,py=-.06,Lw=.6,Rw=.4,**L(.42,1.02,.22,1,-.4,-.4,0),**R(-.42,.98,.10,-1,-.4,-.5,0)),
  .70:dict(cpit=3,cyaw=-4,py=-.01,Lw=.1,Rw=.05)}),
}
