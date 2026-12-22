# everything for the game: city/assets/people/{parts.bin, M.glb, F.glb} and the textures city/assets/tex/pp_*.jpg
import numpy as np,json,os,struct,shutil
from PIL import Image
SRCD=os.path.dirname(os.path.abspath(__file__));W=os.environ.get('PEOPLE_WORK',SRCD);C=SRCD+'/../../city/assets/';O=C+'people/';A=W+'/atlas/';os.makedirs(O,exist_ok=True)
buf=bytearray();H={};CELL=dict(jersey=0,denim=1,poplin=2,pique=3,fleece=4,leather=5,skin=6,linen=7,none=8)
SEEN={}
def put(a):                    # (the same garment under another print is stored once)
    k=np.ascontiguousarray(a).tobytes()
    if k in SEEN:return SEEN[k]
    SEEN[k]=o=put_(a);return o
def put_(a):
    while len(buf)%4:buf.append(0)
    o=len(buf);buf.extend(np.ascontiguousarray(a).tobytes());return o
for s in 'MF':
    Z=np.load(W+'/parts_%s.npz'%s);M=json.loads(str(Z['meta']));I=json.load(open(W+'/out/%s.json'%s));K,zf=I['K'],I['zf'];b=np.load(W+'/bodies.npz');BN=json.loads(str(b['bones']));SH=json.loads(str(Z['lm']))['shapes'];info={k:v for k,v in I.items() if k not in('K','zf','own')};X=H[s]=dict(bones=BN,shapes=SH[1:],info=info,parts={})
    for n,m in M.items():
        L=[]
        for l in(0,1):
            k='%s.%d.'%(n,l)
            if k+'P' not in Z:continue
            P=Z[k+'P'].astype(np.float64)*K;P[...,2]-=zf;P=np.stack([P[...,0],P[...,2],-P[...,1]],-1);F=Z[k+'F'];U=Z[k+'U'];B=Z[k+'B'];Wt=Z[k+'W'];p=P[0];fn=np.cross(p[F[:,1]]-p[F[:,0]],p[F[:,2]]-p[F[:,0]]);N=np.zeros_like(p)
            for i in range(3):np.add.at(N,F[:,i],fn)
            N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
            if n in('beard',) or m['kind']=='hair':       # (hair: lit as the head's round, not card by card)
                c=p.mean(0) if m['kind']=='hair' else p.mean(0)-np.array([0,0,.05]);c=np.array([0,np.percentile(p[:,1],70)-.02,np.percentile(p[:,2],50)]) if m['kind']=='hair' else c;q=p-c;q[:,1]*=.55;q/=np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-9);sg=np.sign((N*q).sum(1,keepdims=True));sg[sg==0]=1;N=N*sg*.45+q*.75;N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
            uv=m['uv'];U=np.stack([uv[0]+U[...,0]*uv[2],uv[1]+U[...,1]*uv[2]],-1);uq=np.clip(U*65535,0,65535).round().astype(np.uint16);key=np.concatenate([F.reshape(-1,1),uq.reshape(-1,2)],1);un,inv=np.unique(key,axis=0,return_inverse=True);vi=un[:,0];ix=inv.reshape(-1,3).astype(np.uint16);assert len(un)<65536
            a3=np.linalg.norm(fn,axis=1);e1,e2=U[:,1]-U[:,0],U[:,2]-U[:,0];au=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]);g=(a3>0)&(au>1e-12);den=float(np.sqrt(a3[g].sum()/au[g].sum())) if g.any() else 1.
            w4=np.argsort(-Wt,1)[:,:4];ww=np.take_along_axis(Wt,w4,1);ww/=np.maximum(ww.sum(1,keepdims=True),1e-9);wq=np.floor(ww*255).astype(int);wq[:,0]+=255-wq.sum(1)
            o=np.argsort((B!=0).astype(int),kind='stable');ix=ix[o];B=B[o]
            e=dict(nv=len(un),nf=len(ix),P=put((p[vi]*16000).round().astype(np.int16)),N=put((N[vi]*127).round().astype(np.int8)),U=put(un[:,1:].astype(np.uint16)),I=put(ix),S=put(w4[vi].astype(np.uint8)),W=put(wq[vi].astype(np.uint8)),B=put(B.astype(np.uint32)) if B.any() else 0,rep=round(den/m['cw'],2),D=[],ds=[])
            for j in range(1,len(SH)):
                d=(P[j]-p)[vi];mx=float(np.abs(d).max())
                if n[:5]=='crowd' or mx<4e-4:e['D'].append(0);e['ds'].append(0)
                else:e['D'].append(put((d/mx*127).round().astype(np.int8)));e['ds'].append(mx/127)
            L.append(e)
        q=dict(kind=m['kind'],bit=m['bit'],cell=CELL[m['cell']],lod=L)
        if m.get('cards'):q['cards']=1
        if m['kind']=='shoes':q['lift']=round(max(0,-float((Z[n+'.0.P'][0][:,2]*K-zf).min())),4)
        X['parts'][n]=q
    shutil.copy(W+'/out/%s.glb'%s,O+s+'.glb')
j=json.dumps(H,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(O+'parts.bin','wb').write(struct.pack('<I',len(j))+j+bytes(buf));print('parts.bin',round((len(j)+len(buf))/1e6,2),'MB')
def sv(a,n,s,q=88,sub=0):
    i=a if isinstance(a,Image.Image) else Image.fromarray(a)
    if i.size[0]!=s:i=i.resize((s,s*i.size[1]//i.size[0]),Image.LANCZOS)
    i.save(C+'tex/'+n,quality=q,subsampling=sub,optimize=True);print(n,s,round(os.path.getsize(C+'tex/'+n)/1e6,2))
im=lambda n:Image.open(A+n);ar=lambda n:np.asarray(im(n))
def nr(n):N=ar(n+'_n.png').copy();N[...,2]=ar(n+'_r.png');return N
Image.MAX_IMAGE_PIXELS=None
cm=ar('cloth_m.png');cn=nr('cloth')
for t,s,sn in(('',4096,2048),('_s',2048,1024)):
    sv(im('cloth_d.png'),'pp_cloth_d%s.jpg'%t,s,86,2);sv(cm,'pp_cloth_m%s.jpg'%t,s,80,0);sv(cn,'pp_cloth_n%s.jpg'%t,sn,88,0)
    for x in 'MF':
        for k in 'ldo':sv(im('skin_%s%s_d.png'%(x,k)),'pp_skin_%s%s%s.jpg'%(x,k,t),2048 if not t else 1024,88,2)
        sv(nr('skin_'+x),'pp_skin_%s_n%s.jpg'%(x,t),1024 if not t else 512,86,0);sv(ar('skin_%s_m.png'%x),'pp_skin_%s_m%s.jpg'%(x,t),2048 if not t else 1024,80,0)
sv(im('detail.png'),'pp_detail.jpg',2048,90,0)
