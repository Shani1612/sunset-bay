# the wardrobe's atlas and the skins: colour, normal, roughness and masks -> atlas/*.png (atlas.py [cloth] [skin] [detail])
#  cloth_d: colour (or light, where the mask says the part's own dye goes on), cloth_m: R cut-out, G dye, cloth_n, cloth_r
#  skin_<sex><l|d|o>_d, skin_<sex>_n/_r, skin_<sex>_m: R beard, G hair's shadow on the scalp, B eyebrows
import numpy as np,json,sys,os,glob
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from scipy import ndimage as nd
SRCD=os.path.dirname(os.path.abspath(__file__));W=os.environ.get('PEOPLE_WORK',SRCD);D=W+'/dl/mhx/opt/makehuman/data/';A=W+'/atlas/';os.makedirs(A,exist_ok=True)
do=sys.argv[1:] or ['cloth','skin','detail'];S=4096;K=1024
def im(p,s=None,m='RGB'):
    q=Image.open(p if p[0]=='/' else D+p).convert(m)
    if s and q.size!=(s,s):q=q.resize((s,s),Image.LANCZOS)
    return np.asarray(q).astype(np.float32)/255
def out(a,n):Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(A+n)
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def noise(s,cell,sd=0):n=max(4,int(s/cell)+2);return np.clip(nd.zoom(np.random.default_rng(sd).normal(size=(n,n)).astype(np.float32),s/n+.01,order=3)[:s,:s]*.6,-2,2)
def nrm(h,k):gy,gx=np.gradient(h);n=np.dstack([-gx*k,gy*k,np.ones_like(h)]);return n/np.linalg.norm(n,axis=2,keepdims=True)
def blend(n,m):v=np.dstack([n[...,0]+m[...,0],n[...,1]+m[...,1],n[...,2]*m[...,2]]);return v/np.maximum(np.linalg.norm(v,axis=2,keepdims=True),1e-6)
def raster(s,U,V,F=None):       # V per corner [t,3,k] over the uv triangles U [t,3,2]; nan outside
    P=np.full((s,s,V.shape[2]),np.nan,np.float32);u=U*s
    for t,p in zip(u,V):
        x0,y0=np.maximum(np.floor(t.min(0)-1).astype(int),0);x1,y1=np.minimum(np.ceil(t.max(0)+1).astype(int),s-1)
        if x1<x0 or y1<y0:continue
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);a,b,c=t;d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9:continue
        w0=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d;w1=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d;w2=1-w0-w1;k=(w0>-.06)&(w1>-.06)&(w2>-.06)
        P[y0:y1+1,x0:x1+1][k]=w0[k,None]*p[0]+w1[k,None]*p[1]+w2[k,None]*p[2]
    return P
def fill(P):i=nd.distance_transform_edt(np.isnan(P[...,0]),return_distances=False,return_indices=True);return P[i[0],i[1]]
def up(P,s):q=s/P.shape[0];return np.dstack([nd.zoom(P[...,k],q,order=1) for k in range(P.shape[2])])
ZM=np.load(W+'/parts_M.npz');ZF=np.load(W+'/parts_F.npz');LM={'M':json.loads(str(ZM['lm'])),'F':json.loads(str(ZF['lm']))}
def pos(Z,*names,s=512,to=K):
    U=np.concatenate([Z[n+'.0.U'] for n in names]);V=np.concatenate([Z[n+'.0.P'][0][Z[n+'.0.F']] for n in names]);P=raster(s,U,V);m=~np.isnan(P[...,0]);m=nd.zoom(m.astype(np.float32),to/s,order=1)>.5;return up(fill(P),to),m
