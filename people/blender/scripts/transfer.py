# stage 3: MakeHuman's shape targets (CC0, github.com/makehumancommunity/mpfb2) carried onto the sculpted bodies -> shapes.npz
#   its body is posed onto ours bone by bone, pulled onto our surface (landmarks on the face first), and every one of our points
#   then reads the targets from the triangle it lies on. Limbs keep their length: a shape changes the flesh, not the skeleton.
# run: PW=work python transfer.py        (needs scipy)
import os,sys,json,gzip,numpy as np
from scipy.spatial import cKDTree
import scipy.sparse as sps,scipy.sparse.linalg as spl
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import bones as BN
W=os.environ['PW']+'/';D=W+'dl/mpfb2/src/mpfb/data/';B=np.load(W+'base.npz');JJ=json.load(open(W+'joints.json'))
ax=lambda a:np.stack([a[...,0],-a[...,2],a[...,1]],-1)*.1
base=[];faces=[];grp=''
for l in open(D+'3dobjs/base.obj'):
    if l[:2]=='v ':base.append([float(x) for x in l.split()[1:4]])
    elif l[:2]=='g ':grp=l.split()[1]
    elif l[:2]=='f ' and grp=='body':faces.append([int(x.split('/')[0])-1 for x in l.split()[1:]])
base=ax(np.array(base));NB=13380;TR=np.array([[q[0],q[i],q[i+1]] for q in faces for i in range(1,len(q)-1)])
_c={}
def T(n):
    if n in _c:return _c[n]
    d=np.zeros_like(base);p=D+'targets/'+n+'.target.gz'
    for l in gzip.open(p,'rt'):
        t=l.split()
        if len(t)==4 and t[0][0]!='#':d[int(t[0])]=[float(x) for x in t[1:]]
    _c[n]=ax(d);return _c[n]
def side(n):
    if '*' not in n:return [n]
    return [n.replace('*',x+'-') for x in 'lr']
G=json.load(open(D+'mesh_metadata/basemesh_vertex_groups.json'));cube=lambda P,n:P[G[n][0][0]:G[n][0][1]+1].mean(0)
RG=json.load(open(D+'rigs/standard/rig.game_engine.json'));RG=RG.get('bones',RG);WG=json.load(open(D+'rigs/standard/weights.game_engine.json'))['weights']
def mh(n):
    if n=='neck':return 'neck_01'
    if n.startswith('toes_'):return 'ball_'+n[-1].lower()
    if n.startswith('spine'):return 'spine_'+n[5:]
    for f in BN.F5:
        if n.startswith(f):return f'{f}_{n[len(f):len(f)+2]}_{n[-1].lower()}'
    return n[:-1]+n[-1].lower() if n[-2:] in('_L','_R') else n
BO=[b for b in BN.B if b[0] in BN.BODY and b[0]!='root'];ix={b[0]:i for i,b in enumerate(BO)}
Wt=np.zeros((NB,len(BO)))
for i,b in enumerate(BO):
    for v,w in WG[mh(b[0])]:
        if v<NB:Wt[v,i]=w
if 'Root' in WG:
    for v,w in WG['Root']:
        if v<NB:Wt[v,0]+=w
Wt/=np.maximum(Wt.sum(1,keepdims=True),1e-9)
def jo(P):    # its joints, by our bone: (head, tail)
    o={}
    for b in BO:
        r=RG[mh(b[0])];o[b[0]]=(cube(P,r['head']['cube_name']),cube(P,r['tail']['cube_name']))
    return o
nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def frame(d,s):y=nz(d);x=nz(s-(s@y)*y);return np.stack([x,y,np.cross(x,y)],1)
def sec(n,h):    # a second direction, so that the twist is right too
    S=n[-1]
    if n[:3] in('upp','low') and n[-2]=='_':return h['index01_'+S][0]-h['pinky01_'+S][0]
    if n[:4]=='hand' or any(n.startswith(f) for f in BN.F5):return h['index01_'+S][0]-h['pinky01_'+S][0]
    if n[:4] in('foot','toes'):return np.array([0,0,1.])
    return np.array([1.,0,0])
