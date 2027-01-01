# the photo studio: a grey room with a centimetre grid, three lights (noon, sunset, a street lamp at night) and cameras all round.
#   studio.room(light) ; studio.shot(path, at, dist, az, el, lens) ; studio.sheet(out, [paths], columns)
import bpy,math,os
from mathutils import Vector
W=os.environ.get('PW','/tmp/pw')
def _mat(name,col,rough=.9):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name);m.use_nodes=True
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;return m
def clay():return _mat('clay',(.42,.30,.24),.55)
def eyes(tex,iris):
    """the white with the iris (its colour laid over the grey picture), and the clear cornea"""
    m=bpy.data.materials.new('eye');m.use_nodes=True;t=m.node_tree;p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(tex);x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY'
    x.inputs[7].default_value=(*[min(1,c*1.25) for c in iris],1);i.image.alpha_mode='CHANNEL_PACKED';t.links.new(i.outputs[0],x.inputs[6]);t.links.new(i.outputs[1],x.inputs[0]);t.links.new(x.outputs[2],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.35
    c=bpy.data.materials.new('cornea');c.use_nodes=True;t=c.node_tree;o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');a=t.nodes.new('ShaderNodeBsdfTransparent');g=t.nodes.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.03;f=t.nodes.new('ShaderNodeFresnel');f.inputs[0].default_value=1.38;k=t.nodes.new('ShaderNodeMixShader')
    t.links.new(f.outputs[0],k.inputs[0]);t.links.new(a.outputs[0],k.inputs[1]);t.links.new(g.outputs[0],k.inputs[2]);t.links.new(k.outputs[0],o.inputs[0]);return m,c
def skin(p):
    """p: the pictures of look.make()"""
    m=bpy.data.materials.new('skin');m.use_nodes=True;t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    def tex(f,data):
        i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(f)
        if data:i.image.colorspace_settings.name='Non-Color'
        return i.outputs[0]
    t.links.new(tex(p['c'],0),b.inputs['Base Color']);t.links.new(tex(p['r'],1),b.inputs['Roughness']);n=t.nodes.new('ShaderNodeNormalMap');t.links.new(tex(p['n'],1),n.inputs['Color']);t.links.new(n.outputs[0],b.inputs['Normal'])
    b.inputs['Subsurface Weight'].default_value=.55;b.inputs['Subsurface Radius'].default_value=(1,.35,.18);b.inputs['Subsurface Scale'].default_value=.0045;b.inputs['Specular IOR Level'].default_value=.42;return m
def room(light='noon',grid=True,samples=24,engine='CYCLES'):
    s=bpy.context.scene;s.render.engine=engine;s.cycles.device='CPU';s.cycles.samples=samples;s.cycles.use_denoising=True;s.cycles.max_bounces=5
    s.render.threads_mode='AUTO';s.view_settings.view_transform='AgX';s.view_settings.look='None'
    for o in [o for o in s.objects if o.name.startswith('ST_')]:bpy.data.objects.remove(o)
    w=s.world or bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND')
    sky,st,sun,sc,el,az,size=dict(noon=((.62,.72,.9),.55,4.2,(1,.96,.9),52,-35,.02),sunset=((.55,.5,.62),.32,3.6,(1,.55,.28),9,-60,.03),lamp=((.05,.06,.1),.25,0,(1,1,1),0,0,0))[light]
    bg.inputs[0].default_value=(*sky,1);bg.inputs[1].default_value=st
    if sun:
        L=bpy.data.lights.new('ST_sun','SUN');L.energy=sun;L.color=sc;L.angle=size;o=bpy.data.objects.new('ST_sun',L);s.collection.objects.link(o)
        o.rotation_euler=(math.radians(90-el),0,math.radians(az))
    else:
        L=bpy.data.lights.new('ST_lamp','SPOT');L.energy=900;L.color=(1,.78,.5);L.spot_size=2.2;L.shadow_soft_size=.15;o=bpy.data.objects.new('ST_lamp',L);s.collection.objects.link(o);o.location=(-1.3,-2.2,5)
        o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
    def plane(n,pts,m):
        me=bpy.data.meshes.new(n);me.from_pydata(pts,[],[(0,1,2,3)]);ob=bpy.data.objects.new(n,me);me.materials.append(m);s.collection.objects.link(ob);return ob
    g=_mat('ST_grey',(.28,.28,.28));plane('ST_floor',[(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],g)
def shot(path,at,dist=3.,az=0.,el=0.,lens=85,res=(360,480),ortho=None):
    s=bpy.context.scene;c=bpy.data.objects.get('ST_cam')
    if not c:c=bpy.data.objects.new('ST_cam',bpy.data.cameras.new('ST_cam'));s.collection.objects.link(c)
    s.camera=c;a,e=math.radians(az),math.radians(el);at=Vector(at)
    # (az 0 is the front: the body looks along -y)
    c.location=at+dist*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)));c.rotation_euler=(at-c.location).to_track_quat('-Z','Y').to_euler()
    c.data.lens=lens;c.data.clip_start=.01;c.data.type='ORTHO' if ortho else 'PERSP'
    if ortho:c.data.ortho_scale=ortho
    s.render.resolution_x,s.render.resolution_y=res;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.filepath=path;bpy.ops.render.render(write_still=True);return path
def sheet(out,paths,cols,tags=None,w=None):
    # (Blender has no Pillow: the sheet is put together with numpy and saved by Blender)
    import numpy as np
    A=[]
    for p in paths:
        i=bpy.data.images.load(p);a=np.array(i.pixels[:],np.float32).reshape(i.size[1],i.size[0],4)[::-1];A.append(a);bpy.data.images.remove(i)
    h,wd=A[0].shape[:2];r=(len(A)+cols-1)//cols;S=np.ones((r*(h+4),cols*(wd+4),4),np.float32)
    for k,a in enumerate(A):y,x=k//cols*(h+4),k%cols*(wd+4);S[y:y+h,x:x+wd]=a[:h,:wd]
    o=bpy.data.images.new('sheet',S.shape[1],S.shape[0]);o.pixels=S[::-1].ravel();o.filepath_raw=out;o.file_format='JPEG' if out.endswith('jpg') else 'PNG';o.save();bpy.data.images.remove(o)
def body(at,out,views=((0,0),(35,0),(90,0),(180,0)),light='noon',**k):
    room(light);P=[shot(f'{W}/r/_{i}.png',at,az=a,el=e,**k) for i,(a,e) in enumerate(views)];sheet(out,P,len(P))
