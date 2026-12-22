# the person's textures: marks painted out, colour 2048 (1024 on a phone), folds 1024 (512), a mask of what may be dyed (r top, g bottom, b shoes)
# Usage: python tex.py NAME ...   -> city/assets/tex/s_<name>_{d,n,m}[_s].jpg, SCAN_WORK/tex/<name>.json (each garment's own colour)
import sys,cv2
from lib import *
from people import P as PP
OUT=HERE+'/../../city/assets/tex/'
def raster(uv,I,A,S):
    """A (per vertex) over the texture; -> image, covered"""
    im=np.zeros((S,S,A.shape[1]),np.float32);ok=np.zeros((S,S),bool);p=uv*S-.5
    for t in I:
        q=p[t];lo=np.floor(q.min(0)).astype(int)-1;hi=np.ceil(q.max(0)).astype(int)+2;lo=np.maximum(lo,0);hi=np.minimum(hi,S)
        if (hi<=lo).any() or (hi-lo).max()>S//2:continue
        y,x=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]];d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if abs(d)<1e-9:continue
        a=((q[1,1]-q[2,1])*(x-q[2,0])+(q[2,0]-q[1,0])*(y-q[2,1]))/d;b=((q[2,1]-q[0,1])*(x-q[2,0])+(q[0,0]-q[2,0])*(y-q[2,1]))/d;c=1-a-b;e=-.7/max(1,np.sqrt(abs(d)));m=(a>=e)&(b>=e)&(c>=e)
        im[y[m],x[m]]=a[m][:,None]*A[t[0]]+b[m][:,None]*A[t[1]]+c[m][:,None]*A[t[2]];ok[y[m],x[m]]=1
    return im,ok
