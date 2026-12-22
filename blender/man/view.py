# python view.py OUT.png W H -- cam|cam ... : the man as he is so far, with his textures (Cycles). SHAPE=Blink_L:1,A:.5  HIDE=hair,shirt
import sys,bpy,math,glob,numpy as np,cv2;from sdf import *
from mathutils import Vector
a=sys.argv[1:];i=a.index('--');OUT,w,h=a[0],int(a[1]),int(a[2]);HIDE=os.environ.get('HIDE','').split(',');SH=dict((x.split(':')[0],float(x.split(':')[1])) for x in os.environ.get('SHAPE','').split(',') if x)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def img(n,cs='sRGB'):
    p=W+f'/tex/{n}.png'
    if not os.path.exists(p):return None
    m=bpy.data.images.load(p);m.colorspace_settings.name=cs;return m
def mat(n,base,rough=.6,alpha=False,sss=0.,normal=None,rmap=None,trans=False,spec=.5):
    t=bpy.data.materials.new(n);t.use_nodes=True;T=t.node_tree;b=T.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=spec
    if base:
        x=T.nodes.new('ShaderNodeTexImage');x.image=img(base);T.links.new(x.outputs[0],b.inputs['Base Color']);
        if alpha:T.links.new(x.outputs[1],b.inputs['Alpha'])
    if normal and img(normal):y=T.nodes.new('ShaderNodeTexImage');y.image=img(normal,'Non-Color');z=T.nodes.new('ShaderNodeNormalMap');T.links.new(y.outputs[0],z.inputs[1]);T.links.new(z.outputs[0],b.inputs['Normal'])
    if rmap and img(rmap):y=T.nodes.new('ShaderNodeTexImage');y.image=img(rmap,'Non-Color');T.links.new(y.outputs[0],b.inputs['Roughness'])
    if sss:b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(.012,.004,.002);b.inputs['Subsurface Scale'].default_value=.6
    if trans:b.inputs['Alpha'].default_value=.08;b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Roughness'].default_value=.03;b.inputs['Specular IOR Level'].default_value=.8
    return t
M={'skin':mat('skin','skin_d',.5,sss=.12,normal='skin_n',rmap='skin_r',spec=.4),'eye':mat('eye','eye',.25),'cornea':mat('cornea',None,trans=True),'lash':mat('lash','lash',.7,1,spec=.1),'teeth':mat('teeth','teeth',.25),'cloth':mat('cloth','cloth_d',.85,normal='cloth_n',rmap='cloth_r',spec=.2),'hair':mat('hair','hair',.55,1,spec=.25)}
from dress import keep
def put(n,p,m):
    Z=np.load(p);v=Z['v'].copy();[v.__iadd__(Z['S_'+k]*x) if 'S_'+k in Z else 0 for k,x in SH.items() if n!='skin'];
    if n=='skin':
        for k,x in SH.items():v[:int(Z['nfv'])]+=Z['S_'+k]*x
    q=v[:,[0,2,1]]*[1,-1,1];me=bpy.data.meshes.new(n);fc=Z['f'];kp=keep(Z) if n=='skin' else np.ones(len(fc),bool);fc=fc[kp];me.from_pydata(q.tolist(),[],fc.tolist());me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));u=me.uv_layers.new();uv=Z['uv'];uv=uv[kp] if uv.ndim==3 else uv[fc];u.data.foreach_set('uv',uv.reshape(-1).astype(np.float32))
    if 'n' in Z:me.normals_split_custom_set_from_vertices((Z['n'][:,[0,2,1]]*[1,-1,1]).tolist())
    o=bpy.data.objects.new(n,me);sc.collection.objects.link(o);me.materials.append(m);return o
put('skin',W+'/skin.npz',M['skin']);PM=dict(shirt='cloth',jeans='cloth',eyeL='eye',eyeR='eye',corneaL='cornea',corneaR='cornea',lashes='lash',teeth='teeth',hair='hair',beard='hair',brows='hair')
for p in sorted(glob.glob(W+'/parts/*.npz')):
    n=os.path.basename(p)[:-4]
    if n in HIDE:continue
    if n not in PM:M[n]=mat(n,n+'_d',.8,normal=n+'_n',rmap=n+'_r');PM[n]=n
    put(n,p,M[PM[n]])
wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[0].default_value=(.55,.62,.72,1);wd.node_tree.nodes['Background'].inputs[1].default_value=.75
l=bpy.data.lights.new('s','SUN');l.energy=3.2;l.color=(1,.94,.86);l.angle=.05;o=bpy.data.objects.new('s',l);o.rotation_euler=(math.radians(48),0,math.radians(38));sc.collection.objects.link(o)
sc.render.engine='CYCLES';sc.cycles.samples=int(os.environ.get('SPP',32));sc.cycles.use_denoising=False;sc.cycles.transparent_max_bounces=24;sc.render.resolution_x=w;sc.render.resolution_y=h;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
cd=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cd);sc.collection.objects.link(co);sc.camera=co;R=[]
for k,c in enumerate(' '.join(a[i+1:]).split('|')):
    tx,ty,tz,d,yaw,pi,fov=map(float,c.split());yw,pt=math.radians(yaw),math.radians(pi);t=Vector((tx,-tz,ty));co.location=t+Vector((math.sin(yw)*math.cos(pt),-math.cos(yw)*math.cos(pt),math.sin(pt)))*d;co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler();cd.angle=math.radians(fov);cd.clip_start=.01
    sc.render.filepath=OUT+f'.{k}.png';bpy.ops.render.render(write_still=True);R.append(cv2.imread(OUT+f'.{k}.png'));os.remove(OUT+f'.{k}.png')
cv2.imwrite(OUT,np.hstack(R))
