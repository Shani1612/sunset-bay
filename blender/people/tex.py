# textures: skin (diffuse/normal/rough), cloth, shoes, strands
import numpy as np,json,sys,os
SRCD=os.path.dirname(os.path.abspath(__file__));os.chdir(os.environ.get('PEOPLE_WORK',SRCD))
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
D='dl/mhx/opt/makehuman/data/';R=np.random.default_rng(7);S=4096
def im(p,s=None):
    m=Image.open(D+p)
    if s:m=m.resize((s,s),Image.LANCZOS)
    return np.asarray(m).astype(np.float32)/255
def save(a,n,s=None):
    m=Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8))
    if s:m=m.resize((s,s),Image.LANCZOS)
    m.save('tex/'+n)
def noise(s,cell,sd=0):
    n=max(2,s//cell+1);return np.clip(nd.zoom(np.random.default_rng(sd).normal(size=(n,n)).astype(np.float32),s/n,order=3)[:s,:s]*.6,-2,2)
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def nrm(h,k):
    gy,gx=np.gradient(h);n=np.dstack([-gx*k,gy*k,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True);return n
Z=np.load('uv.npz')
def raster(s,at=None):
    at=Z['pos'] if at is None else at;P=np.full((s,s,3),np.nan,np.float32)
    uv=Z['uv'].copy();uv[...,1]=1-uv[...,1];uv=uv*s
    for t,p in zip(uv,at):
        x0,y0=np.floor(t.min(0)-1).astype(int);x1,y1=np.ceil(t.max(0)+1).astype(int);x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,s-1),min(y1,s-1)
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);a,b,c=t;d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9:continue
        w0=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d;w1=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d;w2=1-w0-w1
        k=(w0>-.08)&(w1>-.08)&(w2>-.08);P[y0:y1+1,x0:x1+1][k]=(w0[k,None]*p[0]+w1[k,None]*p[1]+w2[k,None]*p[2])
    i=nd.distance_transform_edt(np.isnan(P[...,0]),return_distances=False,return_indices=True);return P[i[0],i[1]]
P=raster(1024);P=np.dstack([nd.zoom(P[...,k],S/1024,order=1) for k in range(3)]);x,y,z=P[...,0],P[...,1],P[...,2]
ao=nd.zoom(nd.gaussian_filter(raster(1024,np.repeat(Z['ao'][...,None],3,2))[...,0],2.5),S/1024,order=1)
eL,eR,lip,nose=Z['eyeL'],Z['eyeR'],Z['lips'],Z['nose'];ec=(eL+eR)/2
head=sm(lip[2]-.075,lip[2]-.055,z)
C=json.load(open(os.path.join(SRCD,'look.json')))
a=im('skins/textures/'+C['skin'],S)[...,:3];lum=a.mean(2)
# the photo's own detail kept, its flat colour evened and toned
c=a*np.array(C['tone'],np.float32)
g=c.mean(2,keepdims=True);c=g+(c-g)*C['sat']
def ell(cx,cy,cz,rx,ry,rz):return np.exp(-(((x-cx)/rx)**2+((y-cy)/ry)**2+((z-cz)/rz)**2))
cheek=sum(ell(e[0]*1.35,ec[1],nose[2]-.002,.026,.06,.02) for e in (eL,eR));ntip=ell(0,nose[1],nose[2],.018,.022,.016)
ear=sm(.0,.012,abs(x)-abs(Z['ears'][:,0]).min()-.004)*head*sm(ec[2]-.07,ec[2]-.05,z)
blood=np.clip(cheek*.55+ntip*.5+ear*.25,0,1)*C['blood']+noise(S,260,1)*.022+noise(S,70,2)*.016+noise(S,24,5)*.010
mel=noise(S,340,3)*.022+noise(S,45,4)*.012
c*=np.exp(-blood[...,None]*np.array([.05,.42,.36],np.float32));c*=np.exp(-mel[...,None]*np.array([.7,1,1.35],np.float32))
under=sum(ell(e[0]*.95,e[1]-.012,e[2]-.017,.017,.03,.0075) for e in (eL,eR));c*=1-under[...,None]*np.array([.13,.15,.10],np.float32)
fore=ell(0,ec[1],ec[2]+.06,.05,.05,.03)
# spots: freckles, moles
sp=np.zeros((S,S),np.float32)
for cnt,r0,r1,v in ((700,1.2,2.4,.07),(60,2,4,.25),(12,5,8,.6)):
    for px,py in R.integers(12,S-12,(cnt,2)):
        r=R.uniform(r0,r1);k=int(r*2)+1;X,Y=np.meshgrid(np.arange(-k,k+1),np.arange(-k,k+1))
        q=sp[py-k:py+k+1,px-k:px+k+1]
        if q.shape==X.shape:np.maximum(q,v*np.exp(-(X*X+Y*Y*R.uniform(.7,1.4))/r/r*1.2),out=q)
