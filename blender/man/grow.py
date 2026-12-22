# eyes, lashes, teeth, and the hair as cards: parts -> parts/<name>.npz (v,n,f,uv, i,w, S_<shape>), textures -> tex/{eye,hair,lash,teeth}.png
import sys,cv2;from sdf import *
import face as F,skin as SK,body
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline as CS
rng=np.random.default_rng(5);os.makedirs(W+'/parts',exist_ok=True);NM=body.NAMES;HD=NM.index('head');FS=F.FS
def save(n,v,f,uv,nr=None,S={}):
    """v in face space (cm); all on the head's bone"""
    v=np.asarray(v,float);f=np.asarray(f,int);nr=F.normals(v,f) if nr is None else np.asarray(nr,float);np.savez(W+f'/parts/{n}.npz',v=F.world(v),n=nr/np.maximum(np.linalg.norm(nr,axis=1,keepdims=True),1e-9),f=f,uv=np.asarray(uv,float),i=np.tile([HD,0,0,0],(len(v),1)),w=np.tile([1.,0,0,0],(len(v),1)),**{'S_'+k:np.asarray(x)*FS for k,x in S.items()});print(n,len(v),len(f))
def dome(R,a0,a1,nr_,ns,fn=lambda t:0.):
    v=[];uv=[];f=[]
    for i in range(nr_+1):
        t=a0+(a1-a0)*i/nr_
        for j in range(ns):p=2*np.pi*j/ns;r=R+fn(t);v.append([r*np.sin(t)*np.cos(p),r*np.sin(t)*np.sin(p),r*np.cos(t)]);k=t/np.radians(115)*.5;uv.append([.5+k*np.cos(p),.5+k*np.sin(p)])
    for i in range(nr_):
        for j in range(ns):a,b,c,d=i*ns+j,i*ns+(j+1)%ns,(i+1)*ns+j,(i+1)*ns+(j+1)%ns;f+=[[a,c,d],[a,d,b]]
    return np.array(v),np.array(f),np.array(uv)
def eyes():
    ER=F.ER-.02;ti=np.arcsin(.60/ER);v,f,uv=dome(ER,0,np.radians(112),18,28,lambda t:-.13*(1-(t/ti)**2)**.6 if t<ti else 0);n=v/np.linalg.norm(v,axis=1,keepdims=True)
    for k,s in(('L',1),('R',-1)):
        a=np.radians(-1.2)*s;R=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]);save('eye'+k,v@R.T+F.EYE*[s,1,1],f,uv,n@R.T)
        c,cf,cu=dome(ER,0,ti*1.18,10,24,lambda t:.012+.075*(1-(t/(ti*1.18))**2)**1.0);cn=F.normals(c,cf);save('cornea'+k,c@R.T+F.EYE*[s,1,1],cf,cu,cn@R.T)
    # the eye's picture: iris fibres, the dark ring, the white's veins and its shade under the upper lid
    S=512;yy,xx=np.mgrid[0:S,0:S];x,y=(xx+.5)/S-.5,.5-(yy+.5)/S;r=np.hypot(x,y)*2*115/np.degrees(ti);th=np.arctan2(y,x);P=lambda a,b,sd,q=1.:SK.noise(np.stack([np.cos(th)*a,np.sin(th)*a,r*b],-1).astype(np.float32),q,sd)
    fib=.55*P(9,.7,1)+.45*P(19,1.1,2)+.25*P(3,2.5,3);col=np.array([.30,.175,.085]);c=col*(1+.50*fib[...,None]);ring=np.exp(-((r-.42)/.13)**2)*(.6+.4*P(6,1,4));c+=ring[...,None]*[.20,.115,.03];c*=(1-.75*SK.sst(r,.78,1.0))[...,None];c*=(1-.35*SK.sst(-r,-.42,-.28))[...,None]
    pu=.285+.006*P(5,0,6);c=c*SK.sst(r,pu-.03,pu+.03)[...,None]+.006
    w=np.array([.83,.785,.745])*(1+.025*P(2,1.2,7))[...,None];e=SK.sst(r,1.5,3.0);w=w*(1-e[...,None]*[.06,.24,.26]);vein=np.clip(1-np.abs(P(2.6,.55,8)+.35*P(6,1.3,9))/.05,0,1)*SK.sst(r,1.25,2.4)*.40;w=w*(1-vein[...,None]*[.10,.55,.55])
    k=SK.sst(r,.955,1.045)[...,None];c=c*(1-k)+w*k;elev=y*2*115;c*=(1-.55*SK.sst(elev,8,27)-.18*SK.sst(-elev,12,32))[...,None];cv2.imwrite(W+'/tex/eye.png',(np.clip(c,0,1)*255).astype(np.uint8)[...,::-1])
