# the exported GLB back in Blender, posed by its own clips
import bpy,sys,os;from mathutils import Vector
SRCD=os.path.dirname(os.path.abspath(__file__));HERE=os.environ.get('PEOPLE_WORK',SRCD);bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=HERE+'/out/hum.glb');sc=bpy.context.scene
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
for o in bpy.data.objects:
    if o.name[:4] in('LOD1','LOD2'):o.hide_render=True
sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.use_denoising=True;w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=.8;w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.85,.9,1)
l=bpy.data.lights.new('s','SUN');l.energy=2.5;o=bpy.data.objects.new('s',l);sc.collection.objects.link(o);o.rotation_euler=(.8,.3,.4)
c=bpy.data.cameras.new('c');c.lens=50;co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);sc.camera=co;co.location=(2.6,-3.6,1.2);co.rotation_euler=(Vector((0,0,.92))-co.location).to_track_quat('-Z','Y').to_euler();sc.render.resolution_x=330;sc.render.resolution_y=500
for t in list(rig.animation_data.nla_tracks):rig.animation_data.nla_tracks.remove(t)
for n in ('Idle','Walk','Run','Drive','Phone','Guard'):
    a=next(x for x in bpy.data.actions if x.name.split('_')[0]==n);rig.animation_data.action=a
    if len(a.slots):rig.animation_data.action_slot=a.slots[0]
    sc.frame_set(int(a.frame_range[0]+(a.frame_range[1]-a.frame_range[0])*.3));sc.render.filepath=HERE+'/r/p_'+n+'.png';bpy.ops.render.render(write_still=True)