c*=np.exp(-sp[...,None]*np.array([.75,1.25,1.6],np.float32))
# pores
def dots(n,r,mask=None):
    h=np.zeros((S,S),np.float32);ix=R.integers(0,S,(n,2));v=R.uniform(.35,1,n).astype(np.float32);h[ix[:,0],ix[:,1]]=v
    return nd.gaussian_filter(h,r)*r*r*6.28
pz=np.clip(cheek*.9+ntip*1.3+fore*.7+.35,0,1.5)*head+.35*(1-head)
por=dots(260000,1.7)*.7+dots(90000,2.6)*pz*1.1
nz=R.normal(size=(S,S)).astype(np.float32)
cre=nd.gaussian_filter(nz,(1.1,3.2))*2.2+nd.gaussian_filter(nz[::-1].T,(3.2,1.1))*2.2;cre=-np.abs(cre)*.45
lipm=np.clip(sm(.02,.09,c[...,0]-c[...,1]*1.0-.13)*np.exp(-(((x)/.03)**2+((z-lip[2])/.013)**2+((y-lip[1])/.03)**2)**2),0,1)
hp=lum-nd.gaussian_filter(lum,9)
h=-por*.55+cre*.5*(1-lipm)+hp*C['hp']
lc=nd.gaussian_filter1d(nd.gaussian_filter1d(nz,9,axis=1),1.6,axis=0)*3.5;h+=lipm*lc*.8
c*=1-np.clip(por*.10,0,.22)[...,None]*np.array([.8,1,1.1],np.float32)
g=c.mean(2,keepdims=True);c=c*(1-lipm[...,None])+lipm[...,None]*((g+(c-g)*.78)*np.array([.93,.9,.9],np.float32))
# the beard: short dark hairs over a shadow
jaw=sm(lip[2]+.033,lip[2]+.004,z+np.clip((abs(x)-.045)*-1.0,0,.03)*.75-np.clip((y-ec[1]-.02)*.9,0,.05))
mou=np.exp(-((x/.031)**2+((z-(lip[2]+.0125))/.0068)**2)**2)*sm(lip[1]+.045,lip[1]+.02,y)
beard=np.clip(np.maximum(jaw,mou),0,1)*head*sm(lip[2]-.074,lip[2]-.052,z)*sm(ec[1]+.085,ec[1]+.055,y)*(1-lipm)
beard*=1-.7*np.exp(-((x/.02)**2+((z-(lip[2]-.013))/.006)**2)**2)*sm(lip[1]+.03,lip[1]+.01,y);beard*=np.clip(.86+noise(S,60,9)*.16,0,1)
st=Image.new('L',(S,S));dr=ImageDraw.Draw(st);bi=beard[::4,::4]
for _ in range(C['stubble']):
    px,py=R.integers(0,S,2)
    if beard[py,px]<R.random():continue
    an=R.normal(0,.6);ln=R.uniform(1.2,3.6);dr.line((px,py,px+ln*np.cos(an),py+ln*np.sin(an)),fill=int(R.uniform(90,220)),width=1)
st=np.asarray(st.filter(ImageFilter.GaussianBlur(.55))).astype(np.float32)/255
c*=1-beard[...,None]*np.array([.20,.17,.12],np.float32)*C['shadow'];hc=np.array(C['hair'],np.float32)
c=c*(1-st[...,None]*.8)+hc*.55*st[...,None]*.8;h+=st*.5
# the scalp under the hair: dark, with the hairs' own direction
import hl
sc=hl.soft(x,y,z,.011).astype(np.float32) if C.get('scalp') else None
if sc is not None:
    ns=nd.gaussian_filter1d(nz,14,axis=1)*3.2;edge=sm(.30,.72,sc+ns*.45+noise(S,14,11)*.16+noise(S,60,12)*.12)*sm(.02,.16,sc)
    c=c*(1-edge[...,None]*.93)+hc*(.62+ns[...,None]*.35)*edge[...,None]*.93