if 'cloth' in do:
    CD=np.ones((S,S,3),np.float32)*.5;CN=np.zeros((S,S,3),np.float32);CN[...,2]=1;CM=np.zeros((S,S,3),np.float32);CM[...,0]=1;CR=np.ones((S,S),np.float32)*.85
    def put(x,y,s,d=None,n=None,al=None,dye=None,r=None):
        q=(slice(y,y+s),slice(x,x+s))
        if d is not None:CD[q]=d if d.ndim==3 else d[...,None]
        if n is not None:CN[q]=n
        if al is not None:CM[q+(0,)]=al
        if dye is not None:CM[q+(1,)]=dye
        if r is not None:CR[q]=r
    def suit(p):
        g=lambda k:glob.glob(D+'clothes/'+p+'/*_'+k+'.png')[0];ao=im(g('ao'),K).mean(2);n=im(g('normal'),K)*2-1;d=im(g('diffuse'),K);return d,n/np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-6),ao
    J=LM['M']['J'];jp=lambda n:np.array(J[n]);rgn=np.random.default_rng(5)
    def limb(P,a,b):            # along the limb a->b from b's joint, the angle round it, and the distance from its axis
        a,b=jp(a),jp(b);ax=(b-a)/np.linalg.norm(b-a);r=P-b;s=r@ax;q=r-s[...,None]*ax;return s,np.arctan2(q[...,0],q[...,1]),np.linalg.norm(q,axis=2)
    def crease(s,phi,per,sig,sd,at=0,sharp=1.6):     # folds stacked across a limb, wandering and broken up
        T=np.random.default_rng(sd).normal(size=(256,256)).astype(np.float32);T=nd.gaussian_filter(T,(1.,1.),mode='wrap');T/=T.std();n1=noise(K,90,sd)
        v=nd.map_coordinates(T,[s/per*3.+n1*1.6+64,phi*4.5+s/per*.9+128],order=1,mode='wrap');v=np.clip(1-np.abs(v)*1.25,0,1)**1.4;return (v-.30)*np.exp(-((s-at)/sig)**2)*np.clip(.75+noise(K,60,sd+1)*.8,.05,1.4)
    def folds(P,kind):
        h=np.zeros((K,K),np.float32);hip=jp('thigh_L')[2];sh=jp('upperarm_L')
        for g in 'LR':
            sg=1 if g=='L' else -1;side=sm(-.01,.02,P[...,0]*sg)
            if kind=='sleeve':
                s,f,r=limb(P,'upperarm_'+g,'lowerarm_'+g);a=side*sm(.10,.14,P[...,0]*sg-.0+(sh[2]-P[...,2])*.0)*(r<.11);h+=a*crease(s,f,.028,.075,11)*1.15+a*crease(s,f,.040,.05,17,at=.17)*.7
                s,f,r=limb(P,'clavicle_'+g,'upperarm_'+g);h+=side*np.exp(-((P[...,0]*sg-sh[0]+.035)/.035)**2)*(P[...,2]<sh[2]+.02)*crease(P[...,2]*.6+P[...,0]*sg,f*0,.034,9,23)*.5
            if kind=='tee':
                h+=side*np.exp(-((P[...,0]*sg-sh[0]+.03)/.04)**2)*(P[...,2]<sh[2]+.01)*crease(P[...,2]*.55+P[...,0]*sg,P[...,0]*0,.036,9,23)*.75
            if kind=='leg':
                s,f,r=limb(P,'thigh_'+g,'calf_'+g);h+=side*crease(s,f,.032,.07,31)*(.45+.55*sm(-.01,.03,P[...,1]-jp('calf_'+g)[1]))*1.0
                s,f,r=limb(P,'calf_'+g,'foot_'+g);h+=side*crease(s,f,.030,.06,37,at=-.03)*1.1
                a=np.arctan2(P[...,2]-hip+.02,P[...,0]*sg-.01);h+=side*np.exp(-((P[...,2]-hip+.03)/.05)**2)*(P[...,1]<0)*crease(a*.05,P[...,0]*0,.024,9,41)*.7
        if kind in('tee','sleeve'):    # the waist: long soft hangs and a few cross folds above the hem
            z=P[...,2];q=np.arctan2(P[...,0],-P[...,1]);t=sm(sh[2]-.14,hip+.12,z)
            h+=t*crease(q*.16+z*.22,q,.055,9,51,sharp=1.2)*.55+np.exp(-((z-hip-.10)/.05)**2)*crease(z+.02*np.sin(q*3),q,.036,9,57)*.65
        return h
    def edges(m,w=5):e=nd.distance_transform_edt(m);return e
    def cloth(P,m,n,ao,kind,wear=.0,kf=1.,seam=1.,f=1.,sd=3):   # light, normal
        h=folds(P,kind)*f;e=edges(m);st=np.exp(-((e-6)/1.1)**2)*seam;h2=nd.gaussian_filter(h,1.6);n=blend(np.dstack([n[...,0]*kf,n[...,1]*kf,n[...,2]]),nrm(h2,4.2));n=blend(n,nrm(-nd.gaussian_filter(st,.7),1.2))
        o_=~nd.binary_dilation(m,iterations=10);n[o_]=(0,0,1);ao=np.where(o_,.8,ao);cv=nd.gaussian_filter(h,2)-nd.gaussian_filter(h,12);l=.84*(.50+.50*ao)*(1+np.clip(cv,-.6,.5)*.34)*(1+noise(K,170,sd)*.03)*(1-st*.10);return l*(1+wear*np.clip(cv,0,1)),n
    ff=lambda s:ImageFont.truetype(sorted(glob.glob('/usr/share/fonts/truetype/**/*Bold.ttf',recursive=True))[0],s) if glob.glob('/usr/share/fonts/truetype/**/*Bold.ttf',recursive=True) else ImageFont.load_default(s)
    def art(k):                 # three prints of our own, 512 px, transparent
        q=Image.new('RGBA',(1024,1024),(0,0,0,0));d=ImageDraw.Draw(q)
        if k==0:                # the sun going down into the bay
            C=[(250,190,70),(244,150,62),(235,108,66),(205,72,84),(140,58,108)]
            for i in range(5):d.pieslice((212,150+0,812,750),180,360,fill=None) if 0 else None
            m=Image.new('L',q.size);ImageDraw.Draw(m).ellipse((212,120,812,720),fill=255);b=Image.new('RGBA',q.size,(0,0,0,0));e=ImageDraw.Draw(b);y=120
            for i,hh in enumerate((170,130,110,100,90)):e.rectangle((0,y,1024,y+hh-10-i*7),fill=C[i]+(255,));y+=hh
            q.paste(b,(0,0),Image.fromarray(np.minimum(np.asarray(m),np.asarray(b)[...,3])));d=ImageDraw.Draw(q)
            for j in range(3):d.line([(150+x,610+j*42+16*np.sin(x/46+j*1.7)) for x in range(0,724,6)],fill=(34,74,104,255),width=15)
            for x0,h0,s in((300,400,1),(700,330,-1)):
                d.line([(x0+s*24*np.sin(t*1.2),620-h0*t) for t in np.linspace(0,1,20)],fill=(28,40,52,255),width=15);cx,cy=x0+s*24*np.sin(1.2),620-h0
                for a in np.linspace(-.5,3.6,8):d.line([(cx+125*t*np.cos(a),cy-105*t*np.sin(a)+95*t*t) for t in np.linspace(0,1,12)],fill=(28,40,52,255),width=13)
            f=ff(104);t='SUNSET BAY';w=d.textlength(t,font=f);d.text((512-w/2,770),t,font=f,fill=(34,74,104,255))
        elif k==1:              # a bicycle in one line over blocks of colour
            for (x,y,r,c) in((330,330,190,(238,196,84)),(640,300,150,(226,110,82)),(560,520,210,(84,150,150))):d.ellipse((x-r,y-r,x+r,y+r),fill=c+(255,))
            c=(26,30,38,255)
            for x in(290,730):d.ellipse((x-140,430,x+140,710),outline=c,width=17)
            for a in(((290,570),(420,370)),((420,370),(650,370)),((650,370),(500,570)),((500,570),(290,570)),((500,570),(405,340)),((365,335),(450,335)),((730,570),(635,310)),((635,310),(720,290))):d.line(a,fill=c,width=19)
            f=ff(92);t='SLOW RIDE';w=d.textlength(t,font=f);d.text((512-w/2,770),t,font=f,fill=c)
        else:
            c=(238,232,214,255);f=ff(330);t='BAY';w=d.textlength(t,font=f);d.text((512-w/2,250),t,font=f,fill=c);d.rectangle((512-w/2,640,512+w/2,664),fill=c);f=ff(74);t='EST. 26 · BY THE SEA';w=d.textlength(t,font=f);d.text((512-w/2,690),t,font=f,fill=c)
        return q
    def printon(l,dye,k,cx,cy,w,fade=.86):   # l [K,K,3], centre and width in the tile
        s=int(w*K);q=np.asarray(art(k).resize((s,s),Image.LANCZOS)).astype(np.float32)/255;x,y=int(cx*K-s/2),int(cy*K-s/2);r=(slice(y,y+s),slice(x,x+s));a=q[...,3]*fade*np.clip(.93+noise(K,5,k+70)[r]*.16,0,1);sh=l[r].mean(2,keepdims=True)/.84
        l[r]=l[r]*(1-a[...,None])+q[...,:3]**1.0*sh*a[...,None];dye[r]=dye[r]*(1-a)
    G3=lambda l:np.repeat(l[...,None],3,2)
    # -- the 06 layout: the tee above, trousers below
    d6,n6,a6=suit('male_casualsuit06');Pt,mt=pos(ZM,'tee');Pj,mj=pos(ZM,'jeans');top=np.arange(K)[:,None]<K*.425;top=np.repeat(top,K,1);hem=Pt[...,2]
    lt,nt=cloth(Pt,mt,n6,a6,'tee',kf=1.1);d=d6;g=d.mean(2)
    sat=d.max(2)-d.min(2);warm=nd.gaussian_filter((d[...,0]>d[...,2]+.03).astype(np.float32),1.2)
    fade=nd.gaussian_filter(g,10);lj,nj=cloth(Pj,mj,n6,a6,'leg',kf=1.,seam=.5,wear=.35)
    jd=np.clip((.30+1.10*(g-.18))*(lj/.80)**.8,0,1)
    dyeJ=np.clip(1-.42*sm(.45,.75,jd)-warm,0,1);jd[~nd.binary_dilation(mj,iterations=10)]=.5;jc=G3(jd)*(1-warm[...,None])+warm[...,None]*np.array([.50,.33,.20])*(.6+.6*g[...,None])
    warm=warm*mj;lp,np_=cloth(Pj,mj,n6,a6,'leg',kf=.75,f=.85,sd=4);ls,ns_=cloth(Pj,mj,np.dstack([n6[...,0]*.0,n6[...,1]*.0,n6[...,2]*0+1]),a6*.5+.5,'leg',f=1.25,sd=5);lo,no=cloth(Pj,mj,n6,a6,'leg',kf=.9,f=.8,sd=6)
    zc=Pj[...,2]-Pj[mj][:,2].min();rib=(zc<.055)&~top;ang=np.arctan2(Pj[...,0]-np.sign(Pj[...,0])*abs(jp('foot_L')[0]),Pj[...,1]);rb=np.sin(ang*46)*rib;ns_=blend(ns_,nrm(rb*1.0,.9));ls=ls*(1-.14*(rb<0)*rib)
    # the drawstring of the sweatpants
    dw=np.exp(-((abs(Pj[...,0])-.012-.012*sm(.0,.12,Pj[mj][:,2].max()-.03-Pj[...,2]))/.0028)**2)*(Pj[...,1]<0)*(Pj[...,2]>Pj[mj][:,2].max()-.15);dw[top]=0
    ls=ls*(1-dw)+dw*.95;ns_=blend(ns_,nrm(nd.gaussian_filter(dw,1.5),2.5))
    def tile6(ix,iy,l3,dyeT,nT,low):
        l3=np.where(top[...,None],l3,low[0]);put(ix*K,iy*K,K,l3,np.where(top[...,None],nT,low[1]),np.ones((K,K)),np.where(top,dyeT,low[2]),low[3])
    one=np.ones((K,K),np.float32)
    tile6(0,0,G3(lt),one,nt,(jc,nj,dyeJ,.85))
    q=G3(lt.copy());dy=one.copy();printon(q,dy,0,.18,.175,.155);tile6(1,0,q,dy,nt,(G3(lp),np_,one-.0,.8))
    q=G3(lt.copy());dy=one.copy();printon(q,dy,1,.18,.175,.15);tile6(2,0,q,dy,nt,(G3(ls),ns_,1-dw,.92))
    mw_=mt.astype(np.float32);zs=nd.gaussian_filter(Pt[...,2]*mw_,11)/np.maximum(nd.gaussian_filter(mw_,11),1e-4);st=(np.mod(zs,.036)<.0125)     # (level, not following the cloth's folds)
    st=st.astype(np.float32);st=nd.gaussian_filter(st,.8)*sm(.012,.02,abs(Pt[...,2]-Pt[mt][:,2].max()));q=G3(lt)*(1-st[...,None])+st[...,None]*np.array([.10,.125,.22])*(lt/.84)[...,None];tile6(3,0,q,1-st,nt,(G3(lo),no,one,.85))
    # the polo: a placket with three buttons; the collar's cloth beside; the leggings below
    q=lt.copy();npo=nt.copy();h=np.zeros((K,K),np.float32);front=Pt[...,1]<jp('spine03')[1];zt=Pt[mt][:,2].max();zp=Pt[...,2];zf=Pt[mt&front&(abs(Pt[...,0])<.01)][:,2].max()
    pl=front&(abs(Pt[...,0])<.0165)&(zp>zf-.135);h+=nd.gaussian_filter(pl.astype(np.float32),1.);q*=1-.16*np.abs(nd.gaussian_filter(pl.astype(np.float32),1.4)-.5<.0)*0;ed=nd.gaussian_filter(np.abs(nd.sobel(pl.astype(np.float32),1))+np.abs(nd.sobel(pl.astype(np.float32),0)),.8);q*=1-np.clip(ed,0,1)*.16;q[pl&(abs(Pt[...,0]-.0)<.0012)]*=.72;dyp=one.copy();bt=np.zeros((K,K),np.float32)
    for k in range(3):bt=np.maximum(bt,(front&((Pt[...,0]**2+(zp-(zf-.022-.044*k))**2)<.0052**2)).astype(np.float32))
    bt=nd.gaussian_filter(bt,.6);q=G3(q)*(1-bt[...,None])+bt[...,None]*np.array([.88,.86,.80]);dyp-=bt;npo=blend(npo,nrm(h+bt*.8,1.6))
    dl,nl,al=suit('female_sportsuit01');Pl,ml=pos(ZF,'leggings');ll,nl=cloth(Pl,ml,nl,al,'leg',kf=.8,f=.35);tile6(0,1,q,dyp,npo,(G3(np.where(ml,ll,.78)),np.where(ml[...,None],nl,np.array([0,0,1.])),one,.8))
    # -- the button shirts
    d3,n3,a3=suit('male_casualsuit03');Ps,ms=pos(ZM,'shirt');l,n=cloth(Ps,ms,n3,a3,'sleeve',kf=1.);bt=nd.gaussian_filter((d3.min(2)>.55).astype(np.float32),.8);bt=np.clip(bt*1.5,0,1);Y,X=np.mgrid[0:K,0:K].astype(np.float32)
    def shirt(ix,iy,l3,dy,r=.72):l3=l3*(1-bt[...,None])+bt[...,None]*np.array([.86,.85,.81]);put(ix*K,iy*K,K,l3,n,one,dy*(1-bt),r)
    shirt(1,1,G3(l*(1-.05*(np.mod(X,9)<1.2))),one)
    pr=19.;a_=(np.mod(X,pr)<pr*.5).astype(np.float32);b_=(np.mod(Y,pr)<pr*.5).astype(np.float32);ck=nd.gaussian_filter((a_+b_)/2,.6);thin=np.maximum(np.mod(X,pr*4)<2,np.mod(Y,pr*4)<2);q=G3(l*(1.08-.0*ck));c=1-ck[...,None]*.0;white=G3(l)*np.array([1.05,1.04,1.0]);w=(1-ck)*.95;shirt(1,3,q*(.62+.4*(1-ck[...,None])),np.clip(ck*1.0+.12,0,1))
    lf=Image.new('RGBA',(K*2,K*2),(0,0,0,0));dr=ImageDraw.Draw(lf)
    for _ in range(620):         # leaves and flowers, a holiday shirt
        x,y=rgn.integers(0,K*2,2);a=rgn.uniform(0,6.28);ln=rgn.uniform(44,96);c=[(58,96,70),(38,72,62),(120,146,92),(204,120,92),(226,190,120)][rgn.choice(5,p=[.32,.28,.2,.12,.08])]
        if c[0]>150:
            for k in range(5):b=a+k*1.2566;px,py=x+15*np.cos(b),y+15*np.sin(b);dr.ellipse((px-13,py-13,px+13,py+13),fill=c+(255,))
            dr.ellipse((x-6,y-6,x+6,y+6),fill=(120,60,40,255));continue
        for k in range(-3,4):
            b=a+k*.28;l_=ln*(1-abs(k)*.12);px,py=x+l_*np.cos(b),y+l_*np.sin(b);nx,ny=-np.sin(b)*4.5,np.cos(b)*4.5;mx,my=(x*.45+px*.55),(y*.45+py*.55);dr.polygon([(x,y),(mx+nx,my+ny),(px,py),(mx-nx,my-ny)],fill=c+(255,))
    f=np.asarray(lf.resize((K,K),Image.LANCZOS)).astype(np.float32)/255;q=G3(l)*(1-f[...,3:])+f[...,:3]*f[...,3:]*(l/.84)[...,None];shirt(3,3,q,1-f[...,3],.8)
    # -- the sweatshirts
    d2,n2,a2=suit('male_casualsuit02');Pw,mw=pos(ZM,'sweat');l,n=cloth(Pw,mw,n2*np.array([.8,.8,1]),a2,'sleeve',kf=.8,f=1.35,sd=9);z=Pw[...,2];hb=z-Pw[mw&(abs(Pw[...,0])<.1)][:,2].min();cu=np.zeros((K,K),bool)
    rr=(hb<.05)&(abs(Pw[...,0])<.24);ph=np.arctan2(Pw[...,0],-Pw[...,1]);rb=np.sin(ph*92)*rr
    for g in 'LR':s,f_,r=limb(Pw,'lowerarm_'+g,'hand_'+g);c=(s>-.062)&(r<.09);cu|=c;rb=np.where(c,np.sin(f_*26),rb)
    zz=Pw[mw][:,2].max();nk=(z>zz-.018);rb=np.where(nk,np.sin(np.arctan2(Pw[...,0],Pw[...,1])*40),rb);n=blend(n,nrm(rb,.9));l=l*(1-.13*(rb<-.1));e=nd.gaussian_filter(np.abs(nd.sobel((rr|cu|nk).astype(np.float32),0))+np.abs(nd.sobel((rr|cu|nk).astype(np.float32),1)),.7);l*=1-np.clip(e*.12,0,.25)
    put(2*K,K,K,G3(l),n,one,one,.93);q=G3(l.copy());dy=one.copy();printon(q,dy,2,.56,.165,.17);put(2*K,3*K,K,q,n,one,dy,.93)
    # -- hers: the blouse and skirt; the fitted tee and denim shorts
    d,n,a=suit('female_elegantsuit01');Pb,mb=pos(ZF,'blouse');Pk,mk=pos(ZF,'skirt');lb,nb=cloth(Pb,mb,n,a,'sleeve',f=.8);lk,nk_=cloth(Pk,mk,n,a,'none',seam=.6);bt=np.clip(nd.gaussian_filter((d.min(2)>.55).astype(np.float32),.8)*1.5,0,1)*mb
    a_=np.arctan2(Pk[...,0],Pk[...,1]);zk=(Pk[mk][:,2].max()-Pk[...,2])/np.ptp(Pk[mk][:,2]);w_=np.sin(a_*18+.7*np.sin(a_*5))*sm(.05,.9,zk);lk*=1+.10*w_;nk_=blend(nk_,nrm(nd.gaussian_filter(w_,1.5)*2.2,1.2));l=np.where(mk,lk,lb);q=G3(l)*(1-bt[...,None])+bt[...,None]*.86;put(3*K,K,K,q,np.where(mk[...,None],nk_,nb),one,1-bt,.78)
    d,n,a=suit('female_casualsuit02');Pf,mf=pos(ZF,'fitted');Pd,md=pos(ZF,'dshorts');l,n1=cloth(Pf,mf,n,a,'tee',f=.8);ld,n2_=cloth(Pd,md,n,a,'none');g=d.mean(2);warm=nd.gaussian_filter((d[...,0]>d[...,2]+.03).astype(np.float32),1.);jd=np.clip(.22+.95*g,0,1)*(.6+.4*a);md2=nd.binary_dilation(md,iterations=8)&~mf
    q=np.where(md2[...,None],G3(jd),G3(l));dy=np.where(md2,np.clip(1-.4*sm(.55,.85,jd),0,1),1);put(0,2*K,K,q,np.where(md2[...,None],n2_,n1),one,dy,.85)
    # -- shoes
    k=512;s=im(W+'/tex/shoes.png',k);n=im(W+'/tex/shoes_n.png',k)*2-1;Y,X=np.mgrid[0:k,0:k]/k;up_=~((Y<.27)&(X>.22));sock=(Y>.84)&(X>.75);put(1024,2048,k,np.where((up_&~sock)[...,None],np.clip(G3(s.mean(2))*1.08,0,1),s),n,np.ones((k,k)),(up_&~sock)*.92,np.full((k,k),.6))
    d=im('clothes/shoes04/shoes04_diffuse.png',k);n=im('clothes/shoes04/shoes04_normal.png',k)*2-1;l=d.mean(2);so=(Y<.27);sk=(Y<.27)&(X>.83);hole=(d[...,0]>d[...,2]+.05);l2=np.clip(.22+l*2.6,0,.95);q=G3(l2);q[so]=(np.array([.13,.11,.10])*(.6+3*l[...,None]))[so];q[sk]=(np.array([.13,.14,.18])*(.7+.3*l[...,None]/max(l[sk].mean(),.01)))[sk];q[hole&~so]=(.06,.05,.045)
    put(1536,2048,k,q,n/np.linalg.norm(n,axis=2,keepdims=True),np.ones((k,k)),(~so&~hole).astype(np.float32),np.where(so,.8,.38))
    q=np.zeros((k,k,3),np.float32)+np.array([.30,.21,.14]);nz=noise(k,14,3)*.04+noise(k,3,4)*.03;q=q*(1+nz[...,None]*2);sd=(Y>.68)&(Y<.87);q[sd]=(np.array([.24,.17,.12])*(1+.12*np.sin(Y*k*.9)[...,None]))[sd];ins=(X<.23)&(Y<.46);q[ins]=(np.array([.50,.37,.25])*(1+nz[...,None]*2.5-.18*np.exp(-(((X-.12)/.05)**2+((Y-.13)/.06)**2))[...,None]-.15*np.exp(-(((X-.12)/.04)**2+((Y-.38)/.05)**2))[...,None]))[ins]
    stp=(Y>.87);q[stp]=(.72*(1+nz*1.5)*(1-.25*np.exp(-((np.abs(Y-.92)-.024)/.004)**2)))[stp][:,None];put(512,3584,k,q,nrm(nz*4,1),np.ones((k,k)),stp*1.+((~stp)&~ins&sd)*.35,np.full((k,k),.75))
    # -- the bags' canvas (panel seams, a zip), the caps' cloth, seams on six gores
    def canvas(sd):return .78*(1+noise(k,60,sd)*.05+noise(k,9,sd+1)*.04)
    l=canvas(80);h=np.zeros((k,k),np.float32);dy=np.ones((k,k),np.float32)
    for y0 in(.20,.46):b=np.exp(-((Y-y0)/.004)**2)*(X<.5);h-=b;l*=1-b*.35
    zp=(np.abs(Y-.155)<.010)&(X<.5);l[zp]=.10+.10*(np.mod(X[zp]*k,4)<2);dy[zp]=0;put(1024,2560,k,G3(l),nrm(nd.gaussian_filter(h,1),2),np.ones((k,k)),dy,np.full((k,k),.86))
    l=canvas(90);h=np.zeros((k,k),np.float32);cr=(X<.5)&(Y>.52)
    g_=np.abs(np.mod((X-.02)/.46*6,1)-.5);b=np.exp(-((g_-.5)/.02)**2)*cr;h-=b;l*=1-b*.28;b2=np.exp(-((g_-.44)/.012)**2)*cr;l*=1-b2*.10;br=(X>.52)&(Y>.62);b=(np.mod(Y*k,13)<1.5)*br;l*=1-b*.12;h-=b*.5;put(1536,2560,k,G3(l),nrm(nd.gaussian_filter(h,.8),2),np.ones((k,k)),np.ones((k,k)),np.full((k,k),.85))
    # -- hair: the strands' light, dyed; the colour carried past their edges
    HX={'short01':(2048,2048),'short02':(2560,2048),'afro01':(2048,2560),'long01':(2560,2560),'bob01':(3072,2048),'bob02':(3584,2048),'braid01':(3072,2560),'ponytail01':(3584,2560),'short04':(0,3072),'short03':(512,3072)}
    for h,(x,y) in HX.items():
        a=im(glob.glob(D+'hair/'+h+'/*diffuse.png')[0],1024,'RGBA');al=a[...,3];g=a[...,:3].mean(2);g=np.where(al>.35,g,np.nan);i=nd.distance_transform_edt(np.isnan(g),return_distances=False,return_indices=True);g=g[i[0],i[1]];lo_,hi_=np.percentile(g[al>.5],[2,97]);g=np.clip((g-lo_)/(hi_-lo_),0,1.15);g=.30+.62*g**.85
        g=np.asarray(Image.fromarray(g).resize((k,k),Image.LANCZOS));al=np.asarray(Image.fromarray(al).resize((k,k),Image.BOX));hh=nd.gaussian_filter(g,.7);put(x,y,k,G3(g),nrm(hh,1.6),np.clip(al*1.25,0,1),np.ones((k,k)),np.full((k,k),.55))
    q=(slice(3072,3072+48),slice(512,512+48));CD[q]=1;CM[q+(1,)]=1;CR[q]=.35;q=(slice(3072,3072+64),slice(512+64,512+130));CD[q]=(.035,.04,.045);CM[q+(1,)]=0;CR[q]=.08
    m=Image.new('L',(k*2,k*2));l=Image.new('L',(k*2,k*2),128);dm,dl=ImageDraw.Draw(m),ImageDraw.Draw(l)
    for _ in range(15000):
        x,y=rgn.integers(-20,k*2+20,2);a=rgn.normal(1.57,.45);r=rgn.uniform(14,42);c=(x,y,x+r*np.cos(a),y+r*np.sin(a));dm.line(c,fill=255,width=2);dl.line(c,fill=int(rgn.uniform(60,225)),width=2)
    al=np.asarray(m.resize((k,k),Image.BOX)).astype(np.float32)/255;g=np.asarray(l.resize((k,k),Image.BOX)).astype(np.float32)/255;put(0,3584,k,G3(.35+.5*g),nrm(g,1.),np.clip(al*1.0-.12,0,1),np.ones((k,k)),np.full((k,k),.7))
    # -- eyes (the iris takes the dye) and lashes
    e=im('eyes/materials/brown_eye.png',256);ir=nd.gaussian_filter(((sm(.10,.25,e.max(2)-e.min(2))*(e.max(2)<.62))>.4).astype(np.float32),.8);g=e.mean(2);q=G3(np.clip(g*2.6,0,1))*ir[...,None]+(1-ir[...,None])*np.where((g>.55)[...,None],np.clip(g[...,None]*np.array([.93,.905,.88]),0,1),g[...,None]);put(1024//1*0+512,3584-0,0) if 0 else None
    put(2*256,14*256,256,q,np.dstack([g*0,g*0,g*0+1]),np.ones((256,256)),ir,np.full((256,256),.12));b=im(W+'/tex/lash.png',256,'RGBA');put(3*256,14*256,256,np.full((256,256,3),.03),np.dstack([g*0,g*0,g*0+1]),b[...,3],np.zeros((256,256)),np.full((256,256),.7))
    out(CD,'cloth_d.png');out(CN*.5+.5,'cloth_n.png');out(CM,'cloth_m.png');out(CR,'cloth_r.png');print('cloth done')
if 'skin' in do:
    s=2048
    for SX in 'MF':
        Z,lm=(ZM,ZF)[SX=='F'],LM[SX];F=Z['bodyfull.F'];U=Z['bodyfull.U'];b0=Z['bodyfull.P'];V=np.concatenate([b0,Z['ao'][:,None],Z['beardf'][:,None] if SX=='M' else 0*Z['ao'][:,None],Z['scalp'][:,None],Z['lipv'][:,None],Z['earv'][:,None]],1)
        P=up(fill(raster(1024,U,V[F])),s);x,y,z,ao,bd,sc,li,ea=[P[...,k] for k in range(8)];lip,EL,ER,nose=(np.array(lm[k]) for k in('lip','EL','ER','nose'));ec=(EL+ER)/2;R=np.random.default_rng(3);head=sm(lip[2]-.075,lip[2]-.055,z)
        def ell(c,r):return np.exp(-(((x-c[0])/r[0])**2+((y-c[1])/r[1])**2+((z-c[2])/r[2])**2))
        cheek=sum(ell((e[0]*1.35,ec[1],nose[2]-.002),(.026,.06,.02)) for e in(EL,ER));tip=ell((0,nose[1],nose[2]),(.018,.022,.016));ear=sm(.25,.8,ea)*head;blood=np.clip(cheek*.5+tip*.45+ear*.25,0,1)*.5+noise(s,130,1)*.024+noise(s,35,2)*.018+noise(s,12,5)*.010;mel=noise(s,170,3)*.024+noise(s,22,4)*.014
        sp=np.zeros((s,s),np.float32)
        for cnt,r0,r1,v in((500,.8,1.4,.09),(50,1.2,2.4,.28),(9,3,4.5,.6)):
            for px,py in R.integers(12,s-12,(cnt,2)):
                r=R.uniform(r0,r1);q=int(r*2)+1;Xk,Yk=np.meshgrid(np.arange(-q,q+1),np.arange(-q,q+1));sl=(slice(py-q,py+q+1),slice(px-q,px+q+1));np.maximum(sp[sl],v*np.exp(-(Xk*Xk+Yk*Yk)/r/r*1.2),out=sp[sl])
        under=sum(ell((e[0]*.95,e[1]-.012,e[2]-.017),(.017,.03,.0075)) for e in(EL,ER));sock=sum(ell((e[0],e[1]-.02,e[2]+.012),(.022,.03,.008)) for e in(EL,ER));lipm=np.clip(sm(.35,.75,nd.gaussian_filter(li,2)),0,1)*np.exp(-((x/.032)**2+((z-lip[2])/.0145)**2)**3)
        cav=sm(0,1,ao)**1.0;cav=1-(1-ao)*head*.75;cav=np.clip(cav,.25,1)
        def dots(n,r):h=np.zeros((s,s),np.float32);ix=R.integers(0,s,(n,2));h[ix[:,0],ix[:,1]]=R.uniform(.35,1,n);return nd.gaussian_filter(h,r)*r*r*6.28
        por=dots(150000,.9)*.6+dots(50000,1.4)*np.clip(cheek+tip+.4,0,1.4)*head;nz=R.normal(size=(s,s)).astype(np.float32);cre=-np.abs(nd.gaussian_filter(nz,(.8,2.2))*2+nd.gaussian_filter(nz[::-1].T,(2.2,.8))*2)*.4
        sexn='male' if SX=='M' else 'female';src={'l':'young_lightskinned_%s_diffuse.png','d':'young_darkskinned_%s_diffuse.png','o':'old_lightskinned_%s_diffuse.png'};H=None
        for t,f in src.items():
            fn=[q for q in glob.glob(D+'skins/textures/*') if os.path.basename(q)==f%sexn] or [q for q in glob.glob(D+'skins/textures/*') if os.path.basename(q).startswith((f%sexn)[:12]) and ('_male' in q)==(SX=='M')];a=im(sorted(fn)[0],s);lum=a.mean(2);g=lum[...,None]
            if t!='d':c=g+(a-g)*.92;c=c*np.array([.95,.91,.88])
            else:c=g+(a-g)*.9
            kb=1. if t!='d' else .45;c=c*np.exp(-blood[...,None]*np.array([.05,.34,.29])*kb)*np.exp(-mel[...,None]*np.array([.7,1,1.35]));c*=1-under[...,None]*np.array([.12,.14,.10]);c*=1-sock[...,None]*.10
            c*=np.exp(-sp[...,None]*np.array([.75,1.25,1.6])*kb);c*=1-np.clip(por*.09,0,.2)[...,None];lc=np.array([.80,.47,.44] if SX=='F' else [.80,.55,.50])*(1 if t!='d' else .62);g2=c.mean(2,keepdims=True);c=c*(1-lipm[...,None]*.62)+lipm[...,None]*.62*lc*(g2/np.maximum(nd.gaussian_filter(g2,(9,9,0)),.05))*.92
            c*=(cav[...,None]**np.array([.86,.98,1.02]));c=np.clip(c,0,1);out(c,'skin_%s%s_d.png'%(SX,t))
            hp=lum-nd.gaussian_filter(lum,5)
            if t=='l':h=-por*.5+cre*.45*(1-lipm)+hp*2.4+lipm*nd.gaussian_filter1d(nd.gaussian_filter1d(nz,5,axis=1),1.,axis=0)*2.0;n=nrm(h,.75);out(n*.5+.5,'skin_%s_n.png'%SX)
        ro=.52+noise(s,20,12)*.03-tip*.13-lipm*.18+por*.08-cheek*.03;out(np.clip(ro,.26,.9),'skin_%s_r.png'%SX)
        # brows: the cards' picture projected from the front onto the skin
        q=im('eyebrows/%s/%s.png'%(('eyebrow012',)*2 if SX=='M' else ('eyebrow006',)*2),1024,'RGBA');brow=np.zeros((s,s),np.float32);bw=.021 if SX=='M' else .020
        yy,xx=np.where((ec[2]+.004<z)&(z<ec[2]+.040)&(abs(x)<.062)&(y<ec[1]+.045));a=im(W+'/tex/brow.png' if SX=='M' else W+'/tex/brow.png',1024,'RGBA')[...,3]
        st=Image.new('L',(1600,600));dr=ImageDraw.Draw(st);rr=np.random.default_rng(8)        # drawn: hairs along an arched line, 32 px a millimetre/2
        th=1. if SX=='M' else .62
        for _ in range(900 if SX=='M' else 620):
            t_=rr.uniform(0,1)**.9;cx=.012+.043*t_;arch=(.0190+.0058*np.sin(min(t_/.68,1)*1.57)-.0085*max(0,t_-.62)**1.15*2.2);w_=(.0044*(1-t_**2.2*.85))*th*(.55+.45*min(1,t_*5));dz=rr.uniform(-1,1)*w_;an=(1.25-1.35*t_)*(1 if dz<0 else .8)+rr.normal(0,.12)-(.7*t_ if dz>0 else 0);ln=rr.uniform(.0035,.0065)*(1-.35*t_)
            X0=(cx+0)*1600/.07;Y0=600-(arch+dz-.008)*600/.03;dr.line((X0,Y0,X0+ln*np.cos(an)*1600/.07,Y0-ln*np.sin(an)*600/.03*.55),fill=int(rr.uniform(150,255)),width=5)
        st=np.asarray(st.filter(ImageFilter.GaussianBlur(1.6))).astype(np.float32)/255;X_=np.clip(abs(x[yy,xx])*1600/.07,0,1599).astype(int);Y_=np.clip(600-(z[yy,xx]-ec[2]-.008)*600/.03,0,599).astype(int);brow[yy,xx]=st[Y_,X_];bb=nd.gaussian_filter(brow,.5);bb=np.clip(bb+nd.gaussian_filter(brow,5)*.35,0,1)
        n1=nd.gaussian_filter1d(nz,7,axis=1)*2.4;scm=sm(.24,.86,nd.gaussian_filter(sc,15)+n1*.20*sm(.03,.4,nd.gaussian_filter(sc,16)));hairs=np.clip(.72+n1*.3,0,1);stb=np.clip(dots(420000,.75)*1.5,0,1);out(np.dstack([bd*(1-sm(.04,.35,nd.gaussian_filter(ea,3)))*(.45+.55*stb),scm*(1-sm(.04,.35,nd.gaussian_filter(ea,3)))*hairs,bb]),'skin_%s_m.png'%SX);print('skin',SX)
if 'detail' in do:               # eight fabrics, 512 px each: R,G the weave's normal, B its light about its mean
    q=np.zeros((1024,2048,3),np.float32)+.5;N=512
    for i,(f,rep,ns) in enumerate((('cotton_jersey',1,1.),('denim_fabric',1,1.),('stretch_poplin',1,1.),('waffle_pique_cotton',1,1.),('jogging_melange',1,1.),('fabric_leather_01',1,.8),('skin',1,1.),('rough_linen',1,1.))):
        if f=='skin':
            R=np.random.default_rng(2);h=np.zeros((N,N),np.float32)
            for cnt,r in((2600,2.6),(5200,1.5)):
                g=np.zeros((N,N),np.float32);ix=R.integers(0,N,(cnt,2));g[ix[:,0],ix[:,1]]=R.uniform(.4,1,cnt);h-=nd.gaussian_filter(g,r,mode='wrap')*r*r*6.28*.5
            nz=R.normal(size=(N,N));h-=.5*np.abs(nd.gaussian_filter(nz,(2,5),mode='wrap')*6)+.5*np.abs(nd.gaussian_filter(nz.T,(5,2),mode='wrap')*6);gy=np.roll(h,-1,0)-np.roll(h,1,0);gx=np.roll(h,-1,1)-np.roll(h,1,1);n=np.dstack([-gx*.55,gy*.55]);l=.5+.16*(h-h.mean())
        else:                    # the middle half of the photo's metre, wrapped edge to edge by a blend
            d=im(W+'/fab/'+f+'_d.jpg');n=im(W+'/fab/'+f+'_n.jpg')*2-1;c=slice(0,512+96) if d.shape[0]>=608 else slice(0,512);d=d[c,c].mean(2);n=n[c,c,:2]
            def wrap(a):
                m=a.shape[0]-N
                if m<=0:return a
                w=np.linspace(0,1,m).reshape((m,)+(1,)*(a.ndim-1));o=a[:N].copy();o[:m]=a[:m]*w+a[N:N+m]*(1-w);o=np.swapaxes(o,0,1);o2=o[:N].copy();o2[:m]=o[:m]*w+o[N:N+m]*(1-w);return np.swapaxes(o2,0,1)
            d=wrap(d);n=wrap(n);d=d/nd.gaussian_filter(d,60,mode='wrap');sd=d.std();l=.5+(d-1)*.5*min(1,.16/max(sd,.02));n=n-n.mean((0,1))
        r=(slice((i//4)*N,(i//4+1)*N),slice((i%4)*N,(i%4+1)*N));q[r]=np.dstack([n[...,0]*.5+.5,n[...,1]*.5+.5,l]);print(f,round(float(np.abs(n).mean()),3),round(float(l.std()),3))
    out(q,'detail.png')
