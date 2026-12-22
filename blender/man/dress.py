# the simulated clothes made ready: back to the rest pose, thinned, hems turned in, weights; folds baked, the cloth painted -> parts/{shirt,jeans}.npz, tex/cloth_{d,n,r}.png
import sys,time;from sdf import *
import body,cv2,skin as SK,face as F
from scipy.spatial import cKDTree
import scipy.sparse as sp
J,NM=body.J,body.NAMES;st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1));SZ=2.16
SOCK=.30
def keep(Z):
    """the skin that can be seen: head and neck, the arms from inside the sleeves, the ankles (socks)"""
    c=Z['v'][Z['f']].mean(1);x=np.abs(c[:,0]);sh,el=J['upperarm_L'],J['lowerarm_L'];t=((c*np.c_[np.sign(c[:,0]),np.ones(len(c)),np.ones(len(c))]-sh)@unit(el-sh))/np.linalg.norm(el-sh);return (c[:,1]>1.515)&(x<.125)|(x>.24)&(t>.46)&(c[:,1]>.95)|(c[:,1]<SOCK)&(c[:,1]>.07)&(c[:,2]<.10)
def adj(n,f):
    e=np.r_[f[:,:2],f[:,1:],f[:,[2,0]]];A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();A.data[:]=1;return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def rim(f):
    e=np.r_[f[:,:2],f[:,1:],f[:,[2,0]]];s=np.sort(e,1);_,i,c=np.unique(s,axis=0,return_index=True,return_counts=True);return e[i[c==1]]
def prep(n):
    Z=np.load(W+f'/cloth_{n}.npz');v,v0,f=Z['v'].copy(),Z['v0'].copy(),Z['f'];N=len(v);b=rim(f);A=adj(N,f);on=np.zeros(N,bool);on[b.ravel()]=1;B=sp.coo_matrix((np.ones(len(b)*2),(np.r_[b[:,0],b[:,1]],np.r_[b[:,1],b[:,0]])),(N,N)).tocsr();B=sp.diags(1/np.maximum(np.asarray(B.sum(1)).ravel(),1))@B
    for x in(v,v0):
        for _ in range(10):x[on]=(x*.45+(B@x)*.55)[on]
        nb=on.copy();
        for _ in range(4):nb|=(A@nb.astype(float))>0
        nb&=~on
        for _ in range(12):x[nb]=(x*.4+(A@x)*.6)[nb]
    k=5 if n=='shirt' else 4
    if n=='shirt':       # (the sleeves' small crumples eased more than the body's folds)
        q=st(np.abs(v0[:,0]),.20,.27)
    else:q=np.zeros(N)
    for i in range(k+10):
        a=(.5 if i<k else .5*q)*np.ones(N);d=(A@v-v);d[on]=0;v+=d*np.asarray(a)[:,None];d=(A@v-v);d[on]=0;v-=d*(np.asarray(a)*(.92 if i<k else .55))[:,None]
    S=np.load(W+'/skin.npz');w=np.zeros((len(S['v']),len(NM)));np.put_along_axis(w,S['i'].astype(int),S['w'],1);ar=[i for i,k_ in enumerate(NM) if any(t in k_ for t in('hand','thumb','index','middle','ring','pinky'))];ok=w[:,ar].sum(1)<.01;ok&=S['v'][:,1]<1.66
    if n=='jeans':ok&=np.abs(S['v'][:,0])<.32;ok&=~((S['v'][:,1]<.12)&(S['v'][:,2]>.09))
    d,i=cKDTree(S['v'][ok]).query(v0,k=6);q=1/(d+.004);q/=q.sum(1,keepdims=True);w=(w[ok][i]*q[...,None]).sum(1)
    if n=='jeans':       # (no toes; each leg its own; between them the hips share)
        to,ft=[NM.index('toes_L'),NM.index('toes_R')],[NM.index('foot_L'),NM.index('foot_R')]
        for a,c in zip(to,ft):w[:,c]+=w[:,a];w[:,a]=0
        cf=[NM.index('calf_L'),NM.index('calf_R')]
        for a,c in zip(ft,cf):w[:,c]+=w[:,a]*.75;w[:,a]*=.25
    for _ in range(14):w=w*.4+(A@w)*.6
    i4=np.argsort(-w,1)[:,:4];w4=np.take_along_axis(w,i4,1);w4/=w4.sum(1,keepdims=True);M=(Z['M'][i4]*w4[...,None,None]).sum(1);R=np.linalg.solve(M[:,:3,:3],(v-M[:,:3,3])[...,None])[...,0]
    return dict(v=R,pose=v,v0=v0,f=f,uv=Z['uv'],panel=Z['panel'],size=Z['size'],w=w,A=A,on=on,M=Z['M'])
