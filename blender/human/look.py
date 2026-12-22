# look.py MESH.npz OUT.png [views: front side back three face hand foot] [-w]: grey pictures of a mesh (v, f of three or four, m material a face) beside a ruler of 178 cm
import sys,os,numpy as np,bpy
from sdf import W
def scene(P,wire=False,ruler=True):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection;bl=lambda p:(p[0],-p[2],p[1])
    def mat(n,c,r=.6,e=0):
        m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r
        if e:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e
        return m
    M=[mat('skin',(.42,.42,.42)),mat('under',(.13,.13,.14),.8),mat('eye',(.62,.62,.62),.25)];o=None
    for k in('','eye_','under_'):
        if k+'v' not in P:continue
        v,f=P[k+'v'],P[k+'f'];me=bpy.data.meshes.new('m'+k);me.from_pydata([bl(p) for p in v],[],f.tolist());me.shade_smooth();ob=bpy.data.objects.new('m'+k,me);C.objects.link(ob)
        me.materials.append(M[{'':0,'eye_':2,'under_':1}[k]])
        if wire:
            w=ob.copy();w.data=me.copy();w.data.materials.clear();w.data.materials.append(mat('w',(.01,.02,.05)));C.objects.link(w);q=w.modifiers.new('w','WIREFRAME');q.thickness=wire;q.offset=1;q.use_replace=True
    def box(c,s,m):
        x=np.array([[i,j,k] for i in(-1,1) for j in(-1,1) for k in(-1,1)])*np.array(s)/2+np.array(c);me=bpy.data.meshes.new('b');me.from_pydata(x.tolist(),[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);ob=bpy.data.objects.new('b',me);me.materials.append(m);C.objects.link(ob);return ob
    return S,C,bl,mat,box
def shot(P,out,view,wire=False,spp=24):
    from mathutils import Vector
    S,C,bl,mat,box=scene(P,wire);D=dict(front=(0,8),side=(90,8),back=(180,8),three=(35,8),face=(20,8),faceside=(90,8),facefront=(0,8),hand=(60,8),foot=(35,30),handin=(-70,8),torso=(0,8),shoulder=(140,12));a,el=D[view];full=view in('front','side','back','three')
    a_=np.radians(a);e_=np.radians(el if not full else 0);d=np.array([np.sin(a_)*np.cos(e_),np.sin(e_),np.cos(a_)*np.cos(e_)]);v=P['v'];t=np.array([0,.89,0]);sc=2.02;W_,H_=760,1180
    hd=v[(v[:,0]>.18)&(v[:,1]<.92)&(v[:,1]>.6)].mean(0) if ((v[:,0]>.18)&(v[:,1]<.92)&(v[:,1]>.6)).any() else np.array([.38,.8,.05])
    if not full:t,sc={'face':((0,1.655,0),.36),'faceside':((0,1.655,0),.36),'facefront':((0,1.655,0),.36),'hand':(hd,.30),'handin':(hd,.30),'foot':((.12,.06,.05),.40),'torso':((0,1.2,0),.75),'shoulder':((.1,1.35,0),.55)}[view];t=np.array(t);W_=H_=900
    if full:
        rt=np.array([np.cos(a_),0,-np.sin(a_)]);k=mat('k',(.02,.02,.02),1);r_=mat('r',(.6,.03,.02),1);R=(np.cos(a_),np.sin(a_));base=-rt*.50;bk=-d*.0
        def bar(x,y,w,h,m):
            c=base+rt*x+np.array([0,y,0])+bk;o=box((0,0,0),(w,.002,h),m);o.location=bl(c);o.rotation_euler=(0,0,a_)
        bar(0,.89,.006,1.78,k)
        for i in range(0,179):
            if i%10==0 or i==178:bar(.014 if i<178 else .5,i/100,.028 if i<178 else 1.0,.003,k if i<178 else r_)
        for i in list(range(0,171,20))+[178]:
            cu=bpy.data.curves.new('t','FONT');cu.body=str(i);cu.size=.035 if i<178 else .045;cu.align_x='RIGHT';cu.align_y='CENTER';cu.materials.append(k if i<178 else r_);o=bpy.data.objects.new('t',cu);C.objects.link(o);o.location=bl(base-rt*.012+np.array([0,i/100,0]));o.rotation_euler=(np.pi/2,0,a_)
        box((0,0,-.005),(6,6,.01),mat('floor',(.30,.30,.30),.9))
    cd=bpy.data.cameras.new('c');cd.type='ORTHO';cd.ortho_scale=sc;c=bpy.data.objects.new('c',cd);C.objects.link(c);S.camera=c;c.location=bl(t+d*5);c.rotation_euler=(Vector(bl(t))-Vector(c.location)).to_track_quat('-Z','Y').to_euler()
    for az,h,en,sz in((a-42,50,170,2.2),(a+60,25,45,3),(a+165,45,130,2)):
        z=np.radians(az);g=np.radians(h);p=np.array([np.sin(z)*np.cos(g),np.sin(g),np.cos(z)*np.cos(g)])*4+np.array([0,1,0]);l=bpy.data.lights.new('l','AREA');l.energy=en;l.size=sz;o=bpy.data.objects.new('l',l);C.objects.link(o);o.location=bl(p);o.rotation_euler=(Vector(bl((0,1,0)))-Vector(o.location)).to_track_quat('-Z','Y').to_euler()
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.33,.33,.33,1);w.node_tree.nodes['Background'].inputs[1].default_value=.75
    S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=spp;S.cycles.use_denoising=True;S.cycles.max_bounces=3;S.view_settings.view_transform='Standard';S.render.resolution_x,S.render.resolution_y=W_,H_;S.render.threads_mode='FIXED';S.render.threads=2;S.render.filepath=out;bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    A=[a for a in sys.argv[1:] if a!='-w'];P=dict(np.load(A[0]));w='-w' in sys.argv;vs=A[2:]
    import subprocess
    if len(vs)==1:shot(P,A[1],vs[0],.0012 if w else False);sys.exit()
    # (two at a time, then side by side)
    ps=[];fs=[]
    for i,k in enumerate(vs):
        fn=f'{A[1]}.{i}.png';fs.append(fn);ps.append(subprocess.Popen([sys.executable,__file__,A[0],fn,k]+(['-w'] if w else []),stdout=subprocess.DEVNULL))
        if i%2:[p.wait() for p in ps]
    [p.wait() for p in ps];from PIL import Image
    I=[Image.open(f).convert('RGB') for f in fs];o=Image.new('RGB',(sum(i.width for i in I),max(i.height for i in I)));x=0
    for i in I:o.paste(i,(x,0));x+=i.width
    o.save(A[1])
