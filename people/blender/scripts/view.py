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
eye=S._mat('eyew',(.75,.72,.68),.12);ir=S._mat('iris',(.09,.05,.025),.1);P=[];last=None;obs=[]
us=B['eyeM'].astype(float);uc=(us.max(0)+us.min(0))/2
for i,it in enumerate(L['items']):
    k=(it['npz'],it['key'])
    if k!=last:
        for o in obs:bpy.data.objects.remove(o)
        D=np.load(it['npz']);V=D[it['key']];C,F2=wear.shells(np.asarray(V,float),F,B['fs'],B['VM']);obs=[mesh('b',V,F2,S.clay(),L.get('sub',1))]
        # (underwear in every picture, always: the bodies are only the base the clothes go on)
        for P2,G in C:
            o=mesh('w',P2,G,S._mat('under',(.16,.165,.175),.95),1);x=o.modifiers.new('t','SOLIDIFY');x.thickness=.0025;x.offset=1;obs.append(o)
        if it['key']+'_eye' in D.files:
            for c in D[it['key']+'_eye']:
                e=(us-uc)*it.get('eyek',1)+c;f=[[int(v) for v in q if v>=0] for q in B['eyeF']];o=mesh('e',e,f,eye);o.data.materials.append(ir);obs.append(o)
                y=np.array([e[q].mean(0) for q in f]);
                for p,z in zip(o.data.polygons,np.hypot(y[:,0]-c[0],y[:,2]-c[2])):
                    if z<.0058 and y[p.index,1]<c[1]:p.material_index=1
        last=k
    P.append(S.shot(f'{W}r/_v{i}.png',it['at'],it.get('dist',3),it.get('az',0),it.get('el',0),it.get('lens',85),L.get('res',[300,400])))
S.sheet(L['out'],P,L['cols']);print('SHEET',L['out'])
