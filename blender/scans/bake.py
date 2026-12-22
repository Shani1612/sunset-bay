# the scan (100,000 to a million triangles) -> 15,000, with its folds kept in a normal map; where its UVs are in shreds, new ones and the colours baked again
# Usage: python bake.py NAME[=uv] ...  -> SCAN_WORK/prep/<name>_lp.npz, _d.png, _n.png
import bpy,sys,math
from lib import *
def main(n,newuv):
    bpy.ops.wm.open_mainfile(filepath=W+f'/prep/{n}.blend');s=bpy.context.scene;hp=next(o for o in bpy.data.objects if o.type=='MESH');bpy.context.view_layer.objects.active=hp
    lp=hp.copy();lp.data=hp.data.copy();s.collection.objects.link(lp);bpy.ops.object.select_all(action='DESELECT');lp.select_set(True);bpy.context.view_layer.objects.active=lp
    t=lp.modifiers.new('t','TRIANGULATE');d=lp.modifiers.new('d','DECIMATE');d.ratio=min(1,15000/len(lp.data.polygons));d.use_collapse_triangulate=True
    for m in ('t','d'):bpy.ops.object.modifier_apply(modifier=m)
    for p in lp.data.polygons:p.use_smooth=True
    for p in hp.data.polygons:p.use_smooth=True
    bpy.ops.mesh.customdata_custom_splitnormals_clear()
    if newuv:
        bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.002,area_weight=.3);bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(margin=.002,rotate=True);bpy.ops.object.mode_set(mode='OBJECT')
    lp.data.materials.clear();m=bpy.data.materials.new('b');m.use_nodes=True;lp.data.materials.append(m);nd=m.node_tree.nodes.new('ShaderNodeTexImage');m.node_tree.nodes.active=nd
    s.render.engine='CYCLES';s.cycles.samples=1;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.bake.use_selected_to_active=True;s.render.bake.cage_extrusion=.012;s.render.bake.max_ray_distance=.03;s.render.bake.margin=8;hp.select_set(True);lp.select_set(True);bpy.context.view_layer.objects.active=lp
    for x in hp.data.materials:   # (the texture's tint counts)
        for z in x.node_tree.nodes:
            if z.type=='EMISSION' and not z.inputs[0].links:print('no texture',x.name)
    def bake(kind,sz,f):
        im=bpy.data.images.new(f,sz,sz,float_buffer=False);im.colorspace_settings.name='sRGB' if kind=='EMIT' else 'Non-Color';nd.image=im
        if kind=='EMIT':s.cycles.samples=4
        bpy.ops.object.bake(type=kind);im.filepath_raw=W+f'/prep/{n}_{f}.png';im.file_format='PNG';im.save()
    bake('NORMAL',1024,'n')
    if newuv:bake('EMIT',2048,'d')
    me=lp.data;me.calc_loop_triangles();nt=len(me.loop_triangles);lt=np.zeros(nt*3,int);me.loop_triangles.foreach_get('loops',lt);tv=np.zeros(nt*3,int);me.loop_triangles.foreach_get('vertices',tv);uv=np.zeros(len(me.loops)*2);me.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,2)[lt];co=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
    k=np.concatenate([tv[:,None],np.round(uv*32768).astype(int)],1);_,a,b=np.unique(k,axis=0,return_index=True,return_inverse=True);V=co[tv[a]];np.savez(W+f'/prep/{n}_lp.npz',v=np.c_[V[:,0],V[:,2],-V[:,1]],uv=np.c_[uv[a][:,0],1-uv[a][:,1]],i=b.reshape(-1,3));print(n,'baked',nt,len(a))
for a in sys.argv[1:]:n,_,y=a.partition('=');main(n,bool(y))
