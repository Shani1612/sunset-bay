# the T-shirt and the jeans: cut on the clay, dropped on the man by Blender's cloth simulation while his arms come down -> cloth_<shirt|jeans>.npz
import sys,time;from sdf import *
import bpy,body,head as H,face as F
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro,Slerp
from mesh import new,arr
J,NM,PAR=body.J,body.NAMES,{k:(p if p in body.NAMES else None) for k,p in body.PAR.items()};NM_,PR_,RW=rig();RW={k:np.array(v) for k,v in RW.items()}
def clip(n):
    Z=np.load(os.environ['SCAN_WORK']+'/clips_M.npz',allow_pickle=True);nm=[str(x) for x in Z['names']];return nm,Z[n+'_q'],Z[n+'_p'],Z[n+'_t']
def world(nm,q,p):
    """a clip's frame -> each bone's matrix from the rest pose"""
    G={};ix={k:i for i,k in enumerate(nm)};hip=RW['pelvis'][1,3]
    def g(k):
        if k in G:return G[k]
        P=PAR[k];L=np.linalg.inv(RW[P])@RW[k] if P else RW[k].copy()
        if k in ix and k!='root':L=L.copy();s=np.linalg.norm(L[:3,:3],axis=0);L[:3,:3]=Ro.from_quat(q[ix[k]]).as_matrix()*s
        if k=='pelvis' and p is not None:L[:3,3]=np.linalg.inv(RW[P] if P else np.eye(4))[:3,:3]@(p*hip)
        G[k]=(g(P) if P else np.eye(4))@L;return G[k]
    return np.stack([g(k)@np.linalg.inv(RW[k]) for k in NM])
def rest_q(nm):
    o=[]
    for k in nm:
        L=np.linalg.inv(RW[PAR[k]])@RW[k] if PAR[k] else RW[k];o.append(Ro.from_matrix(L[:3,:3]/np.linalg.norm(L[:3,:3],axis=0)).as_quat())
    return np.array(o)
def skin(M,v,i,w):A=(M[i]*w[...,None,None]).sum(1);return np.einsum('nij,nj->ni',A[:,:3,:3],v)+A[:,:3,3],A
class Off:
    """a garment's surface: the clay grown by an ease, joined to shapes of its own"""
    def __init__(s,K,ease,extra,k,cap):s.K,s.e,s.x,s.k,s.cap=K,ease,extra,k,cap
    def __call__(s,p):
        d=s.K(p)-s.e(p)
        for f in s.x:
            a=f.f(p);d=smin(d,a,s.k)
        return np.maximum(d,s.cap(p))
    mesh=Clay.mesh
def NECK():A,B=V(0,1.628,-.055),V(0,1.560,.072);no=unit(np.cross(B-A,V(1,0,0)));return A,no*np.sign(no[1])
def field(n,K):
    st=lambda x,a,b:H.sst(x,a,b)
    if n=='shirt':
        sh,el=J['upperarm_L'],J['lowerarm_L'];S=[[t]+list(cm(r))+[0,0] for t,r in((0,(18.6,18.6,12.6,14.9)),(.35,(18.7,18.7,12.4,14.6)),(.7,(18.4,18.4,11.6,13.8)),(1.,(16.4,16.4,10.2,11.4)))]
        x=[loft([V(0,.80,.0),V(0,1.46,-.006)],S,n=2.5)]
        for s in(1,-1):
            q=[1,1,1] if s>0 else [-1,1,1];ax=el-sh;x.append(cone((sh+ax*.25+V(0,-.012,0))*q,(sh+ax*.95+V(0,-.012,0))*q,cm(6.7),cm(7.4)))
        A,no=NECK();pe=sh+(el-sh)*.92;cap=lambda p:np.maximum.reduce([.87-p[:,1],np.where(np.abs(p[:,0])<.13,(p-A)@no-.04,-1),np.where(np.abs(p[:,0])>.24,(p*np.c_[np.sign(p[:,0]),np.ones((len(p),2))]-pe)@unit(el-sh),-1)])
        return Off(K,lambda p:cm(.62)-cm(.25)*st(np.abs(p[:,0]),.16,.22),x,.018,cap),((-.47,.82,-.22),(.47,1.72,.24))
    x=[]
    for s in(1,-1):
        q=np.array([s,1,1]);h,k,a=J['thigh_L']*q,J['calf_L']*q,J['foot_L']*q;x+=[cone(h+V(s*.002,-.06,-.004),k+V(0,.03,-.012),cm(8.7),cm(7.1)),cone(k+V(0,.03,-.012),a+V(0,-.10,.012),cm(7.1),cm(7.7))]
    return Off(K,lambda p:cm(.55)+cm(.55)*st(-p[:,1],-.98,-.80)-.3*st(-p[:,1],-.20,-.13),x,.02,lambda p:np.maximum(-.02-p[:,1],p[:,1]-1.10)),((-.40,-.06,-.22),(.40,1.15,.24))