def light(n,D,target):
    import bpy;from mesh import new,arr
    v,f=D['v'],D['f'];o=new(n,v,f);me=o.data;l=me.uv_layers.new(name='UVMap');l.data.foreach_set('uv',D['at'].reshape(-1).astype(np.float32));bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    m=o.modifiers.new('d','DECIMATE');m.ratio=target/len(f);bpy.ops.object.modifier_apply(modifier='d');me=o.data;a,b=arr(o);u=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',u);li=np.empty(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('loops',li);u=u.reshape(-1,2)[li].reshape(-1,3,2)
    # the hems turned in: an edge 2 mm thick, then 2.5 cm of the inside
    r=rim(b);nr=F.normals(a,b);A=adj(len(a),b);inn=A@a-a;ids=np.unique(r);inn=inn[ids]-nr[ids]*(inn[ids]*nr[ids]).sum(1)[:,None];
    mp=np.full(len(a),-1);mp[ids]=np.arange(len(ids));RB=sp.coo_matrix((np.ones(len(r)*2),(np.r_[mp[r[:,0]],mp[r[:,1]]],np.r_[mp[r[:,1]],mp[r[:,0]]])),(len(ids),)*2).tocsr();RB=sp.diags(1/np.maximum(np.asarray(RB.sum(1)).ravel(),1))@RB
    for _ in range(6):inn=RB@inn
    inn/=np.linalg.norm(inn,axis=1,keepdims=True)+1e-9;nb=nr[ids];na=len(a);k=len(ids);a2=np.r_[a,a[ids]-nb*cm(.28)+inn*cm(.05),a[ids]-nb*cm(.45)+inn*cm(1.3)];uvp={}
    for t,q in zip(b,u):
        for x,y in zip(t,q):uvp.setdefault(int(x),y)
    fe={}
    for t,q in zip(b,u):
        for j in range(3):fe[(int(t[j]),int(t[(j+1)%3]))]=(q[j],q[(j+1)%3],q.mean(0))
    nf,nu=[],[]
    for p,q in r:
        i,j=mp[p],mp[q];ua,ub,uc=fe[(int(p),int(q))];d=(uc-(ua+ub)/2);d=d/(np.linalg.norm(d)+1e-9)*.006
        nf+=[[q,p,na+i],[q,na+i,na+j],[na+j,na+i,na+k+i],[na+j,na+k+i,na+k+j]];nu+=[[ub,ua,ua+d*.3],[ub,ua+d*.3,ub+d*.3],[ub+d*.3,ua+d*.3,ua+d*2],[ub+d*.3,ua+d*2,ub+d*2]]
    f2=np.r_[b,np.array(nf)];u2=np.r_[u,np.array(nu)];d,i=cKDTree(v).query(a2,k=4);q=1/(d+1e-4);q/=q.sum(1,keepdims=True);w=(D['w'][i]*q[...,None]).sum(1);i4=np.argsort(-w,1)[:,:4];w4=np.take_along_axis(w,i4,1);w4/=w4.sum(1,keepdims=True)
    # one normal a point across the seams; the hem's own
    n2=F.normals(a2,f2);n2[:na]=np.where(np.isin(np.arange(na),ids)[:,None],unit_(nr*.8+n2[:na]*.5),nr);np.savez(W+f'/parts/{n}.npz',v=a2,n=n2,f=f2,uv=u2,i=i4,w=w4,main=len(b));print(n,len(a2),len(f2));return a2,n2,f2,u2,np.arange(len(f2))<len(b)
