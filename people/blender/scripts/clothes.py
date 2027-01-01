# the garments: cut over the body's own points (so they follow every shape and bone), then hung on it by Blender's cloth solver.
#   run: PW=work blender -b --python clothes.py -- M tee jeans ...      -> work/cl_M_tee.npz
#   coarse: P (points), F (quads), src (the body point of each), uv per corner; fine: one subdivision, as the solver left it
import bpy,os,sys,json,numpy as np,bmesh
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));W=os.environ['PW']+'/'
import body as Y
nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12);I=Y.I;FL=[[int(v) for v in q if v>=0] for q in Y.F]
ARM=(20,21);FORE=(11,12);LEG=(23,24);SHIN=(15,16)
def info(s,V,H):
    J=lambda n:H[I(n)];c={};c['H']=V[:,2].max();c['waist']=J('spine01')[2];c['hip']=J('thigh_L')[2];c['knee']=J('calf_L')[2];c['ank']=J('foot_L')[2];c['neck']=J('neck');c['J']=J
    p=Y.reg(18);v0=Y.B['VM'];p=p[(np.abs(v0[p,0])<.004)];c['cr']=V[p[V[p][:,2].argmin()],2];return c
def along(V,H,S,a,b):    # 0 at joint a, 1 at joint b, over 1 past it
    A,B=H[I(a+S)],H[I(b+S)];d=B-A;return (V-A)@d/(d@d)
# a garment: which regions, where it is cut (a field that is negative inside), how loose, and how it is hung
def spec(n,s,V,H):
    c=info(s,V,H);x,y,z=V.T;al=np.where(x>0,along(V,H,'L','upperarm_','lowerarm_'),along(V,H,'R','upperarm_','lowerarm_'));fo=np.where(x>0,along(V,H,'L','lowerarm_','hand_'),along(V,H,'R','lowerarm_','hand_'));nk=c['neck'];k=c['H']/1.76
    def collar(r,dz,front):q=(V-nk-[0,-.012*k,dz*k])*[1,1.0,1.25 if front>1 else 1];return r*k*(1+(front-1)*np.clip(-(y-nk[1])/.07,0,1))-np.linalg.norm(q,axis=1)
    sh=lambda w:np.where(z>H[I('upperarm_L')][2]-.10*k,np.abs(x)-w*k,-1)        # (an armhole)
    chin=z-(nk[2]+.05*k)
    T=dict(reg=(1,17,19,18)+ARM+FORE,ease=.016,size=1.04,kind='top',fab='jersey');hem=lambda d:(c['hip']-d*k)-z;arm=(np.abs(x)>.17*k)
    M=s=='M';sl=lambda w:np.where(np.isin(np.arange(len(V)),Y.reg(*ARM,*FORE)),w,-1);zn=nk[2]
    def vee(d,w):t=z-(zn-d*k);return np.where((y<nk[1])&(z<zn+.02*k),np.minimum(t,(t*w-np.abs(x))),-1)      # (an open neck)
    def pants(up,lo,**q):return dict(reg=(18,19)+LEG+SHIN+(13,14),cut=[z-(c['hip']+up*k),lo-z],kind='bottom',**q)
    leg=lambda d:c['hip']-(c['hip']-c['knee'])*d
    G={'tee':lambda:dict(T,cut=[chin,hem(.03),collar(.083,-.01,1.10),sl(al-.56)],ease=.014 if M else .007,size=1.07 if M else 1.02),
       'tank':lambda:dict(T,cut=[chin,hem(.015),collar(.098,-.022,1.28),sh(.148 if M else .128),sl(al+.02)],ease=.012 if M else .004,size=1.04 if M else 1.0),
       'crop':lambda:dict(T,cut=[chin,(c['waist']+.02*k)-z,collar(.092,-.018,1.2),sl(al-.28)],ease=.007,size=1.02),
       'sweat':lambda:dict(T,cut=[chin,hem(.03),collar(.080,-.006,1.08),sl(fo-.97)],ease=.022 if M else .018,size=1.09,fab='fleece',stiff=2.,cuff=(.070,.044)),
       'shirt':lambda:dict(T,cut=[chin,hem(.065),collar(.088,-.012,1.0),vee(.085,.36),sl(fo-.95)],ease=.012 if M else .010,size=1.07,fab='poplin',collar=.040,cuff=(.065,.043)),
       'shirts':lambda:dict(T,cut=[chin,hem(.055),collar(.088,-.012,1.0),vee(.095,.40),sl(al-.66)],ease=.015 if M else .011,size=1.08,fab='linen',collar=.041),
       'jacket':lambda:dict(T,cut=[chin,hem(.045),collar(.094,-.012,1.0),vee(.11,.42),sl(fo-.99)],ease=.024,size=1.07,fab='twill',stiff=3.,collar=.046,rib=.055,cuff=(.074,.047)),
       'dress':lambda:dict(T,cut=[chin,(c['hip']+.02*k)-z,collar(.084,-.024,1.36),sh(.130),sl(al+.02)],ease=.005,size=1.02,kind='dress',fab='viscose',ext=(leg(.72),.30,0)),
       'dressl':lambda:dict(T,cut=[chin,(c['hip']+.06*k)-z,collar(.095,-.018,1.15),vee(.10,.35),sl(al-.42)],ease=.009,size=1.03,kind='dress',fab='viscose',ext=(c['knee']-.17*k,.24,0)),
       'skirt':lambda:pants(.100,c['hip']-.0*k,ease=.004,size=1.02,fab='viscose',ext=(leg(.62),.34,0)),
       'skirtl':lambda:pants(.100,c['hip']-.0*k,ease=.004,size=1.02,fab='linen',ext=(c['knee']-.20*k,.26,0)),
       'jeans':lambda:pants(.090,c['ank']-.028*k,ease=.008 if M else .004,size=1.03 if M else 1.01,fab='denim',stiff=2.5,loose=.013 if M else .006,hemr=(.088,.082) if M else (.076,.068)),
       'chinos':lambda:pants(.092,c['ank']-.020*k,ease=.010,size=1.03,fab='twill',stiff=1.5,loose=.016,hemr=(.090,.084)),
       'shorts':lambda:pants(.090,leg(.80 if M else .42),ease=.010 if M else .006,size=1.03,fab='twill',loose=.022 if M else .014),
       'dshorts':lambda:pants(.090,leg(.30),ease=.005,size=1.01,fab='denim',stiff=2.5,loose=.010),
       'trunks':lambda:pants(.070,leg(.66),ease=.010,size=1.05,fab='viscose',loose=.026),
       'leggings':lambda:pants(.115,c['ank']+.030*k,ease=.0022,size=.98,fab='lycra')}
    G=G[n]()
    return G,c