def garment(n,K,faces):
    import bmesh
    G,(lo,hi)=field(n,K);v,f=G.mesh(lo,hi,.006);o=new(n,v,f);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);b=bmesh.new();b.from_mesh(o.data);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-7);bmesh.ops.dissolve_degenerate(b,dist=1e-6,edges=b.edges);bmesh.ops.triangulate(b,faces=b.faces);print('open edges',sum(not e.is_manifold for e in b.edges));b.to_mesh(o.data);b.free();bpy.context.view_layer.objects.active=o;o.data.remesh_voxel_size=.0108 if n=='shirt' else .0118;o.data.remesh_voxel_adaptivity=0;print(bpy.ops.object.voxel_remesh(),len(o.data.polygons))
    # (its squares evened out along the surface)
    m=o.data;x=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',x);x=x.reshape(-1,3);E_=np.array([e.key for e in m.edges]);import scipy.sparse as sp;A=sp.coo_matrix((np.ones(len(E_)*2),(np.r_[E_[:,0],E_[:,1]],np.r_[E_[:,1],E_[:,0]])),(len(x),)*2).tocsr();A=sp.diags(1/np.asarray(A.sum(1)).ravel())@A
    for it in range(14):
        x=x*.4+(A@x)*.6
        if it%3==1:
            for _ in range(2):x=x-Clay.grad(G,x)*np.clip(G(x),-.01,.01)[:,None]
    m.vertices.foreach_set('co',x.ravel());m.update()
    b=bmesh.new();b.from_mesh(o.data)
    def cut(co,no,geo=None):
        """what is on the side of no goes"""
        g=b.verts[:]+b.edges[:]+b.faces[:]
        if geo:fs=[x for x in b.faces if geo(x.calc_center_median())];g=list({y for x in fs for y in(*x.verts,*x.edges)})+fs
        bmesh.ops.bisect_plane(b,geom=g,plane_co=co,plane_no=no,clear_outer=False)
        kill=[x for x in b.faces if (np.array(x.calc_center_median())-co)@np.array(no)>0 and(not geo or geo(x.calc_center_median()))];bmesh.ops.delete(b,geom=kill,context='FACES')
    if n=='shirt':
        cut((0,.925,0),(0,-1,0));A,no=NECK();cut(tuple(A),tuple(no),lambda c:abs(c[0])<.098)
        sh,el=J['upperarm_L'],J['lowerarm_L'];ax=unit(el-sh);p=sh+(el-sh)*.74
        for s in(1,-1):q=V(s,1,1);cut(tuple(p*q),tuple(ax*q),lambda c,s=s:c[0]*s>.22)
    else:cut((0,1.055,0),(0,1,0));cut((0,.064,0),(0,-1,0))
    # (the biggest piece)
    b.verts.ensure_lookup_table();seen=set();best=[]
    for x in b.verts:
        if x in seen:continue
        st=[x];seen.add(x);L=[]
        while st:
            y=st.pop();L.append(y)
            for e in y.link_edges:
                z=e.other_vert(y)
                if z not in seen:seen.add(z);st.append(z)
        if len(L)>len(best):best=L
    best=set(best);bmesh.ops.delete(b,geom=[x for x in b.verts if x not in best],context='VERTS');bmesh.ops.remove_doubles(b,verts=b.verts,dist=.0022);b.to_mesh(o.data);b.free();bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    m=o.data;print(n,'faces',len(m.polygons))
    v=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',v);return o,v.reshape(-1,3)
