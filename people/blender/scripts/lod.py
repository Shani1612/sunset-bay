# fewer triangles by Blender's collapse; what each new point was made of (a triangle of the old mesh and its weights) is kept, so that
# skinning and every person's shape carry over.   PW=work blender -b --python lod.py -- in.npz out.npz   (in: name.P, name.F tris, name.U per corner, name.n wanted)
import bpy,sys,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];D=np.load(a[0]);o={}
for n in sorted({k.rsplit('.',1)[0] for k in D.files}):
    P,F,U,N=D[n+'.P'].astype(float),D[n+'.F'],D[n+'.U'],int(D[n+'.n']);bpy.ops.wm.read_factory_settings(use_empty=True)
    me=bpy.data.meshes.new('m');me.from_pydata(P.tolist(),[],F.tolist());uv=me.uv_layers.new();uv.data.foreach_set('uv',U.astype(np.float32).ravel());b=bpy.data.objects.new('m',me);bpy.context.scene.collection.objects.link(b);bpy.context.view_layer.objects.active=b
    if n+'.w' in D.files:
        g=b.vertex_groups.new(name='k')
        for i,w in enumerate(D[n+'.w']):g.add([i],float(w),'REPLACE')
    d=b.modifiers.new('d','DECIMATE');d.ratio=min(1,N/len(F));d.use_collapse_triangulate=True
    if n+'.w' in D.files:d.vertex_group='k';d.invert_vertex_group=True;d.vertex_group_factor=1.
    bpy.ops.object.modifier_apply(modifier='d');m=b.data;Q=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',Q);Q=Q.reshape(-1,3).astype(float);G=np.array([list(p.vertices) for p in m.polygons]);V=np.empty(len(m.loops)*2,np.float32);m.uv_layers.active.data.foreach_get('uv',V)
    T=BVHTree.FromPolygons(P.tolist(),F.tolist());fi=np.zeros((len(Q),3),int);bw=np.zeros((len(Q),3))
    for i,q in enumerate(Q):
        c,_,f,_=T.find_nearest(Vector(q));x,y,z=P[F[f]];c=np.array(c);v0,v1,v2=y-x,z-x,c-x;d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1;dn=d00*d11-d01*d01
        k=np.array([1.,0,0]) if abs(dn)<1e-18 else np.array([0,(d11*d20-d01*d21)/dn,(d00*d21-d01*d20)/dn]);k[0]=1-k[1]-k[2] if abs(dn)>=1e-18 else 1.;k=np.clip(k,0,1);fi[i]=F[f];bw[i]=k/k.sum()
    o.update({n+'.F':G,n+'.U':V.reshape(-1,3,2),n+'.P':Q,n+'.fi':fi,n+'.bw':bw});print(n,len(F),'->',len(G),flush=True)
np.savez_compressed(a[1],**o)