lab=lambda im:cv2.cvtColor(im.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
ss=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
lin=lambda c:np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
def main(n):
    c=PP[n];Z=np.load(W+f'/rig/{n}.npz');N=list(Z['names']);V=Z['v'];H=V[:,1].max();w=Z['w'];I=Z['i'];uv=Z['uv']%1.0001;grp=lambda *k:w[:,[N.index(b) for b in N if b.startswith(k)]].sum(1);C=dict(zip(N,Z['P']))
    im=cv2.imread(str(Z['tex']));im=cv2.resize(im,(2048,2048),interpolation=cv2.INTER_AREA) if im.shape[0]!=2048 else im
    nrm=Z['n'];A=np.c_[V/H,grp('head','neck'),grp('upperarm','lowerarm','clavicle'),grp('hand','thumb','index','middle','ring','pinky'),grp('spine','pelvis'),grp('thigh','calf'),grp('foot','toes'),nrm,V[:,1]/H];S=1024;R,ok=raster(uv,I,A,S);x,y,z,hd,ar,ha,tr,lg,ft,nx,ny,nz=[R[...,k] for k in range(12)]
    big=lambda m:cv2.resize(m.astype(np.float32),(2048,2048),interpolation=cv2.INTER_LINEAR)
    fix=c.get('fix',[]);F=im.astype(np.float32)
    if 'bright' in fix:l=lin(F/255)*.36;g=l.mean(2,keepdims=True);l=g+(l-g)*.72;F=np.where(l<.0031,l*12.92,1.055*np.maximum(l,0)**(1/2.4)-.055)*255;F=np.clip(F*[1.05,1,1],0,255)
    if 'lift' in fix:F=255*(F/255)**.78
    def paint(reg,t,rad,seed=None):
        """in the region, what is not the cloth's colour is filled from round it"""
        L=lab(F);rg=big(reg)>.5;med=np.median(L[rg],0) if seed is None else seed;d=np.linalg.norm((L-med)*[.8,1,1],axis=2);rk=rg;rg=cv2.dilate(rg.astype(np.uint8),np.ones((9,9),np.uint8)).astype(bool);m=(rg&(d>t)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((2,2),np.uint8));m=cv2.dilate(m,np.ones((rad,rad),np.uint8))*rg
        g=cv2.GaussianBlur;k=((rk&(m==0))*1.).astype(np.float32);f=g(F.astype(np.float32)*k[...,None],(0,0),28)/(g(k,(0,0),28)[...,None]+1e-4)     # (the cloth's colour from round it)
        no=np.random.default_rng(1).normal(0,1,(2048,2048));no=cv2.GaussianBlur(no,(0,0),1)*3*2;k=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.5)[...,None];k=np.maximum(k,m[...,None]);print('  ',n,'painted',int(m.sum()));return F*(1-k)+np.clip(f+no[...,None],0,255)*k
    def patch(x0,y0,f,at,*polys):
        """polygons (in the texture, x0+f*x) filled with the colour at a point"""
        nonlocal F;px,py=int(x0+f*at[0]),int(y0+f*at[1]);c0=np.median(F[py-5:py+6,px-5:px+6].reshape(-1,3),0);m=np.zeros((2048,2048),np.uint8)
        for q in polys:q=[(q[0],q[1]),(q[2],q[1]),(q[2],q[3]),(q[0],q[3])] if len(q)==4 and not hasattr(q[0],'__len__') else q;cv2.fillPoly(m,[np.round(np.array(q)*f+[x0,y0]).astype(np.int32)],1)
        k=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5),np.uint8)).astype(np.float32),(0,0),1.6)[...,None];F=F*(1-k)+(c0+np.random.default_rng(2).normal(0,3,(2048,2048,1)))*k
    if 'print' in fix:F=paint(ok&(tr+ar>.6)&(y>.47)&(y<.80)&(np.abs(x)<.14)&(hd<.2),8,15)
    if 'hoodie' in fix:F=paint(ok&(tr+ar>.6)&(z>.0)&(y>.53)&(y<.80)&(np.abs(x)<.13)&(nz>.1)&(hd<.2),13,11);F=paint(ok&(ar>.5)&(y<.62)&(y>.47),15,7)
    if 'cap' in fix:
        f=560/480;patch(1650,900,f,(100,150),(33,196,70,242),(253,203,314,244),(138,268,204,342));f=650/480
        patch(1340,1750,f,(70,100),(106,48,140,122));patch(1340,1750,f,(372,150),(393,53,430,104));patch(1340,1750,f,(200,180),(233,156,302,194))
        f=560/480;patch(1480,0,f,(200,250),[(66,52),(88,52),(92,130),(92,200),(107,212),(94,254),(66,254),(48,238),(48,180),(62,120)]);patch(1480,0,f,(200,250),[(264,86),(290,96),(282,180),(276,254),(245,268),(218,228),(224,206),(258,202)]);patch(1480,0,f,(290,70),(253,42,276,88))
        patch(1480,500,f,(200,320),[(258,20),(280,20),(284,110),(294,150),(289,204),(262,213),(236,198),(236,168),(258,162),(264,110)]);patch(1480,500,f,(200,320),[(68,84),(92,90),(90,178),(108,202),(130,216),(124,248),(95,264),(66,236),(66,120)]);patch(1480,500,f,(110,150),(94,28,122,90))
    if 'shorts' in fix:F=paint(ok&(lg+tr>.7)&(y<.44)&(y>.33),16,7)
    if 'shoes' in fix and n!='clean':
        L=lab(F);u=big(ok&(ft>.45)&(y<.08))>.5
        if n=='nathan':m=cv2.dilate(u.astype(np.uint8),np.ones((9,9),np.uint8)).astype(bool)&(L[...,0]>44)&(np.hypot(L[...,1],L[...,2]+2)<9);c0=np.array([44,46,48.])
        else:m=u&(big(np.where(ok,y,0))>.021)&(big(np.where(ok,y,0))<.05)&(L[...,0]>38)&(L[...,1]<42)&(np.linalg.norm((L-lab(np.full((1,1,3),[60,75,110.]))[0,0])*[.5,1,1],axis=2)>16);c0=np.median(F[u&(L[...,1]>55)],0)
        k=cv2.GaussianBlur(cv2.dilate(m.astype(np.uint8),np.ones((9,9),np.uint8)).astype(np.float32),(0,0),1.5)[...,None];F=F*(1-k)+c0*k
        if n=='afman':f=505/480;patch(1271,499,f,(240,240),(213,40,265,78),(158,92,188,133));f=484/480;patch(474,1245,f,(240,240),(78,224,113,278),(152,177,196,216),[(118,0),(168,0),(163,42),(138,42)])
    if 'slipon' in fix:     # (scanned in socks: a canvas shoe with a white sole painted on them)
        s=big(np.where(ok,y,1));u=big(ft)>.4;g=F.mean(2,keepdims=True)/max(1,F[u].mean());shoe=np.array([92,80,72.])*np.clip(g,.6,1.3);sole=np.array([222,226,228.])*np.clip(g,.85,1.08);k=(ss(-s,-.050,-.047)*u)[...,None];F=F*(1-k)+shoe*k;k=(ss(-s,-.0165,-.0145)*u)[...,None];F=F*(1-k)+sole*k;k=((np.abs(s-.0175)<.0012)*u)[...,None]*.5;F=F*(1-k)+40*k
        sk=(u&(s>.05)|(big(lg)>.5)&(s<.11)&(s>.05));k=(sk&(F.mean(2)<95)).astype(np.float32)
    F=np.clip(F,0,255);T=cv2.resize(F.astype(np.float32),(S,S),interpolation=cv2.INTER_AREA);L=lab(T);D=lambda m:np.linalg.norm((L-m)*[.45,1,1],axis=2)
    face=ok&(hd>.9)&(y>.87)&(y<.93)&(nz>.5)&(np.abs(x)<.03);skin=np.median(L[face],0);wa=c['waist'];core=[ok&(tr>.9)&(y>wa+.05)&(y<wa+.2)&(nz<.2 if c.get('suit') else True),ok&(lg>.8)&(y<wa-.05)&(y>wa-.14),ok&(ft>.8)&(y<.045)&(y>.02)];reg=[(tr+ar+ha*.99>.5)&(hd<.5)|(lg>.3)&(y>wa),(lg+tr>.5)&(ft<.55),(ft>.45)&(y<.075)];M=np.zeros((S,S,3),np.float32);col=[]
    yb=[ss(y,wa-.008,wa+.008),1-ss(y,wa-.008,wa+.008),np.ones_like(y)]
    if c.get('dress'):reg[0]=reg[0]|(lg>.2)&(y>wa);core[0]=ok&(hd+ar+ha<.2)&(y>.50)&(y<.64)
    md=[]
    for k in range(3):q=core[k]&(D(skin)>14);md.append(np.median(L[q if q.sum()>200 else core[k]],0))
    if np.linalg.norm((md[0]-md[1])*[.6,1,1])>13 and not c.get('dress'):      # (where the top ends: by the cloth's own colour near the waist)
        nr=cv2.GaussianBlur((D(md[0])<D(md[1])).astype(np.float32)*ok,(0,0),2.5)/(cv2.GaussianBlur(ok.astype(np.float32),(0,0),2.5)+1e-4);up=ss(nr,.4,.6);e=ss(np.abs(y-wa),.10,.13);yb[0]=yb[0]*e+up*(1-e);yb[1]=yb[1]*e+(1-up)*(1-e);z0=(np.abs(y-wa)<.115)&(ha<.5)&(tr+lg>.5);reg[0]=reg[0]|z0;reg[1]=reg[1]|z0
    for k in range(3):
        m=md[k];t=c['tol'][k];d=D(m);a=1-ss(d,t*.8,t*1.15);b=ss(D(skin)-d,-4,6);v=(reg[k]*ok*a*b*yb[k]).astype(np.float32)
        g=reg[k]&ok&(b>.3);v=np.where(g,np.maximum(v,cv2.morphologyEx(v,cv2.MORPH_CLOSE,np.ones((7,7)))),v);v=np.where(ok,v,cv2.dilate(v,np.ones((7,7))));M[...,2-k]=v
        q=v>.6;px=T[q&ok];col.append([round(float(v),4) for v in np.maximum(.006,lin(np.median(px,0)[::-1]/255))] if len(px) else [.2,.2,.2])
    print(n,'dyed share',[round(float((M[...,2-j]>.5).sum()/ok.sum()),2) for j in range(3)],'own colours',col)
    fill=lambda im,mk:cv2.inpaint(im,(~mk).astype(np.uint8),3,cv2.INPAINT_TELEA) if 0 else im
    M=cv2.GaussianBlur(M,(0,0),.7);os.makedirs(W+'/tex',exist_ok=True)
    wr=lambda f,a,s,q:cv2.imwrite(OUT+f's_{n}_{f}.jpg',cv2.resize(a.clip(0,255).astype(np.uint8),(s,s),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,q])
    wr('d',F,2048,86);wr('d_s',F,1024,82);wr('m',M*255,512,85);nr=str(Z['nor'])
    if nr:a=cv2.imread(nr);wr('n',a.astype(np.float32),1024,85)
    cv2.imwrite(W+f'/tex/s_{n}_d.jpg',cv2.resize(F.astype(np.uint8),(1024,1024),interpolation=cv2.INTER_AREA));cv2.imwrite(W+f'/tex/{n}_m.jpg',M*255);json.dump(col,open(W+f'/tex/{n}.json','w'));print('  KB',[os.path.getsize(OUT+f's_{n}_{f}.jpg')//1024 for f in ('d','d_s','m')+(('n',) if nr else ())])
for a in sys.argv[1:]:main(a)
