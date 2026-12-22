# an unrigged scan's skeleton and weights: its joints (joints.py), and the weights of a rigged person put in the same pose, by the nearest surface that faces the same way
# Usage: python skin.py NAME=SEX,TEMPLATE ...   -> SCAN_WORK/rig/<name>.npz
import sys
from lib import *
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,diags
Yr=lambda a:Ro.from_rotvec([0,a,0]).as_matrix()
unit=lambda v:v/(np.linalg.norm(v)+1e-12)
def frame(x,up):x=unit(x);z=unit(np.cross(x,up));return np.stack([x,np.cross(z,x),z],1)
def slerp(A,B,t):d=Ro.from_matrix(B@A.T).as_rotvec();return Ro.from_rotvec(d*t).as_matrix()@A
def upaxis(x,up):   # (the side axis first for the hips' turn, the lean from the spine)
    up=unit(up);x=unit(x-up*(x@up));return np.stack([x,up,np.cross(x,up)],1)
PITCH={('mei','L'):51,('mei','R'):0,('hoodie','L'):0,('stephanie','L'):0,('stephanie','R'):0}   # (seen on the scan, where the measure is misled)
def main(n,X,tpl,*k):
    opt=set(k)
    src=rigs()[X];N=src.N;j=json.load(open(W+f'/prep/{n}_j.json'));J={k:np.array(v) for k,v in j['J'].items()};F=j['F'];Z=np.load(W+f'/rig/{tpl}.npz');TP=dict(zip(N,Z['P'].astype(float)));L=np.load(W+f'/prep/{n}_lp.npz');V=L['v'].astype(float);I=L['i']
    mid=lambda D,a:(D[a+'_L']+D[a+'_R'])/2;hm,sm=mid(J,'thigh'),mid(J,'upperarm');th,ts=mid(TP,'thigh'),mid(TP,'upperarm')
    Ft=lambda D,a,up:upaxis(D[a+'_L']-D[a+'_R'],up);Cp=Ft(J,'thigh',sm-hm)@Ft(TP,'thigh',ts-th).T;Cc=Ft(J,'upperarm',sm-hm)@Ft(TP,'upperarm',ts-th).T
    # the head: ears and nose
    e=mid(J,'ear');xh=unit(J['ear_L']-J['ear_R']);fw=J['nose']-e;fw=unit(fw-xh*(fw@xh));Ch=np.stack([xh,np.cross(fw,xh),fw],1)@Ro.from_rotvec([-.21,0,0]).as_matrix();
    C={'root':np.eye(3),'pelvis':Cp,'spine01':slerp(Cp,Cc,.33),'spine02':slerp(Cp,Cc,.67),'spine03':Cc,'neck':slerp(Cc,Ch,.4),'head':Ch}
    r=np.linalg.norm(sm-hm)/np.linalg.norm(ts-th);P={'root':np.zeros(3)};up=unit(sm-hm)
    for k in('pelvis','spine01','spine02','spine03','neck'):
        f=(TP[k]-th)@unit(ts-th)/np.linalg.norm(ts-th);P[k]=hm+(sm-hm)*f+C[k]@((TP[k]-th)-(ts-th)*f)*r
    P['head']=P['neck']+C['neck']@(TP['head']-TP['neck'])*r
    for g in 'LR':
        P['clavicle_'+g]=sm+Cc@(TP['clavicle_'+g]-ts)*r
        for k in('upperarm_','lowerarm_','hand_','thigh_','calf_','foot_'):P[k+g]=J[k+g]
        # the feet: which way, and tipped or flat (the sole's back and front)
        d=J['toes_'+g]-J['heel_'+g];d[1]=0;d=unit(d);a=J['foot_'+g];q=V-a;al=q@d;la=np.abs(q@np.array([d[2],0,-d[0]]));z=(la<.055)&(q[:,1]<.02)&(al>-.11)&(al<.24);lo=lambda m:np.percentile(V[z&m][:,1],3) if (z&m).sum()>9 else 0;yb,yf=lo(al<-.02),lo((al>.06)&(al<.15));pit=np.arctan2(yb-yf,.14);pit=pit if abs(pit)>.09 else 0
        if (n,g) in PITCH:pit=np.radians(PITCH[(n,g)])
        yaw=lambda v:np.arctan2(v[0],v[2]);t0=TP['toes_'+g]-TP['foot_'+g];dy=yaw(d)-yaw(t0);t0s=t0*[r,0,r]+[0,-(a[1]-min(yb,yf)-.02) if not pit else t0[1]*r,0];Cf=Ro.from_rotvec(np.cross([0,1,0],d)*pit).as_matrix()@Yr(dy);P['toes_'+g]=a+Cf@t0s
        P['_'+g]=(yaw(d),pit)
        s=1.;f=F.get(g);ok=f and f.get('n',0)>=4
        fa=np.linalg.norm(J['hand_'+g]-J['lowerarm_'+g]);tf=np.linalg.norm(TP['hand_'+g]-TP['lowerarm_'+g])
        if ok:
            pl=np.linalg.norm(np.array(f['middle01'])-f['wrist'])/np.linalg.norm(TP['middle01_'+g]-TP['hand_'+g]);ok=.75<pl/r<1.45
        Bt=between(TP['hand_'+g]-TP['lowerarm_'+g],J['hand_'+g]-J['lowerarm_'+g])
        for fn in('thumb','index','middle','ring','pinky'):
            for k in '123':b=f'{fn}0{k}';P[b+'_'+g]=(np.array(f[b])-f['wrist']+J['hand_'+g]) if ok else J['hand_'+g]+Bt@(TP[b+'_'+g]-TP['hand_'+g])*r
        P['ok'+g]=bool(ok)
    def full(Pt):   # the turn from a flat, upright pose Pt to the scan's
        c=solve(N,src.PA,Pt,P)
        # (again down the limbs, from the scan's own trunk)
        D={}
        for k in N:
            p=src.PA[k];cp=D[p] if p else np.eye(3)
            if k in C:D[k]=C[k]
            elif k[:5]=='hand_':D[k]=c[k]
            elif k[:4] in('foot','toes'):
                g=k[-1];t=Pt['toes_'+g]-Pt['foot_'+g];y,pt=P['_'+g];dv=np.array([np.sin(y),0,np.cos(y)]);D[k]=Ro.from_rotvec(np.cross([0,1,0],dv)*pt).as_matrix()@Yr(y-np.arctan2(t[0],t[2]))
            elif k in CH:D[k]=between(cp@(Pt[CH[k]]-Pt[k]),P[CH[k]]-P[k])@cp
            else:D[k]=cp
        return D
    D=full(TP);S={}
    for k in N:
        if k in CH and k[:4] not in('clav','foot'):S[k]=np.clip(np.linalg.norm(P[CH[k]]-P[k])/np.linalg.norm(TP[CH[k]]-TP[k]),.7,1.4)
        else:S[k]=r
    B=np.array([np.c_[S[k]*D[k],P[k]-S[k]*D[k]@TP[k]] for k in N]);tv=Z['v'].astype(float);tw=Z['w'].astype(float);M=np.einsum('nb,bij->nij',tw,B);pv=np.einsum('nij,nj->ni',M,np.c_[tv,np.ones(len(tv))]);pn=np.einsum('nij,nj->ni',M[:,:,:3],Z['n']);pn/=np.linalg.norm(pn,axis=1,keepdims=True)+1e-9
    from pack import smooth
    nn=smooth(V,I);lam=.09
    # twice: the second time the template is pulled out to the scan's surface
    for it in range(3):
        t=cKDTree(np.c_[V,nn*lam]);dd,ii=t.query(np.c_[pv,pn*lam],k=1);off=((V[ii]-pv)*pn).sum(1);off=np.where(dd<.12,np.clip(off,-.06,.09),0)
        q,inv=np.unique(np.round(Z['v'],4),axis=0,return_inverse=True);inv=inv.ravel();ti=inv[Z['i']];A=coo_matrix((np.ones(len(ti)*3),(ti.ravel(),np.roll(ti,1,1).ravel())),(len(q),)*2);A=((A+A.T)>0).astype(float);A=diags(1/np.maximum(1,np.asarray(A.sum(1)).ravel()))@A;o=np.bincount(inv,off)/np.bincount(inv)
        for _ in range(12):o=.5*o+.5*(A@o)
        pv=pv+pn*o[inv][:,None]*.8
    t=cKDTree(np.c_[pv,pn*lam]);dd,ii=t.query(np.c_[V,nn*lam],k=6);z=1/(dd+.004)**2;z/=z.sum(1,keepdims=True);w=(tw[ii]*z[...,None]).sum(1)
    # (trouser legs that the scanner joined: the web between them is cut)
    if "skirt" not in opt:
        sd=w[:,[N.index(k) for k in('thigh_L','calf_L','foot_L','toes_L')]].sum(1)-w[:,[N.index(k) for k in('thigh_R','calf_R','foot_R','toes_R')]].sum(1)
        a=sd[I];web=(a.max(1)>.02)&(a.min(1)<-.02)&(V[I][:,:,1].max(1)<hm[1]-.12);I=I[~web];print('   web cut',int(web.sum()))
    q,inv=np.unique(np.round(V,5),axis=0,return_inverse=True);inv=inv.ravel();ti=inv[I];A=coo_matrix((np.ones(len(ti)*3),(ti.ravel(),np.roll(ti,1,1).ravel())),(len(q),)*2);A=((A+A.T)>0).astype(float);A=diags(1/np.maximum(1,np.asarray(A.sum(1)).ravel()))@A;u=np.zeros((len(q),len(N)));u[inv]=w
    for _ in range(8):u=.4*u+.6*(A@u)
    w=u[inv];w/=w.sum(1,keepdims=True);G0=full(src.P);d_=W+f'/prep/{n}_d.png'
    tex=d_ if os.path.exists(d_) else str(np.load(W+f'/prep/{n}.npz')['tex'][0]);np.savez(W+f'/rig/{n}.npz',v=V,n=nn,uv=L['uv'],i=I,w=w.astype(np.float32),names=N,P=np.array([P[k] for k in N]),C=np.array([G0[k] for k in N]),tex=tex,nor=W+f'/prep/{n}_n.png',sex=X)
    print(n,'scale',round(r,3),'fit mm',int(np.median(dd[:,0])*1000),int(np.percentile(dd[:,0],95)*1000),'hands',P['okL'],P['okR'],'feet pitch',[round(np.degrees(P['_'+g][1])) for g in 'LR'],'yaw',[round(np.degrees(P['_'+g][0])) for g in 'LR'])
if __name__=='__main__':
    for a in sys.argv[1:]:n,o=a.split('=');main(n,*o.split(','))
