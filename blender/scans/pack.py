# a rigged scan -> city/assets/npc/<id>.glb (three levels of detail, the game's skeleton, the hips' own movement)
# Usage: python pack.py NAME=ID[:k=v,...] ...   (idle, walk, talk, look: which recorded clip; h: height in metres)
import bpy,bmesh,sys
from lib import *
from scipy.spatial import cKDTree
OUT=HERE+'/../../city/assets/npc/';KEEP=['Run','Sit','SitPhone','Drive','DriveL','DriveR','Lounge','Tread','Lie','Phone','Guard','Jab','Cross','HitHead','HitBody','FallBack','GetUp']
def smooth(V,I):
    key=np.unique(np.round(V,5),axis=0,return_inverse=True)[1].ravel();f=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]);n=np.zeros((key.max()+1,3))
    for k in range(3):np.add.at(n,key[I[:,k]],f)
    n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;return n[key]
def decimate(V,UV,I,w,tris):
    """collapse to about tris triangles, keeping the texture's seams; corners split again by UV"""
    q,inv=np.unique(np.round(V,5),axis=0,return_inverse=True);inv=inv.ravel();F=inv[I];ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]);F=F[ok];C=I[ok];ww=np.zeros((len(q),w.shape[1]),np.float32);ww[inv]=w
    m=bpy.data.meshes.new('m');m.from_pydata(q.tolist(),[],F.tolist());u=m.uv_layers.new();L=np.array([p.vertices[:] for p in m.polygons]);assert (L==F).all();u.data.foreach_set('uv',UV[C].astype(np.float32).ravel())
    o=bpy.data.objects.new('m',m);bpy.context.scene.collection.objects.link(o)
    if len(F)>tris:
        d=o.modifiers.new('d','DECIMATE');d.ratio=tris/len(F);d.use_collapse_triangulate=True
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();e.calc_loop_triangles();n=len(e.loop_triangles);v=np.zeros(len(e.vertices)*3);e.vertices.foreach_get('co',v);v=v.reshape(-1,3);lt=np.zeros(n*3,int);e.loop_triangles.foreach_get('loops',lt);tv=np.zeros(n*3,int);e.loop_triangles.foreach_get('vertices',tv);uv=np.zeros(len(e.loops)*2);e.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)[lt]
    # the weights: from the nearest corners of the mesh before
    dd,ii=cKDTree(q).query(v,k=4);z=1/(dd+1e-5);z/=z.sum(1,keepdims=True);W2=(ww[ii]*z[...,None]).sum(1);W2=np.where(dd[:,:1]<1e-6,ww[ii[:,0]],W2)
    k=np.concatenate([tv[:,None],np.round(uv*16384).astype(int)],1);_,a,b=np.unique(k,axis=0,return_index=True,return_inverse=True);bpy.data.objects.remove(o)
    return v[tv[a]],uv[a],b.reshape(-1,3),W2[tv[a]]
class Glb:
    def __init__(s):s.J={'asset':{'version':'2.0','extras':{'hands':1,'arms':1}},'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'accessors':[],'bufferViews':[],'materials':[{'name':'NPC_Own','doubleSided':True}],'animations':[],'skins':[],'buffers':[{}]};s.b=bytearray()
    def put(s,d,ty,norm=False,tgt=None):
        d=np.ascontiguousarray(d);
        while len(s.b)%4:s.b.append(0)
        v={'buffer':0,'byteOffset':len(s.b),'byteLength':d.nbytes}
        if tgt:v['target']=tgt
        s.J['bufferViews'].append(v);s.b+=d.tobytes();c=dict(componentType={np.dtype(t):k for k,t in CT.items()}[d.dtype],count=len(d) if ty!='SCALAR' else d.size,type=ty,bufferView=len(s.J['bufferViews'])-1)
        if norm:c['normalized']=True
        if ty in('VEC3','SCALAR'):x=d.reshape(-1,NC[ty]);c['min']=x.min(0).tolist();c['max']=x.max(0).tolist()
        s.J['accessors'].append(c);return len(s.J['accessors'])-1
    def save(s,p):
        while len(s.b)%4:s.b.append(0)
        s.J['buffers'][0]['byteLength']=len(s.b);js=json.dumps({k:v for k,v in s.J.items() if v!=[]},separators=(',',':')).encode();js+=b' '*(-len(js)%4);open(p,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(s.b))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(s.b),0x4E4942)+bytes(s.b))
def top4(w):
    i=np.argsort(-w,1)[:,:4];x=np.take_along_axis(w,i,1);x=x/x.sum(1,keepdims=True);q=np.round(x*255).astype(int);q[:,0]+=255-q.sum(1);i[q==0]=0;return i.astype(np.uint8),q.astype(np.uint8)