def lashes():
    L,Fs,S,info=F.build(1);v=L[0];X,fc=[],[];U=[];SH={'Blink_L':[],'Blink_R':[],'Smile':[]}
    for s,R,nm in((1,F.EL_,'L'),(-1,F.ER_,'R')):
        E=F.EYE*[s,1,1]
        for up in(1,0):
            ids=[R[8]]+list(R[9:16])+[R[0]] if up else [R[8]]+list(R[7:0:-1])+[R[0]];P=v[ids]*.45+v[[dict(zip(R,info['lid1'+nm]))[i] for i in ids]]*.55;n=15;t=np.linspace(.06 if up else .16,1,n)*(len(ids)-1);b0=len(X);sp=CS(np.arange(len(ids)),P)(t)
            for k in SH:D=CS(np.arange(len(ids)),S[k][0][ids])(t) if True else 0;SH[k]+=list(np.repeat(D,3,0)*1.)
            for i,p in enumerate(sp):
                u=i/(n-1);o=unit((p-E)*[1.15,.35,1]);ln=(.62+.42*u) if up else (.30+.16*u);sd=V(s*(u-.35)*.75,0,0)
                X+= [p,p+(o*.62+V(0,.05 if up else -.5,0)+sd*.45)*ln*.55,p+(o*.95+V(0,.62 if up else -.75,0)+sd)*ln];U+=[[u*1.,.5+.0 if up else 0.]]*1+[[u,.75 if up else .25],[u,1. if up else .5]]
            for i in range(n-1):
                a=b0+i*3
                for j in(0,1):q=[a+j,a+3+j,a+4+j,a+1+j];fc+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
    U=np.array(U);X=np.array(X);D={k:np.array(x) for k,x in SH.items()}
    for s,k in((1,'Blink_L'),(-1,'Blink_R')):          # (closed, the upper lashes point down and out)
        m=(np.sign(X[:,0])==s)&(U[:,1]>=.5);D[k][m&(U[:,1]>.9)]+=[0,-.72,.05];D[k][m&(np.abs(U[:,1]-.75)<.1)]+=[0,-.24,.03]
    save('lashes',X,fc,U,np.tile([0,.3,1.],(len(X),1)),D);h,w=128,512;im=np.zeros((h*4,w*4),np.uint8)
    for half,n,(lo,hi) in((0,96,(.55,1.)),(1,54,(.4,.9))):
        for i in range(n):
            x=(i+rng.uniform(-.6,1.6))/n*w*4;y0=(h*2 if half==0 else h*4);l=rng.uniform(lo,hi)*h*2;t=np.linspace(0,1,9);bx=x+rng.normal(0,34)*t**1.6;pts=np.c_[bx,y0-1-l*t]
            for q in range(8):cv2.line(im,tuple(pts[q].astype(int)),tuple(pts[q+1].astype(int)),255,int(round(5*(1-t[q])**.8+1)),cv2.LINE_AA)
    a=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA);cv2.imwrite(W+'/tex/lash.png',np.dstack([np.full((h,w),v_,np.uint8) for v_ in(16,20,26)]+[a]))
