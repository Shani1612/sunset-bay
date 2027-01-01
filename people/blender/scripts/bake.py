# the sculpt's fine shape (677,000 points) as a picture on the coarse skin: normals and hollows, per sex -> bake_M.npz, bake_F.npz
# run: PW=work blender -b --python bake.py
import bpy,os,sys,numpy as np
W=os.environ['PW']+'/';B=np.load(W+'base.npz');A=np.load(W+'atlas.npz');N=2048;F=B['faces'];n=np.where(F[:,3]>=0,4,3);FL=[[int(v) for v in q if v>=0] for q in F];side=A['side'];UV=A['uv'];L=B['loops']
import glob
s=bpy.context.scene;bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=False
with bpy.data.libraries.load(glob.glob(W+'hbm/*/human_base_meshes_bundle.blend')[0]) as (a,b):b.objects=['GEO-body_male_realistic','GEO-body_female_realistic']
im=bpy.data.images.new('b',N,N,float_buffer=True,is_data=True)
for sx,name in (('M','male'),('F','female')):
    o=bpy.data.objects[f'GEO-body_{name}_realistic'];s.collection.objects.link(o);o.location=(0,0,0);m=o.modifiers[0];m.levels=m.render_levels=m.total_levels;z=B['hi'+sx][:10,2].mean()
    bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;v0=np.array(e.vertices[0].co);o.location=(B['hi'+sx][0]-v0).tolist()
    me=bpy.data.meshes.new('low');g=[i for i in range(len(FL)) if side[i]==1];me.from_pydata(B['V'+sx].astype(float).tolist(),[],FL);me.polygons.foreach_set('use_smooth',[True]*len(FL));u=me.uv_layers.new();q=UV.copy();q[:,1]=1-q[:,1]
    # (the right half lies on the left in the picture: it is moved a whole picture aside)
    fc=np.repeat(np.arange(len(F)),n);q[side[fc]==0,0]+=2;u.data.foreach_set('uv',q.ravel());lo=bpy.data.objects.new('low',me);s.collection.objects.link(lo);mt=bpy.data.materials.new('m');mt.use_nodes=True;me.materials.append(mt);t=mt.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;mt.node_tree.nodes.active=t
    for x in s.objects:x.select_set(False)
    o.select_set(True);lo.select_set(True);bpy.context.view_layer.objects.active=lo;out={}
    b=s.render.bake;b.use_selected_to_active=True;b.cage_extrusion=.004;b.max_ray_distance=.012;b.margin=8
    for kind,sm in(('NORMAL',1),('AO',24)):
        s.cycles.samples=sm;bpy.ops.object.bake(type=kind);a=np.empty(N*N*4,np.float32);im.pixels.foreach_get(a);out[kind]=(a.reshape(N,N,4)[::-1,:,:3]*65535).astype(np.uint16)
    np.savez_compressed(W+f'bake_{sx}.npz',n=out['NORMAL'],ao=out['AO'][...,0]);print(sx,'baked',out['NORMAL'].mean((0,1)));o.hide_render=lo.hide_render=True;bpy.data.objects.remove(o);bpy.data.objects.remove(lo)
