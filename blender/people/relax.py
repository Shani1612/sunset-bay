# hands at rest: each finger's local rotation for a loose, slightly closed hand (fingers close about their bone's +x)
import math
def qm(a,b):x,y,z,w=a;X,Y,Z,W=b;return (w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W,w*W-x*X-y*Y-z*Z)
def ax(v,d):s=math.sin(math.radians(d)/2);return (v[0]*s,v[1]*s,v[2]*s,math.cos(math.radians(d)/2))
def rot(q,v):x,y,z,w=q;r=qm(qm(q,(v[0],v[1],v[2],0)),(-x,-y,-z,w));return r[:3]
WANT=dict(index=(14,24,15),middle=(20,28,18),ring=(25,31,20),pinky=(29,31,20),thumb=(6,12,16))     # the whole bend at each joint, degrees
def relaxed(J,ix,extra=0):
    N=J['nodes'];O={};T=lambda n:N[ix[n]].get('translation',[0,0,0]);Q=lambda n:tuple(N[ix[n]].get('rotation',[0,0,0,1]))
    for g in 'LR':
        for f,w in WANT.items():
            for i in(1,2,3):
                n='%s0%d_%s'%(f,i,g);have=0
                if i<3 or 1:                  # the bend the rest pose has already: this segment against the one before, about x
                    c='%s0%d_%s'%(f,i+1,g) if i<3 else None;d=T(c) if c else (N[ix[n]].get('extras',{}).get('tip') or [0,1,0]);v=rot(Q(n),d);p=T(n) if i>1 else (0,1,0)
                    b=lambda u:math.degrees(math.atan2(u[2],u[1]));have=b(v)-b(p) if i>1 else 0
                    have=max(-15,min(35,have))
                O[n]=qm(Q(n),ax((1,0,0),w[i-1]+extra-have))
    return O
