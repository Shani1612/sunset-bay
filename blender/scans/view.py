# look at people in clips without the game: python view.py OUT.png yaw ID:clip:frac[,frac...] ... (clip as in clips_*.npz, or bind)
import bpy,sys,math
from lib import *
from mathutils import Vector
import pack
def pose(g,ID,clip,fr,info):
    J=g.J;N=J['nodes'];Mw=g.world();X=info['scan'];C=np.load(W+f'/clips_{X}.npz');sk=J['skins'][0];par={c:i for i,n in enumerate(N) for c in n.get('children',[])};ql={}
    if clip!='bind':
        kind=clip.rstrip('0123456789');real=info['moves'].get(kind)
        if real:q=C[real+'_q'];f=int(fr*(len(q)-1));ql=dict(zip(C['names'],q[f]))
        else:
            a=rigs()[X].C[clip];t=a[('pelvis','t')][0];f=int(fr*(len(t)-1));ql={k:v[1][min(f,len(v[1])-1)] for (k,p),v in a.items() if p=='r' and k!='root'}
        A=next(a for a in J['animations'] if a['name']==kind or a['name']==clip);pel=g.acc(A['samplers'][0]['output'])[f]
        for i,n in enumerate(N):
            k=n['name']
            if k in ql and k!='root' and not(info.get('hold') and k[-1] in info['hold'] and k[:4] in('clav','uppe','lowe','hand','thum','inde','midd','ring','pink')):n['rotation']=[float(x) for x in ql[k]]
            if k=='pelvis':n['translation']=pel.tolist()
        Mw=g.world()
    ib=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);return np.array([Mw[j]@ib[k] for k,j in enumerate(sk['joints'])])
def mesh(g,B,l,x,yaw,tex):
    p=g.J['meshes'][l]['primitives'][0];a=p['attributes'];v=g.acc(a['POSITION']);j=g.acc(a['JOINTS_0']);w=g.acc(a['WEIGHTS_0']);h=np.c_[v,np.ones(len(v))];o=sum(w[:,k:k+1]*np.einsum('nij,nj->ni',B[j[:,k]],h) for k in range(4))[:,:3]
    c,s=math.cos(yaw),math.sin(yaw);o=np.c_[o[:,0]*c+o[:,2]*s+x,o[:,0]*s-o[:,2]*c,o[:,1]];i=g.acc(p['indices']).reshape(-1,3);m=bpy.data.meshes.new('m');m.from_pydata(o.tolist(),[],i.tolist());u=m.uv_layers.new();uv=g.acc(a['TEXCOORD_0'])[i.ravel()].copy();uv[:,1]=1-uv[:,1];u.data.foreach_set('uv',uv.ravel());m.polygons.foreach_set('use_smooth',[True]*len(i));m.materials.append(tex);b=bpy.data.objects.new('m',m);bpy.context.scene.collection.objects.link(b)
def mat(p):
    m=bpy.data.materials.new(p);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.8;b.inputs['Specular IOR Level'].default_value=.2;i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(p);t.links.new(i.outputs[0],b.inputs['Base Color']);return m
if __name__=='__main__':
    out,yaw=sys.argv[1],math.radians(float(sys.argv[2]));bpy.ops.wm.read_factory_settings(use_empty=True);x=0;mm={}
    for a in sys.argv[3:]:
        ID,clip,fs=a.split(':')[:3];l=int((a.split(':')+['0'])[3]);info=json.load(open(W+f'/info/{ID}.json'))
        t=W+f"/tex/s_{info['tex']}_d.jpg";t=t if os.path.exists(t) else str(np.load(W+f"/rig/{info['src']}.npz")['tex'])
        if t not in mm:mm[t]=mat(t)
        for f in fs.split(','):g=G(pack.OUT+ID+'.glb');mesh(g,pose(g,ID,clip,float(f),info),l,x,yaw,mm[t]);x+=.95
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False;s.cycles.max_bounces=2;s.view_settings.view_transform='Standard';w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.85,1,1)
    L=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));L.data.energy=2.5;s.collection.objects.link(L);L.rotation_euler=(.8,.2,-.4);bpy.ops.mesh.primitive_plane_add(size=60)
    c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(c);s.camera=c;c.data.type='ORTHO';n=round(x/.95);c.data.ortho_scale=max(.95*n,2.05);c.location=((x-.95)/2,-20,.97+1.4);c.rotation_euler=(math.radians(90-4),0,0);px=int(os.environ.get('PX',230));s.render.resolution_x=px*n;s.render.resolution_y=int(px*2.05/.95);s.render.filepath=os.path.abspath(out);bpy.ops.render.render(write_still=True)