else:edge=0
# the brows, on the skin itself: hairs drawn by atlas.py
bw=np.asarray(Image.open('atlas/skin_M_m.png').convert('RGB').resize((S,S),Image.BICUBIC))[...,2].astype(np.float32)/255;bw=np.clip(bw*1.15,0,1)*.88
c=c*(1-bw[...,None])+hc*(.55+ns_b*.2 if (ns_b:=np.clip(noise(S,9,31),-1,1)[...,None]) is not None else 1)*bw[...,None]
ak=np.clip((ao-.12)/.80,.10,1)[...,None];c*=ak**np.array([.62,.92,1.02],np.float32)
save(c,'skin.png');n=nrm(h,C['bump']);save(n*.5+.5,'skin_n.png')
ro=.53+noise(S,40,12)*.03-ntip*.13-fore*.08-lipm*.2+por*.10+beard*.06-cheek*.03+np.asarray(edge)*.2;ro=np.clip(ro+(1-ak[...,0])*.18,.26,.92)
save(np.dstack([np.zeros_like(ro),ro,np.zeros_like(ro)]),'skin_r.png')
if '--skin' in sys.argv:sys.exit()
# ---- clothes
s=2048;d=im('clothes/male_casualsuit06/male_casualsuit06_diffuse.png');nn=im('clothes/male_casualsuit06/male_casualsuit06_normal.png');ao=im('clothes/male_casualsuit06/male_casualsuit06_ao.png')
ao=ao if ao.ndim==2 else ao[...,:3].mean(2)
X,Y=np.meshgrid(np.arange(s),np.arange(s));top=(Y<s*.425)
fold=nn[...,0]*0+1;gm=nd.gaussian_filter(ao,1)
sh=np.array(C['shirt'],np.float32)*(1+noise(s,180,21)[...,None]*.035+R.normal(0,.035,(s,s,1)))*(.55+.45*gm[...,None]);mel2=nd.gaussian_filter(R.normal(size=(s,s)),(.6,2.2))[...,None]*.09;sh=sh*(1+mel2)
j=d*np.array(C['jeans'],np.float32)*(.7+.3*gm[...,None])
# (the leather patch: its print blurred away)
q=(slice(int(.445*s),int(.49*s)),slice(int(.47*s),int(.57*s)));bl=nd.gaussian_filter(j[q],(5,14,0));pm=((j[q][...,0]-j[q][...,2])>.05)[...,None];j[q]=np.where(nd.binary_dilation(pm[...,0],iterations=2)[...,None],bl,j[q])
cl=np.where(top[...,None],sh,j);save(cl,'cloth.png')
v=nn[...,:3]*2-1
rib=np.sin(X*np.pi*2/5)*.10*np.sin(Y*np.pi*2/4.0);tw=np.sin((X+Y)*np.pi*2/5)*.16
hh=np.where(top,rib,tw)+R.normal(0,.05,(s,s));m2=nrm(nd.gaussian_filter(hh,.6),2.2)
k=np.where(top,C['fold'],1.25);v2=np.dstack([v[...,0]*k+m2[...,0]*.55,v[...,1]*k+m2[...,1]*.55,v[...,2]]);v2/=np.linalg.norm(v2,axis=2,keepdims=True);save(v2*.5+.5,'cloth_n.png')
# ---- the trainers: white, their marks painted out
d=im('clothes/shoes06/shoes06_diffuse.png')[...,:3];s=1024;X,Y=np.meshgrid(np.arange(s)/s,np.arange(s)/s)
l=d.mean(2);sat=d.max(2)-d.min(2)
for bx in ((.40,.77,.58,.88),(.44,.38,.56,.47)):    # the tick on the toe, the tongue's label
    q=(slice(int(bx[1]*s),int(bx[3]*s)),slice(int(bx[0]*s),int(bx[2]*s)));z0=l[q];md=nd.median_filter(z0,41);w=nd.gaussian_filter((np.abs(z0-md)>.035).astype(np.float32),3)>.05;l[q]=np.where(w,md+R.normal(0,.008,z0.shape),z0);sat[q]=np.where(w,nd.median_filter(sat[q],41),sat[q])
