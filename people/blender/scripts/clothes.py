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
    G={'tee':dict(T,cut=[chin,hem(.03),collar(.083,-.01,1.10),np.where(np.isin(np.arange(len(V)),Y.reg(*ARM,*FORE)),al-.56,-1)],ease=.020 if s=='M' else .010,size=1.07 if s=='M' else 1.02),
       'tank':dict(T,cut=[chin,hem(.015),collar(.098,-.022,1.28),sh(.148 if s=='M' else .128),np.where(np.isin(np.arange(len(V)),Y.reg(*ARM,*FORE)),al+.02,-1)],ease=.012 if s=='M' else .006,size=1.04 if s=='M' else 1.0),
       'shirt':dict(T,cut=[chin,hem(.055),collar(.070,.004,1.0),fo-.93],ease=.020 if s=='M' else .014,size=1.07,fab='poplin'),
       'jacket':dict(T,cut=[chin,hem(.035),collar(.075,.0,1.0),fo-.97],ease=.030,size=1.07,fab='twill',stiff=3.),
       'jeans':dict(reg=(18,19)+LEG+SHIN+(13,14),cut=[z-(c['hip']+.090*k),(c['ank']-.028*k)-z],ease=.008 if s=='M' else .004,size=1.03 if s=='M' else 1.01,kind='bottom',fab='denim',stiff=2.5,loose=.013 if s=='M' else .006),
       'chinos':dict(reg=(18,19)+LEG+SHIN+(13,14),cut=[z-(c['hip']+.092*k),(c['ank']-.020*k)-z],ease=.010,size=1.03,kind='bottom',fab='twill',stiff=1.5,loose=.016),
       'shorts':dict(reg=(18,19)+LEG,cut=[z-(c['hip']+.090*k),(c['knee']+(.075 if s=='M' else .255)*k)-z],ease=.010,size=1.03,kind='bottom',fab='twill',loose=.022 if s=='M' else .012),
       'leggings':dict(reg=(18,19)+LEG+SHIN+(13,14),cut=[z-(c['hip']+.115*k),(c['ank']+.030*k)-z],ease=.0022,size=.98,kind='bottom',fab='lycra')}
    return G[n],c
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
    return s,g,c,V,H,F,u,P,E,dg,bd,B
def grown(P,F,E,dg,bd,g,c,u,V):    # the cloth's first shape: over the skin's high points, looser where it falls free
    S=smooth(P.copy(),E,dg,10 if g['fab']=='lycra' else 26,fix=bd);N=normals(P,F);N=nz(smooth(N,E,dg,10));d=((P-S)*N).sum(1)
    for _ in range(2):m=d.copy();np.maximum.at(m,E[:,0],d[E[:,1]]);np.maximum.at(m,E[:,1],d[E[:,0]]);d=m
    o=np.maximum(smooth(d[:,None],E,dg,5),0)+g['ease'];z=P[:,2]
    if g['kind']=='top':    # the hem hangs free of the hips, the collar lies on the neck
        o+=(.012*np.clip((c['hip']+.13-z)/.08,0,1))[:,None];o=o*np.clip((np.linalg.norm(P-c['neck'],axis=1)-.075)/.05,.12,1)[:,None]
    if g.get('loose'):o+=(g['loose']*np.clip((c['cr']-z)/.12,0,1)*np.clip(1-.35*np.clip((c['knee']-z)/.3,0,1),0,1))[:,None]
    if g['kind']=='bottom':
        t=np.clip((z-z.max()+.055)/.03,0,1)[:,None];return (S+N*o)*(1-t)+(P+N*(.0035+.35*np.maximum(o-.004,0)*.3))*t
    return S+N*o
def unwrap(ob,F,P,parts):
    bm=bmesh.new();bm.from_mesh(ob.data);bm.faces.ensure_lookup_table()
    for e in bm.edges:
        if len(e.link_faces)==2 and parts[e.link_faces[0].index]!=parts[e.link_faces[1].index]:e.seam=True
    bm.to_mesh(ob.data);bm.free();bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.02);bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(margin=.018,rotate=True);bpy.ops.object.mode_set(mode='OBJECT');a=np.empty(len(ob.data.loops)*2,np.float32);ob.data.uv_layers.active.data.foreach_get('uv',a);return a.reshape(-1,2)