def warp(P,h0,h1,k,girth=True):    # points from skeleton h0 to h1
    out=np.zeros((len(P),3))
    for b,i in ix.items():
        a0,t0=h0[b];a1,t1=h1[b];F0=frame(t0-a0,sec(b,h0));F1=frame(t1-a1,sec(b,h1));l=np.linalg.norm(t1-a1)/np.linalg.norm(t0-a0)
        q=(P-a0)@F0;q=q*np.array([k,l if b not in('head',) else k,k]);out+=Wt[:,i:i+1]*(q@F1.T+a1)
    return out
def nrm(P,t):
    n=np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]]);o=np.zeros_like(P)
    for k in range(3):np.add.at(o,t[:,k],n)
    return nz(o)
def closest(P,N,V,t,VN,near=24):    # the nearest point of a triangle mesh, its triangles facing the same way: (triangle, weights)
    c=V[t].mean(1);tn=nz(np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]]));_,I=cKDTree(c).query(P,near);A,B_,C=V[t[I,0]],V[t[I,1]],V[t[I,2]];p=P[:,None]
    ab,ac,ap=B_-A,C-A,p-A;d00=(ab*ab).sum(-1);d01=(ab*ac).sum(-1);d11=(ac*ac).sum(-1);d20=(ap*ab).sum(-1);d21=(ap*ac).sum(-1);den=d00*d11-d01*d01+1e-18
    v=(d11*d20-d01*d21)/den;w=(d00*d21-d01*d20)/den;u=1-v-w;b=np.clip(np.stack([u,v,w],-1),0,None);b/=b.sum(-1,keepdims=True)
    q=b[...,0:1]*A+b[...,1:2]*B_+b[...,2:3]*C;d=np.linalg.norm(q-p,axis=-1)+.03*np.clip(.35-(tn[I]*N[:,None]).sum(-1),0,None);j=d.argmin(1);r=np.arange(len(P));return I[r,j],b[r,j],q[r,j],d[r,j]
ED=np.array(sorted({tuple(sorted((q[k],q[k-1]))) for q in faces for k in range(len(q))}));dg=np.bincount(ED.ravel(),minlength=NB)[:,None]
def smooth(X,k):
    for _ in range(k):
        S=np.zeros_like(X);np.add.at(S,ED[:,0],X[ED[:,1]]);np.add.at(S,ED[:,1],X[ED[:,0]]);X=X*.5+.5*S/np.maximum(dg,1)
    return X
# face landmarks: on theirs, the point a target moves most; on ours, from the regions
def peak(n,s=None,mid=0):
    d=np.linalg.norm(T(n)[:NB],axis=1)*~HID
    if mid:d=d*(np.abs(base[:NB,0])<mid)
    if s:d=d*(base[:NB,0]*(1 if s=='L' else -1)>0)
    return int(d.argmax())
F=B['faces'];fs=B['fs'];reg=lambda *k:(lambda a:np.unique(a[a>=0]))(F[np.isin(fs,k)])
# (the inside of a mouth has no place outside: their points that look forward at their own lips, and our regions 7 and 8)
def hidden():
    P=base[:NB];m=cube(base,'joint-mouth');c=np.where((np.abs(P-m)<[.045,.07,.045]).all(1))[0];t=TR[(np.abs(P[TR].mean(1)-m)<[.06,.09,.06]).all(1)];a,b_,d=P[t[:,0]],P[t[:,1]],P[t[:,2]];h=np.zeros(NB,bool)
    A,B2,C=a[:,[0,2]],b_[:,[0,2]],d[:,[0,2]];cr=lambda u,v:u[:,0]*v[:,1]-u[:,1]*v[:,0];ar=cr(B2-A,C-A)
    for i in c:
        q=P[i,[0,2]];u=cr(B2-q,C-q)/(ar+1e-15);v=cr(C-q,A-q)/(ar+1e-15);w=1-u-v;y=u*a[:,1]+v*b_[:,1]+w*d[:,1];h[i]=((u>0)&(v>0)&(w>0)&(y<P[i,1]-.0012)&~(t==i).any(1)).any()
    return h
