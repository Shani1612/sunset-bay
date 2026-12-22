# the light mesh: the face at one subdivision, the rest thinned from the clay; UVs and bone weights -> skin.npz; the heavy one -> high.npz
import sys,time;from sdf import *
import bpy,face as F,head as H
from scipy.spatial import cKDTree
c2=lambda e:(e[:,1,0]-e[:,0,0])*(e[:,2,1]-e[:,0,1])-(e[:,1,1]-e[:,0,1])*(e[:,2,0]-e[:,0,0])
def new(n,v,f):
    m=bpy.data.meshes.new(n);m.from_pydata(np.asarray(v).tolist(),[],np.asarray(f).tolist());o=bpy.data.objects.new(n,m);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True);return o
def arr(o):
    m=o.data;m.calc_loop_triangles();v=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',v);f=np.empty(len(m.loop_triangles)*3,int);m.loop_triangles.foreach_get('vertices',f);return v.reshape(-1,3),f.reshape(-1,3)
def _m(b):return _K.mesh(*b)
def heavy():
    K=H.clay();L,Fs,S,info=F.build(3);v,f=L[3],Fs[3];v,_,_=F.detail(v,F.normals(v,f),0,f);v=F.world(v);bl=H.boundary(f)[0]
    import multiprocessing as mp;wr=J('hand_L');global _K;_K=K;Q=mp.get_context('fork').Pool(3);R=[Q.apply_async(_m,(b,)) for b in (((-.115,1.585,-.14),(.115,1.92,.20),.0016),((.37,1.0,-.03),(.68,1.35,.43),.0014),((-.75,-.012,-.22),(.75,1.70,.48),.0032))];(vh,fh),(a,b),(bv,bf)=[r.get() for r in R];Q.terminate();vh=H.trim(vh);vh=H.fit(vh,v,bl,0);hv,hf,_=H.join(vh,fh,v,f)
    bv[:,1]=np.maximum(bv[:,1],0);bv=H.trim(bv)
    print([len(q) for q in (hf,b,bf)]);np.savez(W+'/high.npz',hv=hv,hf=hf,av=a,af=b,bv=bv,bf=bf)
    # the face's light level, with the movements
    v1,f1=L[1],Fs[1];n1=F.normals(v1,f1);d1,_,_=F.detail(v1,n1,1,f1);sh={}
    # (the light mesh's points on the heavy one's surface: level 1's points are level 3's first ones)
    d1=F.local(hv[:len(v1)]);
    for k in S:sh[k]=S[k][1]*F.FS
    return K,(F.world(d1),f1,sh,info)
def light():
    K=H.clay();L,Fs,S,info=F.build(1);hv=np.load(W+'/high.npz')['hv'];return K,(hv[:len(L[1])],Fs[1],{k:S[k][1]*F.FS for k in S},info)
J=lambda n:body_J[n]
import body;body_J=body.J
def low(K,face,target):
    v1,f1,sh,info=face;bl=H.boundary(f1)[0];v,f=K.mesh((-.75,-.012,-.22),(.75,1.92,.48),.0030);v[:,1]=np.maximum(v[:,1],0);v=H.trim(v);v=H.fit(v,v1,bl,0)
    # (cut the face's hole first, so that nothing is spent there)
    o=new('b',v,f)
    m=o.modifiers.new('d','DECIMATE');m.ratio=target/len(f);bpy.ops.object.modifier_apply(modifier='d');v,f=arr(o)
    d,k=cKDTree(v1[bl]).query(v);V_,F_,n=H.join(v,f,v1,f1,gap=.004);print('light: skin',len(V_),len(F_),'face',len(f1),'seam',n);return V_,F_