def smooth(X,E,dg,k,fix=None,a=.5):
    for _ in range(k):
        S=np.zeros_like(X);np.add.at(S,E[:,0],X[E[:,1]]);np.add.at(S,E[:,1],X[E[:,0]]);Xn=X*(1-a)+a*S/dg
        if fix is not None:Xn[fix]=X[fix]
        X=Xn
    return X
def normals(P,F):
    n=np.zeros_like(P);F=np.asarray(F);k=np.cross(P[F[:,2]]-P[F[:,0]],P[F[:,3]]-P[F[:,1]])
    for i in range(4):np.add.at(n,F[:,i],k)
    return nz(n)
def cutout(s,n):
    V,H=Y.make(s);g,c=spec(n,s,V,H);f=np.max(np.stack(g['cut']),0);keep=np.isin(Y.FS,g['reg']);fc=np.array([f[q].mean() for q in FL]);keep&=fc<0;F=[q if len(q)==4 else q+[q[0]] for q,k in zip(FL,keep) if k];F=[q for q in F if len(set(q))==4]
    # (the piece that hangs together)
    par=list(range(len(V)))
    def fd(a):
        while par[a]!=a:par[a]=par[par[a]];a=par[a]
        return a
    for q in F:
        for v in q[1:]:par[fd(v)]=fd(q[0])
    r=[fd(q[0]) for q in F];m=max(set(r),key=r.count);F=np.array([q for q,k in zip(F,r) if k==m]);u=np.unique(F);ix=np.full(len(V),-1);ix[u]=np.arange(len(u));F=ix[F];P=V[u].copy();fu=f[u]
    E=np.sort(np.concatenate([F[:,[i,(i+1)%4]] for i in range(4)]),1);E,ct=np.unique(E,axis=0,return_counts=True);dg=np.maximum(np.bincount(E.ravel(),minlength=len(P)),1)[:,None].astype(float);bd=np.unique(E[ct==1]);B=E[ct==1]
    # the edge ring slides over the skin onto the cut itself
    ex=np.where((Y.F>=0).all(1)[:,None],Y.F,Y.F[:,[0,1,2,0]]);Ea=np.unique(np.sort(np.concatenate([ex[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0);nb={}
    for a,b in Ea:nb.setdefault(a,[]).append(b);nb.setdefault(b,[]).append(a)
    for i in bd:
        v=u[i];best=None
        for w in nb[v]:
            if f[v]*f[w]<0:t=f[v]/(f[v]-f[w]);d=abs(t);best=(d,V[v]+(V[w]-V[v])*t) if best is None or d<best[0] else best
        if best:P[i]=best[1]
    # (the cut runs smooth: a neckline, a strap or a hem has no teeth; each point keeps its height over the skin)
    N0=normals(P,F);Q=P.copy();vee_=n in('shirt','shirts','jacket','dressl')
    sm_=[]
    for l in loops(B):
        if len(l)<6 or vee_ and P[l][:,2].mean()>c['neck'][2]-.12*c['H']/1.76 and abs(P[l][:,0].mean())<.02:continue
        X=P[l].copy()
        for _ in range(14):X+=(.5*(np.roll(X,1,0)+np.roll(X,-1,0))-X)*.5
        d=X-P[l];d-=N0[l]*(d*N0[l]).sum(1,keepdims=True);Q[l]=P[l]+d;sm_+=l
    fx=np.zeros(len(P),bool);fx[bd]=True;nr=np.zeros(len(P),bool);nr[sm_]=True
    for _ in range(2):nr[np.unique(E[(nr[E[:,0]]|nr[E[:,1]])])]=True
    for _ in range(6):
        a_=np.zeros_like(Q);np.add.at(a_,E[:,0],Q[E[:,1]]);np.add.at(a_,E[:,1],Q[E[:,0]]);d=a_/dg-Q;d-=N0*(d*N0).sum(1,keepdims=True);Q+=d*.5*(nr&~fx)[:,None]
    P=Q
    return s,g,c,V,H,F,u,P,E,dg,bd,B
def grown(P,F,E,dg,bd,g,c,u,V):    # the cloth's first shape: over the skin's high points, looser where it falls free
    S=smooth(P.copy(),E,dg,10 if g['fab']=='lycra' else 26,fix=bd);N=normals(P,F);N=nz(smooth(N,E,dg,10));d=((P-S)*N).sum(1)
    up=bd[P[bd,2]>c['hip']+.30*c['H']/1.76];dn_=np.linalg.norm(P[up]-c['neck'],axis=1);up=up[dn_<.17] if g['kind']!='bottom' else up[:0]
    for _ in range(1 if g['kind']=='top' else 2):m=d.copy();np.maximum.at(m,E[:,0],d[E[:,1]]);np.maximum.at(m,E[:,1],d[E[:,0]]);d=m
    o=np.maximum(smooth(d[:,None],E,dg,5),0)+g['ease'];z=P[:,2]
    if g['kind']=='top':o+=(.012*np.clip((c['hip']+.13-z)/.08,0,1))[:,None]
    if g.get('rib'):zl=c['hip']-.045*c['H']/1.76;f_=np.clip((z-zl-g['rib'])/.05,0,1)[:,None];o=o*f_+np.minimum(o,.013)*(1-f_)+.010*np.exp(-((z-zl-g['rib']-.045)/.035)**2)[:,None]      # (gathered into a knitted band, full above it)
    c['open']=up
    if len(up):    # (the neckline lies on the skin)
        t=np.clip(np.linalg.norm(P[:,None]-P[up][None],axis=2).min(1)/.055,0,1)[:,None];t=t*t*(3-2*t);return P*(1-t)+(S+N*o)*t+normals(P,F)*(1-t)*(.0045 if not g.get('collar') else .008)
    if g.get('loose'):o+=(g['loose']*np.clip((c['cr']-z)/.12,0,1)*np.clip(1-.35*np.clip((c['knee']-z)/.3,0,1),0,1))[:,None]
    if g['kind']=='bottom':
        t=np.clip((z-z.max()+.055)/.03,0,1)[:,None];return (S+N*o)*(1-t)+(P+N*(.0035+.35*np.maximum(o-.004,0)*.3))*t
    return S+N*o
def slender(G,u,H,V,g,s):    # sleeves and legs narrow towards the cuff
    f=1 if s=='M' else .88
    for S in ('_L','_R'):
        for regs,a,b,e,rs in ((ARM+FORE,'lowerarm','hand','upperarm',g.get('cuff')),(LEG+SHIN+(13,14),'calf','foot','thigh',g.get('hemr'))):
            if not rs:continue
            A,B=H[I(a+S)],H[I(b+S)];d=B-A;m=np.isin(u,Y.reg(*regs))&((V[u,0]>0)==(S=='_L'));t=(G-A)@d/(d@d);ax=A+np.outer(t,d);q=G-ax;r=np.linalg.norm(q,axis=1);rm=np.interp(t,[-.25,.1,.95,1.2],[.3,rs[0]*f,rs[1]*f,rs[1]*f]);k=np.minimum(1,rm/r);m&=t>-.25;G=np.where(m[:,None],ax+q*k[:,None],G)
    if g.get('cuff'):
        for S in ('_L','_R'):A,B=H[I('upperarm'+S)],H[I('lowerarm'+S)];d=B-A;m=np.isin(u,Y.reg(*ARM,*FORE))&((V[u,0]>0)==(S=='_L'));t=(G-A)@d/(d@d);ax=A+np.outer(t,d);q=G-ax;r=np.linalg.norm(q,axis=1);rm=np.interp(t,[.1,.5,1.],[.25,(g['cuff'][0]+.012)*f,(g['cuff'][0]+.004)*f]);G=np.where((m&(t<1.05)&(t>.1))[:,None],ax+q*np.minimum(1,rm/r)[:,None],G)
    return G
def loops(B):
    nb={}
    for a,b in B:nb.setdefault(int(a),[]).append(int(b));nb.setdefault(int(b),[]).append(int(a))
    L=[];seen=set()
    for s0 in nb:
        if s0 in seen:continue
        l=[s0];seen.add(s0);p=s0
        while 1:
            q=[w for w in nb[p] if w not in seen]
            if not q:break
            p=q[0];seen.add(p);l.append(p)
        L.append(l)
    return L
def extend(s,g,c,V,G,F,wb,ww,src,bd,B):    # a skirt under the waist, a collar over the neck: new rows on the cut's own edge
    L=loops(B);P=list(G);FF=F.tolist();wb=list(wb);ww=list(ww);src=list(src);tag=[0]*len(F)
    def row(pts,ids,wn,sr,t,l0,closed=True):
        i0=len(P);P.extend(pts);wb.extend(wn[0]);ww.extend(wn[1]);src.extend(sr);n=len(pts)
        for i in range(n if closed else n-1):
            j=(i+1)%n;q=[l0[i],l0[j],i0+j,i0+i];FF.append(q if flip else q[::-1]);tag.append(t)
        return list(range(i0,i0+n))
    # (which way round the edge runs, so that the new faces look outwards too)
    def turn(l):
        e=(l[0],l[1])
        for q in F:
            q=list(q)
            for i in range(4):
                if (q[i],q[(i+1)%4])==e:return True
                if (q[(i+1)%4],q[i])==e:return False
    if g.get('ext'):
        zh,fl,_=g['ext'];l=min(L,key=lambda l:G[l][:,2].mean());flip=not turn(l);p=G[l];z0=p[:,2].mean();ce=np.array([0,p[:,1].mean()]);d=p[:,:2]-ce;r=np.linalg.norm(d,axis=1);d/=r[:,None];n=int(round((z0-zh)/.030));ids=l;leg=Y.reg(18,*LEG,*SHIN);r1=r.copy();tI=[I('thigh_L'),I('thigh_R'),I('pelvis'),I('calf_L'),I('calf_R')]
        for i in range(1,n+1):
            f=i/n;zz=p[:,2]*(1-f)**2+(1-(1-f)**2)*(z0+(zh-z0)*f) if 0 else p[:,2]+(zh-p[:,2])*f;zm=zz.mean();m=leg[np.abs(V[leg,2]-zm)<.022];q=V[m][:,:2]-ce;h=(q@d.T).max(0) if len(m) else r1*0;r1=np.maximum(r1+(z0-zh)/n*fl*(.55 if g['kind']!='bottom' else .7),h+.024);Q=np.concatenate([ce+d*r1[:,None],zz[:,None]],1)
            a=np.clip((z0-zm)/.22,0,1)*.9;lft=np.clip(.5+Q[:,0]/.16,0,1);k2=np.clip((c['knee']+.05-zm)/.16,0,1)*.6
            W4=np.stack([a*lft*(1-k2),a*(1-lft)*(1-k2),1-a+0*lft,a*k2*lft,a*k2*(1-lft)],1);o=np.argsort(-W4,1)[:,:4];w=np.take_along_axis(W4,o,1);w/=w.sum(1,keepdims=True);sr=[int(leg[np.linalg.norm(V[leg]-x,axis=1).argmin()]) for x in Q];ids=row(Q,None,(np.array(tI)[o],w),sr,1,ids)
    if g.get('collar'):
        l=max(L,key=lambda l:G[l][:,2].max());p=G[l];i=p[:,2].argmin();l=l[i:]+l[:i];flip=turn(l)==False;p=G[l];nk=c['neck'];h=g['collar'];lo=p[:,2].min();fz=p[:,2]-lo;t=np.clip((fz-.002)/.020,0,1)[:,None];tip=np.exp(-((fz-.026)/.017)**2)[:,None]
        o=p-np.array([0,nk[1],0]);o[:,2]=0;o=nz(o);up=np.array([0,0,1.]);w=(np.array([wb[j] for j in l]),np.array([ww[j] for j in l]));sr=[src[j] for j in l];ids=l
        fw=nz(np.stack([np.sign(p[:,0])*np.ones(len(p)),-.35*np.ones(len(p)),0*t[:,0]],1));o=nz(o*t+fw*(1-t))
        for a_,b_ in((.52,-.002),(.90,.000),(.89,.008),(.30,.0145),(-.52,.0225)):
            a_=a_ if a_>0 else -(.56+.62*tip)      # (the leaf ends in a point in front)
            Q=p+(up*h*a_*t+o*b_*t)+o*(h*.45*(1-np.minimum(a_,1))*(1-t)*.9+.003*(a_<.9))*(1-t)*np.clip((p[:,2:3]-lo)/.01,0,1);ids=row(Q,None,w,sr,2,ids)
    F2=np.array(FF);E=np.sort(np.concatenate([F2[:,[i,(i+1)%4]] for i in range(4)]),1);E,ct=np.unique(E,axis=0,return_counts=True);P=np.array(P);dg=np.maximum(np.bincount(E.ravel(),minlength=len(P)),1)[:,None].astype(float)
    return P,F2,np.array(wb),np.array(ww),np.array(src),E,dg,np.unique(E[ct==1]),E[ct==1],np.array(tag)
def hides(V,c,g,u,F,bd):    # the body's points nobody sees under it: three rows in from the edges, never by the neck
    S=u[F];inn=set(u.tolist());ed=set(u[bd].tolist())
    for _ in range(3):inn-=ed;ed={int(v) for q in S if ed&set(q.tolist()) for v in q}
    h=np.zeros(len(V),bool);h[list(inn)]=True;e=V[u[bd]];h&=np.array([np.linalg.norm(e-v,axis=1).min()>.045 if k else False for v,k in zip(V,h)])
    if g.get('ext'):h|=np.isin(np.arange(len(V)),Y.reg(18,*LEG,*SHIN))&(V[:,2]>g['ext'][0]+.05)&(V[:,2]<c['hip']+.03)
    return h
def unwrap(ob,F,P,parts):
    bm=bmesh.new();bm.from_mesh(ob.data);bm.faces.ensure_lookup_table()
    for e in bm.edges:
        if len(e.link_faces)==2 and parts[e.link_faces[0].index]!=parts[e.link_faces[1].index]:e.seam=True
    bm.to_mesh(ob.data);bm.free();bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.02);bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(margin=.018,rotate=True);bpy.ops.object.mode_set(mode='OBJECT');a=np.empty(len(ob.data.loops)*2,np.float32);ob.data.uv_layers.active.data.foreach_get('uv',a);return a.reshape(-1,2)
def yoke(o,t,g,X,H):      # (a top is cut to the shoulders and the upper chest, its room is lower down: no gathers hang from the neckline)
    if g['kind'] not in('top','dress'):return
    z0=H[I('upperarm_L')][2];w=np.clip((X[:,2]-(z0-.17))/.11,0,1);w=w*w*(3-2*w);v=o.vertex_groups.new(name='yoke');[v.add([int(i)],float(w[i]),'REPLACE') for i in np.where(w>0)[0]];t.vertex_group_shrink='yoke';t.shrink_max=.004
def sleeves(X,X0,g,H,s,arm):      # (the cloth hung from arms held out: brought in to a sleeve's width all round, close at the cuff)
    X=X.copy();f=1 if s=='M' else .88
    for S in('_L','_R'):
        A,B,C=(H[I(n+S)] for n in('upperarm','lowerarm','hand'));x0=abs(A[0])+.02
        for P0,P1,t0,t1,r0,r1 in((A,B,.25,1.,g['cuff'][0]*f*1.12,g['cuff'][0]*f*.97),(B,C,0.,1.25,g['cuff'][0]*f*.97,g['cuff'][1]*f)):
            d=P1-P0;t=(X0-P0)@d/(d@d);own=(np.sign(X0[:,0])==np.sign(A[0]))&(np.abs(X0[:,0])>x0)&(np.linalg.norm(X0-P0-np.outer(t,d),axis=1)<.14)&(t>t0)&(t<=t1)&arm      # (which cloth is this stretch of sleeve, as it was cut)
            t2=np.clip((X-P0)@d/(d@d),t-.12,t+.12);ax=P0+np.outer(t2,d);q=X-ax;q=q-np.outer(q@d/(d@d),d);r=np.linalg.norm(q,axis=1);m=own;rm=r0+(r1-r0)*np.clip(t,0,1);k=np.where(r>rm,(rm+np.minimum((r-rm)*.12,.008))/np.maximum(r,1e-6),1.);k=1-(1-k)*np.clip((t-t0)/.2 if t0>0 else 1+0*t,0,1);X[m]=(ax+q*k[:,None])[m]
    return X
def solve(s,n,frames=36):
    s,g,c,V,H,F,u,P,E,dg,bd,B=cutout(s,n);G=slender(grown(P,F,E,dg,bd,g,c,u,V),u,H,V,g,s)
    hid=hides(V,c,g,u,F,bd);wb,ww=Y.WB[u],Y.WW[u];tag=np.zeros(len(F),int);u0=u
    if g.get('ext') or g.get('collar'):G,F,wb,ww,u,E,dg,bd,B,tag=extend(s,g,c,V,G,F,wb,ww,u,bd,B);P=G
    # starts with the arms a little raised and comes down with them: that is where a sleeve's folds come from
    r={}
    bare=g['kind']!='bottom' and not np.isin(np.arange(len(V)),Y.reg(*ARM))[u].sum()>120
    if bare:r={}
    elif g['kind']!='bottom':r={'upperarm_L':Y.rotm((0,1,0),-np.radians(24)),'upperarm_R':Y.rotm((0,1,0),np.radians(24)),'lowerarm_L':Y.rotm((0,1,0),-np.radians(6)),'lowerarm_R':Y.rotm((0,1,0),np.radians(6))}
    elif g.get('ext'):r={}
    else:r={'calf_L':Y.rotm((1,0,0),np.radians(16)),'calf_R':Y.rotm((1,0,0),np.radians(16)),'thigh_L':Y.rotm((1,0,0),-np.radians(9)),'thigh_R':Y.rotm((1,0,0),-np.radians(9))}
    V1,_,M=Y.pose(V,H,r);M=np.stack(M);H1=Y.pose(V,H,r)[1];G1=np.zeros_like(G)
    for k in range(4):b=wb[:,k];G1+=ww[:,k:k+1]*(np.einsum('vij,vj->vi',M[b],G-H[b])+H1[b])
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.frame_start=1;sc.gravity=(0,0,-6);sc.frame_end=frames
    Vc=V.copy()
    if g['kind']=='top':    # (room for the trousers' waist under a shirt)
        bn=np.zeros_like(V);e4=Y.F[(Y.F>=0).all(1)];bn=normals(V,e4);r_=.019*np.clip((c['hip']+.13-V[:,2])/.03,0,1)*np.isin(np.arange(len(V)),Y.reg(1,18,19,*LEG));V1=V1+bn*r_[:,None];Vc=V+bn*r_[:,None]
    elif c['ank']>P[:,2].min():    # (and for the shoe under a trouser leg)
        bn=normals(V,Y.F[(Y.F>=0).all(1)]);fx=H[I('foot_L')][1];r_=(.007+.012*np.clip((fx-V[:,1])/.03,0,1))*np.clip((.135-V[:,2])/.03,0,1);V1=V1+bn*r_[:,None];Vc=V+bn*r_[:,None]
    b=bpy.data.meshes.new('body');b.from_pydata(V1.tolist(),[],FL);bo=bpy.data.objects.new('body',b);sc.collection.objects.link(bo);bo.shape_key_add(name='a');k=bo.shape_key_add(name='b');k.data.foreach_set('co',Vc.astype(np.float32).ravel())
    for f,v in((1,0.),(3,0.),(20,1.)):k.value=v;k.keyframe_insert('value',frame=f)
    bo.modifiers.new('c','COLLISION');bo.collision.thickness_outer=.0035;bo.collision.cloth_friction=14;bo.collision.damping=.6
    def obj(nm,Q):
        m=bpy.data.meshes.new(nm);m.from_pydata(Q.tolist(),[],F.tolist());o=bpy.data.objects.new(nm,m);sc.collection.objects.link(o);return o
    o=obj('cloth',G1);N=normals(G,F);co=nz(N);cen=P[F].mean(1);fn=nz(np.cross(G[F[:,2]]-G[F[:,0]],G[F[:,3]]-G[F[:,1]]));src=u[F];fsr=np.array([np.bincount(a,minlength=2).argmax() for a in np.zeros((len(F),4),int)])
    # the pattern's pieces: front and back, sleeves and legs apart
    side=(smooth(N,E,dg,6)[F].mean(1)[:,1]>0).astype(int);lim=np.isin(Y.FS[[0]],[0])[0]
    fsv=np.zeros(len(V),int)
    for q,f in zip(FL,Y.FS):
        if f in ARM+FORE:fsv[q]=1 if V[q[0],0]>0 else 2
    sl=np.array([np.bincount(fsv[a],minlength=3).argmax() for a in src]);part=side+2*sl
    if g['kind']=='bottom':part=side+(0 if g.get('ext') else 2*(cen[:,0]>0))
    if g['kind']!='bottom' and sl.any():part=np.where(sl>0,10+sl+0*side,side);      # (a sleeve is one piece: its seam runs underneath)
    if g['kind']!='bottom':
        for S,q in((1,'_L'),(2,'_R')):
            a=H[I('upperarm'+q)];d=nz(H[I('lowerarm'+q)]-a);dn=nz(np.array([0,0,-1.])-d*(-d[2]));yy=np.cross(d,dn);m=sl==S;w=cen[m]-a;part[m]=part[m]*10+((w@yy)>0)*((w@dn)>-.0)*1
    part=np.where(tag==2,900,part)
    uv=unwrap(o,F,G,part)
    cen0=G[F].mean(1);lay=np.repeat(part,4)
    sub=o.modifiers.new('s','SUBSURF');sub.levels=sub.render_levels=int(os.environ.get('LV',1));sub.boundary_smooth='PRESERVE_CORNERS';sub.uv_smooth='NONE'
    bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='s');m=o.data;nf=len(m.vertices);a=np.empty(nf*3,np.float32);m.vertices.foreach_get('co',a);fine0=a.reshape(-1,3).copy();FF=np.array([list(p.vertices) for p in m.polygons]);a=np.empty(len(m.loops)*2,np.float32);m.uv_layers.active.data.foreach_get('uv',a);fuv=a.reshape(-1,2).copy()
    # pins: a waistband holds; a shirt hangs from its collar
    vg=o.vertex_groups.new(name='pin');z=fine0[:,2];top=z.max()
    if g['kind']=='bottom':w=np.clip((z-(c['hip']+.055))/.03,0,1)
    else:w=np.clip(1-(np.linalg.norm(fine0-np.array(c['neck'])-[0,0,.0],axis=1)-.088-(.05 if g.get('collar') else 0))/.02,0,1)*.75
    if g.get('rib'):w=np.maximum(w,np.clip((z.min()+g['rib']+.008-z)/.010,0,1)*(np.abs(fine0[:,0])<.235*c['H']/1.76)*.95)
    if bare:w=np.maximum(w,np.clip((z-(H[I('upperarm_L')][2]-.055))/.03,0,1)*.9)
    if len(c.get('open',[])):w=np.maximum(w,np.clip(1.5-np.linalg.norm(fine0[:,None]-G[c['open']][None],axis=2).min(1)/.014,0,1)*.95)
    for i in np.where(w>0)[0]:vg.add([int(i)],float(w[i]),'REPLACE')
    if g['fab']!='lycra':
        cl=o.modifiers.new('cl','CLOTH');t=cl.settings;st=g.get('stiff',1.);t.quality=6;t.mass=.22*st**.3;t.tension_stiffness=t.compression_stiffness=60*st;t.shear_stiffness=14*st;t.bending_stiffness=.35*st**1.6;t.tension_damping=t.compression_damping=12;t.air_damping=2.2;t.vertex_group_mass='pin';t.pin_stiffness=1.;t.shrink_min=1-g['size'];yoke(o,t,g,fine0,H);cs=cl.collision_settings;cs.collision_quality=2;cs.distance_min=.0035;cs.use_self_collision=False;cs.self_distance_min=.003;cs.self_friction=5;cl.point_cache.frame_end=frames
        for f in range(1,frames+1):sc.frame_set(f)
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;a=np.empty(len(e.vertices)*3,np.float32);e.vertices.foreach_get('co',a);fine=a.reshape(-1,3).astype(float)
    else:fine=fine0+0;  # (tights: no folds)
    if g['fab']=='lycra':fine=np.concatenate([G,fine0[len(G):]]) if False else fine0
    if g.get('cuff'):ids=[I(q_+e_) for q_ in('upperarm','lowerarm','hand') for e_ in('_L','_R')];aw=(np.isin(wb,ids)*ww).sum(1);fine=sleeves(fine,fine0,g,H,s,np.concatenate([aw[np.linalg.norm(fine0[i_:i_+4000,None]-G[None],axis=2).argmin(1)] for i_ in range(0,nf,4000)])>.5)
    nc=len(G);ED=np.unique(np.sort(np.concatenate([FF[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0);df=np.maximum(np.bincount(ED.ravel(),minlength=nf),1)[:,None].astype(float);soft=smooth(fine.copy(),ED,df,1,a=.35)
    if g['fab']=='lycra':soft=fine
    mv=np.linalg.norm(fine-fine0,axis=1);print(s,n,'uv use',round(float(np.abs(np.cross(uv.reshape(-1,4,2)[:,2]-uv.reshape(-1,4,2)[:,0],uv.reshape(-1,4,2)[:,3]-uv.reshape(-1,4,2)[:,1])).sum()/2),2),'faces',len(F),'fine',len(FF),'moved mm',np.round(np.percentile(mv,[50,99])*1000,1),'hem z',np.round(fine[:,2].min(),3),flush=True)
    # (it must cover what it hides: a garment that slid off is thrown away and never photographed)
    hv=V[hid][::3];far=np.array([np.linalg.norm(fine[::2]-v,axis=1).min() for v in hv]);
    if np.percentile(far,98)>(.16 if g.get('ext') else .075) or not np.isfinite(fine).all():print(s,n,'BAD: does not cover',np.percentile(far,98));os.path.exists(W+f'cl_{s}_{n}.npz') and os.remove(W+f'cl_{s}_{n}.npz');return
    np.savez_compressed(W+f'cl_{s}_{n}.npz',P=fine[:nc],F=F,src=u,uv=uv,b=wb,w=ww,hide=hid,hemz=g['ext'][0] if g.get('ext') else 0,fP=fine,sP=soft,fF=FF,fuv=fuv,bd=bd,B=B,part=part,V=V,H=H,fab=g['fab'],kind=g['kind'])
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:]
    for n in a[1:]:solve(a[0],n)