unit_=lambda x:x/(np.linalg.norm(x,axis=1,keepdims=True)+1e-9)
def main():
    import bpy;t=time.time();bpy.ops.wm.read_factory_settings(use_empty=True);D={n:prep(n) for n in('shirt','jeans')};pos={}
    x=.006
    for l in range(4):pos['jeans',l]=(x,.006);x+=D['jeans']['size'][l][0]+.012
    x=.006;y=max(s[1] for s in D['jeans']['size'])+.02;s_=D['shirt']['size']
    for l in range(3):pos['shirt',l]=(x,y);x+=s_[l][0]+.012
    pos['shirt',3]=(sum(s[0] for s in D['jeans']['size'])+.06,.006);print('panels',{k:np.round(v,2).tolist() for k,v in pos.items()},'right end',round(max(x,pos['shirt',3][0]+s_[3][0]),2),'top',round(y+s_[:3,1].max(),2))
    S=2048;V_=[];Fc=[];U=[];off=0;Hv,Hn,Hc,Hz=[],[],[],[];lines={'seam':[],'open':[]};tag=[];MNs=[]
    for n in('shirt','jeans'):
        d=D[n];o=np.array([pos[n,int(l)] for l in d['panel']]);d['at']=(d['uv']+o[:,None])/SZ
        a,nn,f,u,mn=light(n,d,5200 if n=='shirt' else 5600);V_.append(np.c_[a,nn]);Fc.append(f+off);U.append(u);off+=len(a);tag+=[n=='shirt']*len(f);MNs.append(mn)
        hn=F.normals(d['v'],d['f']);sm=d['v'].copy()
        for _ in range(16):sm=sm*.4+(d['A']@sm)*.6
        cv=((sm-d['v'])*hn).sum(1)/cm(1);cv[d['on']]=0;d['cav']=cv;d['hn']=hn
        # the panels' edges, in metres on the atlas
        f_=d['f'];uv=d['at']*SZ;e=np.concatenate([np.stack([f_[:,j],f_[:,(j+1)%3]],1) for j in range(3)]);ue=np.concatenate([np.stack([uv[:,j],uv[:,(j+1)%3]],1) for j in range(3)]);k=np.round(ue*1e5).astype(np.int64);k=np.where((k[:,0]*[1,3]).sum(1,keepdims=True)[...,None]<=(k[:,1]*[1,3]).sum(1,keepdims=True)[...,None],k,k[:,::-1]).reshape(-1,4);_,i,inv,c=np.unique(k,axis=0,return_index=True,return_inverse=True,return_counts=True);b=i[c==1];op=set(map(tuple,np.sort(rim(f_),1)))
        for j in b:
            q=ue[j][0]+(ue[j][1]-ue[j][0])*np.linspace(0,1,10)[:,None];lines['open' if tuple(sorted(e[j])) in op else 'seam'].append(np.c_[q,np.repeat(d['v0'][e[j]].mean(0)[None],10,0)])
    V_,Fc,U,tag=np.concatenate(V_),np.concatenate(Fc),np.concatenate(U),np.array(tag);MN=np.concatenate(MNs);P,ix=SK.raster(np.where(MN[:,None,None],U,-1.),Fc,V_,S);M=ix>=0;isS=tag[np.maximum(ix,0)]
    N=P[...,3:6].copy();cav=np.zeros((S,S),np.float32);R0=np.zeros((S,S,3),np.float32)
    for n in('shirt','jeans'):
        d=D[n];q=M&(isS==(n=='shirt'));dd,i=cKDTree(d['v']).query(P[q][:,:3],k=6);w=1/(dd**2+3e-6);w/=w.sum(1,keepdims=True);N[q]=(d['hn'][i]*w[...,None]).sum(1);cav[q]=(d['cav'][i]*w).sum(1);R0[q]=(d['v0'][i]*w[...,None]).sum(1)
    N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9;yy,xx=np.mgrid[0:S,0:S];um,vm=(xx+.5)/S*SZ,(S-yy-.5)/S*SZ;Q=np.c_[um[M],vm[M]];ds,do=np.full((S,S),9.),np.full((S,S),9.);L1,L2=np.concatenate(lines['seam']),np.concatenate(lines['open']);ds[M]=cKDTree(L1[:,:2]).query(Q,workers=-1)[0]*100;dq,iq=cKDTree(L2[:,:2]).query(Q,workers=-1);do[M]=dq*100;oy=np.zeros((S,S));oy[M]=L2[iq,3];ox=np.zeros((S,S));ox[M]=np.abs(L2[iq,2])
    p=R0;ax,py,pz=np.abs(p[...,0]),p[...,1],p[...,2];a3=np.stack([um*100,vm*100,isS*50.],-1).astype(np.float32);n1,n2,n3=SK.fbm(a3,9,4,1),SK.fbm(a3,1.3,4,12),SK.noise(a3,.16,33)
    # --- the T-shirt: a cotton knit, heathered; twin-needle hems, taped seams, a ribbed collar
    g=lambda d,w:np.exp(-(d/w)**2);knit=np.sin(um*1000*np.pi/1.05*1.)*.5+.5;row=np.sin(vm*1000*np.pi/1.05)*.5+.5;her=SK.noise(np.stack([um*100,vm*22,0*um],-1).astype(np.float32),.13,41)
    cs=np.array([.335,.365,.300])*(1+.06*n1+.05*n2+.07*her+.05*(knit*row-.25))[...,None];neck=(oy>1.52)&(ox<.13);col=neck&(do<2.0);rib=np.sin(np.arctan2(p[...,0],p[...,2]-.0)*150)*.5+.5
    dash=(np.sin((um+vm)*1000*np.pi/2.6)>-.35);hem=~neck&isS;tw=(g(do-1.9,.055)+g(do-2.5,.055))*hem*dash;pk=g(do-2.2,.5)*hem;cs*=(1-.20*g(ds,.14)-.16*g(do-2.85,.10)*hem)[...,None];cs=cs*(1-tw[...,None]*.32)+np.array([.44,.47,.40])*tw[...,None]*.32;cs*=np.where(col,.90+.13*rib,1)[...,None];cs*=(1-.45*g(do-2.03,.09)*neck)[...,None];cs*=(1+.05*st(-cav,.0,.35)-.30*st(cav,.03,.45))[...,None]
    hS=(knit*row)*.05+tw*-.12+col*rib*.22-g(ds,.10)*.25-g(do-2.03,.08)*neck*.5+pk*.05*SK.noise(a3,.45,51)+n2*.05
    # --- the jeans: twill, uneven yarns, worn paler on the thighs, knees and seat, along the seams and folds
    tl=np.sin((um+vm*1.7)*1000*np.pi/1.5)*.5+.5;slub=SK.noise(np.stack([um*100,vm*7,0*um],-1).astype(np.float32),.11,61);we=SK.noise(np.stack([um*16,vm*100,0*um],-1).astype(np.float32),.10,62);kn=J['calf_L'][1];fr=st(pz,-.01,.05);leg=J['thigh_L'][0]+.02
    fade=.62*fr*g(ax-leg,.060)*st(py,.50,.62)*(1-st(py,.90,.98))+.55*fr*g(np.hypot((ax-.165)*1.1,(py-kn-.0)*.75),.060)+.42*(1-fr)*g(np.hypot(ax-.085,py-.95),.075)+.30*(1-fr)*g(np.hypot(ax-.17,(py-kn)*.8),.06)
    wh=np.zeros((S,S))
    for i,(h0,sl) in enumerate(((.985,.55),(.955,.42),(.925,.30),(.898,.16))):wh+=g(py-(h0-sl*(ax-.10)+.004*np.sin(ax*90+i)),.0042)*st(ax,.05,.09)*(1-st(ax,.155,.20))*fr*(.9-.12*i)
    for i,h0 in enumerate((.075,.045,.012,-.03)):wh+=.6*g(py-(kn+h0+.012*np.sin(ax*60+i*2)),.0042)*(1-fr)*st(ax,.11,.13)*(1-st(ax,.20,.23))
    fade=np.clip(fade*(1+.35*n1)+.42*wh+.35*st(-cav,.05,.35)-.35*st(cav,.03,.4)+.10*n1,0,1);cj=np.array([.105,.150,.240])*(1-fade[...,None])+np.array([.40,.485,.585])*fade[...,None];cj*=(1+.16*slub+.10*we+.10*(tl-.5)+.04*n2)[...,None]
    pu=np.clip(SK.noise(np.stack([um*100,vm*100,0*um],-1).astype(np.float32),.85,71),0,1);sm_=g(ds-.35,.32);cj=cj*(1-.42*g(ds,.10))[...,None]+(sm_*pu*.30)[...,None]*np.array([.36,.42,.48])
    T=np.zeros((S,S))
    outs=ax>J['calf_L'][0]*.55+.045;T+=(g(ds-.25,.05)+g(ds-.85,.05))*outs*(py<1.0);T+=g(do-1.25,.055)*(oy<.3)
    # (pockets, front curve and back patches; the fly; drawn on the cut's own place)
    q=np.hypot((ax-.205)/.085,(py-1.045)/.095);T+=(g((q-1)*8,.055*1.1)+g((q-.92)*8,.055*1.1))*fr*(ax<.19)*(py>.93);line=g((q-1.05)*8,.09)*fr*(ax<.19)*(py>.93)
    bx,by=np.abs(ax-.088),py-(.935+.0);bk=(pz<-.03)*(py>.80)*(py<1.02);bot=.865-.018*(1-bx/.062);edge=np.minimum(.062-bx,np.minimum(py-bot,1.0-py))*100;T+=(g(edge-.25,.05)+g(edge-.8,.05))*bk*(edge>0);line+=g(edge,.08)*bk;T+=(g(p[...,0]*100-3.4,.05)+g(p[...,0]*100-4.0,.05))*fr*(py>.90)*(py<1.03)
    ds2=(np.sin((um+vm*1.02)*1000*np.pi/3.4)>-.45);T=np.clip(T,0,1)*ds2;cj*=(1-.45*np.clip(line,0,1))[...,None];cj=cj*(1-T[...,None]*.85)+np.array([.62,.42,.20])*(1+.15*n3)[...,None]*T[...,None]*.85;cj*=(1-.16*st(-py,-.16,-.07))[...,None]
    hJ=(tl-.5)*.07+slub*.03+T*.16-g(ds,.09)*.45-np.clip(line,0,1)*.4+sm_*pu*.45*.6+g(do-1.0,.5)*(oy<.3)*pu*.35+wh*.30+n2*.05
    c=np.where(isS[...,None],cs,cj);h=np.where(isS,hS,hJ);ins=np.zeros(len(Fc),bool)
    from shoe import tangent,SKs
    tn=tangent(V_[:,:3],Fc,U,N,P[...,3:6],h*np.clip(1,0,1),ix,S);ro=np.where(isS,.90,.80-.06*fade)+.05*n2*.5;SKs(c,tn,ro,M,'cloth');print(round(time.time()-t,1),'s')
if __name__=='__main__':main()