def panels(n,v,o):
    """each face's panel of cloth (front, back, sleeves / four leg panels), flattened with its grain upright -> uv in metres"""
    m=o.data;c=np.array([p.center[:] for p in m.polygons]);x,y,z=c.T
    if n=='shirt':
        sh,el=J['upperarm_L'],J['lowerarm_L'];ax=unit(el-sh);t=(c*np.c_[np.sign(x),np.ones(len(x)),np.ones(len(x))]-sh)@ax;arm=(t>.035)&(np.abs(x)>.19)&(y>1.22);L=np.where(arm,np.where(x>0,2,3),np.where(z>np.interp(y,[.9,1.45,1.6],[0,-.008,.004]),0,1))
    else:
        zl=np.interp(y,[.05,.55,1.02],[J['foot_L'][2]-.006,J['calf_L'][2]-.02,-.004]);L=np.where(x>0,0,2)+(z<zl)
    # (evened: a face goes with most of its neighbours)
    ed={}
    for p in m.polygons:
        for k in p.edge_keys:ed.setdefault(k,[]).append(p.index)
    N=[[] for _ in m.polygons]
    for k,q in ed.items():
        if len(q)==2:N[q[0]].append(q[1]);N[q[1]].append(q[0])
    for _ in range(6):
        L2=L.copy()
        for i,q in enumerate(N):
            w=np.bincount(L[q+[i]],minlength=4)
            if w.max()>=3:L2[i]=w.argmax()
        L=L2
    for e in m.edges:q=ed[e.key];e.use_seam=bool(len(q)<2 or L[q[0]]!=L[q[1]])
    # (a sleeve is opened along its underside)
    if n=='shirt':
        for s,l in((1,2),(-1,3)):
            q=V(s,1,1);a0=sh*q;d=ax*q;dn=unit(V(0,-1,0)-d*(V(0,-1,0)@d));I=set(np.nonzero(L==l)[0]);vs={i for k in I for i in m.polygons[k].vertices};
            import heapq;vi=list(vs);P=v[vi];tt=(P-a0)@d;r=P-a0-tt[:,None]*d;under=(r/np.linalg.norm(r,axis=1)[:,None])@dn;st=vi[int(np.argmax(under*2-tt*8))];en=vi[int(np.argmax(under*2+tt*8))];cost={i:1.02-u for i,u in zip(vi,under)};G={}
            for k,q_ in ed.items():
                if k[0] in cost and k[1] in cost:G.setdefault(k[0],[]).append(k[1]);G.setdefault(k[1],[]).append(k[0])
            D={st:0};Pv={};H_=[(0,st)]
            while H_:
                dd,i=heapq.heappop(H_)
                if i==en:break
                for j in G[i]:
                    w=dd+cost[j]
                    if w<D.get(j,9e9):D[j]=w;Pv[j]=i;heapq.heappush(H_,(w,j))
            path=set();i=en
            while i!=st:path.add(tuple(sorted((i,Pv[i]))));i=Pv[i]
            for e in m.edges:
                if tuple(sorted(e.key)) in path:e.use_seam=True
    m.uv_layers.new(name='UVMap');bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=0);bpy.ops.object.mode_set(mode='OBJECT')
    u=np.empty(len(m.loops)*2);m.uv_layers[0].data.foreach_get('uv',u);u=u.reshape(-1,2);vi=np.empty(len(m.loops),int);m.loops.foreach_get('vertex_index',vi);pl=np.repeat(np.arange(len(m.polygons)),[len(p.vertices) for p in m.polygons]);sh_=[]
    for l in range(4):
        q=L[pl]==l;U=u[q];P=v[vi[q]];up=(P@(-ax*V(1 if l==2 else -1,1,1)) if n=='shirt' and l>1 else P[:,1]);A=np.c_[U,np.ones(len(U))];g=np.linalg.lstsq(A,up,rcond=None)[0][:2];th=np.arctan2(g[0],g[1]);R=np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]]);U=U@R.T
        # one scale: metres
        nxt=np.r_[1:len(U),0];same=pl[q][nxt]==pl[q];a=np.linalg.norm(U[nxt]-U,axis=1)[same].sum();b=np.linalg.norm(P[nxt]-P,axis=1)[same].sum();U*=b/a;side=P@(np.cross(ax*V(1 if l==2 else -1,1,1),V(0,1,0)) if n=='shirt' and l>1 else V(1,0,0))
        U-=U.min(0);u[q]=U;sh_.append(U.max(0))
    return L,u,np.array(sh_)
