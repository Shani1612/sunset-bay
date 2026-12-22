# hair cards on the scalp -> object P_hair in hum.blend
import bpy,sys,os,json,numpy as np
SRCD=os.path.dirname(os.path.abspath(__file__));HERE=os.environ.get('PEOPLE_WORK',SRCD);sys.path.insert(0,SRCD);import hl
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=HERE+'/hum.blend');C=json.load(open(SRCD+'/look.json'))['cut']
sk=bpy.data.objects['P_skin'];rig=bpy.data.objects['Rig'];R=np.random.default_rng(3)
me=sk.data;me.calc_loop_triangles();V=np.array([v.co[:] for v in me.vertices]);NV=np.array([v.normal[:] for v in me.vertices])
F=np.array([t.vertices[:] for t in me.loop_triangles]);c=V[F].mean(1);F=F[(c[:,2]>1.58)];bv=BVHTree.FromPolygons([Vector(v) for v in V],[list(map(int,f)) for f in F])
ar=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1);ar[hl.line(*V[F].mean(1).T)<-.012]=0
def nz(v):return v/(np.linalg.norm(v)+1e-9)
def ip(x,a,b):return np.interp(x,a,b)
vs=[];fs=[];uv=[];nn=[]
top=1.805;sd=C['part']
def card(p,n,ly):
    x,y,z=p
    up=np.clip((z-1.735)/.045,0,1)                      # 0 the sides, 1 the top
    up=max(up,np.clip((-y-.098)/.018,0,1)*np.clip((z-1.735)/.012,0,1));frt=np.clip((-y-.075)/.06,0,1)*up                   # the front
    ln=ip(z,[1.61,1.66,1.70,1.74,1.765,1.80],C['len'])*R.uniform(.8,1.2)*(1+C['front']*frt)
    # the direction it is combed: the sides down and back; the top from the parting sideways, the front up and back
    s=1. if x>sd else -1.
    ds=np.array([0,.55,-.85])
    dt=np.array([C['sweep']*np.interp(x,[-.06,-.03,.0],[-.15,.35,.9]),C['back']*(.45+.55*frt),0.])
    d=nz(ds*(1-up)+dt*up+R.normal(0,C['mess'],3)*(.35+.65*up)); d=nz(d-n*d.dot(n))
    lift=C['lift'][0]*(1-up)+C['lift'][1]*up+C['quiff']*frt
    wd=(.0085+.0075*up)*R.uniform(.75,1.25)*(1 if ly<2 else .6)
    N=5 if up>.3 else 3;q=p-n*.0012;D=nz(n*lift+d*(1-lift*.55));pts=[q.copy()]
    h0=(.0006,.0032,.006)[ly]*(.35+.65*up)
    for i in range(N):
        t=(i+1)/N;q=q+D*ln/N;lo,no,_,ds_=bv.find_nearest(Vector(q));lo=np.array(lo);no=np.array(no)
        side=(q-lo).dot(no);want=h0*(1 if i<N-1 else .8)+.0012
        if side<want:q=lo+no*want
        pts.append(q.copy());dn=nz(d-no*d.dot(no));D=nz(D*.45+dn*(.62)-no*(C['fall']*t)+np.array([0,0,-.10])*t+R.normal(0,C['curl'],3))
    b=len(vs);col=int(R.choice(8,p=([.2,.2,.2,.18,.12,.1,0,0] if ly==0 else [.05,.05,.12,.16,.2,.2,.14,.08] if ly==1 else [0,0,0,0,.05,.2,.35,.4])));fl=R.random()<.5
    for i,q in enumerate(pts):
        t=i/N;tg=nz(pts[min(i+1,N)]-pts[max(i-1,0)]);lo,no,_,_=bv.find_nearest(Vector(q));no=np.array(no);sx=nz(np.cross(tg,no))
        sx=nz(sx+no*tw(ly));w=wd*(1-.35*t)*.5
        for e in (-1,1):
            vs.append(q+sx*w*e);uv.append(((col+(.5+.48*e*(-1 if fl else 1)))/8,1-t*.98-.01));nn.append(nz(no*.9+sx*e*.24+tg*-.10+R.normal(0,.03,3)))
        if i:k=b+i*2;fs.append((k-2,k-1,k+1,k))
def tw(ly):return R.normal(0,(.12,.28,.5)[ly])
for ly,cnt in enumerate(C['count']):
    for f in R.choice(len(F),cnt,p=ar/ar.sum()):
        r1,r2=R.random(2);r1=r1**.5;w=np.array([1-r1,r1*(1-r2),r1*r2]);p=w@V[F[f]];n=nz(w@NV[F[f]])
        if hl.line(*p)<R.uniform(-.004,.006):continue
        card(p,n,ly)
ln=hl.line(*V[F].mean(1).T);yy=V[F].mean(1)[:,1];fr=ar*(abs(ln)<.013)*(yy<-.07);n0=len(vs)
for f in R.choice(len(F),C['fringe'],p=fr/fr.sum()):
    r1,r2=R.random(2);r1=r1**.5;w=np.array([1-r1,r1*(1-r2),r1*r2]);p=w@V[F[f]]
    if not -.004<hl.line(*p)<.010:continue
    card(p,nz(w@NV[F[f]]),int(R.choice([1,2,2])))
