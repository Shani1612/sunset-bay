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
def hair(tex,col):
    """cards of strands: cut by the picture's red, lit by its green and blue, darker at the root, a long highlight across"""
    m=bpy.data.materials.new('hair');m.use_nodes=True;t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(tex,check_existing=True);i.image.colorspace_settings.name='Non-Color'
    sp=t.nodes.new('ShaderNodeSeparateColor');t.links.new(i.outputs[0],sp.inputs[0]);uv=t.nodes.new('ShaderNodeUVMap');xy=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(uv.outputs[0],xy.inputs[0])
    def M(op,a,b_):
        n=t.nodes.new('ShaderNodeMath');n.operation=op
        for k,x in enumerate((a,b_)):
            if isinstance(x,(int,float)):n.inputs[k].default_value=x
            else:t.links.new(x,n.inputs[k])
        return n.outputs[0]
    root=M('MINIMUM',M('ADD',M('MULTIPLY',M('SUBTRACT',1.,xy.outputs[1]),2.2),.42),1.);lum=M('MULTIPLY',M('MULTIPLY',M('ADD',M('MULTIPLY',sp.outputs[1],1.9),.3),M('ADD',M('MULTIPLY',sp.outputs[2],.55),.45)),root)
    x=t.nodes.new('ShaderNodeVectorMath');x.operation='SCALE';x.inputs[0].default_value=col;t.links.new(lum,x.inputs['Scale']);t.links.new(x.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.42;b.inputs['Anisotropic'].default_value=.85;b.inputs['Anisotropic Rotation'].default_value=.25;b.inputs['Specular IOR Level'].default_value=.45
    tr=t.nodes.new('ShaderNodeBsdfTransparent');mx=t.nodes.new('ShaderNodeMixShader');t.links.new(M('GREATER_THAN',sp.outputs[0],.42),mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(b.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0]);return m
def room(light='noon',grid=True,samples=24,engine='CYCLES'):
    s=bpy.context.scene;s.render.engine=engine;s.cycles.device='CPU';s.cycles.samples=samples;s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.cycles.transparent_max_bounces=40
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
def cloth(f,dye):
    """a garment's three pictures (paint.py) and its dye: the same sums as the game's shader"""
    m=bpy.data.materials.new('cloth');m.use_nodes=True;t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    def tex(k,data):
        i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(f+'_'+k+'.png',check_existing=True)
        if data:i.image.colorspace_settings.name='Non-Color'
        s=t.nodes.new('ShaderNodeSeparateColor');t.links.new(i.outputs[0],s.inputs[0]);return i.outputs[0],s.outputs
    d,_=tex('d',0);_,M=tex('m',1);n,N=tex('n',1);x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[7].default_value=(*[c*1.22 for c in dye],1);t.links.new(M[1],x.inputs[0]);t.links.new(d,x.inputs[6]);t.links.new(x.outputs[2],b.inputs['Base Color']);t.links.new(N[2],b.inputs['Roughness'])
    c=t.nodes.new('ShaderNodeCombineColor');t.links.new(N[0],c.inputs[0]);t.links.new(N[1],c.inputs[1]);c.inputs[2].default_value=.97;k=t.nodes.new('ShaderNodeNormalMap');t.links.new(c.outputs[0],k.inputs['Color']);t.links.new(k.outputs[0],b.inputs['Normal']);b.inputs['Specular IOR Level'].default_value=.35;b.inputs['Sheen Weight'].default_value=.15;return m
