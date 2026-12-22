# the man put together for the game: city/assets/man.glb (three levels of detail, blend shapes, clips) and city/assets/tex/man_*.jpg|png
import sys,time,cv2,json,struct;from sdf import *
import body,face as F,skin as SK
from cloth import clip,world,RW,PAR,NM,J
from dress import keep,SOCK
import pose
from scipy.spatial.transform import Rotation as Ro
from scipy.spatial import cKDTree
A=ROOT+'/city/assets';ARM=4.5;SH=['Blink_L','Blink_R','Smile','A','O','E','M','Brows']
def corner(v,n,uv,i,w,S):
    """per-corner uv -> points (one for each place + uv + normal)"""
    f=v[1];k=f.ravel();u=uv.reshape(-1,2) if uv.ndim==3 else uv[k];q=np.c_[k,np.round(u*40000)].astype(np.int64);_,a,b=np.unique(q,axis=0,return_index=True,return_inverse=True);k=k[a];return dict(v=v[0][k],n=n[k],uv=u[a],i=i[k],w=w[k],f=b.reshape(-1,3),S={s:x[k] for s,x in S.items()})
def part(n):
    Z=np.load(W+(f'/parts/{n}.npz' if n!='skin' else '/skin.npz'));S={k[2:]:Z[k] for k in Z.files if k.startswith('S_')};v,f=Z['v'],Z['f'];nr=Z['n'] if 'n' in Z else F.normals(v,f);uv=Z['uv'];i,w=Z['i'],Z['w']
    if n=='skin':
        nf=int(Z['nfv']);S={k:np.r_[x,np.zeros((len(v)-nf,3))] for k,x in S.items()};kp=keep(Z);f,uv=f[kp],uv[kp]
        # (the socks: the ankle's skin a little out, so the shoe's collar meets it)
    if n=='jeans':       # (nothing under the shirt)
        c=v[f][:,:,1].min(1);kp=c<.985;f,uv=f[kp],uv[kp]
    return corner((v,f),nr,uv,i.astype(int),w,S)
def join(P):
    o=dict(f=[],S={});b=0;ks=set(k for p in P for k in p['S'])
    for p in P:o['f'].append(p['f']+b);b+=len(p['v'])
    for k in('v','n','uv','i','w'):o[k]=np.concatenate([p[k] for p in P])
    o['f']=np.concatenate(o['f']);o['S']={k:np.concatenate([p['S'].get(k,np.zeros_like(p['v'])) for p in P]) for k in ks};return o
def thin(p,target):
    """fewer triangles, the uv and weights kept"""
    import bpy;from mesh import new,arr
    # (weld the uv's cuts first)
    _,a,b=np.unique(np.round(p['v']*2e5).astype(np.int64),axis=0,return_index=True,return_inverse=True);b=b.ravel();v=p['v'][a];f=b[p['f']];g=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,2]!=f[:,0]);f=f[g];uv=p['uv'][p['f'][g]];o=new('t',v,f);me=o.data;l=me.uv_layers.new();l.data.foreach_set('uv',uv.reshape(-1).astype(np.float32));bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;m=o.modifiers.new('d','DECIMATE');m.ratio=target/len(f);bpy.ops.object.modifier_apply(modifier='d');me=o.data;v2,f2=arr(o);u=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',u);li=np.empty(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('loops',li);u=u.reshape(-1,2)[li].reshape(-1,3,2);_,k=cKDTree(p['v']).query(v2);bpy.data.objects.remove(o);return corner((v2,f2),p['n'][k],u,p['i'][k],p['w'][k],{})
def cards(p,step,wide):
    """every step-th card of the hair, wider"""
    import scipy.sparse as sp;from scipy.sparse.csgraph import connected_components as cc
    n=len(p['v']);f=p['f'];A_=sp.coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(n,n));_,l=cc(A_,directed=False);q=(l*7919)%step==0;v=p['v'].copy();P2=np.arange(n)^1          # (a card's points go in pairs across)
    fk=q[f].all(1);ids=np.unique(f[fk]);m=np.full(n,-1);m[ids]=np.arange(len(ids));o={k:p[k][ids] for k in('v','n','uv','i','w')};o['f']=m[f[fk]];o['S']={}
    c=np.zeros((l.max()+1,3));ct=np.bincount(l,minlength=l.max()+1);np.add.at(c,l,v);c/=ct[:,None];o['v']=c[l[ids]]+(o['v']-c[l[ids]])*wide;return o