sole=(Y<.27)&(X>.22)
w=np.clip(l/np.maximum(nd.gaussian_filter(l,22),.06),.4,1.5);o=.80*(w**.5)*(.93+.07*sm(.2,.5,nd.gaussian_filter(l,22)));o=nd.gaussian_filter(o,.5)
o=np.dstack([o,o*.985,o*.955]);o[sole]=(np.clip(.52*w**.5,0,1)[...,None]*np.array([.92,.80,.62]))[sole];sock=(Y>.84)&(X>.75);o[sock]=np.repeat(np.clip(l[...,None]*1.25,0,.9),3,2)[sock]
save(o,'shoes.png');save(nrm(nd.gaussian_filter(l,1),3.0)*.5+.5,'shoes_n.png')
# ---- strands: 8 columns, roots at the top
W0,H0=2048,1024;T=np.zeros((H0,W0,4),np.float32);img=Image.new('L',(W0,H0));sh=Image.new('L',(W0,H0),128)
A,B=ImageDraw.Draw(img),ImageDraw.Draw(sh)
for k in range(8):
    cnt=[46,46,38,38,30,26,16,9][k];x0=k*256
    for _ in range(cnt):
        a0=R.uniform(18,238);a1=128+(a0-128)*R.uniform(.55,1.0)+R.normal(0,14);bend=R.normal(0,16);ln=R.uniform(.62,.99)*H0;w0=R.uniform(4.0,7.5);v=int(np.clip(R.normal(128,42),20,240))
        pts=[(x0+np.clip(a0+(a1-a0)*t+bend*np.sin(t*3.1),6,250),t*ln) for t in np.linspace(0,1,26)]
        for i in range(25):
            w=max(1,int(round(w0*(1-(i/25)**2.2*.8))));A.line((*pts[i],*pts[i+1]),fill=255,width=w);B.line((*pts[i],*pts[i+1]),fill=v,width=w)
al=np.asarray(img.filter(ImageFilter.GaussianBlur(.8))).astype(np.float32)/255;v=np.asarray(sh.filter(ImageFilter.GaussianBlur(.7))).astype(np.float32)/255
t=np.linspace(0,1,H0)[:,None];b=(.52+.62*t**.7)*(.45+1.1*v);col=hc*b[...,None]*1.25;col+=np.array([.035,.02,.008])*(t**2*v)[...,None]
Image.fromarray((np.dstack([np.clip(col,0,1),al])*255).astype(np.uint8)).save('tex/strand.png')
# eyes: the brown toned to a natural hazel brown, a soft shade under the lids is the light's
e=im('eyes/materials/brown_eye.png');rgb=e[...,:3];iris=sm(.10,.25,rgb.max(2)-rgb.min(2))*(rgb.max(2)<.62)
g=rgb.mean(2,keepdims=True);br=g*np.array([1.75,1.15,.66])*1.35;rgb=np.where(nd.gaussian_filter(iris,1.2)[...,None]>.4,br,g+(rgb-g)*.8);rgb=np.where((g>.55),np.clip(rgb*np.array([1.0,.965,.93])*.80,0,1),rgb)
save(np.dstack([rgb,e[...,3]]),'eye.png')

b=im('eyebrows/eyebrow012/eyebrow012.png',1024);al=b[...,3]
al=np.clip(al*1.15+1.5*(al-nd.gaussian_filter(al,7)),0,1);al[al<.02]=0;v=nd.gaussian_filter(R.normal(size=(1024,1024)),(1.5,6))*8
save(np.dstack([np.ones((1024,1024,1))*(hc*(.95+.25*np.clip(v,-1,1)[...,None])),al]),'brow.png')
b=im('eyelashes/eyelashes01/eyelashes01.png',1024);al=b[...,3];lo=np.zeros_like(al);lo[int(.52*1024):]=1;al=al*(1-lo)      # (the upper lid's only: the lower ones turn to dots from afar)
al=np.where(lo>0,np.clip(nd.gaussian_filter(al,.8)*1.0-.30,0,1)*.95,np.clip(al*1.0-.05,0,1));save(np.dstack([np.zeros((1024,1024,3))+.035,al]),'lash.png')