def weights(v,f):
    """each point's bones: Blender's heat from the skeleton; the head all of a piece above the jaw"""
    NM,PR=body.NAMES,body.PAR;ad=bpy.data.armatures.new('a');a=bpy.data.objects.new('a',ad);bpy.context.scene.collection.objects.link(a);bpy.context.view_layer.objects.active=a;bpy.ops.object.mode_set(mode='EDIT');kids={}
    for n in NM:kids.setdefault(PR[n],[]).append(n)
    MAIN={'pelvis':'spine01','spine03':'neck','hand_L':'middle01_L','hand_R':'middle01_R'}
    for n in NM:
        if n=='root':continue
        b=ad.edit_bones.new(n);p=body.J[n];c=[MAIN[n]] if n in MAIN else kids.get(n,[])
        if c:t=body.J[c[0]]
        elif n=='head':t=p+V(0,.2,.02)
        elif n.startswith('toes'):t=p+V(0,-.01,.08)
        else:q=body.J[PR[n]];t=p+unit(p-q)*.022
        b.head=p;b.tail=t
    bpy.ops.object.mode_set(mode='OBJECT');o=new('s',v,f);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);a.select_set(True);bpy.context.view_layer.objects.active=a;bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    gi={g.index:NM.index(g.name) for g in o.vertex_groups};w=np.zeros((len(v),len(NM)))
    for x in o.data.vertices:
        for g in x.groups:w[x.index,gi[g.group]]=g.weight
    hd,nk=NM.index('head'),NM.index('neck');y=v[:,1];s=H.sst(y,1.635,1.70);fr=H.sst(v[:,2]*1.0+(y-1.665)*1.6,.045,.075)*(np.abs(v[:,0])<.12)*(y>1.62);s=np.maximum(s,fr);c=(np.abs(v[:,0])<.13)&(y>1.56);t=w*(1-s)[:,None];t[:,hd]+=s;w[c]=t[c]
    zero=w.sum(1)<1e-4
    if zero.any():d,k=cKDTree(v[~zero]).query(v[zero]);w[zero]=w[~zero][k];print('weights filled',zero.sum())
    # evened a little over the mesh, four bones each
    import scipy.sparse as sp;A=sp.coo_matrix((np.ones(len(f)*3),(f.ravel(),np.roll(f,1,1).ravel())),(len(v),)*2);A=((A+A.T)>0).astype(float).tocsr();A=sp.diags(1/np.maximum(1,np.asarray(A.sum(1)).ravel()))@A
    for _ in range(3):w=w*.5+(A@w)*.5
    w[(s>=1)&c]=0;w[(s>=1)&c,hd]=1;i=np.argsort(-w,1)[:,:4];k=np.take_along_axis(w,i,1);k/=k.sum(1,keepdims=True);return i,k
