# the people for the game: every body, garment, hair style and accessory, in three levels of detail, fitted to the game's own skeleton and clips
#   PW=work python3 pack.py parts | atlas | write     -> city/assets/people2/{parts.bin,M.glb,F.glb}, city/assets/tex/pq_*.jpg
# The mesh format is that of blender/people/pack.py (read by ppMerge in city/index.html); the clips are those of city/assets/people/*.glb.
import os,sys,json,struct,subprocess,numpy as np
from PIL import Image
from scipy.spatial import cKDTree
import body as Y,bones as BN,gen,fit
W=os.environ['PW']+'/';C='/'.join(os.path.abspath(__file__).split('/')[:-4])+'/city/assets/';I=Y.I;nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12);SCALE=1.9/1.75
NB=[n for n in BN.NAMES if n!='root']
# six bones round the waist that no clip moves: the game swings them, and a hem, a skirt and a jacket hang on them. Name, and where it stands (0 in front, to the person's left)
HEM=[('hem_FL',35),('hem_L',90),('hem_BL',145),('hem_BR',-145),('hem_R',-90),('hem_FR',-35)];HEM2=[(n.replace('hem_','hen_'),a) for n,a in HEM]      # (and a second ring at the knees, for what is longer)
def hen_at(V,H):p=hem_at(V,H);p[2]=H[I('calf_L')][2];return p
def hem_at(V,H):return np.array([0,H[I('thigh_L')][1],H[I('thigh_L')][2]+.11*V[:,2].max()/1.76])
def hemmed(P,Wt,V,H,kind,ext):      # a cloth's share on them: all of a skirt, a little of a shirt's edge
    p=hem_at(V,H);k=V[:,2].max()/1.76;tw=np.clip((Wt[:,[i for i,x_ in enumerate(NB) if x_[:5] in('spine','pelvi','thigh','calf_')]].sum(1)-.5)/.4,0,1);h=p[2]-P[:,2];sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
    f=sm((h-.05*k)/(.19*k)) if ext else .30*sm((h+.01*k)/(.16*k));f=f*tw;az=np.degrees(np.arctan2(P[:,0],-(P[:,1]-p[1])));A=np.array([a for _,a in HEM],float);w=np.zeros((len(P),6))
    d=np.abs((az[:,None]-A+180)%360-180);o=np.argsort(d,1)[:,:2];r=np.arange(len(P));a,b=d[r,o[:,0]],d[r,o[:,1]];w[r,o[:,0]]=b/(a+b);w[r,o[:,1]]=a/(a+b)
    # (at most two others beside them: four bones a point)
    K=Wt.copy();lo=np.argsort(-K,1)[:,2:];np.put_along_axis(K,lo,np.where(f[:,None]>.01,0,np.take_along_axis(K,lo,1)),1);K/=K.sum(1,keepdims=True);X_=np.concatenate([K*(1-f)[:,None],w*f[:,None]],1)
    pr=None;g_=sm((H[I('calf_L')][2]+.05*k-P[:,2])/(.11*k))[:,None] if ext else 0*f[:,None];X_=np.concatenate([X_[:,:len(NB)],X_[:,len(NB):]*(1-g_),X_[:,len(NB):]*g_],1)
    if ext:      # (how far out it hangs there, at rest: three heights, six ways round)
        hm=h[f>.5].max();pr=dict(h=[round(float(hm*q*SCALE),4) for q in(.5,.75,.97)],R=[[round(float(np.percentile(R_,40)*SCALE),4) if len(R_:=np.hypot(P[:,0],P[:,1]-p[1])[(np.abs(h-hm*q)<.05)&(np.abs((az-a_+180)%360-180)<24)]) else .15 for a_ in A] for q in(.5,.75,.97)],E=[[round(float(np.percentile(np.hypot(P[:,0],P[:,1]-p[1])[(np.abs(h-hm*q)<.05)&(np.abs(np.abs(az)-a_)<16)],30)*SCALE),4) for a_ in(15,165)] for q in(.5,.75,.97)])      # (E: the same over the legs themselves, in front and behind)
    return X_,pr
# who there is: age and build, spread out; the faces come from the seed
WHO={'M':[(3,22,-.35),(11,27,.05),(21,31,.35),(34,36,-.1),(47,43,.6),(52,52,.25),(68,63,.1),(74,74,-.2),(85,24,.15),(96,29,-.5),(103,39,.0),(118,48,-.15)],
     'F':[(5,20,-.3),(14,24,.0),(23,28,.3),(37,33,-.15),(41,38,.55),(58,47,.1),(66,58,.35),(79,71,.0),(82,26,-.5),(91,30,.1),(109,42,-.2),(112,35,.75)]}
GAR={'M':['tee','tee:stripes','tank','shirt','shirts','shirts:check','sweat','jacket','jeans','chinos','shorts','trunks'],
     'F':['tee','tee:stripes','tank','crop','shirt','shirts','shirts:floral','sweat','jacket','dress','dressl','dressl:floral','skirt','skirtl','jeans','shorts','dshorts','leggings']}
