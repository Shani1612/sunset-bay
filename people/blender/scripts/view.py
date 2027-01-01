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
kinds=lambda it:(lambda h:h|({'top','bottom'} if 'dress' in h else set()))({str(np.load(W+f'cl_{x[0]}.npz')['kind']) for x in it.get('wear',[])})
P=[];last=None;obs=[]
for i,it in enumerate(L['items']):
    k=(it['npz'],it['key'])
    if k!=last:
        for o in obs:bpy.data.objects.remove(o)
        D=np.load(it['npz']);V=D[it['key']];C,F2=wear.shells(np.asarray(V,float),F,B['fs'],B['VM'],only=[k for k in ('bottom','top') if k not in kinds(it)]);
        sk=it.get('skin');b_=mesh('b',V,F2,S.skin(sk) if sk else S.clay(),L.get('sub',1));obs=[b_]
        if sk:uv=b_.data.uv_layers.new();uv.data.foreach_set('uv',[x for q in F2 for c in UVF[tuple(q)] for x in c])
        # (underwear in every picture, always: the bodies are only the base the clothes go on)
        # (real garments take the place of the underwear they cover, never leave it out)
        wr=[np.load(W+f'cl_{x[0]}.npz') for x in it.get('wear',[])];have={str(z['kind']) for z in wr};FAB=dict(jersey=(.30,.31,.32),denim=(.045,.075,.14),twill=(.22,.18,.12),poplin=(.45,.52,.60),lycra=(.03,.03,.035),fleece=(.16,.19,.24),viscose=(.34,.10,.09),linen=(.48,.45,.38))
        if wr:
            hid=set()
            for z in wr:hid|=set(np.where(z['hide'])[0].tolist())
            me=obs[0].data;import bmesh;bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[q for q in bm.faces if all(v.index in hid for v in q.verts)],context='FACES');bm.to_mesh(me);bm.free()
            for z,x in zip(wr,it['wear']):
                col=x[1] if len(x)>1 else FAB[str(z['fab'])];t_=W+'tx/'+x[0]+('_'+x[2] if len(x)>2 else '');ok=os.path.exists(t_+'_d.png')
                o=mesh('cl',z['P'] if ok else z['sP'],(z['F'] if ok else z['fF']).tolist(),S.cloth(t_,col) if ok else S._mat('cl_'+x[0],col,.9),0);obs.append(o)
                if ok:u=o.data.uv_layers.new();u.data.foreach_set('uv',z['uv'].astype(np.float32).ravel())
        lf=max([float(z['lift']) for z in wr if 'lift' in z.files]+[0])
        for o in bpy.data.objects:
            if 'ground' in o.name.lower() or 'floor' in o.name.lower():o.location.z=-lf
        for (P2,G),kd in zip(C,('bottom','top')):
            if kd in have or 'dress' in have:continue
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