o=bpy.data.objects.get('P_hair')
if o:bpy.data.objects.remove(o,do_unlink=True)
m=bpy.data.meshes.new('P_hair');m.from_pydata([tuple(v) for v in vs],[],fs);u=m.uv_layers.new(name='UVMap')
for l in m.loops:u.data[l.index].uv=uv[l.vertex_index]
for p in m.polygons:p.use_smooth=True
m.normals_split_custom_set_from_vertices([tuple(n) for n in nn])
o=bpy.data.objects.new('P_hair',m);bpy.context.scene.collection.objects.link(o);g=o.vertex_groups.new(name='mixamorig:Head');g.add(range(len(vs)),1,'REPLACE')
o.parent=rig;md=o.modifiers.new('A','ARMATURE');md.object=rig;print('cards',len(fs),'faces',len(vs))
import bmesh
for k,t in (('cloth',.0045),):
    ob=bpy.data.objects['P_'+k];bm=bmesh.new();bm.from_mesh(ob.data);bm.normal_update();ed=[e for e in bm.edges if e.is_boundary]
    nv={v:v.normal.copy() for e in ed for v in e.verts};r=bmesh.ops.extrude_edge_only(bm,edges=ed)['geom'];nw=[x for x in r if isinstance(x,bmesh.types.BMVert)]
    from mathutils.kdtree import KDTree
    old=list(nv);kd=KDTree(len(old));[kd.insert(v.co,i) for i,v in enumerate(old)];kd.balance()
    for v in nw:v.co=v.co-nv[old[kd.find(v.co)[1]]]*t
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces) if 0 else None;bm.to_mesh(ob.data);bm.free()
# ---- materials
def mat(n,dif,nor=None,rough=None,alpha=False,r=.6,spec=.5,**k):
    M=bpy.data.materials.new(n);M.use_nodes=True;t=M.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Metallic'].default_value=0;b.inputs['Roughness'].default_value=r;b.inputs['Specular IOR Level'].default_value=spec
    def tx(f,cs='sRGB'):
        i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(f if f[0]=='/' else HERE+'/tex/'+f);i.image.colorspace_settings.name=cs;return i
    a=tx(dif);t.links.new(a.outputs[0],b.inputs['Base Color'])
    if alpha:
        g=t.nodes.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=k.get('cut',.5);t.links.new(a.outputs[1],g.inputs[0]);t.links.new(g.outputs[0],b.inputs['Alpha'])
    if nor:
        q=t.nodes.new('ShaderNodeNormalMap');q.inputs[0].default_value=k.get('ns',1);t.links.new(tx(nor,'Non-Color').outputs[0],q.inputs[1]);t.links.new(q.outputs[0],b.inputs['Normal'])
    if rough:
        q=t.nodes.new('ShaderNodeSeparateColor');t.links.new(tx(rough,'Non-Color').outputs[0],q.inputs[0]);t.links.new(q.outputs[1],b.inputs['Roughness'])
    return M
A=HERE+'/dl/mhx/opt/makehuman/data/'
MT=dict(skin=mat('MBLab_skin_hum','skin.png','skin_n.png','skin_r.png'),cloth=mat('HUM_Cloth','cloth.png','cloth_n.png',r=.86,spec=.3),shoes=mat('HUM_Shoes','shoes.png','shoes_n.png',r=.7),
 hair=mat('HUM_Hair','strand.png',alpha=True,r=.62,spec=.25),brows=mat('HUM_Brows','brow.png',alpha=True,r=.7,cut=.45),lashes=mat('HUM_Lashes','lash.png',alpha=True,r=.7,cut=.35),
 eyes=mat('MBlab_human_eyes_hum','eye.png',r=.32),teeth=mat('HUM_Teeth',A+'teeth/materials/teeth.png',r=.25),tongue=mat('HUM_Tongue',A+'tongue/tongue01/tongue01_diffuse.png',r=.35))
sb=MT['skin'].node_tree.nodes['Principled BSDF'];sb.inputs['Subsurface Weight'].default_value=.22;sb.inputs['Subsurface Radius'].default_value=(1,.35,.18);sb.inputs['Subsurface Scale'].default_value=.006
co=bpy.data.materials.new('HUM_cornea');co.use_nodes=True;b=co.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Roughness'].default_value=.02;b.inputs['Alpha'].default_value=.18;b.inputs['Specular IOR Level'].default_value=1
for k,M in MT.items():
    o=bpy.data.objects['P_'+k];o.data.materials.clear();o.data.materials.append(M)
    if k=='eyes':
        o.data.materials.append(co);u=o.data.uv_layers[0].data;n=0
        for p in o.data.polygons:
            c=np.mean([u[i].uv[:] for i in p.loop_indices],0);t=c[0]>.86 and c[1]<.14;p.material_index=int(t);n+=t
        print('cornea',n)
bpy.ops.wm.save_as_mainfile(filepath=HERE+'/hum2.blend')
