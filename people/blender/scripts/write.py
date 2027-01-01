# the last step: the shared skeleton fitted to the new bodies inside the old clips' files, the far crowd, and everything in parts.bin
#   PW=work python3 write.py crowd | bin
import os,sys,json,struct,pickle,numpy as np
from pack import *
def old(s):
    d=open(C+f'people/{s}.glb','rb').read();n=struct.unpack('<I',d[12:16])[0];return json.loads(d[20:20+n]),bytearray(d[28+n:])
CT={5126:('f4',4),5123:('u2',2),5121:('u1',1),5122:('i2',2),5120:('i1',1),5125:('u4',4)};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def acc(j,B,i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];t=CT[a['componentType']][0];c=NC[a['type']];return np.frombuffer(B,t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
def qm(q):
    x,y,z,w=np.moveaxis(np.asarray(q,float),-1,0);return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],-1),np.stack([2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],-1),np.stack([2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1)],-2)
G=lambda p:np.stack([p[...,0],p[...,2],-p[...,1]],-1)*SCALE      # to the game's frame and the old people's size
def skeleton(s):
    j,B=old(s);N=j['nodes'];name={x['name']:i for i,x in enumerate(N)};par={c:i for i,x in enumerate(N) for c in x.get('children',[])};H=G(np.load(W+f'people_{s}.npz')['H']);J=lambda n:H[I(n)]
    Wr={};
    def go(i,R,t):
        x=N[i];r=R@qm(x.get('rotation',[0,0,0,1]));p=R@np.array(x.get('translation',[0,0,0]),float)+t;Wr[x['name']]=(r,p);[go(c,r,p) for c in x.get('children',[])]
    go(name['Rig'],np.eye(3),np.zeros(3));O=lambda n:Wr[n][1];A={}
    def base(d,u):a=nz(d);b=nz(u-a*(u@a));return np.stack([a,b,np.cross(a,b)],1)
    for n in BN.NAMES:
        S_=n[-2:]
        if n.startswith('hand'):f=lambda P:base(P('middle01'+S_)-P(n),P('index01'+S_)-P('pinky01'+S_));A[n]=f(O)@f(J).T
        elif n[:5] in('foot_','toes_'):f=lambda P:nz((P('toes'+S_)-P('foot'+S_))*[1,0,1]);A[n]=frames(f(J),f(O))
        elif any(n.startswith(q) for q in BN.F5):
            k=int(n[-3]);m=n[:-4]+f'{min(k,2)+1:02d}'+S_;b=n[:-4]+f'{min(k,2):02d}'+S_;d0,d1=J(m)-J(b),O(m)-O(b);h=A['hand'+S_];A[n]=frames(h@d0,d1)@h
        elif n[:5] in('thigh','calf_') or n[:8] in('upperarm','lowerarm'):
            c={'thigh':'calf','calf':'foot','upperarm':'lowerarm','lowerarm':'hand'}[n[:-2]]+S_;A[n]=frames(J(c)-J(n),O(c)-O(n))
        else:A[n]=np.eye(3)
    R={n:(A[n].T@Wr[n][0] if n in Wr else np.eye(3)) for n in BN.NAMES};R['root']=Wr['root'][0];leg=(J('thigh_L')[1])/(O('thigh_L')[1]);P0={'pelvis':O('pelvis')}
    for n in BN.NAMES:
        p=BN.B[I(n)][1]
        if n in name and p and n!='pelvis':N[name[n]]['translation']=[float(v) for v in R[p].T@(J(n)-J(p))]
        if n not in name:      # (the living face: jaw, eyes, lids)
            N.append(dict(name=n,translation=[float(v) for v in R[p].T@(J(n)-J(p))],rotation=mq(R[p].T@R[n])));name[n]=len(N)-1;N[name[p]].setdefault('children',[]).append(name[n])
    V_=np.load(W+f'people_{s}.npz');hp=G(hem_at(V_['V'],V_['H']))
    for n,_ in HEM:N.append(dict(name=n,translation=[float(v) for v in R['pelvis'].T@(hp-J('pelvis'))],rotation=mq(R['pelvis'].T)));name[n]=len(N)-1;N[name['pelvis']].setdefault('children',[]).append(name[n])
    hq=G(hen_at(V_['V'],V_['H']))
    for n,_ in HEM2:N.append(dict(name=n,translation=[float(v) for v in hq-hp]));name[n]=len(N)-1;N[name[n.replace('hen_','hem_')]].setdefault('children',[]).append(name[n])
    for x in N:x.pop('scale',None)
    # every clip: the hips at the new legs' height, the soles on the ground as they were
    so=lambda P:{q+S_:P(q+S_)*[1,0,1]+(np.array([0,0,-.05]) if q=='foot' else 0) for S_ in('_L','_R') for q in('foot','toes')}
    def low(clip,tr,Jt,Rr,P,rest):      # the lowest sole point at every frame
        nf=max(len(v) for v in clip.values());loc=lambda n:clip.get(n,None);X={};M={}
        T0=so(rest);out=np.full(nf,9.)
        def rec(i,Rp,tp):
            x=N0[i];n=x['name'];q=clip.get(n);r=Rp@(qm(q) if q is not None and len(q)==nf else np.broadcast_to(qm(x.get('rotation',[0,0,0,1]) if q is None else q[0]),(nf,3,3)));t=tr if n=='pelvis' else np.broadcast_to(np.array(Jt(x)),(nf,3));p=np.einsum('nij,nj->ni',Rp,t)+tp
            if n[:5] in('foot_','toes_'):out[:]=np.minimum(out,(np.einsum('nij,j->ni',r@Rr[n].T,T0[n]-rest(n))+p)[:,1])
            for c in x.get('children',[]):rec(c,r,p)
        rec(name['Rig'],np.broadcast_to(np.eye(3),(nf,3,3)),np.zeros((nf,3)));return out
    jo,_=old(s);Ro={n:v[0] for n,v in Wr.items()};dh=(J('pelvis')-J('thigh_L'))[1]-(O('pelvis')-O('thigh_L'))[1]*leg;info=[]
    for an in j['animations']:
        cl={};pt=None
        for c in an['channels']:
            n=N[c['target']['node']]['name'];o=an['samplers'][c['sampler']]['output']
            if c['target']['path']=='rotation':
                a=acc(j,B,o).astype(float);t=j['accessors'][o]['componentType'];cl[n]=a if t==5126 else a/{5122:32767,5120:127}[t]
            else:pt=o
        nf=max(len(v) for v in cl.values());t0=acc(j,B,pt).astype(float).copy();full=lambda t:np.repeat(t,nf,0) if len(t)==1 else t if len(t)==nf else t[np.minimum(np.arange(nf)*len(t)//nf,len(t)-1)]
        t1=t0*leg;t1[:,2]+=dh;N0=jo['nodes'];a=low(cl,full(t0),lambda x:x.get('translation',[0,0,0]),Ro,0,O);N0=N;b=low(cl,full(t1),lambda x:x.get('translation',[0,0,0]),R,0,J);f=an['name'] in('Lie','Lounge','Tread','GetUp','FallBack');e=0 if f else float(a.min()*leg-b.min());t1[:,2]+=e;info.append((an['name'],round(e,3)))
        if an['name'] in('Sit','SitPhone'):      # (on a seat 45 cm high, as the clip was made for: the hips at its height, the longer thighs a little raised, the shins as they were)
            hipd,kn={'M':(.027,.016),'F':(-.049,.049)}[s];t1[:,2]+=hipd;chn={}
            for c in an['channels']:
                if c['target']['path']=='rotation':chn[N[c['target']['node']]['name']]=an['samplers'][c['sampler']]['output']
            pn={c:x['name'] for x in N for c in [N[k]['name'] for k in x.get('children',[])]}
            def wrot(n):
                q=cl.get(n);M=np.broadcast_to(qm(N[name[n]].get('rotation',[0,0,0,1]) if q is None else q[0]),(nf,3,3)) if q is None or len(q)!=nf else qm(q);return wrot(pn[n])@M if n in pn and n!='Rig' else M
            for S_ in('_L','_R'):
                th,ca='thigh'+S_,'calf'+S_;Rp=wrot(pn[th]);Rt=wrot(th);v_=np.einsum('nij,j->ni',Rt,np.array(N[name[ca]]['translation']));r_=np.hypot(v_[:,1],v_[:,2]);f0=np.arcsin(v_[:,1]/r_);al=-(np.arcsin(np.clip((v_[:,1]+kn)/r_,-1,1))-f0);co,si=np.cos(al),np.sin(al);z_=0*al;A=np.stack([np.stack([z_+1,z_,z_],-1),np.stack([z_,co,-si],-1),np.stack([z_,si,co],-1)],-2);tr_=lambda m:np.swapaxes(m,-1,-2);Mt=tr_(Rp)@Rt;Mc=tr_(Rt)@wrot(ca)
                for n,M in((th,tr_(Rp)@A@Rt),(ca,tr_(Rt)@tr_(A)@Rt@Mc)):
                    o=chn[n];AC=j['accessors'][o];vv=j['bufferViews'][AC['bufferView']];of=vv.get('byteOffset',0)+AC.get('byteOffset',0);old_=acc(j,B,o).astype(float);Q=np.array([mq(m) for m in M])[:len(old_)];Q*=np.where((Q*(old_/np.linalg.norm(old_,axis=1,keepdims=True))).sum(1)<0,-1,1)[:,None];k={5126:1,5122:32767,5120:127}[AC['componentType']];y=(Q*k if k==1 else np.round(Q*k)).astype(CT[AC['componentType']][0]);B[of:of+y.nbytes]=y.tobytes()
        A_=j['accessors'][pt];v=j['bufferViews'][A_['bufferView']];x=t1.astype(np.float32);B[v.get('byteOffset',0)+A_.get('byteOffset',0):][:0];o=v.get('byteOffset',0)+A_.get('byteOffset',0);B[o:o+x.nbytes]=x.tobytes()
        if 'min' in A_:A_['min'],A_['max']=x.min(0).tolist(),x.max(0).tolist()
    # the bind
    sk=j['skins'][0];names=[N[i]['name'] for i in sk['joints']];
    for n in['jaw','eye_L','eye_R','lid_L','lid_R']+[q for q,_ in HEM+HEM2]:sk['joints'].append(name[n]);names.append(n)
    ib=np.zeros((len(names),4,4),np.float32)
    for k,n in enumerate(names):m=np.eye(4);hb=n[:4] in('hem_','hen_');m[:3,:3]=np.eye(3) if hb else R[n] if n!='root' else Wr['root'][0];m[:3,3]=hq if n[:4]=='hen_' else hp if hb else J(n) if n!='root' else 0;ib[k]=np.linalg.inv(m).T
    while len(B)%4:B.append(0)
    j['bufferViews'].append(dict(buffer=0,byteOffset=len(B),byteLength=ib.nbytes));B+=ib.tobytes();j['accessors'].append(dict(bufferView=len(j['bufferViews'])-1,componentType=5126,count=len(names),type='MAT4'));sk['inverseBindMatrices']=len(j['accessors'])-1
    t=dh+O('pelvis')[1]*leg;N[name['pelvis']]['translation']=[0.,float(-J('pelvis')[2]),float(J('pelvis')[1])];j['buffers'][0]['byteLength']=len(B);e=j['asset'].get('extras',{})
    if 'run' in e:e['run'][0]*=leg
    jb=json.dumps(j,separators=(',',':')).encode();jb+=b' '*(-len(jb)%4);os.makedirs(C+'people2',exist_ok=True);open(C+f'people2/{s}.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(jb)+len(B))+struct.pack('<II',len(jb),0x4E4F534A)+jb+struct.pack('<II',len(B),0x4E4942)+bytes(B));print(s,'leg ratio',round(leg,3),info);return leg
def mq(m):
    w=np.sqrt(max(0,1+m[0,0]+m[1,1]+m[2,2]))/2;return [float(v) for v in ((m[2,1]-m[1,2])/(4*w),(m[0,2]-m[2,0])/(4*w),(m[1,0]-m[0,1])/(4*w),w)]
def load(s):    # the parts with their second level
    X,hides=pickle.load(open(W+f'parts_{s}.pkl','rb'));L=np.load(W+f'lod_{s}.npz')
    for n,x in X.items():
        if n+'.P' in L.files and len(x['m'])<2:
            a=x['m'][0];fi,bw=L[n+'.fi'],L[n+'.bw'];x['m'].append(dict(P=L[n+'.P'],F=L[n+'.F'],U=L[n+'.U'],W=(a['W'][fi]*bw[...,None]).sum(1),D=(a['D'][:,fi]*bw[...,None]).sum(2),N=None,fi=fi,bw=bw))
    b=X['body']['m']
    for m in b:
        f=np.zeros(len(m['F']),np.int64)
        for i,h in enumerate(hides):v=h if 'fi' not in m else (h[m['fi']]*m['bw']).sum(1)>.5;f|=v[m['F']].all(1).astype(np.int64)<<i
        m['B']=f
    return X,hides
CROWD={'M':{'a':'tee+jeans+sneakers+crop','b':'tee+shorts+flips+buzz','c':'shirt+chinos+leather+volume'},'F':{'a':'tee+jeans+sneakers+straight','b':'dressl+sandals+ponytail','c':'tank+shorts+flips+bob'}};SLOT=dict(top=0,dress=0,bottom=1,shoes=2,body=3,hair=4);WANT=dict(body=330,top=190,dress=260,bottom=170,shoes=80,hair=150)
def crowd(s):
    X,_=load(s);o={};keep={}
    for v,ps in CROWD[s].items():
        ps=ps.split('+');bits=sum(1<<X[p]['bit'] for p in ps if 'bit' in X[p])
        for p in ps+['body']:
            m=X[p]['m'][1];F=m['F'];U=m['U']
            if p=='body':k=(m['B']&bits)==0;F=F[k];U=U[k]
            u=np.unique(F);r=np.full(len(m['P']),-1);r[u]=np.arange(len(u));n=f'{v}-{p}';o.update({n+'.P':m['P'][u],n+'.F':r[F],n+'.U':U,n+'.n':WANT[X[p]['kind']]});keep[n]=(m['W'][u],SLOT[X[p]['kind']])
            if p=='body':o[n+'.w']=np.clip((m['P'][u][:,2]-1.42)/.05,0,1)*.5
    np.savez(W+f'crowdin_{s}.npz',**o);pickle.dump(keep,open(W+f'crowd_{s}.pkl','wb'))
def binary():
    buf=bytearray();seen={};H={};old_=json.load(open(C+'npc/npcs.json'));IN={}
    def put(a):
        a=np.ascontiguousarray(a);k=a.tobytes()
        if k in seen:return seen[k]
        while len(buf)%4:buf.append(0)
        seen[k]=o=len(buf);buf.extend(k);return o
    def putd(a):      # (each number less the one before it, a component and a byte at a time: the same data, a third smaller once zipped)
        a=np.ascontiguousarray(a);u=a.view(a.dtype.str.replace('i','u'));d=u.copy();d[1:]=u[1:]-u[:-1];x=d.T.copy().reshape(-1);return put(x.view(np.uint8).reshape(-1,x.itemsize).T.copy())
    def entry(P,F,U,Wt,D,N,cw,B=None,fine=.00015):
        P=G(P);D=None if D is None else G(D);fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
        if N is None:
            N=np.zeros_like(P)
            for i in range(3):np.add.at(N,F[:,i],fn)
        else:N=G(N)
        N=nz(N);uq=np.clip(U*65535,0,65535).round().astype(np.uint16);un,inv=np.unique(np.concatenate([F.reshape(-1,1),uq.reshape(-1,2)],1),axis=0,return_inverse=True);vi=un[:,0];ix=inv.reshape(-1,3).astype(np.uint16);assert len(un)<65536
        a3=np.linalg.norm(fn,axis=1);e1,e2=U[:,1]-U[:,0],U[:,2]-U[:,0];au=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]);g=(a3>0)&(au>1e-12);den=float(np.sqrt(a3[g].sum()/au[g].sum())) if g.any() else 1.
        w4=np.argsort(-Wt,1)[:,:4];ww=np.take_along_axis(Wt,w4,1);ww/=np.maximum(ww.sum(1,keepdims=True),1e-9);wq=np.floor(ww*255).astype(int);wq[:,0]+=255-wq.sum(1)
        if B is not None:o=np.argsort((B!=0).astype(int),kind='stable');ix=ix[o];B=B[o]
        e=dict(nv=len(un),nf=len(ix),P=putd(((P[vi]*16000/(4 if fine>.0003 else 1)).round()*(4 if fine>.0003 else 1)).astype(np.int16)),N=putd((N[vi]*127).round().astype(np.int8)),U=putd(un[:,1:].astype(np.uint16)),I=putd(ix),S=put(w4[vi].astype(np.uint8)),W=put(wq[vi].astype(np.uint8)),B=put(B.astype(np.uint32)) if B is not None and B.any() else 0,rep=round(den/SCALE/cw,2),D=[],ds=[])
        for d in(D if D is not None else []):
            d=d[vi];mx=float(np.abs(d).max())
            if mx<3e-4:e['D'].append(0);e['ds'].append(0)
            else:st=max(mx/127,fine);e['D'].append(putd((d/st).round().astype(np.int8)));e['ds'].append(round(float(st),8))
        return e
    for s in 'MF':
        leg=skeleton(s);X,hides=load(s);pm=json.loads(str(np.load(W+f'people_{s}.npz')['meta']));id_='m_a' if s=='M' else 'f_a';inf=json.loads(json.dumps(old_[id_]));H_=np.load(W+f'people_{s}.npz')['H'];inf['height']=round(float(H_[:,2].max()*0+np.load(W+f'people_{s}.npz')['V'][:,2].max()*SCALE),3);inf['hip']*=leg;inf['walk']['metres']*=leg;inf['run']['metres']*=leg
        for k in('sit_drop','lounge_drop','tread_neck'):inf['seat'][k]*=leg
        IN[id_]=inf;h=H[s]=dict(bones=NB+[q for q,_ in HEM+HEM2],shapes=[f'p{i}' for i in range(len(pm))]+['cap','kippa'],who=pm,info=inf,parts={},enc=1,phone=acc_phone())
        for n,x in X.items():
            fab=x['fab'];q=dict(kind='top' if x['kind']=='dress' else x['kind'],bit=x.get('bit',-1),cell=CELL[fab] if n!='body' else 6,lod=[entry(m['P'],m['F'],m['U'],m['W'],m['D'],m['N'],TILE['skin'] if n=='body' else TILE[fab],m.get('B'),.0004 if x['kind'] in('hair','beard') else .00015) for m in x['m']])
            if x['kind']=='dress':q['dress']=1
            if x.get('cards'):q['cards']=1
            if x.get('hem'):q['hem']=x['hem']
            if 'lift' in x:q['lift']=round(x['lift']*SCALE,4)
            h['parts'][n]=q
        K=pickle.load(open(W+f'crowd_{s}.pkl','rb'));L=np.load(W+f'crowd_{s}.npz')
        for v in 'abc':
            P=[];F=[];U=[];w=[];b=0
            for n,(Wt,sl) in K.items():
                if n[0]!=v:continue
                f=L[n+'.F'];P.append(L[n+'.P']);F.append(f+b);U.append(np.full((len(f),3,2),[(sl+.5)/8,.5]));Wt=np.pad(Wt,((0,0),(0,len(NB)+12-Wt.shape[1])));w.append((Wt[L[n+'.fi']]*L[n+'.bw'][...,None]).sum(1));b+=len(P[-1])
            h['parts']['crowd_'+v]=dict(kind='crowd',bit=-1,cell=8,lod=[entry(np.concatenate(P),np.concatenate(F),np.concatenate(U),np.concatenate(w),None,None,1.)])
        print(s,{k:[(e['nv'],e['nf'],e['rep']) for e in v['lod']] for k,v in h['parts'].items() if k in('body','jeans','tee','crop','crowd_a','crowd_b')})
    j=json.dumps(H,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(C+'people2/parts.bin','wb').write(struct.pack('<I',len(j))+j+bytes(buf));json.dump(IN,open(C+'people2/npcs.json','w'));print('parts.bin',round((len(j)+len(buf))/1e6,2),'MB')
def acc_phone():import acc;return acc.phone()
if __name__=='__main__':
    if sys.argv[1]=='crowd':[crowd(s) for s in 'MF']
    else:binary()
