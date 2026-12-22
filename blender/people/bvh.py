# a BVH recording read into numpy: names, parents, offsets, world rotations (frames, joints, 3, 3) and positions
import numpy as np
def rot(ax,d):
    a=np.radians(d);c,s=np.cos(a),np.sin(a);o=np.zeros_like(a);i=np.ones_like(a)
    M={'X':[[i,o,o],[o,c,-s],[o,s,c]],'Y':[[c,o,s],[o,i,o],[-s,o,c]],'Z':[[c,-s,o],[s,c,o],[o,o,i]]}[ax]
    return np.moveaxis(np.array(M),-1,0)
def load(p):
    T=open(p).read().split();i=0;N=[];par=[];off=[];ch=[];st=[];end=False
    while T[i]!='MOTION':
        t=T[i]
        if t in('ROOT','JOINT'):N.append(T[i+1]);par.append(st[-1] if st else -1);ch.append([]);off.append(None);cur=len(N)-1;i+=2;continue
        if t=='End':cur=-2;i+=2;continue
        if t=='{':st.append(cur)
        elif t=='}':st.pop()
        elif t=='OFFSET':
            if cur>=0:off[cur]=[float(x) for x in T[i+1:i+4]]
            i+=4;continue
        elif t=='CHANNELS':n=int(T[i+1]);ch[cur]=T[i+2:i+2+n];i+=2+n;continue
        i+=1
    nf=int(T[i+2]);dt=float(T[i+5]);D=np.array(T[i+6:],float).reshape(nf,-1)
    k=0;R=np.zeros((nf,len(N),3,3));P=np.zeros((nf,len(N),3))
    for j in range(len(N)):
        L=np.tile(np.eye(3),(nf,1,1));t=np.tile(np.array(off[j]),(nf,1))
        for c in ch[j]:
            if c.endswith('rotation'):L=L@rot(c[0],D[:,k])
            else:t=t.copy();t[:,'XYZ'.index(c[0])]=D[:,k]
            k+=1
        if par[j]<0:R[:,j]=L;P[:,j]=t
        else:q=par[j];R[:,j]=R[:,q]@L;P[:,j]=P[:,q]+np.einsum('nij,nj->ni',R[:,q],t)
    return dict(N=N,par=par,R=R,P=P,dt=dt,off=np.array(off))
