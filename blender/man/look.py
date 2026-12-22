# python look.py OUT.png W H file.npz[:r,g,b] ... -- cam tx ty tz dist yaw pitch fov [| more cams]: a quick clay render (Cycles)
import sys,bpy,numpy as np,math
from mathutils import Vector
a=sys.argv[1:];i=a.index('--');OUT,w,h=a[0],int(a[1]),int(a[2]);S=bpy.context
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
for s in a[3:i]:
    p,*c=s.split(':');Z=np.load(p);v=Z['v'][:,[0,2,1]]*[1,-1,1];m=bpy.data.meshes.new('m');m.from_pydata(v.tolist(),[],Z['f'].tolist());m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool));o=bpy.data.objects.new('m',m);sc.collection.objects.link(o)
    t=bpy.data.materials.new('m');t.use_nodes=True;b=t.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*(map(float,c[0].split(',')) if c else (.62,.5,.43)),1);b.inputs['Roughness'].default_value=.5;m.materials.append(t)
wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[0].default_value=(.45,.5,.58,1);wd.node_tree.nodes['Background'].inputs[1].default_value=.55
l=bpy.data.lights.new('s','SUN');l.energy=3.6;l.angle=.12;o=bpy.data.objects.new('s',l);o.rotation_euler=(math.radians(48),0,math.radians(38));sc.collection.objects.link(o)
sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=False;sc.render.resolution_x=w;sc.render.resolution_y=h;sc.view_settings.view_transform='Standard'
cd=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cd);sc.collection.objects.link(co);sc.camera=co;import cv2;R=[]
for k,c in enumerate(' '.join(a[i+1:]).split('|')):
    tx,ty,tz,d,yaw,pi,fov=map(float,c.split());yw,pt=math.radians(yaw),math.radians(pi);t=Vector((tx,-tz,ty));co.location=t+Vector((math.sin(yw)*math.cos(pt),-math.cos(yw)*math.cos(pt),math.sin(pt)))*d;co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler();cd.angle=math.radians(fov);cd.clip_start=.01
    sc.render.filepath=OUT+f'.{k}.png';bpy.ops.render.render(write_still=True);R.append(cv2.imread(OUT+f'.{k}.png'))
import os;cv2.imwrite(OUT,np.hstack(R));[os.remove(OUT+f'.{k}.png') for k in range(len(R))]
