# hands at rest: each finger's local rotation for a loose, slightly closed hand (fingers close about their bone's +x)
import math
def qm(a,b):x,y,z,w=a;X,Y,Z,W=b;return (w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W,w*W-x*X-y*Y-z*Z)
def ax(v,d):s=math.sin(math.radians(d)/2);return (v[0]*s,v[1]*s,v[2]*s,math.cos(math.radians(d)/2))
def rot(q,v):x,y,z,w=q;r=qm(qm(q,(v[0],v[1],v[2],0)),(-x,-y,-z,w));return r[:3]
WANT=dict(index=(3,13,8),middle=(6,17,10),ring=(9,20,11),pinky=(11,21,12),thumb=(0,8,10))     # the whole bend at each joint, degrees
THUMB=27                      # degrees between the thumb's base and the index finger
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
        # the fingers side by side, not spread
        u=lambda v:[x/math.sqrt(sum(y*y for y in v)) for x in v];dt=lambda a,b:sum(x*y for x,y in zip(a,b));A_=u([y-x for x,y in zip(T('index01_'+g),T('pinky01_'+g))]);md=u(rot(O['middle01_'+g],T('middle02_'+g)))
        for f,k in(('index',.75),('ring',.75),('pinky',.7)):
            n=f+'01_'+g;d=u(rot(O[n],T(f+'02_'+g)));t=(dt(d,A_)-dt(md,A_))*k;e=u([x-t*y for x,y in zip(d,A_)]);c=[d[1]*e[2]-d[2]*e[1],d[2]*e[0]-d[0]*e[2],d[0]*e[1]-d[1]*e[0]]
            if sum(x*x for x in c)>1e-8:O[n]=qm(ax(u(c),math.degrees(math.acos(max(-1,min(1,dt(d,e)))))),O[n])
        # the thumb: from standing off the palm to lying along the hand
        d=rot(Q('thumb01_'+g),T('thumb02_'+g));e=rot(Q('index01_'+g),T('index02_'+g));u=lambda v:[x/math.sqrt(sum(y*y for y in v)) for x in v];d,e=u(d),u(e)
        c=[d[1]*e[2]-d[2]*e[1],d[2]*e[0]-d[0]*e[2],d[0]*e[1]-d[1]*e[0]];an=math.degrees(math.acos(max(-1,min(1,sum(x*y for x,y in zip(d,e))))));O['thumb01_'+g]=qm(ax(u(c),max(0,an-THUMB)),O['thumb01_'+g])
    return O
