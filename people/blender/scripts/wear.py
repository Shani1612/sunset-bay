# plain grey underwear for every studio picture of a base body: shorts and a top, as a smooth shell over the body's own points.
# The body under it is taken out of the picture, so a base body can never be photographed without it (view.py always calls this).
import numpy as np
def shells(V,F,fs,rest,only=('bottom','top')):
    """V: points as shown; F: faces (lists); fs: regions; rest: the man's sculpt (the cut is by height on it)
    -> ([(points, faces)], the body's faces that stay)"""
    fs=np.asarray(fs);c=np.array([rest[q].mean(0) for q in F]);z=c[:,2];crotch=.767;n=len(V)
    E=np.array(sorted({tuple(sorted((q[k],q[k-1]))) for q in F for k in range(len(q))}));dg=np.maximum(np.bincount(E.ravel(),minlength=n),1)[:,None]
    def sm(X,k):
        for _ in range(k):
            S=np.zeros_like(X);np.add.at(S,E[:,0],X[E[:,1]]);np.add.at(S,E[:,1],X[E[:,0]]);X=X*.5+.5*S/dg
        return X
    def nr(P):
        o=np.zeros_like(P)
        for q in F:
            m=np.cross(P[q[2]]-P[q[0]],P[q[3 if len(q)>3 else 1]]-P[q[1]])*(1 if len(q)>3 else -1);o[q]+=m
        return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12)
    P=sm(V.copy(),45);N=nr(P);d=((V-P)*N).sum(1)
    for _ in range(3):      # (the cloth lies over the highest point near by)
        m=d.copy();np.maximum.at(m,E[:,0],d[E[:,1]]);np.maximum.at(m,E[:,1],d[E[:,0]]);d=m
    d=sm(d[:,None],6);C=P+N*(np.maximum(d,0)+.0035)
    shorts=(np.isin(fs,(18,19))&(z<1.02))|(np.isin(fs,(23,24))&(z>crotch-.085))
    top=(np.isin(fs,(1,19))&(z>1.06)&(z<1.43-np.clip(.05-np.abs(c[:,0]),0,.05)*.9)&(np.abs(c[:,0])<.155))
    out=[];hide=np.zeros(len(F),bool)
    for k,nm in ((shorts,'bottom'),(top,'top')):
        g=[F[i] for i in np.where(k)[0]];out.append((C,g));inn=k.copy()      # (one ring of skin is kept under the hem)
        cnt=np.zeros(n,int);tot=np.zeros(n,int)
        for i,q in enumerate(F):tot[q]+=1;cnt[q]+=bool(k[i])
        edge=(cnt>0)&(cnt<tot)
        for i in np.where(k)[0]:
            if edge[F[i]].any():inn[i]=False
        if nm in only:hide|=inn      # (a real garment hides its own skin: clothes.py hides, and its check that it covers)
    return out,[q for q,h in zip(F,hide) if not h]