def main(n):
    t=time.time();bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;K=body.clay();o,v=garment(n,K,{'shirt':13000,'jeans':13000}[n]);L,uv,size=panels(n,v,o);print('panels (m)',np.round(size,2).tolist(),np.bincount(L),round(time.time()-t,1),'s')
    # the body under it: from the rest pose to standing, step by step
    Z=np.load(W+'/skin.npz');bv,bf,bi,bw=Z['v'],Z['f'],Z['i'],Z['w'];nm,q,p,_=clip('Idle0');q1=q[0];q0=rest_q(nm);S=[Slerp([0,1],Ro.from_quat([a,b*(1 if a@b>=0 else -1)])) for a,b in zip(q0,q1)];hip=RW['pelvis'][:3,3];p1=p[0]
    if n=='shirt':        # (the shirt hangs over the jeans)
        nr=F.normals(bv,bf);y=bv[:,1];bv=bv+nr*(cm(.75)*(H.sst(y,.80,.86)-H.sst(y,1.04,1.06))*(np.abs(bv[:,0])<.30))[:,None]
    STEP=12;Ms=[];b=new('body',bv,bf);b.shape_key_add(name='b')
    for k in range(1,STEP+1):
        a=k/STEP;a=a*a*(3-2*a);M=world(nm,np.array([s(a).as_quat() for s in S]),None);pel=(1-a)*np.zeros(3)+a*(p1*RW['pelvis'][1,3]-hip)*[1,1,1];T=np.eye(4);T[:3,3]=pel;M=T@M;x,_=skin(M,bv,bi,bw);s=b.shape_key_add(name=str(k));s.data.foreach_set('co',x.ravel());Ms.append(M)
        fr=4+k*4
        for f_,val in((fr-4,0),(fr,1),(fr+4,0)):
            if k==STEP and f_>fr:continue
            s.value=val;s.keyframe_insert('value',frame=f_)
    act=b.data.shape_keys.animation_data.action
    try:fcs=act.fcurves
    except AttributeError:fcs=[c for l in act.layers for st in l.strips for bag in st.channelbags for c in bag.fcurves]
    for c in fcs:
        for kp in c.keyframe_points:kp.interpolation='LINEAR'
    cm_=b.modifiers.new('c','COLLISION');b.collision.thickness_outer=.0025;b.collision.thickness_inner=.02;b.collision.cloth_friction=1.5 if n=='shirt' else 2;b.collision.damping=.3
    if n=='jeans':      # (shoes for the hems to rest on)
        for s in(1,-1):
            f=J['foot_L']*V(s,1,1)
    c=o.modifiers.new('cl','CLOTH');S_=c.settings;S_.quality=7;S_.mass=.18 if n=='shirt' else .4;k={'shirt':(16,16,7,.45),'jeans':(30,30,12,5.)}[n];S_.tension_stiffness=k[0];S_.compression_stiffness=k[1];S_.shear_stiffness=k[2];S_.bending_stiffness=k[3];S_.tension_damping=S_.compression_damping=8;S_.shear_damping=6;S_.bending_damping=.6;S_.air_damping=1.5
    C=c.collision_settings;C.distance_min=.0028;C.collision_quality=3;C.use_self_collision=True;C.self_distance_min=.0035
    g=o.vertex_groups.new(name='pin')
    if n=='jeans':
        w=H.sst(v[:,1],1.005,1.045);[g.add([int(i)],float(w[i]),'REPLACE') for i in np.nonzero(w>0)[0]];S_.vertex_group_mass='pin';S_.pin_stiffness=1.
        # (the waistband moves with the hips)
        o.shape_key_add(name='b');x,_=skin(Ms[-1][[NM.index('pelvis')]],v,np.zeros((len(v),1),int),np.ones((len(v),1)));s=o.shape_key_add(name='h');s.data.foreach_set('co',x.ravel());s.value=0;s.keyframe_insert('value',frame=4);s.value=1;s.keyframe_insert('value',frame=52);S_.use_dynamic_mesh=False
        o.modifiers.move(0,0)
    end=92;sc.frame_start=1;sc.frame_end=end;c.point_cache.frame_start=1;c.point_cache.frame_end=end;sc.gravity=(0,-9.81,0)
    for fr in range(1,end+1):
        sc.frame_set(fr)
        if fr in(5,30):print(fr,round(time.time()-t,1),flush=True)
    dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg).to_mesh();x=np.empty(len(e.vertices)*3);e.vertices.foreach_get('co',x);x=x.reshape(-1,3);print('simulated',round(time.time()-t,1),'s; moved cm',np.round(np.percentile(np.linalg.norm(x-v,axis=1),[50,99])/.0108571,1),'low',x[:,1].min().round(3))
    m=o.data;P=[list(p.vertices) for p in m.polygons];lp=np.array([len(p) for p in P]);off=np.r_[0,np.cumsum(lp)];tri=[];tu=[];tl=[]
    for i,p in enumerate(P):
        for a in range(1,len(p)-1):tri.append([p[0],p[a],p[a+1]]);tu.append([off[i],off[i]+a,off[i]+a+1]);tl.append(L[i])
    b1,_=skin(Ms[-1],np.asarray(Z['v']),bi,bw);np.savez(W+f'/cloth_{n}.npz',v0=v,v=x,f=np.array(tri),uv=uv[np.array(tu)],panel=np.array(tl),size=size,M=Ms[-1],body=b1,bf=bf)
if __name__=='__main__':main(sys.argv[1])