def uvs(v,f,nf):
    """the face laid out flat as one piece (the biggest); the rest in pieces by direction"""
    o=new('u',v,f);m=o.data;m.uv_layers.new(name='UVMap');c=v[f].mean(1);hd=(np.abs(c[:,0])>.40)&(c[:,1]>1.0)&(c[:,1]<1.3);print('hands',hd.sum());from dress import keep;vis=keep(dict(v=v,f=f));ax=np.abs(c[:,0]);hand=(ax>.50)&(c[:,1]<1.22)&(c[:,1]>.95)
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    def sel(q):m.polygons.foreach_set('select',q);m.update()
    isf=np.zeros(len(f),bool);isf[:nf]=1;import bmesh
    parts=[(isf,'f'),(~isf&(c[:,1]>1.585)&vis,'n'),(~isf&(c[:,1]<=1.585)&vis,'a'),(~isf&~vis,'b')];bpy.context.scene.tool_settings.use_uv_select_sync=False
    for q,k in parts:
        bpy.ops.object.mode_set(mode='OBJECT');m.vertices.foreach_set('select',np.zeros(len(m.vertices),bool));m.edges.foreach_set('select',np.zeros(len(m.edges),bool));sel(q);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_mode(type='FACE')
        if k=='a':
            # (each arm in two halves, the back and the palm's side, cut where they meet; no slivers)
            bpy.ops.object.mode_set(mode='OBJECT');nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12;lab=np.zeros(len(f),int)
            for s,sg in(('_L',1),('_R',-1)):
                w=J('hand'+s);k1,k2=J('index01'+s),J('pinky01'+s);o_=unit(np.cross(k1-w,k2-w));o_*=-np.sign(o_@(J('middle03'+s)-J('middle01'+s)));m_=np.sign(c[:,0])==sg;lab[m_]=(nn[m_]@o_>0)
            m.calc_loop_triangles();E={}
            for i,t in enumerate(f):
                for a_ in range(3):E.setdefault(tuple(sorted((int(t[a_]),int(t[(a_+1)%3])))),[]).append(i)
            pr=np.array([x for x in E.values() if len(x)==2])
            for _ in range(14):
                sm=lab*1.0;ct=np.ones(len(f));np.add.at(sm,pr[:,0],lab[pr[:,1]]);np.add.at(ct,pr[:,0],1);np.add.at(sm,pr[:,1],lab[pr[:,0]]);np.add.at(ct,pr[:,1],1);r_=sm/ct;lab=np.where(np.abs(r_-.5)<.01,lab,r_>.5).astype(int)
            for e in m.edges:
                t=E[tuple(sorted(e.key))];e.use_seam=bool(len(t)==2 and lab[t[0]]!=lab[t[1]])
            bpy.ops.object.mode_set(mode='EDIT');bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.0)
        elif k=='f':bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.0)
        else:bpy.ops.uv.smart_project(angle_limit=np.radians(72 if k!='a' else 80),island_margin=.0,area_weight=.6)
    bpy.ops.object.mode_set(mode='OBJECT');u=np.empty(len(m.loops)*2);m.uv_layers[0].data.foreach_get('uv',u);u=u.reshape(-1,3,2)
    # one density for each part (px of a 2048 texture a millimetre), then packed
    den=[3.0,1.7,1.8,.01];P=v[f]
    for (q,k),d in zip(parts,den):
        a3=np.linalg.norm(np.cross(P[q][:,1]-P[q][:,0],P[q][:,2]-P[q][:,0]),axis=1).sum()/2;e=u[q];a2=np.abs(c2(e)).sum()/2;s=d*1000/2048*np.sqrt(a3/a2);u[q]=u[q]*s
        if k=='n':          # (the scalp under the hair needs less)
            pass
    m.uv_layers[0].data.foreach_set('uv',u.ravel());
    # (only what is seen is laid out; the rest has no place in the picture)
    out=~isf&~vis;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='DESELECT');bpy.ops.object.mode_set(mode='OBJECT');sel(~out);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(rotate=True,scale=True,margin=.0022,shape_method='CONCAVE');bpy.ops.object.mode_set(mode='OBJECT')
    m.uv_layers[0].data.foreach_get('uv',(z:=np.empty(len(m.loops)*2)));u=z.reshape(-1,3,2);u[out]=-1;q=isf;a3=np.linalg.norm(np.cross(P[q][:,1]-P[q][:,0],P[q][:,2]-P[q][:,0]),axis=1).sum()/2;e=u[q];a2=np.abs(c2(e)).sum()/2;print('face texels a mm at 2048:',round(2048*np.sqrt(a2/a3)/1000,2),'used',round(np.abs(c2(u)).sum()/2,2));return u
if __name__=='__main__':
    t=time.time();bpy.ops.wm.read_factory_settings(use_empty=True)
    if '-u' in sys.argv:Z=dict(np.load(W+'/skin.npz'));Z['uv']=uvs(Z['v'],Z['f'],int(Z['nface']));np.savez(W+'/skin.npz',**Z);sys.exit()       # (only the uvs again)
    K,face=heavy() if "-l" not in sys.argv else light();print('heavy',round(time.time()-t,1));v,f=low(K,face,24000);i,w=weights(v,f);print('weights',round(time.time()-t,1));u=uvs(v,f,len(face[1]))
    sh=face[2];np.savez(W+'/skin.npz',v=v,f=f,uv=u,i=i,w=w,nface=len(face[1]),nfv=len(face[0]),names=np.array(body.NAMES),**{'S_'+k:x for k,x in sh.items()});print(round(time.time()-t,1),'s')
