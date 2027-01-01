# renders bodies saved by the numpy stages: PW=work blender -b --python view.py -- list.json
#   list: {"out":file,"cols":n,"light":..,"items":[{"npz":f,"key":k,"at":[x,y,z],"dist":..,"az":..,"el":..,"lens":..}],"res":[w,h],"sub":1}
import bpy,sys,os,json,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import studio as S
W=os.environ['PW']+'/';L=json.load(open(sys.argv[-1]));B=np.load(W+'base.npz');import wear;F=[[int(v) for v in q if v>=0] for q in B['faces']];bpy.ops.wm.read_factory_settings(use_empty=True);S.room(L.get('light','noon'),samples=L.get('samples',20))
def mesh(n,V,F,m,sub=0):
    me=bpy.data.meshes.new(n);me.from_pydata(np.asarray(V,float).tolist(),[],F);me.materials.append(m);o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o)
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if sub:x=o.modifiers.new('s','SUBSURF');x.levels=x.render_levels=sub
    return o
EY=json.load(open(W+'eye.json'));eye,cor=S.eyes(W+'eye.png',L.get('iris',(.30,.155,.075)))
_A=np.load(W+'atlas.npz')['uv'].copy() if os.path.exists(W+'atlas.npz') else None
if _A is not None:_A[:,1]=1-_A[:,1];UVF={tuple(q):[_A[l+i].tolist() for i in range(len(q))] for q,l in zip(F,B['loops'])}
P=[];last=None;obs=[]
for i,it in enumerate(L['items']):
    k=(it['npz'],it['key'])
    if k!=last:
        for o in obs:bpy.data.objects.remove(o)
        D=np.load(it['npz']);V=D[it['key']];C,F2=wear.shells(np.asarray(V,float),F,B['fs'],B['VM']);
        sk=it.get('skin');b_=mesh('b',V,F2,S.skin(sk) if sk else S.clay(),L.get('sub',1));obs=[b_]
        if sk:uv=b_.data.uv_layers.new();uv.data.foreach_set('uv',[x for q in F2 for c in UVF[tuple(q)] for x in c])
        # (underwear in every picture, always: the bodies are only the base the clothes go on)
        for P2,G in C:
            o=mesh('w',P2,G,S._mat('under',(.16,.165,.175),.95),1);x=o.modifiers.new('t','SOLIDIFY');x.thickness=.0025;x.offset=1;obs.append(o)
        if it['key']+'_eye' in D.files:
            er=it.get('er',.0118)
            for c in D[it['key']+'_eye']:
                o=mesh('e',np.array(EY['V'])*er+c,EY['F'],eye);obs.append(o);u=o.data.uv_layers.new();u.data.foreach_set('uv',[x for p in o.data.polygons for v in p.vertices for x in EY['uv'][v]])
                obs.append(mesh('c',np.array(EY['C'])*er+c,EY['G'],cor))
        if it.get('hair'):
            h=it['hair'];Z=np.load(W+'hair.npz') if 'Z' not in globals() else Z;HP=D[h['key']] if h.get('key') else Z[h['name']+'_P'];HF=Z[h['name']+'_F'];U=Z[h['name']+'_U'].copy();U[:,1]=1-U[:,1];o=mesh('h',HP,HF.tolist(),S.hair(W+'hair.png',h['col']));u=o.data.uv_layers.new();u.data.foreach_set('uv',U[HF.ravel()].astype(np.float32).ravel());o.data.normals_split_custom_set_from_vertices(Z[h['name']+'_N'].tolist());obs.append(o)
        if it['key']+'_lash' in D.files:q=D[it['key']+'_lash'];obs.append(mesh('l',q,[[i*5,i*5+1,i*5+3] for i in range(len(q)//5)]+[[i*5,i*5+3,i*5+2] for i in range(len(q)//5)]+[[i*5+2,i*5+3,i*5+4] for i in range(len(q)//5)],S._mat('lash',(.008,.006,.005),.6)))
        last=k
    P.append(S.shot(f'{W}r/_v{i}.png',it['at'],it.get('dist',3),it.get('az',0),it.get('el',0),it.get('lens',85),L.get('res',[300,400])))
S.sheet(L['out'],P,L['cols']);print('SHEET',L['out'])
