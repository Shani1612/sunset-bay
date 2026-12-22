# an unrigged scan -> one mesh, facing +z, feet at 0, 1.75 m: SCAN_WORK/prep/<name>.npz, and views round it for the joints
# Usage: python prep.py NAME[=yaw degrees] ...
import bpy,bmesh,sys,math
from lib import *
from mathutils import Matrix,Vector
VY=[-80,-55,-30,0,30,55,80]
def islands(I,n):
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    a=np.concatenate([I[:,0],I[:,1]]);b=np.concatenate([I[:,1],I[:,2]]);return connected_components(coo_matrix((np.ones(len(a)),(a,b)),(n,n)),False)
def flat(mats):
    for m in mats:
        if not m.use_nodes:continue
        t=m.node_tree;b=next((x for x in t.nodes if x.type=='BSDF_PRINCIPLED'),None);o=next((x for x in t.nodes if x.type=='OUTPUT_MATERIAL'),None)
        if not o:continue
        e=t.nodes.new('ShaderNodeEmission');im=next((x for x in t.nodes if x.type=='TEX_IMAGE' and b and any(l.to_node==b and l.to_socket.name=='Base Color' for l in x.outputs[0].links)),None) or next((x for x in t.nodes if x.type=='TEX_IMAGE'),None)
        if im:t.links.new(im.outputs[0],e.inputs[0]);m['tex']=im.image.filepath_from_user()
        t.links.new(e.outputs[0],o.inputs[0])
def main(n,yaw):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=W+f'/dl/{n}/scene.gltf')
    M=[o for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('Icosphere') and len(o.data.polygons)>50];bpy.ops.object.select_all(action='DESELECT')
    for o in M:mw=o.matrix_world.copy();o.parent=None;o.matrix_world=mw;o.select_set(True)
    bpy.context.view_layer.objects.active=M[0]
    if len(M)>1:bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);m=o.data
    for a in list(bpy.data.objects):
        if a!=o:bpy.data.objects.remove(a)
    co=np.zeros(len(m.vertices)*3);m.vertices.foreach_get('co',co);co=co.reshape(-1,3);H=np.ptp(co[:,2]);co*=1.75/H
    # loose bits out
    bm=bmesh.new();m.vertices.foreach_set('co',co.ravel());bm.from_mesh(m);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5);bm.verts.index_update();bm.verts.ensure_lookup_table()
    I=np.array([[v.index for v in f.verts][:3] for f in bm.faces]);k,lb=islands(I,len(bm.verts));cnt=np.bincount(lb[I[:,0]],minlength=k);big=cnt>max(200,.004*len(I))
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not big[lb[v.index]]],context='VERTS');bm.to_mesh(m);bm.free()
    co=np.zeros(len(m.vertices)*3);m.vertices.foreach_get('co',co);co=co.reshape(-1,3);lo=co.min(0);hi=co.max(0);H=hi[2]-lo[2];co=(co-[*((lo+hi)/2)[:2],lo[2]])*1.75/H;c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw));co=np.c_[co[:,0]*c-co[:,1]*s,co[:,0]*s+co[:,1]*c,co[:,2]];m.vertices.foreach_set('co',co.ravel());m.update()
    flat(m.materials);mt=[x.get('tex','') for x in m.materials]
    m.calc_loop_triangles();nt=len(m.loop_triangles);lt=np.zeros(nt*3,int);m.loop_triangles.foreach_get('loops',lt);tv=np.zeros(nt*3,int);m.loop_triangles.foreach_get('vertices',tv);uv=np.zeros(len(m.loops)*2);m.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,2)[lt];tm=np.zeros(nt,int);m.loop_triangles.foreach_get('material_index',tm)
    key=np.concatenate([tv[:,None],np.round(uv*32768).astype(int)],1);_,a,b=np.unique(key,axis=0,return_index=True,return_inverse=True);UI=b.reshape(-1,3);isl=islands(UI,len(a))[0];os.makedirs(W+'/prep/'+n,exist_ok=True)
    V=co[tv[a]];np.savez(W+f'/prep/{n}.npz',v=np.c_[V[:,0],V[:,2],-V[:,1]],uv=np.c_[uv[a][:,0],1-uv[a][:,1]],i=UI,tm=tm,tex=np.array(mt));bpy.ops.wm.save_as_mainfile(filepath=W+f'/prep/{n}.blend')
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=4;s.cycles.use_denoising=False;s.cycles.max_bounces=0;s.render.threads_mode='FIXED';s.render.threads=2;s.view_settings.view_transform='Standard';w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.7,1)
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=1.9;s.render.resolution_x=768;s.render.resolution_y=1024
    for y in VY+[180]:
        a=math.radians(y);d=Vector((math.sin(a),-math.cos(a),0));cam.location=Vector((0,0,.9))+d*8;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();s.render.filepath=W+f'/prep/{n}/{y}.png';bpy.ops.render.render(write_still=True)
    print(n,'tris',nt,'uv islands',isl,'mats',len(mt),'islands kept',int(big.sum()),'of',k,'width',np.round(np.ptp(co,0),2))
for a in sys.argv[1:]:n,_,y=a.partition('=');main(n,float(y or 0))
