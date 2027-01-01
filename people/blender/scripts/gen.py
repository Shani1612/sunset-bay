# one person from a seed: origin, age, build and about thirty face shapes, all continuous -> shape weights for body.make (numpy only).
# The same table is meant for the game: names and ranges only, no pictures of real people.
import numpy as np
# (name: how far it may go each way; the middle is the sculpt. Written from the spread seen in photographs of crowds, not from a person)
FACE={'skull_long':(-.25,.25),'skull_wide':(-.5,.4),'f_oval':(0,.6),'f_round':(0,.6),'f_square':(0,.6),'f_rect':(0,.5),'f_tri':(0,.6),'nose_wide':(-.5,.7),'nose_long':(-.5,.8),'nose_deep':(-.35,.55),'nose_hump':(-.25,.9),'nose_up':(-.7,.6),'nose_tip':(-.5,.9),'nose_flare':(-.4,.5),
 'mouth_wide':(-.55,.5),'lip_up':(-.35,.7),'lip_low':(-.3,.5),'mouth_down':(-.35,.35),'eye_big':(-.5,.5),'eye_tilt':(-.6,.6),'eye_apart':(-.35,.35),'eye_bag':(-.2,.4),'cheekbone':(-.3,.6),'cheek_full':(-.35,.5),'chin_wide':(-.4,.4),'chin_long':(-.25,.25),'chin_out':(-.35,.4),'jaw_strong':(-.4,.4),
 'brow_low':(-.35,.3),'brow_ridge':(-.2,.2),'brow_angle':(-.4,.4),'forehead_high':(-.12,.12),'temple':(-.2,.4),'ear_big':(-.3,.5),'ear_wing':(-.2,.5),'chin_cleft':(0,.6)}
def person(seed,sex=None,age=None,build=None):
    """-> dict(sex, age, height factor, sh: shape weights, org: origin)"""
    g=np.random.default_rng(seed);s=sex or ('M' if g.random()<.5 else 'F');t=lambda a,b:a+(b-a)*(g.random()+g.random()+g.random())/3
    a=age if age is not None else float(np.clip(g.gamma(4.2,9.)+3,18,84));org=g.choice(['med','med','med','euro','euro','east','ethio','asia'],p=[.2,.2,.16,.12,.1,.09,.09,.04]);sh={}
    for k,(lo,hi) in FACE.items():sh[k]=t(lo,hi)*1.45
    one=['f_oval','f_round','f_square','f_rect','f_tri'];p=g.choice(one)      # (one shape of the face leads)
    for k in one:sh[k]*=(1. if k==p else .2)*(.7 if s=='F' and k in('f_square','f_rect') else 1)
    if s=='F':sh['brow_ridge']-=.12;sh['jaw_strong']-=.18;sh['nose_deep']-=.1;sh['lip_up']+=.15
    if org=='med':sh['nose_hump']+=.25;sh['nose_long']+=.15
    if org=='ethio':sh['african']=g.uniform(.35,.75);sh['lip_up']+=.2;sh['nose_hump']-=.3
    if org=='asia':sh['asian']=g.uniform(.6,.95);sh['eye_fold']=.6;sh['nose_hump']-=.4
    w=build if build is not None else float(np.clip(g.normal(.08+.004*(a-30),.38),-.8,1));m=float(np.clip(g.normal(.1,.3)-max(0,a-45)*.012,-.4,.9))
    if w<0:sh['thin']=-w*.9
    else:sh['full']=w;sh['f_fat']=w*.5;sh['cheek_full']+=w*.25;sh['neck_double']=max(0,w-.4)*.8;sh['belly']=max(0,w-.25)*(.55 if s=='M' else .35)
    if m>0:sh['muscle']=m*(.6 if s=='M' else .35)
    else:sh['soft']=-m
    o=max(0,a-50)/32;sh['old']=min(1,o)*.75;sh['face_old']=min(1,max(0,a-35)/35);sh['eye_bag']+=o*.5;sh['laugh']=min(1,max(0,a-28)/35);sh['lid']=t(-2.5,3)+o*3;sh['mouth_down']+=o*.3
    if s=='F':sh['bust']=t(-.3,.45);sh['seat']=t(-.2,.5);sh['hip_w']=t(-.3,.45)
    else:sh['vshape']=t(-.2,.6)
    return dict(seed=seed,sex=s,age=a,org=str(org),build=w,height=float(np.clip(g.normal(1,.036),.925,1.09)),sh=sh)