def solve(s,n,frames=36):
    s,g,c,V,H,F,u,P,E,dg,bd,B=cutout(s,n);G=grown(P,F,E,dg,bd,g,c,u,V)
    # starts with the arms a little raised and comes down with them: that is where a sleeve's folds come from
    r={}
    if g['kind']=='top':r={'upperarm_L':Y.rotm((0,1,0),-np.radians(24)),'upperarm_R':Y.rotm((0,1,0),np.radians(24)),'lowerarm_L':Y.rotm((0,1,0),-np.radians(6)),'lowerarm_R':Y.rotm((0,1,0),np.radians(6))}
    else:r={'calf_L':Y.rotm((1,0,0),np.radians(16)),'calf_R':Y.rotm((1,0,0),np.radians(16)),'thigh_L':Y.rotm((1,0,0),-np.radians(9)),'thigh_R':Y.rotm((1,0,0),-np.radians(9))}
    V1,_,M=Y.pose(V,H,r);M=np.stack(M);H1=Y.pose(V,H,r)[1];G1=np.zeros_like(G)
    wb,ww=Y.WB[u],Y.WW[u]
    for k in range(4):b=wb[:,k];G1+=ww[:,k:k+1]*(np.einsum('vij,vj->vi',M[b],G-H[b])+H1[b])
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.frame_start=1;sc.gravity=(0,0,-6);sc.frame_end=frames
    Vc=V.copy()
    if g['kind']=='top':    # (room for the trousers' waist under a shirt)
        bn=np.zeros_like(V);e4=Y.F[(Y.F>=0).all(1)];bn=normals(V,e4);r_=.014*np.clip((c['hip']+.13-V[:,2])/.03,0,1)*np.isin(np.arange(len(V)),Y.reg(1,18,19,*LEG));V1=V1+bn*r_[:,None];Vc=V+bn*r_[:,None]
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
    if g['kind']=='bottom':part=side+2*(cen[:,0]>0)
    if g['kind']=='top' and sl.any():part=np.where(sl>0,10+sl+0*side,side);      # (a sleeve is one piece: its seam runs underneath)
    if g['kind']=='top':
        for S,q in((1,'_L'),(2,'_R')):
            a=H[I('upperarm'+q)];d=nz(H[I('lowerarm'+q)]-a);dn=nz(np.array([0,0,-1.])-d*(-d[2]));yy=np.cross(d,dn);m=sl==S;w=cen[m]-a;part[m]=part[m]*10+((w@yy)>0)*((w@dn)>-.0)*1
    uv=unwrap(o,F,G,part)
    cen0=G[F].mean(1);lay=np.repeat(part,4)
    sub=o.modifiers.new('s','SUBSURF');sub.levels=sub.render_levels=int(os.environ.get('LV',1));sub.boundary_smooth='PRESERVE_CORNERS'
    bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='s');m=o.data;nf=len(m.vertices);a=np.empty(nf*3,np.float32);m.vertices.foreach_get('co',a);fine0=a.reshape(-1,3).copy();FF=np.array([list(p.vertices) for p in m.polygons]);a=np.empty(len(m.loops)*2,np.float32);m.uv_layers.active.data.foreach_get('uv',a);fuv=a.reshape(-1,2).copy()
    # pins: a waistband holds; a shirt hangs from its collar
    vg=o.vertex_groups.new(name='pin');z=fine0[:,2];top=z.max()
    if g['kind']=='bottom':w=np.clip((z-(c['hip']+.055))/.03,0,1)
    else:w=np.clip(1-(np.linalg.norm(fine0-np.array(c['neck'])-[0,0,.0],axis=1)-.088)/.02,0,1)*.75
    for i in np.where(w>0)[0]:vg.add([int(i)],float(w[i]),'REPLACE')
    if g['fab']!='lycra':
        cl=o.modifiers.new('cl','CLOTH');t=cl.settings;st=g.get('stiff',1.);t.quality=6;t.mass=.22*st**.3;t.tension_stiffness=t.compression_stiffness=60*st;t.shear_stiffness=14*st;t.bending_stiffness=.35*st**1.6;t.tension_damping=t.compression_damping=12;t.air_damping=2.2;t.vertex_group_mass='pin';t.pin_stiffness=1.;t.shrink_min=1-g['size'];cs=cl.collision_settings;cs.collision_quality=2;cs.distance_min=.0035;cs.use_self_collision=False;cs.self_distance_min=.003;cs.self_friction=5;cl.point_cache.frame_end=frames
        for f in range(1,frames+1):sc.frame_set(f)
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;a=np.empty(len(e.vertices)*3,np.float32);e.vertices.foreach_get('co',a);fine=a.reshape(-1,3).astype(float)
    else:fine=fine0+0;  # (tights: no folds)
    if g['fab']=='lycra':fine=np.concatenate([G,fine0[len(G):]]) if False else fine0
    nc=len(G);ED=np.unique(np.sort(np.concatenate([FF[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0);df=np.maximum(np.bincount(ED.ravel(),minlength=nf),1)[:,None].astype(float);soft=smooth(fine.copy(),ED,df,1,a=.35)
    if g['fab']=='lycra':soft=fine
    mv=np.linalg.norm(fine-fine0,axis=1);print(s,n,'faces',len(F),'fine',len(FF),'moved mm',np.round(np.percentile(mv,[50,99])*1000,1),'hem z',np.round(fine[:,2].min(),3),flush=True)
    np.savez_compressed(W+f'cl_{s}_{n}.npz',P=fine[:nc],F=F,src=u,uv=uv,fP=fine,sP=soft,fF=FF,fuv=fuv,bd=bd,B=B,part=part,V=V,H=H,fab=g['fab'],kind=g['kind'])
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:]
    for n in a[1:]:solve(a[0],n)