def person(n,ID,o):
    Z=np.load(W+f'/rig/{n}.npz');X=str(Z['sex']);src=rigs()[X];N=src.N;C0=np.load(W+f'/clips_{X}.npz');V=Z['v'].astype(float);P=dict(zip(N,Z['P'].astype(float)));s=float(o.get('h',V[:,1].max()))/V[:,1].max();V=V*s;P={k:v*s for k,v in P.items()};w=Z['w'];I=Z['i'];UV=Z['uv']
    C=dict(zip(N,Z['C'])) if 'C' in Z else solve(N,src.PA,src.P,P);R={k:C[k]@src.R[k] for k in N};q0={k:(R[src.PA[k]].T@R[k] if src.PA[k] else R[k]) for k in N};T={k:(R[src.PA[k]].T@(P[k]-P[src.PA[k]]) if src.PA[k] else P[k]) for k in N}
    th=lambda P:(P['thigh_L'][1]+P['thigh_R'][1])/2;hold=o.get('hold','');HB=[k for k in N if k[-1:] in hold and k[:4] in('clav','uppe','lowe','hand','thum','inde','midd','ring','pink')]
    G_=Glb();J=G_.J;ix={}
    for k in N:
        ix[k]=len(J['nodes']);J['nodes'].append({'name':k,'rotation':Ro.from_matrix(q0[k]).as_quat().round(7).tolist(),'translation':T[k].round(6).tolist()})
    for k in N:
        c=[ix[j] for j in N if src.PA[j]==k]
        if c:J['nodes'][ix[k]]['children']=c
    ib=[]
    for k in N:m=np.eye(4);m[:3,:3]=R[k];m[:3,3]=P[k];ib.append(np.linalg.inv(m).T)
    J['skins']=[{'joints':[ix[k] for k in N],'inverseBindMatrices':G_.put(np.array(ib,np.float32).reshape(-1,16),'MAT4'),'skeleton':0}];rig={'name':'Rig','children':[ix['root']]};J['nodes'].append(rig);J['scenes'][0]['nodes']=[len(J['nodes'])-1]
    n0=smooth(V,I);tree=cKDTree(V);info=[]
    for l,(nm,t) in enumerate((('LOD0_body',int(o.get('t0',15000))),('LOD1_body',4500),('LOD2_Crowd',1300))):
        v,u,i,ww=decimate(V,UV,I,w,t);nn=n0[tree.query(v,k=3)[1]].sum(1);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9;sj,sw=top4(ww);nb=np.zeros((len(v),4),np.int8);nb[:,:3]=np.round(nn*127)
        J['meshes'].append({'name':nm,'primitives':[{'attributes':{'POSITION':G_.put(v.astype(np.float32),'VEC3',tgt=34962),'NORMAL':G_.put(nn.astype(np.float32),'VEC3',tgt=34962),'TEXCOORD_0':G_.put(u.astype(np.float32),'VEC2',tgt=34962),'JOINTS_0':G_.put(sj,'VEC4',tgt=34962),'WEIGHTS_0':G_.put(sw,'VEC4',True,34962)},'indices':G_.put(i.astype(np.uint16).ravel(),'SCALAR',tgt=34963),'material':0}]});rig['children'].append(len(J['nodes']));J['nodes'].append({'name':nm,'mesh':l,'skin':0});info.append(len(i))
        if l==1:sv,sji,swi=v,sj,sw/255.
    # the hips: each clip's own movement in this body's leg length, the lowest sole on the ground (frame by frame, smoothed)
    foot=np.isin(np.array(N)[sji[:,0]],['foot_L','foot_R','toes_L','toes_R']);fv=np.c_[sv[foot],np.ones(foot.sum())];fj=sji[foot];fw=swi[foot];IB=np.array(ib).transpose(0,2,1)
    def sole(Rw,Pw):
        M=np.zeros((len(N),3,4))
        for a,k in enumerate(N):M[a,:,:3]=Rw[k];M[a,:,3]=Pw[k]
        M=M@IB;y=np.zeros(len(fv))
        for h in range(4):y+=fw[:,h]*(M[fj[:,h],1]*fv).sum(1)
        return y.min()
    H0=th(P);dT=(T['thigh_L']+T['thigh_R'])/2;mv={};meta={}
    def clip(name,t,q,pp,fit,loop=True):
        out=[];ys=[]
        for a in range(len(t)):
            ql={k:Ro.from_quat(q[a][k]).as_matrix() for k in q[a]}
            Rp=R['root']@ql['pelvis'];pel=pp[a]-Rp@dT;Rw,Pw=fk(ql,pel);out.append(pel);ys.append(sole(Rw,Pw) if fit else 0)
        out=np.array(out);ys=np.array(ys)
        if fit:
            k=5 if fit=='walk' else 9;e=np.concatenate([ys[:-1]]*3) if loop else np.pad(ys,len(ys),'edge');e=np.convolve(e,np.hanning(k+2)[1:-1]/np.hanning(k+2)[1:-1].sum(),'same');m=len(ys)-1 if loop else len(ys);c=e[m:m+len(ys)];out[:,1]-=c-.004
        loc=(R['root'].T@(out-P['root']).T).T;J['animations'].append({'name':name,'samplers':[{'input':G_.put(np.asarray(t,np.float32).reshape(-1,1),'SCALAR'),'output':G_.put(loc.astype(np.float32),'VEC3')}],'channels':[{'sampler':0,'target':{'node':ix['pelvis'],'path':'translation'}}]});return ys
    def fk(ql,pel):
        Rw={'root':R['root']};Pw={'root':P['root']}
        for k in N[1:]:
            p=src.PA[k];Rw[k]=Rw[p]@(ql[k] if k in ql and k not in HB else q0[k]);Pw[k]=pel if k=='pelvis' else Pw[p]+Rw[p]@T[k]
        return Rw,Pw
    for kind in('Idle','Walk','Talk','Look'):
        c=kind+str(o.get(kind.lower(),0));q=C0[c+'_q'];pl=C0[c+'_p'];t=C0[c+'_t'];pp=pl*H0;ys=clip(kind,t,[dict(zip(N,x)) for x in q],pp,'walk' if kind=='Walk' else 'stand');meta[kind]=c;print('  ',ID,c,'sole before fit',ys.min().round(3),ys.max().round(3))
    h1=th(src.P)
    for c in KEEP:
        a=src.C[c];t=a[('pelvis','t')][0];nn=[k for (k,p) in a if p=='r'];sd=(src.R['pelvis'].T@((src.P['thigh_L']+src.P['thigh_R'])/2-src.P['pelvis']));q=[];pp=[]
        def at(tr,x):
            tt,vv=tr
            if len(tt)==1:return vv[0]
            f=np.clip(np.searchsorted(tt,x)-1,0,len(tt)-2);u=np.clip((x-tt[f])/(tt[f+1]-tt[f]),0,1);b=vv[f+1]*(np.sign(vv[f]@vv[f+1]) if len(vv[0])==4 else 1);z=vv[f]*(1-u)+b*u;return z/np.linalg.norm(z) if len(z)==4 else z
        for x in t:
            z={k:at(a[(k,'r')],x) for k in nn if k!='root'};q.append(z);pp.append((src.P['root']+src.R['root']@at(a[('pelvis','t')],x)+src.R['root']@Ro.from_quat(z['pelvis']).as_matrix()@sd)*[H0/h1]*3 if 0 else (src.P['root']+src.R['root']@at(a[('pelvis','t')],x)+src.R['root']@Ro.from_quat(z['pelvis']).as_matrix()@sd)*(H0/h1))
        ys=clip(c,t,q,pp,'walk' if c=='Run' and 0 else None)
    G_.save(OUT+ID+'.glb');D=json.load(open(OUT+'npcs.json'));m=json.load(open(HERE+'/base.json'))[X];ph=H0/h1;hs={'M':.895278,'F':.91905546}[X];wk=o['_walk'][X][int(o.get('walk',0))]
    e=json.loads(json.dumps(m));e.pop('mod',0);e.pop('real',0);e.update(own=True,scan=X,moves=meta,height=round(float(V[:,1].max()),3),hip=round(m['hip']*ph,4),hold=hold or None,sex='male' if X=='M' else 'female',walk={'metres':round(wk[0]/hs*H0,4),'seconds':wk[1]},run={'metres':round(m['run']['metres']*ph,4),'seconds':m['run']['seconds']})
    for k in('sit_drop','lounge_drop','tread_neck'):e['seat'][k]=round(m['seat'][k]*ph,4)
    print(ID,'height',e['height'],'tris',info,'KB',os.path.getsize(OUT+ID+'.glb')//1024,'walk',e['walk']);return e
if __name__=='__main__':
    WK={'M':[(1.5,1.0667),(1.21,1.2),(1.44,1.0667),(1.5,1.0667),(1.12,1.2667),(1.2,1.4667)],'F':[(1.6,1.2333),(1.46,1.2),(1.63,1.2333),(1.6,1.2333),(1.28,1.3667),(1.28,1.3667)]}
    from people import P as PP
    bpy.ops.wm.read_factory_settings(use_empty=True);os.makedirs(W+'/info',exist_ok=True);D=json.load(open(OUT+'npcs.json'));base=HERE+'/base.json'
    if not os.path.exists(base):json.dump({'M':D['m_a'],'F':D['f_a']},open(base,'w'))
    for n in sys.argv[1:] or PP:
        X=str(np.load(W+f'/rig/{n}.npz')['sex']);ID=X.lower()+'_'+n;o=dict(PP[n]);o['_walk']=WK;e=person(n,ID,o);e.update(tex=n,own_col=json.load(open(W+f'/tex/{n}.json')),dye=PP[n]['dye'],nor=1 if str(np.load(W+f'/rig/{n}.npz')['nor']) else 0);e={k:v for k,v in e.items() if v is not None}
        if 'w' in PP[n]:e['w']=PP[n]['w']
        json.dump(e,open(W+f'/info/{ID}.json','w'));D.pop('m_a',0);D.pop('f_a',0);D[ID]=e
    json.dump(D,open(OUT+'npcs.json','w'),separators=(',',':'))
