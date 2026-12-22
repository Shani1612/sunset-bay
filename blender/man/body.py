# the man's body, sculpted: an average build (78 kg at 1.78), every form on the skeleton. clay() -> the field (neck to toes)
from sdf import *
NAMES,PAR,M0=rig();J={k:m[:3,3] for k,m in M0.items()}
def clay(clothed=False):
    K=Clay();j=lambda n:J[n+'_L'].copy();mid=lambda a,b,t:a+(b-a)*t
    S=lambda *r:[[t]+list(cm([a,b,c,d,x,z])) for t,a,b,c,d,x,z in r]
    # --- the trunk: heights, half width, back, front (cm)
    ys=[.90,.945,1.00,1.06,1.12,1.18,1.26,1.34,1.42,1.48,1.53,1.57,1.605];a=[6,12.5,15.8,16.6,16.1,15.4,15.5,16.4,17.2,16.6,13.6,9.2,6];bb=[5,8.5,11.6,12.0,10.4,9.4,9.7,10.9,11.8,11.8,10.6,8.8,7.0];bf=[4,7.0,9.8,11.2,11.8,11.9,11.6,11.7,11.9,10.8,8.2,6.0,5.0];y0,y1=ys[0],ys[-1]
    K.add(loft([V(0,y0,-.004),V(0,y1,-.004)],S(*[((y-y0)/(y1-y0),p,p,q,r,0,0) for y,p,q,r in zip(ys,a,bb,bf)]),n=2.35,k=.02))
    # --- the neck: forward, wider at the trapezius, the sterno-mastoids from behind the ear to the notch, the larynx
    K.add(loft([V(0,1.52,-.022),V(0,1.62,-.002),V(0,1.70,.014),V(0,1.80,.030)],S((0,4.2,4.2,3.8,3.3,0,0),(.33,5.15,5.15,5.0,4.7,0,0),(.62,4.95,4.95,4.7,4.9,0,0),(1,4.9,4.9,5.0,4.6,0,0)),k=.03))
    K.mirror(cone((.062,1.735,.0),(.012,1.578,.054),cm(1.15),cm(.75),k=.018),cone((.026,1.685,-.026),(.080,1.588,-.028),cm(2.7),cm(3.1),k=.035),cone((.085,1.592,-.028),(.185,1.553,-.008),cm(3.4),cm(2.4),k=.03))
    K.add(ell((0,1.652,.060),cm([1.35,1.9,1.35]),k=.022),ell((0,1.583,.064),cm([1.5,1.3,1.0]),k=.018,op='s'))
    # --- chest: pectorals, the breastbone's groove, collar bones, shoulder blades, spine, stomach, hips
    K.mirror(ell((.082,1.452,.082),cm([8.6,6.0,3.2]),frame((.25,1,-.1),(.25,.12,1)),k=.03),ell((.095,1.425,-.085),cm([5.8,8.5,3.6]),k=.05),ell((.13,1.36,-.05),cm([4.6,10,5]),k=.05))
    A=[K.on((x,y,.3),(0,-.12,-1))-V(0,0,cm(z)) for x,y,z in ((.022,1.583,.25),(.06,1.590,.1),(.105,1.592,.15),(.15,1.590,.45),(.186,1.586,.8))]     # (the collar bone: an S from the notch to the shoulder's point)
    K.mirror(*[cone(p,q,cm(.60),cm(.60),k=.018) for p,q in zip(A[:-1],A[1:])],ell((.09,1.613,.052),cm([3.6,1.2,1.6]),k=.02,op='s'))
    K.add(cone((0,1.50,.128),(0,1.42,.140),cm(.9),cm(.7),k=.03,op='s'),cone((0,1.45,-.142),(0,1.13,-.112),cm(1.1),cm(1.0),k=.045,op='s'),ell((0,1.155,.075),cm([10.5,9.5,5.4]),k=.05),ell((0,1.137,K.on((0,1.137,.3),(0,0,-1))[2]+.001),cm([.75,.6,.8]),k=.008,op='s'))
    K.mirror(ell((.122,1.135,.01),cm([4.6,5.2,8.0]),k=.05),ell((.066,.985,-.062),cm([7.6,8.2,6.6]),k=.03))      # (flanks, seat)
    # --- the arm
    sh,el,wr=j('upperarm'),j('lowerarm'),j('hand');ax=unit(el-sh);fx=unit(wr-el);H=M0['hand_L'][:3,:3]
    kn=[j(f+'01') for f in ('index','middle','ring','pinky')];c0=np.mean(kn,0);hd=unit(c0-wr);hs=unit(kn[0]-kn[3]);hs=unit(hs-hd*(hs@hd));pl=np.cross(hd,hs)         # (hand: along, towards the thumb, one side of the palm)
    th=j('thumb02')-wr
    bend=j('middle03')-c0;pl=pl*np.sign(pl@(bend-hd*(bend@hd)));bk=-pl               # (pl: out of the palm: the side the fingers curl to)
    fr=unit(np.cross(ax,V(0,0,1)));front=unit(fx-ax*(fx@ax))                    # (front: the biceps' side)
    K.mirror(ell(sh+ax*cm(2.5)+V(cm(.9),cm(.1),-cm(.2)),cm([5.4,8.2,5.9]),frame(ax,(0,0,1)),k=.03),
      loft([sh-ax*cm(3),mid(sh,el,.5),el,mid(el,wr,.5),wr+hd*cm(1.0)],S((0,2.2,2.2,2.2,2.2,0,0),(.09,4.6,4.6,4.8,4.8,0,0),(.30,4.35,4.35,4.6,4.6,0,0),(.44,3.95,3.95,3.8,3.8,0,0),(.53,3.9,3.9,3.4,3.7,0,0),(.63,4.35,4.35,3.8,4.0,0,0),(.75,3.75,3.75,3.3,3.4,0,0),(.88,2.95,2.95,2.3,2.3,0,0),(.96,2.8,2.8,1.95,1.95,0,0),(1,2.9,2.9,1.9,1.9,0,0)),up=pl,k=.016,n=2.15),
      ell(mid(sh,el,.55)+front*cm(2.0),cm([3.2,7.8,3.0]),frame(ax,front),k=.022),ell(mid(sh,el,.48)-front*cm(2.2),cm([3.7,8.2,3.0]),frame(ax,front),k=.022))
    # the forearm: round and full below the elbow, flat at the wrist (its breadth across the hand's)
    n0=np.cross(fx,front);K.mirror(
      ell(el-ax*cm(-.3)-front*cm(3.0),cm([1.5,1.9,1.5]),frame(ax,front),k=.018),                                                   # (the elbow's point)
      ell(wr-fx*cm(1.7)-hs*cm(2.1)+bk*cm(1.35),cm([1.0,1.25,.95]),frame(fx,bk),k=.012),                                        # (the ulna's knob)
      cone(mid(el,wr,.55)+pl*cm(1.95)+hs*cm(.3),wr-fx*cm(.6)+pl*cm(1.55)+hs*cm(.25),cm(.42),cm(.3),k=.009),cone(mid(el,wr,.6)+pl*cm(1.9)-hs*cm(.45),wr-fx*cm(.6)+pl*cm(1.5)-hs*cm(.45),cm(.36),cm(.28),k=.008),
      cone(mid(el,wr,.08)+hs*cm(2.6)+bk*cm(1.2),mid(el,wr,.5)+hs*cm(1.7)+bk*cm(1.1),cm(2.2),cm(1.4),k=.02))
    # --- the hand: the palm's slab, heel and thumb pads, knuckles with their tendons, fingers with joints, pads and nails
    kr=[.98,1.0,.95,.85];cc=[mid(wr,k,.12)+hd*cm(.3) for k in kn];q=[]
    for i,(k,c) in enumerate(zip(kn,cc)):
        q+=[cone(wr+(c-wr)*1.0+hs*cm([1.35,.45,-.45,-1.35][i]),k-hd*cm(.55)+pl*cm(.12),cm(1.35),cm(1.12),k=.013)]
    q+=[ell(wr+hd*cm(2.7)-hs*cm(1.9)+pl*cm(.95),cm([1.35,3.0,1.25]),frame(hd,pl),k=.012),ell(mid(c0,wr,.18)+pl*cm(.75),cm([3.6,1.1,.9]),frame(hd,pl),k=.012)]
    t1,t2,t3=j('thumb01'),j('thumb02'),j('thumb03');tb=mid(wr,t1,.35)+hs*cm(1.0);q+=[cone(tb+pl*cm(.7),t2,cm(1.75),cm(1.15),k=.014),ell(mid(tb,t1,.6)+pl*cm(1.0),cm([1.6,2.7,1.45]),frame(t2-tb,pl),k=.014)]
    K.mirror(*q);q=[]
    for i,f in enumerate(('index','middle','ring','pinky')):
        a,b,c=[j(f+f'0{n}') for n in (1,2,3)];e=c+unit(c-b)*cm([1.95,2.05,2.0,1.75][i]);r=kr[i];d0,d1,d2=unit(b-a),unit(c-b),unit(e-c);o=lambda d:unit(pl-d*(pl@d))
        web=hs*cm([.12,.03,-.03,-.12][i])
        q+=[cone(a+web,b,cm(1.06*r),cm(.95*r),k=.009),cone(b,c,cm(.94*r),cm(.86*r),k=.006),cone(c,e,cm(.85*r),cm(.70*r),k=.005)]
        q+=[ell(b-o(unit(d0+d1))*cm(.18),cm([.97*r,.7,.9*r]),frame(d0+d1,-o(unit(d0+d1))),k=.005),ell(c-o(unit(d1+d2))*cm(.12),cm([.87*r,.55,.79*r]),frame(d1+d2,-o(unit(d1+d2))),k=.004)]    # (the joints)
        q+=[ell(mid(a,b,.55)+o(d0)*cm(.3),cm([.78*r,1.1,.72*r]),frame(d0,o(d0)),k=.005),ell(mid(b,c,.5)+o(d1)*cm(.25),cm([.7*r,.75,.66*r]),frame(d1,o(d1)),k=.004),ell(mid(c,e,.55)+o(d2)*cm(.2),cm([.68*r,.95,.6*r]),frame(d2,o(d2)),k=.005)]   # (pads)
        q+=[ell(a-pl*cm(.42)-hd*cm(.1),cm([.70,.9,.62])*r,frame(hd,bk),k=.009),cone(a-pl*cm(.95)-hd*cm(.9),wr+hd*cm(1.0)+(a-wr-hd*((a-wr)@hd))*.42-pl*cm(1.42),cm(.24),cm(.16),k=.008)]         # (knuckle, tendon)
        # the nail: a plate sunk in the back of the tip
        for bb_,ee in ((b,d0),(c,d1)):
            t=-o(unit(ee+(d1 if ee is d0 else d2)));
            for s in (-.13,.13):q+=[cone(bb_+t*cm(.90*r)+unit(ee)*cm(s)+hs*cm(-.35),bb_+t*cm(.90*r)+unit(ee)*cm(s)+hs*cm(.35),cm(.035),cm(.035),k=.0016,op='s')]
    d1,d2=unit(t2-t1),unit(t3-t2);e=t3+unit(t3-t2)*cm(2.35);tn=unit(np.cross(d2,np.cross(-hs*.55+pl*.8,d2)))     # (the thumb's pad looks across the palm)
    q+=[cone(t2,t3,cm(1.12),cm(.98),k=.006),cone(t3,e,cm(.98),cm(.72),k=.004),ell(t3-tn*cm(.12),cm([1.06,.6,.96]),frame(d2,-tn),k=.005),ell(mid(t3,e,.55)+tn*cm(.25),cm([.9,1.25,.7]),frame(d2,tn),k=.006),ell(t2-tn*cm(.2),cm([1.08,.8,1.02]),frame(d1+d2,-tn),k=.007)]
    K.mirror(*q)
    # --- the leg
    hp,kl,an,to=j('thigh'),j('calf'),j('foot'),j('toes');ld=unit(kl-hp);cd=unit(an-kl);Z=V(0,0,1)
    top=hp+V(-.012,-.01,.0)
    K.mirror(loft([hp+V(-.022,.055,-.004),hp+V(-.012,-.05,.0),mid(hp,kl,.5)+V(0,0,.012),kl,mid(kl,an,.5)+V(0,0,-.006),an],S((0,3,3,3,3,0,0),(.07,7.4,6.6,7.6,6.9,0,0),(.15,8.8,8.2,9.2,8.5,0,0),(.27,8.5,8.3,8.7,8.6,0,0),(.40,7.0,6.9,7.1,7.4,0,0),(.50,5.7,5.6,5.8,5.9,0,0),(.56,5.4,5.3,5.3,5.3,0,0),(.67,5.3,5.2,6.3,4.8,0,0),(.80,4.3,4.2,4.9,4.1,0,0),(.92,3.3,3.2,3.5,3.4,0,0),(1,3.4,3.3,3.6,3.7,0,0)),k=.03),
      ell(mid(hp,kl,.45)+V(.02,0,.05),cm([4.6,15,4.2]),frame(ld,Z),k=.03),ell(mid(hp,kl,.80)+V(-.028,0,.032),cm([2.9,5.2,2.8]),frame(ld,Z),k=.025),ell(mid(hp,kl,.76)+V(.038,0,.028),cm([2.6,5.4,2.7]),frame(ld,Z),k=.025),
      ell(kl+V(0,.012,.046),cm([2.5,2.9,1.7]),frame(ld,Z),k=.016),ell(kl+V(0,-.052,.043),cm([1.5,2.0,1.3]),frame(cd,Z),k=.016),                        # (kneecap, shin's bump)
      ell(mid(kl,an,.27)+V(-.024,0,-.030),cm([3.1,7.8,3.3]),frame(cd,Z),k=.022),ell(mid(kl,an,.25)+V(.026,0,-.028),cm([2.8,7.0,3.1]),frame(cd,Z),k=.022),
      cone(mid(kl,an,.15)+V(-.004,0,.044),mid(kl,an,.8)+V(-.006,0,.030),cm(.9),cm(.7),k=.016),
      ell(an+V(.034,.0,-.002),cm([1.0,1.5,1.4]),k=.014),ell(an+V(-.034,.010,.006),cm([1.0,1.6,1.5]),k=.014),cone(mid(kl,an,.72)+V(0,0,-.036),an+V(0,-.02,-.050),cm(.9),cm(1.1),k=.014))
    fo=unit((to-an)*V(1,0,1));gx=an*V(1,0,1);side=V(fo[2],0,-fo[0])                      # (foot: heel to toes, 26.5 cm long)
    P=lambda x,y,z:gx+side*cm(x)+fo*cm(z)+V(0,cm(y),0)
    K.mirror(ell(P(0,3.0,-4.6),cm([3.1,3.4,3.6]),k=.02),cone(P(0,5.4,.2),P(-.8,2.6,11.5),cm(3.5),cm(2.0),k=.03),cone(P(1.4,2.0,-2),P(2.6,1.7,12),cm(2.2),cm(1.6),k=.03),cone(P(-1.2,3.0,3),P(-2.4,2.0,13),cm(2.0),cm(1.9),k=.03))
    q=[]
    for i,(x,z,r,l) in enumerate(((-2.7,15.0,1.35,3.2),(-.6,15.2,.85,2.8),(.9,14.6,.8,2.5),(2.2,13.8,.77,2.2),(3.4,12.7,.75,1.9))):q.append(cone(P(x*.85,1.9,z-3),P(x,r*.95,z),cm(1.3),cm(r),k=.012));q.append(cone(P(x,r*.95,z),P(x*1.03,r*.9,z+l*.75),cm(r),cm(r*.86),k=.005))
    K.mirror(*q);K.floor=0
    return K
if __name__=='__main__':
    import time;t=time.time();K=clay();v,f=K.mesh((-.75,-.012,-.22),(.75,1.70,.48),.004 if len(sys.argv)<2 else float(sys.argv[1]));v[:,1]=np.maximum(v[:,1],0);np.savez(W+'/body.npz',v=v,f=f);print(len(v),len(f),round(time.time()-t,1),'s')
    for y in (1.655,1.42,1.18,1.0):
        s=v[np.abs(v[:,1]-y)<.003];s=s[np.abs(s[:,0])<(.22 if y>1.3 else .3)];from scipy.spatial import ConvexHull;h=ConvexHull(s[:,[0,2]]);print('girth at',y,round(h.area/.0108571,1),'cm')