J_c=lambda s:JJ[s]['chin'][2]
HID=hidden();TRO=TR[~HID[TR].any(1)];print('inside the mouth:',HID.sum())
def marks(s):
    V=B['V'+s].astype(float);A=[];O=[]
    def add(i,p):A.append(i);O.append(p)
    lips=V[np.intersect1d(reg(7),reg(17))];seam=lips[np.abs(lips[:,0])<.006].mean(0)
    nose=V[reg(17)];nose=nose[(np.abs(nose[:,0])<.02)&(nose[:,2]>seam[2]+.018)];tip=nose[nose[:,1].argmin()];add(peak('nose/nose-point-up'),tip)
    for S,g,e in (('L',1,2),('R',-1,3)):
        l=S.lower();x=lips[(lips[:,0]*g).argmax()];add(peak('mouth/mouth-angles-up',S),x)
        E=V[reg(e)];c=B[f'eye{s}{S}'];r=np.linalg.norm(E-c,axis=1);rim=E[r<np.sort(r)[max(20,len(r)//6)]]
        add(peak(f'eyes/{l}-eye-corner1-up'),rim[(rim[:,0]*g).argmin()]);add(peak(f'eyes/{l}-eye-corner2-up'),rim[(rim[:,0]*g).argmax()])
        m=rim[np.abs(rim[:,0]-c[0])<.005];add(peak(f'eyes/{l}-eye-height2-incr'),m[m[:,2].argmax()])
        ear=V[reg(4 if g>0 else 5)];me=np.where(np.linalg.norm(T(f'ears/{l}-ear-trans-up')[:NB],axis=1)>.7*np.linalg.norm(T(f'ears/{l}-ear-trans-up')[:NB],axis=1).max())[0]
        add(me[base[me,2].argmax()],ear[ear[:,2].argmax()]);add(me[base[me,2].argmin()],ear[ear[:,2].argmin()]);add(me[base[me,1].argmax()],ear[ear[:,1].argmax()])
    def fwd(z0,z1,k):c=V[reg(*k)];c=c[(np.abs(c[:,0])<.005)&(c[:,2]>seam[2]+z0)&(c[:,2]<seam[2]+z1)];return c[c[:,1].argmin()]
    add(peak('mouth/mouth-upperlip-volume-incr',mid=.004),fwd(.0005,.009,(17,)));add(peak('mouth/mouth-lowerlip-volume-incr',mid=.004),fwd(-.014,-.002,(22,)))
    c=V[reg(22)];c=c[(np.abs(c[:,0])<.005)&(c[:,2]<seam[2]-.022)&(c[:,2]>J_c(s)+.008)];add(peak('chin/chin-prominent-incr',mid=.006),c[c[:,1].argmin()])
    return np.array(A),np.array(O),V
def tps(P,A,O):    # a smooth warp that takes the landmarks A to O
    d=O-A;r=np.linalg.norm(A[:,None]-A[None],axis=-1);s=.03;K=np.exp(-(r/s)**2)+np.eye(len(A))*.05;c=np.linalg.solve(K,d);R=np.exp(-(np.linalg.norm(P[:,None]-A[None],axis=-1)/s)**2);return P+R@c
E2=np.array(sorted({tuple(sorted((int(q[k]),int(q[k-1])))) for q in [[v for v in q if v>=0] for q in F] for k in range(len(q))}));dg2=np.bincount(E2.ravel(),minlength=len(B['VM']))[:,None].astype(float)
out={};_t=[(q[0],q[i],q[i+1],f) for q,f in zip(F,fs) for i in range(1,3 if q[3]>=0 else 2)];TM=np.array(_t)[:,:3];TME=TM[~np.isin(np.array(_t)[:,3],(7,8))]
SX={'M':'male','F':'female'}
def macro(s,age='young',mus='average',wei='average',race='caucasian'):return T(f'macrodetails/{race}-{SX[s]}-{age}')+T(f'macrodetails/universal-{SX[s]}-{age}-{mus}muscle-{wei}weight')
L=lambda *a:a
FACE={'skull_long':L('head/head-back-scale-depth-incr'),'skull_wide':L('head/head-scale-horiz-incr'),'f_oval':L('head/head-oval'),'f_round':L('head/head-round'),'f_square':L('head/head-square'),'f_rect':L('head/head-rectangular'),'f_tri':L('head/head-invertedtriangular'),'f_fat':L('head/head-fat-incr'),
 'nose_wide':L('nose/nose-scale-horiz-incr'),'nose_long':L('nose/nose-scale-vert-incr'),'nose_deep':L('nose/nose-scale-depth-incr'),'nose_hump':L('nose/nose-hump-incr'),'nose_up':L('nose/nose-point-up'),'nose_tip':L('nose/nose-point-width-incr'),'nose_flare':L('nose/nose-flaring-incr'),
 'mouth_wide':L('mouth/mouth-scale-horiz-incr'),'lip_up':L('mouth/mouth-upperlip-volume-incr','mouth/mouth-upperlip-height-incr'),'lip_low':L('mouth/mouth-lowerlip-volume-incr','mouth/mouth-lowerlip-height-incr'),'mouth_down':L('mouth/mouth-angles-down'),'laugh':L('mouth/mouth-laugh-lines-in'),
 'eye_big':L('eyes/*eye-scale-incr'),'eye_tilt':L('eyes/*eye-corner2-up'),'eye_fold':L('eyes/*eye-eyefold-down'),'eye_bag':L('eyes/*eye-bag-incr'),'eye_apart':L('eyes/*eye-trans-out'),'eye_narrow':L('eyes/*eye-height2-decr'),
 'cheekbone':L('cheek/*cheek-bones-incr'),'cheek_full':L('cheek/*cheek-volume-incr'),'cheek_in':L('cheek/*cheek-inner-decr'),'chin_wide':L('chin/chin-width-incr'),'chin_long':L('chin/chin-height-incr'),'chin_out':L('chin/chin-prominent-incr'),'jaw_strong':L('chin/chin-bones-incr'),'chin_cleft':L('chin/chin-cleft-incr'),
 'brow_low':L('eyebrows/eyebrows-trans-down'),'brow_ridge':L('eyebrows/eyebrows-trans-forward'),'brow_angle':L('eyebrows/eyebrows-angle-down'),'forehead_high':L('forehead/forehead-scale-vert-incr'),'temple':L('forehead/forehead-temple-decr'),'ear_big':L('ears/*ear-scale-incr'),'ear_wing':L('ears/*ear-wing-incr'),'neck_double':L('neck/neck-double-incr'),'face_old':L('head/head-age-incr')}
BODYK={'waist_w':L('torso/measure-waist-circ-incr'),'hip_w':L('hip/hip-scale-horiz-incr'),'bust':L('torso/measure-bust-circ-incr'),'vshape':L('torso/torso-vshape-incr'),'seat':L('buttocks/buttocks-volume-incr'),'chest_d':L('torso/torso-scale-depth-incr')}
for s in 'MF':
    J={k:np.array(v) for k,v in JJ[s].items()};h1={b[0]:(J[b[2]],J[b[3]]) for b in BO}
    N0=base+macro(s);h0=jo(N0);k=(h1['head'][0][2])/(h0['head'][0][2]-N0[:NB,2].min());P=warp(N0[:NB],h0,h1,k)
    A,O,V=marks(s);
    # (the head first set by the eyes, chin and crown)
    hd=Wt[:,ix['head']]>.5;e=P[A]
    for _ in range(3):P=np.where(hd[:,None],tps(P,P[A],O),P)
    VN=nrm(V,TM);print(s,'scale',round(k,3),'landmarks off by mm',np.round(np.linalg.norm(P[A]-O,axis=1)*1000,1))
    for it in range(34):
        n=nrm(P,TR);_,_,q,d=closest(P,n,V,TME,VN,16);D_=(q-P)*(d<.05)[:,None];D_[HID]=0;g=max(1,int(22*(1-it/28)**2));P=P+smooth(D_,g)
        if it<14:P=np.where(hd[:,None],tps(P,P[A],O),P)
    n=nrm(P,TR);ti,bw,q,d=closest(V,VN,P,TRO,n,24);OUT=np.union1d(reg(7),reg(8));d[OUT]=1;print('  our points from its surface, mm: median %.2f p95 %.2f max %.1f'%tuple(np.percentile(d,[50,95,100])*1000))
    # (points that landed on the wrong fold, as inside the mouth or under the arm: an edge of theirs is stretched or torn. They
    #  take their neighbours' movement instead)
    sp=(N0[:NB][TRO[ti]]*bw[...,None]).sum(1)*k;r=np.linalg.norm(sp[E2[:,0]]-sp[E2[:,1]],axis=1)/np.maximum(np.linalg.norm(V[E2[:,0]]-V[E2[:,1]],axis=1),8e-4)
    bd=(r>1.75)|(r<.22);nb=np.bincount(E2[bd].ravel(),minlength=len(V));bad=(nb/dg2[:,0]>.24)|(d>.009)
    for _ in range(2):    # (and the ring about them)
        q_=np.zeros(len(V),bool);q_[E2[bad[E2[:,1]],0]]=True;q_[E2[bad[E2[:,0]],1]]=True;bad=bad|(q_&(nb>0))
    print('   on a wrong fold:',int(bad.sum()))
    AD=sps.coo_matrix((np.ones(2*len(E2)),(np.r_[E2[:,0],E2[:,1]],np.r_[E2[:,1],E2[:,0]])),shape=(len(V),)*2).tocsr()/1.;LP=sps.diags(dg2[:,0]+1e-4)-AD;LU=spl.splu(LP[bad][:,bad].tocsc());AG=AD[bad][:,~bad];DI=sps.diags(.5/dg2[:,0])@AD
    def fill(D_):    # (harmonic over the gaps, then lightly smoothed)
        D_=D_.copy();D_[bad]=LU.solve(AG@D_[~bad])
        for _ in range(2):D_=D_*.5+DI@D_
        return D_
    # a target's effect, its own skeleton's change taken out, turned into our pose
    Rb={b:frame(h1[b][1]-h1[b][0],sec(b,h1))@frame(h0[b][1]-h0[b][0],sec(b,h0)).T for b in ix};RM=np.stack([Rb[b[0]] for b in BO]);RV=np.einsum('vb,bij->vij',Wt,RM)
    def key(d,flesh=True):
        N1=N0+d
        if flesh:Q=warp(N1[:NB],jo(N1),h0,1.)
        else:Q=N1[:NB]
        dv=np.einsum('vij,vj->vi',RV,(Q-N0[:NB]))*k;return fill((dv[TRO[ti]]*bw[...,None]).sum(1)).astype(np.float32)
    o={}
    o['thin']=key(macro(s,wei='min')-macro(s));o['full']=key(macro(s,wei='max')-macro(s));o['muscle']=key(macro(s,mus='max')-macro(s));o['soft']=key(macro(s,mus='min')-macro(s));o['old']=key(macro(s,age='old')-macro(s))
    o['african']=key(macro(s,race='african')-macro(s));o['asian']=key(macro(s,race='asian')-macro(s));o['belly']=key(T('stomach/stomach-pregnant-incr')*.45+T('stomach/stomach-tone-decr'))
    for n,t in BODYK.items():o[n]=key(sum(T(x) for a in t for x in side(a)))
    for n,t in FACE.items():o[n]=key(sum(T(x) for a in t for x in side(a)),False)
    C=N0+macro(s,age='child')-macro(s);hc=jo(C);o['child']=key(C-N0);out['childJ'+s]=np.array([[hc[b[0]][0]-[0,0,C[:NB,2].min()],hc[b[0]][1]-[0,0,C[:NB,2].min()]] for b in BO]);out['stdJ'+s]=np.array([[h0[b[0]][0]-[0,0,N0[:NB,2].min()],h0[b[0]][1]-[0,0,N0[:NB,2].min()]] for b in BO])
    for n,a in o.items():out[f'{s}_{n}']=a
    print('  ',{n:round(float(np.linalg.norm(a,axis=1).max()*1000),1) for n,a in o.items()})
np.savez_compressed(W+'shapes.npz',**out)
