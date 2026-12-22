# the recorded clips on the game's skeleton: SCAN_WORK/clips_{M,F}.npz: local quaternions, the pelvis's place in hip heights
import numpy as np,json
from lib import *
SEL={'M':dict(Idle=['idle_neutral_01','idle_neutral_02','idle_breathe_02','idle_breathe_03'],Walk=['walk_neutral','walk_neutral_01','walk_neutral_02','walk_neutral_03','walk_slow_02','walk_slow_01'],Talk=['gestic_talk_relaxed_01','gestic_talk_relaxed_02','gestic_talk_neutral_01'],Look=['idle_look_around_01','idle_look_around_02']),
     'F':dict(Idle=['idle_neutral_01','idle_neutral_02','idle_neutral_03','idle_breathe_02','idle_breathe_03'],Walk=['walk_neutral','walk_neutral_01','walk_neutral_02','walk_neutral_04','walk_neutral_03','walk_slow_02'],Talk=['gestic_talk_relaxed_01','gestic_talk_relaxed_02','gestic_talk_neutral_01'],Look=['idle_look_around_01','idle_look_around_02'])}
RG=rigs()
for X in 'MF':
    r=RG[X];T=lambda n:np.load(W+f'/mocap/{X.lower()}_{n}.npz')
    Z=T('idle_neutral_01');K=list(Z['names']);ix={k:i for i,k in enumerate(K)};ref={k:Z['R'][0,i].astype(float) for k,i in ix.items()};Ps={k:Z['P'][0,i].astype(float) for k,i in ix.items()}
    A=np.concatenate([T(n)['R'] for n in SEL[X]['Idle']])
    for k in TRUNK[1:]:ref[k]=orth(A[:,ix[k]].mean(0))
    C=solve(r.N,r.PA,r.P,Ps);O={n:ref[n].T@C[n]@r.R[n] for n in r.N if n in ix};hs=np.mean([T(n)['P'][:,ix['pelvis'],1].mean() for n in SEL[X]['Idle'][:2]]);out={};info={}
    for kind,L in SEL[X].items():
        for j,n in enumerate(L):
            z=T(n);st={'Idle':2,'Talk':3,'Look':2,'Walk':1}[kind];R=z['R'].astype(float);P=z['P'].astype(float);m=len(R);fr=list(range(0,m-1,st))+[m-1];q=np.zeros((len(fr),len(r.N),4),np.float32);pel=np.zeros((len(fr),3),np.float32)
            pp=P[:,ix['pelvis']].copy();dr=(pp[-1]-pp[0])*[1,0,1];
            if kind=='Walk':pp-=np.linspace(0,1,m)[:,None]*dr
            c=pp.mean(0)*[1,0,1]
            for a,f in enumerate(fr):
                w={}
                for b,k in enumerate(r.N):
                    p=r.PA[k];w[k]=R[f,ix[k]]@O[k] if k in O else (w[p]@r.R[p].T@r.R[k] if p else r.R[k]);q[a,b]=Ro.from_matrix(w[p].T@w[k] if p else np.eye(3)).as_quat()
                pel[a]=(pp[f]-c)/hs
            for a in range(1,len(fr)):q[a]*=np.where((q[a]*q[a-1]).sum(1,keepdims=True)<0,-1,1)
            lo=[Ro.from_quat(q[0,b]).inv()*Ro.from_quat(q[-1,b]) for b in range(len(r.N))];e=max(np.degrees(np.linalg.norm(x.as_rotvec())) for x in lo)
            nm=f'{kind}{j}';out[nm+'_q']=q;out[nm+'_p']=pel;out[nm+'_t']=np.array(fr,np.float32)/30;info[nm]=(n,round((m-1)/30,2),'loop error deg',round(float(e),1),'drift',np.round(dr,2).tolist())
    np.savez_compressed(W+f'/clips_{X}.npz',names=r.N,**out);print(X,r.P['pelvis'],hs);[print(' ',k,*v) for k,v in info.items()]