SHOE=['sneakers','leather','sandals','flips'];HAIR=['buzz','crop','volume','medium','bob','straight','wavy','curly','afro','shortcurl','ponytail','highpony','braid','bun','halfbald']
HAS={'M':['buzz','crop','volume','medium','shortcurl','afro','halfbald','bun','straight','curly'],'F':['volume','bob','straight','wavy','curly','afro','ponytail','highpony','braid','bun','medium']}
CELL=dict(jersey=0,denim=1,poplin=2,twill=3,fleece=4,leather=5,skin=6,linen=7,viscose=2,lycra=0,none=8);TILE=dict(jersey=.05,denim=.04,poplin=.04,twill=.05,fleece=.06,leather=.06,skin=.035,linen=.06,viscose=.05,lycra=.04,none=1)
# ---- the picture all of them share: 4096, cells of 640
def cells():
    R={};i=0
    for s in 'MF':
        for g in GAR[s]:R[f'{s}_{g.replace(":","_")}']=(i%6*640,i//6*640,640);i+=1
    R['hair']=(1280,3200,(2560,896))
    assert i<=30,i;i=30
    for k,n in enumerate(SHOE):R[n]=(i%6*640+k%2*320,i//6*640+k//2*320,320)
    i+=1;R['acc']=(i%6*640,i//6*640,640);R['eye']=(3840,0,256);R['dark']=(3840,256,256);return R
def atlas():
    R=cells();D=Image.new('RGB',(4096,4096),(128,128,128));M=Image.new('RGB',(4096,4096),(255,255,200));N=Image.new('RGB',(4096,4096),(128,128,220));op=lambda f,z:Image.open(f).convert('RGB').resize((z,z),Image.LANCZOS)
    for s in 'MF':
        for g in GAR[s]+SHOE:
            if g in SHOE and s=='F':continue
            n=g.replace(':','_');x,y,z=R[n if g in SHOE else f'{s}_{n}']
            for A,k in((D,'d'),(M,'m'),(N,'n')):A.paste(op(W+f'tx/{s}_{n}_{k}.png',z),(x,y))
    h=np.asarray(Image.open(W+'hair.png').convert('RGB').resize((2560,896),Image.LANCZOS),np.float32)/255;x,y,z=R['hair'];g=.30+.62*h[...,1]*(.45+.55*h[...,2]);sr=lambda a:np.where(a<.0031308,a*12.92,1.055*np.clip(a,1e-9,1)**(1/2.4)-.055)
    im=lambda *c:Image.fromarray((np.clip(np.dstack([np.broadcast_to(q,(z,z) if np.ndim(z)==0 else z[::-1]) for q in c]),0,1)*255).astype(np.uint8));D.paste(im(sr(g),sr(g),sr(g)),(x,y));M.paste(im(h[...,0],1.,h[...,2]),(x,y));N.paste(im(.5,.5,.46),(x,y))
    e=Image.open(W+'eye.png');e=np.dstack([np.asarray(c.resize((256,256),Image.LANCZOS),np.float32)/255 for c in e.split()]);x,y,z=R['eye'];D.paste(im(*[e[...,i] for i in range(3)]),(x,y));M.paste(im(1.,e[...,3],1.),(x,y));N.paste(im(.5,.5,.10),(x,y))
    x,y,z=R['dark'];D.paste(im(.10,.085,.075),(x,y));M.paste(im(1.,0.,1.),(x,y));N.paste(im(.5,.5,.7),(x,y))
    if os.path.exists(W+'tx/acc_d.png'):
        x,y,z=R['acc']
        for A,k in((D,'d'),(M,'m'),(N,'n')):A.paste(op(W+f'tx/acc_{k}.png',z),(x,y))
    sv=lambda A,n,z,q,sub:(A.resize((z,z),Image.LANCZOS) if A.size[0]!=z else A).save(C+f'tex/pq_{n}.jpg',quality=q,subsampling=sub,optimize=True)
    for t,z,k in(('',4096,2048),('_s',2048,1024)):sv(D,'cloth_d'+t,z,84,2);sv(M,'cloth_m'+t,z,78,0);sv(N,'cloth_n'+t,z if not t else k,84,0)
    for s in 'MF':
        for k in 'cmno':
            A=Image.open(W+f'skin_{s}_{k}.png').convert('RGB')
            for t,z in(('',2048 if k in'cm' else 1024 if k=='o' else 2048),('_s',1024 if k in 'cmn' else 512)):sv(A,f'skin_{s}_{k}{t}',z,86 if k in 'cn' else 82,0 if k in 'mno' else 2)
    # the cloths' own weave, 8 small tiles: normal xy and lightness
    T=512;y,x=np.mgrid[0:T,0:T]/T;rg=np.random.default_rng(2);from scipy.ndimage import gaussian_filter as G;nw=lambda f:(lambda a:a/a.std())(G(rg.standard_normal((T,T)),f,mode='wrap'));tp=2*np.pi;H=[]
    wale=np.abs(np.sin(tp*x*20))*.8+.35*np.sin(tp*(y*56+.35*np.abs(((x*40)%1)*2-1)));H.append((wale,.5))                     # jersey: wales of small v's
    tw=np.sin(tp*(x*46+y*46))*.7+.3*np.sin(tp*y*92)*np.sin(tp*x*92);H.append((tw+.55*nw((9,.8)),.55))                        # denim
    H.append((np.sin(tp*x*60)*np.sin(tp*y*60)+.25*nw((6,.7))+.25*nw((.7,6)),.28))                                             # poplin
    H.append((np.sin(tp*(x*44+y*44)),.35));H.append((nw(1.8)*.7+nw(4)*.5,.55));H.append((nw(3)*.5-np.clip(np.abs(nw(7)),0,.5)*1.2,.35))
    c=nw(3.2);H.append((-np.clip(np.abs(c),0,.6)*1.6+.2*nw(1.2),.35));H.append((np.sin(tp*x*38+.5*nw((20,2)))*np.sin(tp*y*38+.5*nw((2,20)))+.6*nw((14,1))+.6*nw((1,14)),.5))
    O=np.zeros((1024,2048,3))
    for i,(h,a) in enumerate(H):h=h/np.abs(h).max();gx=(np.roll(h,-1,1)-np.roll(h,1,1));gy=(np.roll(h,-1,0)-np.roll(h,1,0));m=max(np.percentile(np.hypot(gx,gy),97),1e-6);r,c=i//4,i%4;O[r*T:(r+1)*T,c*T:(c+1)*T]=np.dstack([.5-gx/m*a*.5,.5+gy/m*a*.5,.5+h*a*.30])
    Image.fromarray((np.clip(O,0,1)*255).astype(np.uint8)).save(C+'tex/pq_detail.jpg',quality=86,subsampling=0);print('atlas',sum(os.path.getsize(C+'tex/'+f) for f in os.listdir(C+'tex') if f[:3]=='pq_' and '_s.' not in f)/1e6,'MB')
# ---- people as shapes: each one's body brought back to the shared skeleton, so that only flesh and face differ
def frames(D0,D1):    # the turn from direction D0 to D1
    a,b=nz(D0),nz(D1);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
def tip(H,i,V=None,s=None):
    k=[c for c in Y.KIDS[BN.NAMES[i]]];k=[c for c in k if BN.NAMES[c][:6]=='middle'] or k;return H[k[0]] if k else None
def people(s):
    f=W+f'people_{s}.npz'
    V0,H0=Y.make(s);out=[];meta=[]
    for sd,age,bu in WHO[s]:
        p=gen.person(sd,s,age,bu);V,H=Y.make(s,p['sh']);M=[np.eye(3)]*len(H)
        for i,n in enumerate(BN.NAMES):
            a,b=tip(H,i),tip(H0,i)
            if a is None or n in('root','head','neck') or n[:3] in('jaw','eye','lid'):M[i]=M[BN.PAR[i]] if n[:2] in('in','mi','ri','pi','th') and n[-4:-2] in('01','02','03') else np.eye(3);continue
            d0,d1=a-H[i],b-H0[i]
            if n in('pelvis','spine01','spine02','spine03'):M[i]=np.diag([1,1,np.clip(d1[2]/max(d0[2],1e-3),.7,1.4)]) if d0[2]>.02 else np.eye(3);continue
            R=frames(d0,d1);u=nz(d1);k=np.linalg.norm(d1)/np.linalg.norm(d0);M[i]=(np.eye(3)+np.outer(u,u)*(k-1))@R
        o=np.zeros_like(V)
        for k in range(4):b=Y.WB[:,k];o+=Y.WW[:,k:k+1]*(np.einsum('vij,vj->vi',np.stack(M)[b],V-H[b])+H0[b])
        ey=[H[I('eye_'+q)]-H[I('head')]+H0[I('head')]-H0[I('eye_'+q)] for q in 'LR'];out.append(np.concatenate([o-V0,ey]));meta.append(dict(age=age,org=p['org'],h=round(p['height'],3),bu=bu))
    np.savez_compressed(f,D=np.array(out),V=V0,H=H0,meta=json.dumps(meta));print(s,'people',len(out),'largest mm',round(np.abs(out).max()*1000),flush=True)
def weights(b,w):
    X=np.zeros((len(b),len(BN.NAMES)));np.add.at(X,(np.repeat(np.arange(len(b)),b.shape[1]),b.ravel()),w.ravel());X[:,1]+=X[:,0];X=X[:,1:];return X/X.sum(1,keepdims=True)
def reduce(P,F,U,N,C_,tris,rows,seed=1,wmax=2.6):    # hair: fewer cards, fewer bends, wider strands
    nc=int(F[0][2]-F[0][1]);n=np.bincount(C_);st=np.concatenate([[0],np.cumsum(n)])[:-1];m=len(n);L=[];g=np.random.default_rng(seed);rk=np.array([min(rows,a//nc) for a in n]);tot=(rk-1).sum()*2;keep=np.ones(m,bool);z=max(1.,tot/tris)
    if z>1:keep=g.random(m)<1/z
    wd=min(z**.62,wmax);oP=[];oU=[];oN=[];oF=[];b=0
    for c in np.where(keep)[0]:
        k=n[c]//nc;r=np.round(np.linspace(0,k-1,rk[c])).astype(int)
        for q,(A,o) in enumerate(((P,oP),(U,oU),(N,oN))):
            X=A[st[c]:st[c]+n[c]].reshape(k,nc,-1)[r][:,[0,nc-1]]
            if A is P:mid=X.mean(1,keepdims=True);X=mid+(X-mid)*wd
            o.append(X.reshape(-1,X.shape[-1]))
        for i in range(len(r)-1):a=b+i*2;oF+=[[a,a+1,a+3],[a,a+3,a+2]]
        b+=len(r)*2
    return np.concatenate(oP),np.array(oF),np.concatenate(oU),np.concatenate(oN)
TUCK=dict(M=('shirt','shirts','tee'),F=('shirt','tank','tee'))
def turned(P,d,F,uv,Wt,th):      # the cloth's own thickness: every open edge turns in, and runs a centimetre up the inside
    e=np.concatenate([F[:,[i,(i+1)%4]] for i in range(4)]);ue=np.concatenate([uv[:,[i,(i+1)%4]] for i in range(4)]);u,iv,ct=np.unique(np.sort(e,1),axis=0,return_inverse=True,return_counts=True);iv=iv.ravel();b=np.where(ct[iv]==1)[0];e,ue=e[b],ue[b];bv=np.unique(e);ix=np.full(len(P),-1);ix[bv]=np.arange(len(bv));m=len(bv)
    nn=np.zeros_like(P);k=np.cross(P[F[:,2]]-P[F[:,0]],P[F[:,3]]-P[F[:,1]])
    for i in range(4):np.add.at(nn,F[:,i],k)
    nn=nz(nn);a=np.zeros_like(P);c=np.zeros(len(P));isb=np.zeros(len(P),bool);isb[bv]=True
    for x,y in((u[:,0],u[:,1]),(u[:,1],u[:,0])):k=~isb[y];np.add.at(a,x[k],P[y[k]]);np.add.at(c,x[k],1)
    for _ in range(3):      # (a corner point with no inner neighbour borrows its neighbours' way in)
        k=c[e[:,0]]==0;q=c[e[:,1]]==0;a0,c0=a.copy(),c.copy()
        for x,y,w in((e[:,0],e[:,1],k),(e[:,1],e[:,0],q)):w=w&(c0[y]>0);np.add.at(a,x[w],a0[y[w]]/c0[y[w]][:,None]-P[y[w]]+P[x[w]]);np.add.at(c,x[w],1)
    t=a[bv]/np.maximum(c[bv],1)[:,None]-P[bv];t-=nn[bv]*(t*nn[bv]).sum(1,keepdims=True);t=nz(t);Q=np.concatenate([P,P[bv]-nn[bv]*th+t*.0006,P[bv]-nn[bv]*th*1.1+t*.011]);o=len(P);f=[];U=[]
    for r in(0,1):
        A=e if r==0 else ix[e]+o;B=ix[e]+o+r*m;f.append(np.stack([A[:,1],A[:,0],B[:,0],B[:,1]],1));U.append(np.stack([ue[:,1],ue[:,0],ue[:,0],ue[:,1]],1))
    return Q,np.concatenate([d,d[:,bv],d[:,bv]],1),np.concatenate([F]+f),np.concatenate([uv]+U),np.concatenate([Wt,Wt[bv],Wt[bv]])
def skin_gap(C,X,bf,T,ix,k=6):
    bn=np.zeros_like(X);kk=np.cross(X[bf[:,1]]-X[bf[:,0]],X[bf[:,2]]-X[bf[:,0]])
    for i in range(3):np.add.at(bn,bf[:,i],kk)
    t=ix[T.query(C,k=k)[1]];n_=nz(nz(bn)[t].sum(1));return ((C[:,None]-X[t])*n_[:,None]).sum(-1).min(1),n_
def tucked(P,d,F,uv,Wt,V,D,H,bf):      # the same shirt worn inside the trousers: gathered under the waistband, a little full above it
    zt=H[I('thigh_L')][2]+.101*V[:,2].max()/1.76;ix=Y.reg(1,18,19);tw=np.clip((Wt[:,[i for i,x_ in enumerate(NB) if x_[:5] in('spine','pelvi','thigh')]].sum(1)-.5)/.4,0,1);d=d.copy();E=np.unique(np.sort(np.concatenate([F[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0);dg=np.maximum(np.bincount(E.ravel(),minlength=len(P)),1)
    lim=np.interp(P[:,2],[zt-.03,zt+.002,zt+.018,zt+.05,zt+.16],[.0025,.0035,.014,.026,.09])
    for j in range(len(d)):
        X=V+D[j];T=cKDTree(X[ix])
        for _ in range(3):g_,n_=skin_gap(P+d[j],X,bf,T,ix);d[j]-=n_*(np.clip(g_-lim,0,.2)*tw)[:,None]
    k=(P[F][:,:,2].max(1)>zt-.040)|(tw[F].max(1)<=0);F=F[k];uv=uv[k];u=np.unique(F);r=np.full(len(P),-1);r[u]=np.arange(len(u));return P[u],d[:,u],r[F],uv,Wt[u]
def waist_belt(s,X,V,D,H):      # laid round the waistband of whichever trousers stand out most, on every person
    import acc;zt=H[I('thigh_L')][2]+.090*V[:,2].max()/1.76-.0215;n=44;t=np.arange(n)/n*2*np.pi;U=np.stack([np.sin(t),-np.cos(t),0*t],-1);bt=[X[k]['m'][0] for k in('jeans','chinos','shorts') if k in X];out=[]
    from scipy.ndimage import gaussian_filter1d as G1
    for Dj in [0*D[0]]+list(range(len(D))):
        r=np.zeros(n);ct=None
        for b in bt:
            Q=b['P']+(0 if not np.isscalar(Dj) else b['D'][Dj]);Q=Q[np.abs(Q[:,2]-zt)<.024];c=np.array([0,(Q[:,1].min()+Q[:,1].max())/2,0]) if ct is None else ct;ct=c;q=Q-c;a=np.arctan2(q[:,0],-q[:,1]);ra=np.hypot(q[:,0],q[:,1])
            for i in range(n):k=np.abs((a-t[i]+np.pi)%(2*np.pi)-np.pi)<.11;r[i]=max(r[i],ra[k].max() if k.any() else 0)
        r=np.maximum(r,G1(r,1.,mode='wrap'));C=ct+U*(r[:,None]+.0012);C[:,2]=zt;T_=np.roll(C,-1,0)-np.roll(C,1,0);N=nz(np.cross(T_,[0,0,1.]));N*=np.sign((N*U).sum(1))[:,None];out.append(acc.belt(C,N))
    o=out[0];P=o['P'];bb=bt[0];i=cKDTree(bb['P']).query(P,k=6)[1];w=bb['W'][i].mean(1);return P,o['F'],o['U'],w/w.sum(1,keepdims=True),np.stack([q['P']-P for q in out[1:]])
def parts(s):
    Z=np.load(W+f'people_{s}.npz');V,H,D=Z['V'],Z['H'],Z['D'];n=len(V);R=cells();X={};hides=[];L={}
    def put(name,kind,P,F,U,Wt,dl,fab,cell,N=None,lod=1000,w=None,hide=None,**q):    # U per corner, in the cell
        x,y,z=R[cell] if cell else (0,0,4096);U=np.asarray(U,float).reshape(-1,3,2);X[name]=dict(kind=kind,fab=fab,**q);o=X[name];o['m']=[dict(P=P,F=F,U=(U*(z-2)+1+[x,y])/4096,W=Wt,D=dl,N=N)]
        if hide is not None:
            for i,h in enumerate(hides):
                if (h==hide).all():o['bit']=i;break
            else:hides.append(hide);o['bit']=len(hides)-1
        if lod:L[name+'.P']=P;L[name+'.F']=F;L[name+'.U']=o['m'][0]['U'];L[name+'.n']=lod
        if lod and w is not None:L[name+'.w']=w
    tri=lambda F,U:(np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]),np.concatenate([U[:,[0,1,2]],U[:,[0,2,3]]]))
    # the body
    at=np.load(W+'atlas.npz')['uv'];lp=Y.B['loops'];F=[];U=[]
    for q,l in zip(Y.F,lp):
        c=[int(v) for v in q if v>=0]
        for k in range(1,len(c)-1):F.append([c[0],c[k],c[k+1]]);U.append([at[l],at[l+k],at[l+k+1]])
    hd=np.clip((V[:,2]-H[I('neck')][2])/.06,0,1)+.8*np.isin(np.arange(n),Y.reg(9,10,*range(64,104)));put('body','body',V,np.array(F),np.array(U),weights(Y.WB,Y.WW),D[:,:n],'skin',None,lod=4200,w=np.clip(hd*.55,0,1))
    # the garments
    for g in GAR[s]+SHOE:
        PK=[];b=g.split(':')[0];z=np.load(W+f'cl_{s}_{b}.npz');P,Fq=z['P'],z['F'];uv=z['uv'].reshape(-1,4,2).copy();uv[...,1]=1-uv[...,1];src=z['src'];E=np.unique(np.sort(np.concatenate([Fq[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0);dg=np.maximum(np.bincount(E.ravel(),minlength=len(P)),1)[:,None];d=D[:,src]
        if b in('shirt','sweat','jacket'):      # (no pouch of cloth hangs under a forearm: at most this far off the arm, all round)
            gw=weights(z['b'],z['w']);al=gw[:,[i for i,x_ in enumerate(NB) if x_[:8]=='lowerarm' or x_[:4]=='hand']].sum(1);ab=np.where(np.isin(np.arange(n),Y.reg(*[r_ for r_ in range(0,64)]))&(weights(Y.WB,Y.WW)[:n][:,[i for i,x_ in enumerate(NB) if x_[:8]=='lowerarm' or x_[:4]=='hand']].sum(1)>.3))[0];tb=cKDTree(V[ab]);P=P.copy()
            for _ in range(4):
                dd,T=tb.query(P,k=5);q_=V[ab][T].mean(1)-P;ex=np.clip(dd[:,0]-(.027 if b=='jacket' else .019),0,1)*.8*np.clip((al-.35)/.3,0,1);P+=nz(q_)*ex[:,None]
                a_=np.zeros_like(P);np.add.at(a_,E[:,0],P[E[:,1]]);np.add.at(a_,E[:,1],P[E[:,0]]);P+=(a_/dg-P)*.3*(ex>0)[:,None]
        nn=np.zeros_like(P);k=np.cross(P[Fq[:,2]]-P[Fq[:,0]],P[Fq[:,3]]-P[Fq[:,1]])
        for i in range(4):np.add.at(nn,Fq[:,i],k)
        nn=nz(nn);d0=d
        if str(z['kind'])!='shoes':    # (the cloth follows the flesh, a little smoother; never under it)
            for _ in range(6):
                a=np.zeros_like(d)
                for j in range(len(d)):np.add.at(a[j],E[:,0],d[j][E[:,1]]);np.add.at(a[j],E[:,1],d[j][E[:,0]])
                d=d*.5+.5*a/dg
            k=np.maximum(((d0-d)*nn).sum(-1,keepdims=True),0);d=d+nn*k*.9
        if str(z['kind'])!='shoes':    # (on every person at least 6 mm outside the skin under it: a waistband the flesh came through)
            bf=np.array([[q[0],q[1],q[2]] for q in Y.F]);wz=H[I('spine01')][2];lo=np.where(P[:,2]<wz+.06,.013,.006) if str(z['kind'])=='top' else np.where(P[:,2]>P[:,2].max()-.07,.0105,.006) if float(z['hemz'])>0 and str(z['kind'])=='bottom' else .006      # (a top over the waistband, the waistband close to the waist)
            bk=np.clip((P[:,2]-P[:,2].max()+.09)/.03,0,1)
            for j in range(len(d)):
                X_=V+D[j,:n];bn=np.zeros_like(X_);kk=np.cross(X_[bf[:,1]]-X_[bf[:,0]],X_[bf[:,2]]-X_[bf[:,0]])
                for i in range(3):np.add.at(bn,bf[:,i],kk)
                bn=nz(bn)
                for _ in range(2):
                    C=P+d[j];T=cKDTree(X_).query(C,k=8)[1];nn_=nz(bn[T].sum(1));gap=((C[:,None]-X_[T[:,:4]])*nn_[:,None]).sum(-1).min(1);d[j]+=nn_*np.clip(lo-gap,0,.03)[:,None]
                    if str(z['kind'])=='bottom':d[j]-=nn_*(np.clip(gap-(.0125 if float(z['hemz'])>0 else .009),0,.01)*bk)[:,None]
        if str(z['kind']) in('top','dress'):      # (over the chest the cloth spans smoothly, it never clings to the skin's relief)
            tr_=Y.reg(1);tz=H[I('spine03')][2];q_=tr_[(V[tr_,0]>.04)&(V[tr_,2]>tz-.09)&(V[tr_,2]<tz+.09)];ap=V[q_[V[q_,1].argmin()]];r_=np.minimum(np.linalg.norm(P-ap,axis=1),np.linalg.norm(P-ap*[-1,1,1],axis=1));kw=np.clip((.095-r_)/.045,0,1)[:,None]
            for j in range(len(d)):
                C=P+d[j];C0=C.copy()
                for _ in range(40):a=np.zeros_like(C);np.add.at(a,E[:,0],C[E[:,1]]);np.add.at(a,E[:,1],C[E[:,0]]);C=C+(a/dg-C)*.6*kw
                # (then out again, as one soft dome, until all of it stands 7 mm clear of the skin)
                X_=V+D[j,:n];bq=np.zeros_like(X_);kk=np.cross(X_[bf[:,1]]-X_[bf[:,0]],X_[bf[:,2]]-X_[bf[:,0]])
                for i in range(3):np.add.at(bq,bf[:,i],kk)
                bq=nz(bq);n_=nz(nn);tb=cKDTree(X_)
                for _ in range(3):
                    T=tb.query(C,k=10)[1];g_=((C[:,None]-X_[T])*nz(bq[T].sum(1))[:,None]).sum(-1).min(1);f=np.clip(.007-g_,0,.03)*(kw[:,0]>0)
                    for it in range(14):a=np.zeros(len(f));np.add.at(a,E[:,0],f[E[:,1]]);np.add.at(a,E[:,1],f[E[:,0]]);a/=dg[:,0];f=np.maximum(f,a) if it<8 else .5*f+.5*a
                    C=C+n_*f[:,None]
                d[j]=C-P
        if str(z['kind'])=='top':      # (the arms hang by the sides nearly always: the cloth there lies pressed to the body, on every person)
            gw=weights(z['b'],z['w']);tw=gw[:,[i for i,x_ in enumerate(NB) if x_[:5] in('spine','pelvi','thigh')]].sum(1);ua=H[I('upperarm_L')][2];tv=Y.reg(1,18,19)
            for j in range(len(d)):
                C=P+d[j];X_=V+D[j,:n];bq=np.zeros_like(X_);kk=np.cross(X_[bf[:,1]]-X_[bf[:,0]],X_[bf[:,2]]-X_[bf[:,0]])
                for i in range(3):np.add.at(bq,bf[:,i],kk)
                bq=nz(bq);T=tv[cKDTree(X_[tv]).query(C,k=6)[1]];n_=nz(bq[T].sum(1));g_=((C[:,None]-X_[T])*n_[:,None]).sum(-1).min(1);side=np.clip((np.abs(n_[:,0])-.42)/.35,0,1);side=side*side*(3-2*side)
                f=np.clip(g_-.017,0,.08)*.9*side*np.clip((tw-.5)/.4,0,1)*np.clip((ua-.045-C[:,2])/.05,0,1)
                for _ in range(10):a=np.zeros(len(f));np.add.at(a,E[:,0],f[E[:,1]]);np.add.at(a,E[:,1],f[E[:,0]]);f=np.minimum(.5*f+.5*a/dg[:,0],np.clip(g_-.015,0,1))
                d[j]-=n_*f[:,None]
        W_=weights(z['b'],z['w'])
        for tk in ((0,1) if b in TUCK[s] and ':' not in g else (0,)):
            P1,d1,F1,U1,W1=P,d,Fq,uv,W_
            if tk:P1,d1,F1,U1,W1=tucked(P,d,Fq,uv,W_,V,D[:,:n],H,bf)
            if str(z['kind'])!='shoes':P1,d1,F1,U1,W1=turned(P1,d1,F1,U1,W1,.0011 if str(z['fab'])=='lycra' else .0032 if str(z['fab']) in('fleece','denim') else .0022)
            PK.append((P1,d1,F1,U1,W1))
        hid_=z['hide'].copy()
        if str(z['kind']) in('top','dress'):hid_[tr_[np.minimum(np.linalg.norm(V[tr_]-ap,axis=1),np.linalg.norm(V[tr_]-ap*[-1,1,1],axis=1))<.052]]=True      # (covered by any top: that skin is taken out)
        for tk,(P,d,Fq,uv,W_) in enumerate(PK):
          if str(z['kind']) in('top','dress','bottom') and (str(z['kind'])!='bottom' or float(z['hemz'])>0) and not tk:
            W_,pr=hemmed(P,W_,V,H,str(z['kind']),float(z['hemz'])>0)
          else:pr=None
          Ft,Ut=tri(Fq,uv);q=dict(lift=float(z['lift'])) if g in SHOE else dict(hem=pr) if pr else {}
          put(g.replace(':','_')+('_in' if tk else ''),str(z['kind']),P,Ft,Ut,W_,d,str(z['fab']),g if g in SHOE else f'{s}_{g.replace(":","_")}',hide=hid_,lod=max(260,int(len(Ft)*.30)),**q)
    # (any top hangs outside any trousers or skirt, on every person)
    def nrm(Q,F):
        o=np.zeros_like(Q);k=np.cross(Q[F[:,1]]-Q[F[:,0]],Q[F[:,2]]-Q[F[:,0]])
        for i in range(3):np.add.at(o,F[:,i],k)
        return nz(o)
    bt=[x['m'][0] for x in X.values() if x['kind']=='bottom']
    for xn,x in X.items():
        if x['kind']!='top' or xn.endswith('_in'):continue
        m=x['m'][0];lowp=np.where(m['P'][:,2]<max(b['P'][:,2].max() for b in bt)+.01)[0]
        if not len(lowp):continue      # (a cropped top that ends above every waistband)
        F_=m['F'];E_=np.unique(np.sort(np.concatenate([F_[:,[0,1]],F_[:,[1,2]],F_[:,[2,0]]]),1),axis=0);de=np.maximum(np.bincount(E_.ravel(),minlength=len(m['P'])),1)
        for j in range(len(D)):
            for _ in range(2):      # (how far each point must go, spread softly over the cloth: no ridge along the waistband)
                C_=m['P']+m['D'][j];C=C_[lowp];r=np.zeros(len(C_));Xb=V+D[j,:n];nb=nrm(Xb,np.array([[q[0],q[1],q[2]] for q in Y.F]))[cKDTree(Xb).query(C)[1]]      # (outward as the body is there: a waistband's rolled edge points anywhere)
                for b in bt:
                    Q=b['P']+b['D'][j];dd,T=cKDTree(Q).query(C,k=3);g_=((C[:,None]-Q[T])*nb[:,None]).sum(-1).min(1);ok=(dd[:,0]<.06)&(C[:,2]<Q[:,2].max()+.01);r[lowp]=np.maximum(r[lowp],np.clip(.004-g_,0,.025)*ok)
                f=r.copy()
                for _ in range(60):
                    a=np.zeros(len(r));np.add.at(a,E_[:,0],f[E_[:,1]]);np.add.at(a,E_[:,1],f[E_[:,0]]);f=np.maximum(r,a/de)
                for _ in range(6):
                    a=np.zeros(len(r));np.add.at(a,E_[:,0],f[E_[:,1]]);np.add.at(a,E_[:,1],f[E_[:,0]]);f=.4*f+.6*a/de
                f*=np.clip((m['P'][lowp,2].max()+.16-m['P'][:,2])/.14,0,1);f*=np.clip((m['W'][:,[i for i,x_ in enumerate(NB) if x_[:5] in('spine','pelvi','thigh')]].sum(1)-.5)/.4,0,1);m['D'][j]+=nrm(C_,F_)*f[:,None]
    P_,F_,U_,w_,d_=waist_belt(s,X,V,D[:,:n],H);put('belt','belt',P_,F_,U_,w_,d_,'leather','acc',lod=150)
    # eyes, lashes
    E_=json.load(open(W+'eye.json'));ev=np.array(E_['V'])*.0118;ef=E_['F'];eu=np.array(E_['uv']);eu[:,1]=1-eu[:,1];P=[];F=[];U=[];w=[];dl=[]
    for k,S_ in enumerate('LR'):
        o=len(ev)*k;P.append(ev+H[I('eye_'+S_)]);dl.append(np.repeat(D[:,n+k][:,None],len(ev),1));x=np.zeros((len(ev),len(NB)));x[:,NB.index('eye_'+S_)]=1;w.append(x)
        for q in ef:
            for j in range(1,len(q)-1):t=[q[0],q[j],q[j+1]];F.append([o+a for a in t]);U.append(eu[t])
    put('eyes','eyes',np.concatenate(P),np.array(F),np.array(U),np.concatenate(w),np.concatenate(dl,1),'none','eye',lod=120)
    lp_,lf,lb=Y.lashes(s,V,H);nl=150 if s=='F' else 120;up_=np.concatenate([np.arange(0,nl,3),(nl+60)+np.arange(0,nl,3)]);lp_=np.concatenate([lp_[u*5:u*5+5] for u in up_]);lb=sum([list(lb[u*5:u*5+5]) for u in up_],[]);lf=[[a+i*5 for a in t] for i in range(len(up_)) for t in((0,1,3),(0,3,2),(2,3,4))];src=cKDTree(V).query(lp_)[1];x=np.zeros((len(lp_),len(NB)));x[np.arange(len(lp_)),np.array(lb)-1]=1;put('lashes','lashes',lp_,np.array(lf),np.full((len(lf),3,2),.5),x,D[:,src],'none','dark',lod=0,cards=1)
    # hair
    import acc;HD=acc.Head(s);HZ=np.load(W+'hair.npz');hw=np.zeros(len(NB));hw[NB.index('head')]=1;nk=H[I('neck')][2]
    for h in HAS[s]+(['beard','tash'] if f'{s}_beard_P' in HZ.files else []):
        P0,F0,U0,N0,C0=(HZ[f'{s}_{h}_{k}'] for k in 'PFUNC');ms=[];big=h in('straight','wavy','curly','bob','medium')
        for tr,rw in((9000 if big else 6500,10 if h in('curly','wavy') else 8 if big or h in('ponytail','highpony','braid','bun') else 2 if h in('buzz','beard','tash','halfbald') else 3 if h=='crop' else 4),(1300,6 if h=='curly' else 2 if h in('buzz','beard','tash','halfbald') else 3 if h=='crop' else 4)):
            a,f,u,nn=reduce(P0,F0,U0,N0,C0,tr*(.85 if h in('beard','tash') else 1),rw,wmax=1.35 if tr>2000 and h in('buzz','crop','beard','tash','halfbald') else 2.6);p=fit.carry(s,a,V);d=np.array([fit.carry(s,a,V+D[j][:n])-p for j in range(len(D))]);
            if h not in('beard','tash'):d=np.concatenate([d,[fit.carry(s,HD.flat(a,k_),V)-p for k_ in('cap','kippa')]])      # (two more shapes: the hair pressed down under a hat)
            wt=np.tile(hw,(len(p),1));t=np.clip((H[I('head')][2]-.03-p[:,2])/.16,0,1)[:,None]*.75;wt*=1-t;wt[:,NB.index('neck')]+=t[:,0]*.45;wt[:,NB.index('spine03')]+=t[:,0]*.55;x,y,z=R['hair'];ms.append(dict(P=p,F=f,U=((u*.99+.005)*z+[x,y])[f]/4096,W=wt,D=d,N=nn))
        X[h]=dict(kind='beard' if h in('beard','tash') else 'hair',fab='none',m=ms)
    if os.path.exists(W+f'acc_{s}.npz'):
        A=np.load(W+f'acc_{s}.npz',allow_pickle=True)['a'].item()
        for k,a in A.items():
            P=a['P'];src=cKDTree(V).query(P)[1];d=np.array([fit.carry(s,a['P0'],V+D[j][:n])-P for j in range(len(D))]) if a.get('head') else D[:,src]*.9
            put(k,a['kind'],P,a['F'],a['U'],a['W'],d,a['fab'],'acc',lod=max(120,len(a['F'])//3))
    np.savez(W+'lodin.npz',**L);subprocess.run([W+'bl/blender','-b','--python',os.path.dirname(os.path.abspath(__file__))+'/lod.py','--',W+'lodin.npz',W+f'lod_{s}.npz'],stdout=subprocess.DEVNULL,check=True) if 0 else None
    np.savez(W+f'lodin_{s}.npz',**L);import pickle;pickle.dump((X,hides),open(W+f'parts_{s}.pkl','wb'));print(s,len(X),'parts',len(hides),'hide sets',{k:[len(m['F']) for m in v['m']] for k,v in X.items()},flush=True)
if __name__=='__main__':
    c=sys.argv[1];s=sys.argv[2] if len(sys.argv)>2 else None
    if c=='atlas':atlas()
    if c=='people':people(s)
    if c=='parts':parts(s)
