# things made on the sculpt's head (hair, beards, hats, glasses) carried to any body: a similarity of the whole head, then what is left of the face's own shape
import numpy as np
from scipy.spatial import cKDTree
import body as Y
_h={}
def head(s):
    if s not in _h:r=Y.reg(17,4,5);V=Y.B['V'+s];r=r[V[r,2]>Y.heads(s)[Y.I('head')][2]+.02];_h[s]=(r,cKDTree(V[r]))
    return _h[s]
def carry(s,X,V):
    """X: points on the sculpt s; V: the body's points now"""
    r,T=head(s);A=Y.B['V'+s][r].astype(float);B=V[r];a,b=A.mean(0),B.mean(0);P,Q=A-a,B-b;U,S,Vt=np.linalg.svd(P.T@Q);R=(U@Vt).T;k=(Q*(P@R.T)).sum()/(P**2).sum();res=B-((P@R.T)*k+b)
    d,i=T.query(X,12);w=1/(d+.004)**2;w/=w.sum(1,keepdims=True);f=np.clip(1-(d[:,0]-.03)/.12,0,1)[:,None]
    return ((X-a)@R.T)*k+b+(res[i]*w[...,None]).sum(1)*f
