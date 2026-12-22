# a look at outfits straight from parts_<sex>.npz, before the game: outfit.py OUT W H cam 'M:tee+jeans+sneakers+short01' ...  (cam: front|back|face|feet)
import sys,os,json,bpy,math,numpy as np
from mathutils import Vector
SRCD=os.path.dirname(os.path.abspath(__file__));WK=os.environ.get('PEOPLE_WORK',SRCD);a=sys.argv[1:];OUT,W,H,CAM=a[0],int(a[1]),int(a[2]),a[3];bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
Z={s:np.load(WK+'/parts_'+s+'.npz') for s in 'MF'};A=WK+'/atlas/';tex=os.path.exists(A+'cloth_d.png') and '--clay' not in a
COL=dict(top=(.35,.5,.6),bottom=(.12,.18,.35),shoes=(.7,.7,.68),hair=(.12,.07,.04),body=(.75,.5,.38),beard=(.12,.07,.04),bag=(.4,.25,.1),hat=(.6,.1,.1),glasses=(.02,.02,.02),eyes=(.9,.9,.9),lashes=(0,0,0))
def mat(k,cards):
    m=bpy.data.materials.new(k);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*COL[k],1);b.inputs['Roughness'].default_value=.75
    if tex:
        f='skin' if k=='body' else 'cloth'
        def im(n,cs):
            i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(A+n,check_existing=True);i.image.colorspace_settings.name=cs;return i
        d=im('skin_'+SX+'l_d.png' if f=='skin' else 'cloth_d.png','sRGB');q=im('skin_'+SX+'_m.png' if f=='skin' else 'cloth_m.png','Non-Color');s=t.nodes.new('ShaderNodeSeparateColor');t.links.new(q.outputs[0],s.inputs[0])
        if f=='cloth':
            mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';t.links.new(s.outputs[1],mx.inputs[0]);t.links.new(d.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(*[c**1 for c in COL[k]],1);t.links.new(mx.outputs[2],b.inputs['Base Color'])
            if cards:g=t.nodes.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.42;t.links.new(s.outputs[0],g.inputs[0]);t.links.new(g.outputs[0],b.inputs['Alpha'])
        else:t.links.new(d.outputs[0],b.inputs['Base Color'])
        nn=im('skin_'+SX+'_n.png' if f=='skin' else 'cloth_n.png','Non-Color');nm=t.nodes.new('ShaderNodeNormalMap');t.links.new(nn.outputs[0],nm.inputs[1]);t.links.new(nm.outputs[0],b.inputs['Normal'])
    return m
L=[x for x in a[4:] if ':' in x];n=len(L)
for q,o in enumerate(L):
    SX,ps=o.split(':');z=Z[SX];M=json.loads(str(z['meta']));ps=ps.split('+');shp=[p for p in ps if p in('slim','heavy','musc','old','afr','asi','fa','fb','fc')];ps=['body','eyes','lashes']+[p for p in ps if p not in shp];S=json.loads(str(z['lm']))['shapes'];bits=sum(1<<M[p]['bit'] for p in ps if M[p]['bit']>=0)
    for p in ps:
        P=z[p+'.0.P'];v=P[0].copy()
        for s in shp:v+=P[S.index(s)]-P[0]
        F=z[p+'.0.F'];U=z[p+'.0.U'];k=(z[p+'.0.B']&bits)==0;hv=set(F[~k].ravel().tolist());F,U=F[k],U[k];me=bpy.data.meshes.new(p);me.from_pydata([tuple(x) for x in v],[],F.tolist());u=me.uv_layers.new(name='U');uv=M[p]['uv'];u.data.foreach_set('uv',np.stack([uv[0]+U[...,0]*uv[2],1-(uv[1]+U[...,1]*uv[2])],-1).astype(np.float32).ravel())
        me.polygons.foreach_set('use_smooth',[True]*len(F));me.update()
        if p=='body':
            N=np.array([x.vector[:] for x in me.vertex_normals])
            for i in hv:me.vertices[i].co-=Vector(N[i])*.006
        ob=bpy.data.objects.new(p,me);ob.location=((q-(n-1)/2)*(.95 if CAM in('front','back') else .5),0,0);sc.collection.objects.link(ob);me.materials.append(mat(M[p]['kind'],M[p].get('cards')))
sc.render.engine='CYCLES';sc.cycles.samples=int(os.environ.get('SMP',10));sc.cycles.use_denoising=True;sc.cycles.transparent_max_bounces=24;sc.view_settings.view_transform='AgX';w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,.95,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
l=bpy.data.lights.new('s','SUN');l.energy=3;l.angle=.05;o=bpy.data.objects.new('s',l);sc.collection.objects.link(o);o.rotation_euler=(.75,.35,.3) if CAM!='back' else (-.75,.3,.3)
wd=n*(.95 if CAM in('front','back') else .5);c=bpy.data.cameras.new('c');c.type='ORTHO';co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);sc.camera=co;c.ortho_scale=max(wd,wd) if W>=H else wd*H/W
p={'front':((0,-6,.88),(0,0,.88)),'back':((0,6,.88),(0,0,.88)),'face':((1.2,-6,1.55),(0,0,1.52)),'feet':((1.5,-5,2.5),(0,0,.08))}[CAM];co.location=p[0];co.rotation_euler=(Vector(p[1])-Vector(p[0])).to_track_quat('-Z','Y').to_euler();sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.filepath=OUT;bpy.ops.render.render(write_still=True)