def tex():
    im=lambda n:cv2.imread(W+f'/tex/{n}.png',cv2.IMREAD_UNCHANGED);os.makedirs(A+'/tex',exist_ok=True);sz={}
    # (the socks are painted here: a ribbed charcoal over the ankles)
    d=im('skin_d')[...,:3];Z=np.load(W+'/bake.npz');S=d.shape[0];m=np.zeros(Z['m'].shape,np.float32);p=Z['p'];q=np.zeros(len(p),np.float32);q[p[:,1]<SOCK+.02]=1;m[Z['m']]=q;m=cv2.dilate(m,np.ones((5,5)));m=cv2.resize(m,(S,S))[...,None];d=(d*(1-m)+np.array([52,48,46])*m).astype(np.uint8);T={'skin_d':d,'skin_n':im('skin_n')[...,:3],'cloth_d':im('cloth_d'),'cloth_n':im('cloth_n'),'shoes_d':im('shoes_d'),'shoes_n':im('shoes_n'),'eye':im('eye'),'teeth':im('teeth')}
    for k,x in T.items():
        for s in('','_s'):
            y=x if not s else cv2.resize(x,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);fn=A+f'/tex/man_{k}{s}.jpg';cv2.imwrite(fn,y,[cv2.IMWRITE_JPEG_QUALITY,(90 if '_n' in k else 88) if not s else 84]);sz[k+s]=os.path.getsize(fn)//1024
    # (three roughnesses in one picture: skin in red.. each its own picture, half size)
    for k in('skin','cloth','shoes'):
        x=im(k+'_r');x=cv2.resize(x,(1024,1024) if k!='shoes' else (512,512),interpolation=cv2.INTER_AREA);cv2.imwrite(A+f'/tex/man_{k}_r.jpg',x,[cv2.IMWRITE_JPEG_QUALITY,85])
    from PIL import Image
    for k in('hair','lash'):
        x=im(k);g=x[...,:3].astype(float).max(2);g=np.clip(g*(1.55 if k=='hair' else 1),0,255).astype(np.uint8);Image.merge('LA',(Image.fromarray(g//8*8),Image.fromarray((x[...,3].astype(int)//8*8.2).clip(0,255).astype(np.uint8)))).save(A+f'/tex/man_{k}.png',optimize=True);sz[k]=os.path.getsize(A+f'/tex/man_{k}.png')//1024
    print('textures KB',sz,sum(sz.values()))
def bakecol(p,n,mul=1.):
    """a part's colour at its corners, from its picture"""
    t=cv2.imread(W+f'/tex/{n}.png')[...,:3][...,::-1]/255.;t=cv2.GaussianBlur(t,(0,0),5);h,w=t.shape[:2];q=p['uv'];return (t[np.clip(((1-q[:,1])*h).astype(int),0,h-1),np.clip((q[:,0]*w).astype(int),0,w-1)]*mul)
def quat(M):return Ro.from_matrix(M[:3,:3]/np.linalg.norm(M[:3,:3],axis=0)).as_quat()
def main():
    import bpy;t=time.time();bpy.ops.wm.read_factory_settings(use_empty=True);P={n:part(n) for n in('skin','eyeL','eyeR','corneaL','corneaR','lashes','teeth','hair','beard','brows','shirt','jeans','shoes')}
    L0=dict(Skin=P['skin'],Eyes=join([P['eyeL'],P['eyeR']]),Cornea=join([P['corneaL'],P['corneaR']]),Lashes=P['lashes'],Teeth=P['teeth'],Hair=P['hair'],Beard=join([P['beard'],P['brows']]),Cloth=join([P['shirt'],P['jeans']]),Shoes=P['shoes'])
    e1=join([thin(P['eyeL'],140),thin(P['eyeR'],140)]);L1=dict(Skin=thin(P['skin'],3600),Eyes=e1,Hair=cards(P['hair'],3,1.35),Cloth=join([thin(P['shirt'],1700),thin(P['jeans'],1700)]),Shoes=thin(P['shoes'],900))
    # far away: one piece, coloured at its points; the hair a cap grown from the scalp
    sk=thin(P['skin'],1100);cl=join([thin(P['shirt'],600),thin(P['jeans'],600)]);sh=thin(P['shoes'],260);e=F.local(sk['v']);sc=SK.sst(SK.scalp(e),-.4,.6)*(sk['v'][:,1]>1.6);sk['v']=sk['v']+sk['n']*(sc*cm(1.9))[:,None];bd=SK.beard(e)*(sk['v'][:,1]>1.55);C=bakecol(sk,'skin_d');C=C*(1-sc[:,None])+np.array([.095,.070,.052])*sc[:,None];C=C*(1-bd[:,None]*.45)+np.array([.16,.12,.10])*bd[:,None]*.45;C=np.where((sk['v'][:,1]<SOCK)[:,None],.18,C);far=join([sk,cl,sh]);far['c']=np.r_[C,bakecol(cl,'cloth_d'),bakecol(sh,'shoes_d')]**2.2;L2=dict(Far=far)
    pose.refit([p for L in(L0,L1,L2) for p in L.values()])
    # --- the file
    src=open(A+'/people/M.glb','rb').read();n=struct.unpack('<I',src[12:16])[0];G=json.loads(src[20:20+n]);SB=src[28+n:];B=bytearray();acc=[];bv=[]
    CT={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
    def rd(i):a=G['accessors'][i];b=G['bufferViews'][a['bufferView']];o=b.get('byteOffset',0)+a.get('byteOffset',0);c=NC[a['type']];return np.frombuffer(SB,CT[a['componentType']],a['count']*c,o).reshape(-1,c)
    def put(x,ty,ct,mm=False,norm=False):
        x=np.asarray(x).astype(CT[ct]);B.extend(b'\0'*(-len(B)%4));bv.append(dict(buffer=0,byteOffset=len(B),byteLength=x.nbytes));B.extend(x.tobytes());a=dict(bufferView=len(bv)-1,componentType=ct,count=len(x) if x.ndim>1 or ty=='SCALAR' else 1,type=ty)
        if mm:y=x.reshape(len(x),-1);a['min']=y.min(0).tolist();a['max']=y.max(0).tolist()
        if norm:a['normalized']=True
        acc.append(a);return len(acc)-1
    nodes=[dict(x) for x in G['nodes']];nm={x['name']:i for i,x in enumerate(nodes)};
    for x in nodes:x.pop('mesh',None);x.pop('skin',None)
    for k in NM:
        if PAR[k]:nodes[nm[k]]['translation']=(np.linalg.inv(RW[PAR[k]])@np.r_[RW[k][:3,3],1])[:3].tolist()
    jn=[nm[k] for k in NM];ibm=put(np.stack([np.linalg.inv(RW[k]).T.ravel() for k in NM]),'MAT4',5126);meshes=[];mats=[];rep={}
    rig=nm['Rig'];nodes[rig]['children']=[c for c in nodes[rig]['children'] if c!=nm['LOD0_body']]
    for lv,L in enumerate((L0,L1,L2)):
        for k,p in L.items():
            at=dict(POSITION=put(p['v'],'VEC3',5126,1),NORMAL=put(p['n'],'VEC3',5126),TEXCOORD_0=put(p['uv'],'VEC2',5126),JOINTS_0=put(p['i'],'VEC4',5121));w=np.round(p['w']/p['w'].sum(1,keepdims=True)*255).astype(int);w[:,0]+=255-w.sum(1);at['WEIGHTS_0']=put(w,'VEC4',5121,norm=True)
            if 'c' in p:at['COLOR_0']=put(p['c'],'VEC3',5126)
            pr=dict(attributes=at,indices=put(p['f'].ravel(),'SCALAR',5123 if len(p['v'])<65536 else 5125));me=dict(name=k,primitives=[pr]);ks=[s for s in SH if s in p['S'] and np.abs(p['S'][s]).max()>1e-5]
            if ks:pr['targets']=[dict(POSITION=put(p['S'][s],'VEC3',5126,1)) for s in ks];me['extras']=dict(targetNames=ks);me['weights']=[0]*len(ks)
            mats.append(dict(name='MAN_'+k,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.8),doubleSided=k in('Hair','Beard','Lashes','Cloth')));pr['material']=len(mats)-1;meshes.append(me);nodes.append(dict(name=f'LOD{lv}_{k}',mesh=len(meshes)-1,skin=0));nodes[rig]['children'].append(len(nodes)-1);rep.setdefault(lv,{})[k]=len(p['f'])
    nodes[nm['LOD0_body']]=dict(name='unused')
    # --- the movements
    an=[];q_rest={k:quat(np.linalg.inv(RW[PAR[k]])@RW[k] if PAR[k] else RW[k]) for k in NM};info={}
    def anim(name,tr):
        s,c=[],[];tm={}
        for k,pa,t_,v in tr:
            if len(t_)>1 and np.abs(v-v[0]).max()<2e-4:t_,v=t_[:1]*0,v[:1]
            key=t_.tobytes();ti=tm.setdefault(key,None)
            if ti is None:ti=tm[key]=put(t_.reshape(-1),'SCALAR',5126,1)
            s.append(dict(input=ti,output=put(v,'VEC3' if pa=='translation' else 'VEC4',5126),interpolation='LINEAR'));c.append(dict(sampler=len(s)-1,target=dict(node=nm[k],path=pa)))
        an.append(dict(name=name,samplers=s,channels=c))
    hip=RW['pelvis'][1,3];Rr=np.linalg.inv(RW[PAR['pelvis']])
    for name,cn in(('Idle','Idle2'),('Idle2','Idle0'),('Walk','Walk0'),('Talk','Talk0'),('Look','Look0')):
        nn,q,p,t_=clip(cn);q=q.astype(float);ix={k:i for i,k in enumerate(nn)}
        # (standing: re-posed; else the arms hang a little nearer to the body, turned about the way he faces, in the collar bone's frame)
        if name!='Walk':q,p=pose.stand(name,nn,q,p.astype(float),t_)
        else:
            for s_,sg in(('_L',-1),('_R',1)):
                for a in range(len(q)):
                    M=world(nn,q[a],p[a]);cR=(M[NM.index('clavicle'+s_)]@RW['clavicle'+s_])[:3,:3];cR=cR/np.linalg.norm(cR,axis=0);sp_=M[NM.index('spine03')][:3,:3];fw_=sp_@V(0,0,1);T_=Ro.from_rotvec(cR.T@fw_/np.linalg.norm(fw_)*np.radians(ARM*sg));q[a,ix['upperarm'+s_]]=(T_*Ro.from_quat(q[a,ix['upperarm'+s_]])).as_quat()
            s=pose.FK(nn,q,p);pose.fingers(s,.95);q=s.q(q)
        # the loop closed: the last frames eased on to the first; the feet's lowest point on the ground
        m=len(t_);e=int(min(m*.25,14));
        for a in range(e):
            u=(a+1)/e;j=m-e+a;u=u*u*(3-2*u)
            if name!='Walk' or True:q[j]=q[j]*(1-u)+q[0]*np.where((q[j]*q[0]).sum(1,keepdims=True)<0,-1,1)*u;q[j]/=np.linalg.norm(q[j],axis=1,keepdims=True);p[j]=p[j]*(1-u)+p[0]*u
        fw=[world(nn,q[a],p[a]) for a in range(0,m)];tr=[];sv=P['shoes']['v'];si,sw=P['shoes']['i'],P['shoes']['w'];lo=[];pos=[]
        sub=np.unique(np.r_[np.nonzero(sv[:,1]<.03)[0]])
        for M in fw:
            X=(M[si[sub]]*sw[sub][...,None,None]).sum(1);y=np.einsum('nij,nj->ni',X[:,:3,:3],sv[sub])+X[:,:3,3];lo.append(y[:,1].min())
        lo=np.array(lo);off=lo if name!='Walk' else np.convolve(np.r_[lo[-4:-1],lo,lo[1:4]],np.ones(7)/7,'valid');P_=p.astype(float)*hip;P_[:,1]-=off
        info[name]=dict(seconds=round(float(t_[-1]),3),low_cm=[round(float(x)*100,1) for x in((lo-off).min(),(lo-off).max())])
        if name=='Walk':    # (the stride: how far the standing foot goes back in a cycle)
            fz=[];h_=NM.index('foot_L')
            for M in fw:c=M[h_]@np.r_[J['foot_L'],1];fz.append(c[2])
            info[name]['metres']=round(float((max(fz)-min(fz))*2/.92 if 0 else 2*(max(fz)-min(fz))),3)
        tr.append(('pelvis','translation',t_.astype(np.float32),(Rr[:3,:3]@P_.T).T+0*Rr[:3,3]))
        for k in NM:
            if k!='root' and k in ix:tr.append((k,'rotation',t_.astype(np.float32),q[:,ix[k]]))
        anim(name,tr)
    for a in G['animations']:
        if a['name'] in('Run','Drive','Lie'):anim(a['name'],[(G['nodes'][c['target']['node']]['name'],c['target']['path'],rd(a['samplers'][c['sampler']]['input']).ravel().copy(),rd(a['samplers'][c['sampler']]['output']).copy()) for c in a['channels'] if c['target']['path']=='rotation' or G['nodes'][c['target']['node']]['name']=='pelvis' and c['target']['path']=='translation'])
    g=dict(asset=dict(version='2.0',generator='blender/man'),scene=0,scenes=[dict(name='Scene',nodes=G['scenes'][0]['nodes'])],nodes=nodes,meshes=meshes,materials=mats,skins=[dict(joints=jn,inverseBindMatrices=ibm,skeleton=nm['root'])],animations=an,accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(B))]);j=json.dumps(g,separators=(',',':')).encode();j+=b' '*(-len(j)%4);B.extend(b'\0'*(-len(B)%4));open(A+'/man.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(B))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(B),0x004E4942)+bytes(B))
    for lv,r in rep.items():print('LOD',lv,r,sum(r.values()))
    print(info,'glb MB',round(os.path.getsize(A+'/man.glb')/1e6,1),round(time.time()-t,1),'s')
if __name__=='__main__':
    if 'm' not in sys.argv:tex()
    main()
