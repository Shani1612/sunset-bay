import bpy,sys,os,math
from mathutils import Vector
SRCD=os.path.dirname(os.path.abspath(__file__));HERE=os.environ.get('PEOPLE_WORK',SRCD);a=sys.argv[sys.argv.index('--')+1:];OUT=a[0];which=a[1].split(',');smp=int(a[2]) if len(a)>2 else 40
bpy.ops.wm.open_mainfile(filepath=HERE+'/hum2.blend');sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=smp;sc.cycles.use_denoising=True;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.cycles.transparent_max_bounces=24
rig=bpy.data.objects['Rig'];from mathutils import Quaternion,Matrix
def rot(n,ax,d):       # turn a bone about a world axis
    b=rig.pose.bones['mixamorig:'+n];M=b.matrix.copy();bpy.context.view_layer.update();b.matrix=Matrix.Translation(M.translation)@Matrix.Rotation(math.radians(d),4,ax)@Matrix.Translation(-M.translation)@M;bpy.context.view_layer.update()
rot('LeftArm','Y',28);rot('RightArm','Y',-28);rot('LeftForeArm','X',-14);rot('RightForeArm','X',-14)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.72,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
def lamp(p,s,e,c):
    l=bpy.data.lights.new('l','AREA');l.size=s;l.energy=e;l.color=c;o=bpy.data.objects.new('l',l);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector((0,0,1.4))-Vector(p)).to_track_quat('-Z','Y').to_euler()
lamp((-1.7,-2.2,2.7),.9,95,(1,.94,.86));lamp((2.2,-1.4,1.7),1.6,20,(.8,.88,1));lamp((1.0,2.0,2.6),.8,75,(1,.95,.9))
bpy.ops.mesh.primitive_plane_add(size=30);p=bpy.context.object;m=bpy.data.materials.new('f');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.33,.32,.30,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9;p.data.materials.append(m)
V=dict(front=((0,-4.3,1.0),(0,0,.92),50,600,1100),side=((4.3,-.3,1.0),(0,0,.92),50,600,1100),back=((-1.6,4.0,1.3),(0,0,.92),50,600,1100),face=((-.13,-.92,1.70),(0,-.06,1.70),85,1000,1000),prof=((.9,-.35,1.72),(0,-.05,1.70),85,1000,1000),q34=((.55,-.75,1.74),(0,-.05,1.70),85,1000,1000),eye=((.02,-.62,1.69),(.02,-.1,1.69),140,1000,700),top=((-.35,-.6,2.15),(0,-.04,1.75),85,1000,1000),hand=((-.75,-.9,1.0),(-.30,0,.95),70,900,900),body=((.5,-1.7,1.35),(0,0,1.2),55,900,1000))
for k in which:
    k,_,ex=k.partition(':');p,t,f,W,H=V[k]
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data.shape_keys:
            for b in o.data.shape_keys.key_blocks[1:]:b.value=0
            for e in ex.split('+'):
                if e and e in o.data.shape_keys.key_blocks:o.data.shape_keys.key_blocks[e].value=1
    c=bpy.data.cameras.new('c');c.lens=f;co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);co.location=p;co.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();sc.camera=co;sc.render.resolution_x=W;sc.render.resolution_y=H;c.clip_start=.01
    sc.render.filepath=OUT+'_'+k+ex.replace('+','')+'.png';bpy.ops.render.render(write_still=True)
