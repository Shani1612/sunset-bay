# measures a body (points in metres, z up, the face to -y) against the spec: PW=work python measure.py [file.npz]
import numpy as np,json,sys,os
SPEC={'M':dict(height=(162,192,176),heads=(7.5*.97,7.5*1.03,7.5),shoulders=(44,48,46),waist=(32,40,34),hips=(34,38,36),crotch=(.485,.515,.5),finger=(.36,.44,.4),hand_face=(.97,1.03,1)),
      'F':dict(height=(150,178,163),heads=(7.3*.97,7.3*1.03,7.3),shoulders=(38,42,40),waist=(28,36,30),hips=(36,42,38),crotch=(.485,.515,.5),finger=(.36,.44,.4),hand_face=(.97,1.03,1))}
def rot(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
_E=[]
def edges():
    if not _E:F=np.load(os.environ['PW']+'/base.npz')['faces'];_E.append(np.unique(np.sort(np.concatenate([np.stack([F[:,k],np.where(F[:,(k+1)%4]<0,F[:,0],F[:,(k+1)%4])],1) for k in range(4)]),1),axis=0));_E[0]=_E[0][(_E[0][:,0]>=0)&(_E[0][:,0]!=_E[0][:,1])]
    return _E[0]
def measure(V,J,sex,body=None):
    """body: a mask of the points of the trunk and legs (without arms)"""
    V=np.asarray(V,float);J={k:np.array(v) for k,v in J.items()};H=V[:,2].max()-V[:,2].min();z0=V[:,2].min();o={'height':H*100}
    o['heads']=H/(V[:,2].max()-J['chin'][2])
    # (the shoulders with the arms hanging: the deltoid stands 0.046 of the height out of the joint)
    near=V[np.linalg.norm((V-J['upperarm_L'])*[1,1,1],axis=1)<.075*H];dl=near[:,0].max()
    d=J['lowerarm_L']-J['upperarm_L'];R=rot(d,np.array([.08,0,-1]));out=((near-J['upperarm_L'])@R.T)[:,0].max();o['shoulders']=200*(J['upperarm_L'][0]+out)
    ok=np.ones(len(V),bool) if body is None else body;E=edges();E=E[ok[E].all(1)]
    def w(z):    # (the width of a true cut through the mesh, not of the points near it)
        a,b=V[E[:,0]],V[E[:,1]];c=(a[:,2]-z)*(b[:,2]-z)<0;a,b=a[c],b[c];x=a[:,0]+(b[:,0]-a[:,0])*(z-a[:,2])/(b[:,2]-a[:,2]);return np.ptp(x)*100
    o['waist']=min(w(z) for z in np.linspace(J['spine01'][2],J['spine02'][2]+.03,24));o['hips']=max(w(z) for z in np.linspace(J['crotch'][2]+.02,J['pelvis'][2],24))
    o['crotch']=(J['crotch'][2]-z0)/H
    # (the fingertips' height with the arm hanging straight)
    L=sum(np.linalg.norm(J[a]-J[b]) for a,b in (('upperarm_L','lowerarm_L'),('lowerarm_L','hand_L'),('hand_L','middle01_L'),('middle01_L','middle02_L'),('middle02_L','middle03_L'),('middle03_L','middle_tip_L')))
    o['finger']=(J['upperarm_L'][2]-z0-L*.99)/H
    hand=sum(np.linalg.norm(J[a]-J[b]) for a,b in (('hand_L','middle01_L'),('middle01_L','middle02_L'),('middle02_L','middle03_L'),('middle03_L','middle_tip_L')));face=(V[:,2].max()-J['chin'][2])*.80
    o['hand_face']=hand/face;o['hand_cm']=hand*100;o['foot_cm']=(np.ptp(V[(V[:,2]-z0<.05)&(V[:,0]>0)][:,1]))*100;return o
def table(V,J,sex,body=None):
    m=measure(V,J,sex,body);bad=0
    for k,v in m.items():
        t=SPEC[sex].get(k);ok=t is None or t[0]<=round(v,3)<=t[1];bad+=not ok;print(f'  {sex} {k:10s} {v:7.2f}  '+(f'{t[0]:.4g}..{t[1]:.4g} {"ok" if ok else "XX"}' if t else ''))
    return bad
if __name__=='__main__':
    W=os.environ['PW']+'/';B=np.load(W+'base.npz');J=json.load(open(W+'joints.json'));N=np.load(sys.argv[1]) if len(sys.argv)>1 else B
    if len(sys.argv)>2:J=json.load(open(sys.argv[2]))
    F=B['faces'];arm=np.isin(B['fs'],[9,10,11,12,20,21]+list(range(64,104)));body=np.ones(len(B['VM']),bool);body[np.unique(F[arm])]=False
    for s in 'MF':table(N['V'+s],J[s],s,body)
