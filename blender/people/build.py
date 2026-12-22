# the realistic player: MPFB body + MakeHuman CC0 assets -> hum.blend (pieces with weights, shape keys), uv.npz
import sys,os,bpy,re,gzip,json,numpy as np
import addon_utils
SRCD=os.path.dirname(os.path.abspath(__file__));HERE=os.environ.get('PEOPLE_WORK',SRCD); D=HERE+'/dl/mhx/opt/makehuman/data/'; T=HERE+'/dl/mpfb2/src/mpfb/data/targets/'
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('bl_ext.user_default.mpfb',default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
from bl_ext.user_default.mpfb.services.targetservice import TargetService as TS
C=json.load(open(SRCD+'/face.json'))
m=TS.get_default_macro_info_dict(); print(m)
m.update(C['macro']); m['race']=C['race']
h=H.create_human(macro_detail_dict=m,detailed_helpers=True)
def tgt(p,w):
    f=T+p+'.target.gz'
    if not os.path.exists(f): raise SystemExit('no '+p)
    TS.load_target(h,f,weight=w)
for k,w in C['targets'].items():
    if k.startswith('*'):          # both sides
        a,b=k[1:].split('/'); tgt(a+'/l-'+b,w); tgt(a+'/r-'+b,w)
    else: tgt(k,w)
TS.bake_targets(h)
n=len(h.data.vertices)
def co(d): a=np.zeros(len(d)*3); d.foreach_get('co',a); return a.reshape(-1,3)
base=co(h.data.vertices).copy()
U={}
for f in sorted(os.listdir(T+'expression/units/caucasian')):
    nm=f[:-10]; sk=TS.load_target(h,T+'expression/units/caucasian/'+f,weight=0); U[nm]=co(sk.data)-co(h.data.shape_keys.key_blocks[0].data)
h.shape_key_clear()
EX={k:sum(U[u]*w for u,w in v.items()) for k,v in C['expr'].items()}
rig=H.add_builtin_rig(h,'mixamo')
def asset(p,t): return H.add_mhclo_asset(D+p+'.mhclo',h,asset_type=t,subdiv_levels=0,material_type='MAKESKIN')
def refs(p):
    V=[];on=0
    for l in open(D+p+'.mhclo'):
        if l.startswith('verts '): on=1; continue
        if not on: continue
        s=l.split()
        if not s or not re.match(r'^-?\d+$',s[0]):
            if V: break
            continue
        V.append(([int(s[0])]*3,[1,0,0]) if len(s)==1 else ([int(x) for x in s[:3]],[float(x) for x in s[3:6]]))
    return np.array([v[0] for v in V]),np.array([v[1] for v in V])
P={}
for k,(p,t) in C['assets'].items(): P[k]=(asset(p,t),p)
# the body: helpers and what the clothes hide taken off
gi={g.index:g.name for g in h.vertex_groups}; print([g for g in gi.values() if not g.startswith(('joint','helper','mixamo'))][:60])
keep=np.zeros(n,bool); hid=np.zeros(n,bool)
for v in h.data.vertices:
    for g in v.groups:
        nm=gi[g.group]
        if nm=='body' and g.weight>0: keep[v.index]=1
        if nm.lower().startswith('delete') and g.weight>0: hid[v.index]=1
GR={nm:np.array([v.index for v in h.data.vertices for g in v.groups if gi[g.group]==nm]) for nm in ('lips','ears','scalp','fingernails')}
print('body',keep.sum(),'hidden',(keep&hid).sum())
h.data.attributes.new('oi','INT','POINT').data.foreach_set('value',np.arange(n,dtype=np.int32))
import bmesh
for md in list(h.modifiers):
    if md.type!='ARMATURE': h.modifiers.remove(md)
bm=bmesh.new(); bm.from_mesh(h.data); bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[bm.verts[i] for i in range(n) if not keep[i] or hid[i]],context='VERTS'); bm.to_mesh(h.data); bm.free()
bm=bmesh.new(); bm.from_mesh(h.data); bm.normal_update(); r0={v for e in bm.edges if e.is_boundary for v in e.verts}; r0={v for v in r0 if v.co.z>.3 and not(v.co.z>1.55 and v.co.y<-.08)}
r1={e.other_vert(v) for v in r0 for e in v.link_edges}-r0; mv=[(v,v.normal*.007) for v in r0]+[(v,v.normal*.0035) for v in r1]
for v,d in mv: v.co-=d
print('tucked',len(mv)); bm.to_mesh(h.data); bm.free()
oi=np.zeros(len(h.data.vertices),np.int32); h.data.attributes['oi'].data.foreach_get('value',oi)
P['skin']=(h,None)
for k,(o,p) in P.items():
    if p: ix,w=refs(p); print(k,len(ix),len(o.data.vertices),len(o.data.polygons)); assert len(ix)==len(o.data.vertices),k
    if k in ('cloth','shoes','hair'): continue
    b=co(o.data.vertices); o.shape_key_add(name='Basis')
    for e,d in EX.items():
        dd=d[oi] if not p else (d[ix]*w[:,:,None]).sum(1)
        if abs(dd).max()<2e-5: dd=dd*0
        s=o.shape_key_add(name=e); s.data.foreach_set('co',(b+dd).ravel()); s.value=0
        print('  ',e,round(float(abs(dd).max())*1000,1),'mm')
for k,(o,p) in P.items():
    o.name='P_'+k; o.data.name='P_'+k
    for md in list(o.modifiers):
        if md.type!='ARMATURE': o.modifiers.remove(md)
    for vg in list(o.vertex_groups):
        if not vg.name.startswith('mixamorig'): o.vertex_groups.remove(vg)
    for q in o.data.polygons: q.use_smooth=True
rig.name='Rig'
bpy.ops.wm.save_as_mainfile(filepath=HERE+'/hum.blend')
def ctr(k): return co(P[k][0].data.vertices)
ey=ctr('eyes'); L=dict(eyeL=ey[ey[:,0]>0].mean(0),eyeR=ey[ey[:,0]<0].mean(0))
L['lips']=base[GR['lips']].mean(0); L['ears']=base[GR['ears']]; f=base[keep&(base[:,2]>L['lips'][2]+.01)]; L['nose']=f[f[:,1].argmin()]
L['scalp']=np.isin(oi,GR['scalp'])
me=h.data; me.calc_loop_triangles(); uv=np.zeros(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
lt=np.array([t.loops[:] for t in me.loop_triangles]); vt=np.array([t.vertices[:] for t in me.loop_triangles])
nr=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('normal',nr)
np.savez(HERE+'/uv.npz',uv=uv[lt],pos=base[oi][vt],nor=nr.reshape(-1,3)[vt],vt=vt,**L); print('H',base[keep][:,2].max(),base[keep][:,2].min())