def mouth():
    """teeth on their arches, and a tongue"""
    VV=lambda *a:np.array(a,float);V,f,U=[],[],[];n=22
    for up in(1,0):
        for i in range(n+1):
            t=(i/n-.5)*2;x=2.35*np.sin(t*1.32)/np.sin(1.32);z=3.75-(.0 if up else .22)-2.6*abs(t)**2.1;y0=-4.34 if up else -4.62;ys=[y0+1.35,y0+.45,y0-.20,y0-.22] if up else [y0-1.25,y0-.35,y0+.18,y0+.2]
            for j,(y,dz) in enumerate(zip(ys,(-.12,.03,-.02,-.38))):V.append([x,y,z+dz]);U.append([.03+.94*i/n,(.5,.72,.93,1.)[j] if up else (.5,.28,.07,0.)[j]])
        b=0 if up else (n+1)*4
        for i in range(n):
            for j in range(3):a=b+i*4+j;q=[a,a+4,a+5,a+1];f+=[[q[0],q[2],q[1]],[q[0],q[3],q[2]]] if up else [[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
    b=len(V)
    for i in range(7):
        for j in range(9):u,w=i/6,(j/8-.5)*2;V.append([1.55*w*(1-.45*u**3),-5.05-.25*w*w+.18*np.sin(u*3),-.2+3.35*u-.25*w*w]);U.append([.03+.02*j/8,.49+.01*u])
    for i in range(6):
        for j in range(8):a=b+i*9+j;f+=[[a,a+9,a+10],[a,a+10,a+1]]
    V=np.array(V);low=np.arange(len(V))>=(n+1)*4
    def jaw(a):a=np.radians(a);c=VV(0,.6,-2.0);q=V-c;return (np.stack([q[:,0],q[:,1]*np.cos(a)-q[:,2]*np.sin(a),q[:,1]*np.sin(a)+q[:,2]*np.cos(a)],1)+c-V)*low[:,None]
    save('teeth',V,f,U,None,{'A':jaw(9.5),'O':jaw(5),'E':jaw(3.5)})
    im=np.zeros((256,512,3),np.float32)+[.52,.22,.21];yy,xx=np.mgrid[0:256,0:512];u=(xx/512-.03)/.94*2-1;q=np.interp(np.abs(u),[0,.17,.31,.46,.6,.74,.88,1.02],np.arange(8));k=q%1;v_=1-yy/256
    for up in(1,0):
        h=(v_-.5)*2 if up else (.5-v_)*2;gum=.40-.10*np.abs(np.sin(k*np.pi))**.6;m=SK.sst(h,gum-.02,gum+.03)*SK.sst(np.minimum(k,1-k),.015,.07);e=np.minimum(k,1-k);t=np.array([.80,.755,.66])*(.72+.28*SK.sst(e,0,.25))[...,None]*(1-.10*SK.sst(-h,-.6,-.4))[...,None];im=np.where((h>0)[...,None],im*(1-m[...,None])+t*m[...,None],im)
    im*=(1-.55*SK.sst(np.abs(u),.35,1.))[...,None];cv2.imwrite(W+'/tex/teeth.png',(np.clip(im,0,1)*255).astype(np.uint8)[...,::-1])
def hair_tex():
    """strips of strands with thin ends; the brightness is each strand's, the alpha its cover: 4 long tufts above, 8 short below"""
    S=1024;k=3;A=np.zeros((S*k//1,S*k),np.uint8);C=np.zeros_like(A)
    def tuft(x0,x1,y0,y1,n,wd,sp,cl):
        t=np.linspace(0,1,14)
        for i in range(n):
            a=rng.uniform(.06,.94);b=.5+(a-.5)*cl+rng.normal(0,sp);l=rng.uniform(.62,1.) if rng.random()<.8 else rng.uniform(.35,.7);x=x0+(x1-x0)*np.clip(a+(b-a)*t**1.5+.012*np.sin(t*7+rng.uniform(0,6)),.02,.98);y=y0+(y1-y0)*t*l;br=int(np.clip(rng.normal(150,38),55,250))
            for q in range(13):
                w=max(1,int(round(wd*k*(1-t[q]**2.2*.85))));p=(int(x[q]*k),int(y[q]*k)),(int(x[q+1]*k),int(y[q+1]*k));cv2.line(A,*p,255,w,cv2.LINE_AA);cv2.line(C,*p,br,w)
    for i in range(4):tuft(i*256+6,i*256+250,4,640,[118,96,74,46][i],2.3,.05,[.92,.8,.75,.9][i])
    for i in range(8):tuft(i*128+4,i*128+124,664,1020,[34,30,26,22,9,7,6,5][i],2.6 if i<4 else 3.4,.07 if i<4 else .13,[1.0,1.05,1.,1.1,1.1,1.1,1.1,1.1][i])
    a=cv2.resize(A,(S,S),interpolation=cv2.INTER_AREA);w=cv2.resize((A>0).astype(np.float32),(S,S),interpolation=cv2.INTER_AREA);c=cv2.resize(C.astype(np.float32)*(A>0),(S,S),interpolation=cv2.INTER_AREA)/np.maximum(w,1e-3)
    m=w>.02;bl=cv2.GaussianBlur(np.where(m,c,0),(0,0),7)/np.maximum(cv2.GaussianBlur(m.astype(np.float32),(0,0),7),1e-3);c=np.where(m,c,np.where(bl>0,bl,130));y=np.linspace(0,1,S)[:,None];v=np.where(y<.64,y/.64,(y-.648)/.35);tone=(c/255)*(.55+.55*np.clip(v,0,1)**.7)
    cv2.imwrite(W+'/tex/hair.png',np.dstack([np.clip(tone[...,None]*np.array([.215,.148,.104])*2.1*255,0,255)[...,::-1],a]).astype(np.uint8))
class Skull:
    def __init__(s):
        Z=np.load(W+'/high.npz');v,f=F.local(Z['hv']),Z['hf'];s.v=v;s.n=F.normals(v,f)
        ear=(np.abs(v[:,0])>7.5)&(v[:,2]<-2.3)&(v[:,1]<3.6);ok=~ear&(np.linalg.norm(s.n,axis=1)>.5);s.t=cKDTree(v[ok]);s.sv,s.sn=v[ok],s.n[ok];u=np.linalg.norm(s.n,axis=1)>.5;s.v,s.n=v[u],s.n[u]
    def near(s,p):d,k=s.t.query(p,k=6);w=1/(d+1e-3);w/=w.sum(-1,keepdims=True);n=(s.sn[k]*w[...,None]).sum(-2);n/=np.linalg.norm(n,axis=-1,keepdims=True);q=(s.sv[k]*w[...,None]).sum(-2);return q,n,((p-q)*n).sum(-1)
def cards(roots,dirs,length,width,lift,seg,sk,tufts,curl=0.,grav=.0,floor=.12,nmix=.75,side=None):
    """strips that leave the skin at an angle and lie along it"""
    n=len(roots);q,nn,_=sk.near(roots);p=roots.copy();P=[p.copy()];Ns=[nn];d=dirs-nn*(dirs*nn).sum(1)[:,None];d/=np.linalg.norm(d,axis=1,keepdims=True)
    for k in range(seg):
        a=lift*(1-(k/seg))**1.3;q,nk,h=sk.near(p);d=d-nk*(d*nk).sum(1)[:,None];d=d/np.linalg.norm(d,axis=1,keepdims=True);step=d*np.cos(a)[:,None]+nk*np.sin(a)[:,None]+V(0,-grav,0)*(k/seg);step/=np.linalg.norm(step,axis=1,keepdims=True)
        if side is not None:step=step+side*curl*(k/seg);step/=np.linalg.norm(step,axis=1,keepdims=True)
        p=p+step*(length/seg)[:,None];q,nk,h=sk.near(p);fl=floor*(k+1)/seg;p=p+nk*np.maximum(fl-h,0)[:,None];P.append(p.copy());Ns.append(nk)
    P=np.stack(P,1);Ns=np.stack(Ns,1);T=np.gradient(P,axis=1);T/=np.linalg.norm(T,axis=2,keepdims=True);Sd=np.cross(T,Ns);Sd/=np.linalg.norm(Sd,axis=2,keepdims=True);tw=rng.normal(0,.35,n)[:,None,None];Sd=Sd*np.cos(tw)+np.cross(T,Sd)*np.sin(tw);t=np.linspace(0,1,seg+1);wd=width[:,None]*(1-.25*t)[None];A,B=P-Sd*wd[...,None]/2,P+Sd*wd[...,None]/2;crv=Ns*(wd*.10)[...,None]
    v=np.stack([A-crv,B-crv],2).reshape(-1,3);N=np.stack([Ns-Sd*.55,Ns+Sd*.55],2).reshape(-1,3);x0,x1,y0,y1=tufts.T;uv=np.stack([np.stack([np.repeat(x0[:,None],seg+1,1),1-(y0[:,None]+(y1-y0)[:,None]*t)],-1),np.stack([np.repeat(x1[:,None],seg+1,1),1-(y0[:,None]+(y1-y0)[:,None]*t)],-1)],2).reshape(-1,2);b=np.arange(n)[:,None]*(seg+1)*2;f=[]
    for k in range(seg):a=b+k*2;f+=[np.c_[a,a+1,a+3],np.c_[a,a+3,a+2]]
    f=np.concatenate(f);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);fl=(fn*N[f[:,0]]).sum(1)<0;f[fl]=f[fl][:,::-1];return v,f,uv,N
long_=lambda i:np.stack([(i*256+3)/1024,(i*256+253)/1024,np.full(len(i),3/1024),np.full(len(i),640/1024)],1)
short=lambda i:np.stack([(i*128+2)/1024,(i*128+126)/1024,np.full(len(i),663/1024),np.full(len(i),1020/1024)],1)
def pick(sk,dens,n,sp):
    """places on the skin at least sp apart where dens is high"""
    d=dens(sk.v);I=np.nonzero(d>.02)[0];o=I[rng.permutation(len(I))];o=o[rng.random(len(o))<np.clip(d[o],0,1)];t=cKDTree(sk.v[o]);alive=np.ones(len(o),bool);out=[]
    for i in range(len(o)):
        if not alive[i]:continue
        out.append(o[i]);alive[t.query_ball_point(sk.v[o[i]],sp)]=0
        if len(out)>=n:break
    return sk.v[np.array(out)]
def hair():
    sk=Skull();hair_tex();ear=lambda p:(np.abs(p[:,0])>7.6)&(p[:,2]<-2.2)&(p[:,2]>-6.6)&(p[:,1]<3.7)
    Q=[]
    def flow(p):
        """which way it is combed: from the crown; on top forward and to his left, the sides back and down"""
        x,y,z=p.T;top=SK.sst(y,8.6,11.2);c=V(-.8,13.4,-9.5);r=p-c;r/=np.linalg.norm(r,axis=1,keepdims=True)+1e-6;ft=np.c_[.62+0*x,.0*x,.75+0*x];sd=np.c_[0*x,-np.ones_like(x),-.55*SK.sst(z,-5,0)+0*x];bk=np.c_[0*x,-np.ones_like(x),0*x];fr=SK.sst(z,-7,-3)[:,None];lo=sd*fr+bk*(1-fr);return (r*.6+ft*.8*fr+r*.6*(1-fr))*top[:,None]+lo*(1-top[:,None])
    ln=lambda p:np.interp(p[:,1]+.25*np.clip(p[:,2]+4,-6,6),[-5,-1,3,6,8.5,10.5,13],[.55,.75,1.0,1.7,3.2,4.6,5.4])
    dn=lambda p:SK.sst(SK.scalp(p),.05,.5)*~ear(p)
    for (n,sp,wl,lift,lm,tf) in((1500,.46,.95,.36,.92,'a'),(620,.72,1.15,.52,1.02,'b'),(260,1.05,.9,.62,1.06,'c')):
        r=pick(sk,dn,n,sp);d=flow(r)+rng.normal(0,.20,(len(r),3));L=ln(r)*rng.uniform(.8,1.15,len(r))*lm;sh=L<2.0;W_=np.where(sh,.62,wl)*rng.uniform(.8,1.2,len(r));lf=np.where(sh,lift*.55,lift*1.05)+rng.normal(0,.06,len(r));a=rng.integers(0,{'a':2,'b':3,'c':4}[tf],len(r))+{'a':0,'b':1,'c':0}[tf];a=np.minimum(a,3);tuf=np.where(sh[:,None],short(rng.integers(0,4,len(r))),long_(a if tf!='c' else np.full(len(r),3)))
        sg=np.cross(d,sk.near(r)[1]);sg/=np.linalg.norm(sg,axis=1,keepdims=True)
        for q,s_ in((~sh,4),(sh,2)):
            if q.any():Q.append(cards(r[q],d[q],L[q],W_[q],lf[q],s_,sk,tuf[q],curl=rng.normal(0,.22,(q.sum(),1)),floor={'a':.16,'b':.38,'c':.6}[tf],side=sg[q]))
    # the hairline: small tufts that thin out over the forehead and by the ears
    r=pick(sk,lambda p:SK.g(SK.scalp(p)-.05,.28)*~ear(p),420,.30);d=flow(r)+rng.normal(0,.25,(len(r),3));L=np.minimum(ln(r),2.6)*rng.uniform(.45,.9,len(r));Q.append(cards(r,d,L,rng.uniform(.35,.6,len(r)),np.full(len(r),.45),2,sk,short(rng.integers(2,8,len(r))),floor=.12))
    out('hair',Q)
    # the beard: 5-8 mm, denser on the chin; the brows' own hairs over the painted ones
    poly=F.build(1)[0][0][F.LO][:,:2];de=lambda p:SK.beard(p)*(SK.lips(np.where((p[:,2]>2)[:,None],p,50),poly)<-.10)*(p[:,1]>-12)*~ear(p);r=pick(sk,lambda p:de(p)*.9,3000,.20);n=len(r);d=np.c_[np.sign(r[:,0])*.35*np.clip(np.abs(r[:,0])/3,0,1),-np.ones(n),.25+0*r[:,0]]+rng.normal(0,.28,(n,3));d[(r[:,1]>-3.9)&(np.abs(r[:,0])<2.6)]+=(np.sign(r[:,0:1])*[.55,0,0]*1.)[(r[:,1]>-3.9)&(np.abs(r[:,0])<2.6)]
    ch=.55+.45*SK.g(np.hypot(r[:,0],(r[:,1]+7.8)*.8),3.4);Q=[cards(r,d,rng.uniform(.55,.8,n)*ch*1.1,rng.uniform(.40,.62,n),np.full(n,.55),1,sk,short(rng.integers(4,8,n)),floor=.07)];out('beard',Q)
    def brow(q):x_,y_=np.abs(q[:,0]),q[:,1];yc=np.interp(x_,[1.35,2.2,3.2,4.2,5.05],[4.33,4.62,4.86,4.80,4.32]);w=np.interp(x_,[1.2,1.7,2.6,3.6,4.6,5.1],[.16,.30,.30,.25,.15,.05]);return SK.g((y_-yc+.05)/w,1.)*SK.sst(x_,1.2,1.6)*(1-SK.sst(x_,4.7,5.1))*(q[:,2]>.5)
    r=pick(sk,brow,420,.12);n=len(r);xx=np.clip((np.abs(r[:,0])-1.2)/3.8,0,1);d=np.c_[np.sign(r[:,0])*(.3+1.1*xx),1.-1.6*xx,0*xx]+rng.normal(0,.15,(n,3));Q=[cards(r,d,rng.uniform(.55,.85,n)*(1-.3*xx),rng.uniform(.26,.40,n),np.full(n,.34),1,sk,short(rng.integers(4,8,n)),floor=.05)];out('brows',Q)
def out(n,Q):
    b=0;V_,f,u,N=[],[],[],[]
    for v,g_,uv,nn in Q:V_.append(v);f.append(g_+b);u.append(uv);N.append(nn);b+=len(v)
    v=np.concatenate(V_);S={}
    if n in('beard','brows'):       # (they move with the skin under them)
        L,Fs,Sh,_=F.build(1);d,k=cKDTree(L[1]).query(v,k=4);w=1/(d+1e-3);w/=w.sum(1,keepdims=True);far=np.clip(1-(d[:,0]-1.)/1.5,0,1)[:,None]
        for q in(('Smile','A','O','E','M') if n=='beard' else('Brows',)):S[q]=(Sh[q][1][k]*w[...,None]).sum(1)*far
    save(n,v,np.concatenate(f),np.concatenate(u),np.concatenate(N),S)
if __name__=='__main__':
    q=sys.argv[1:] or ['eyes','lashes','mouth','hair']
    for k in q:globals()[k]()
