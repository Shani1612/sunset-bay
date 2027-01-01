# the skin as pictures, 2048 square, per sex (numpy, scipy, Pillow). No photographs: painted by where a texel lies on the body.
#   skin_S_c : red = how light the spot is (.5 = the person's own), green = blood, blue = melanin (freckles, moles, darker creases)
#   skin_S_m : red = stubble, green = scalp under hair, blue = eyebrows ; alpha = lips
#   skin_S_n : normal (red, green) and roughness (blue) ; skin_S_o : the same for an old person (wrinkles)
# a person's colour = exp(-(melanin*EM + blood*EH))*BASE : see tone()
# run: PW=work python skin.py [M|F]
import os,sys,json,numpy as np
from scipy.ndimage import gaussian_filter as G,map_coordinates
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
W=os.environ['PW']+'/';N=2048
BASE=np.array([.80,.64,.54]);EM=np.array([1.50,2.10,2.75]);EH=np.array([.10,.52,.42])
def tone(c,mel,blood=.50):    # c: the colour picture 0..1 ; mel 0 (palest) .. 1 (darkest): linear light
    m=np.clip(mel*(.55+.9*c[...,2:3])+ (c[...,2:3]-.5)*.10,0,1.3);h=np.clip(blood*(c[...,1:2]*2),0,3)*(1-.45*mel);return BASE*np.exp(-(m*EM+h*EH))*(.5+c[...,0:1])
def main(s):
    B=np.load(W+'base.npz');A=np.load(W+'atlas.npz');J={k:np.array(v) for k,v in json.load(open(W+'joints.json'))[s].items()};V=B['V'+s].astype(float);F=B['faces'];fs=B['fs'];tri,bw,TL,VI=A['tri'],A['bw'],A['tl'],A['corner'];g=np.random.default_rng(7 if s=='M' else 8)
    ok=tri>=0;T=TL[tri[ok]];P=np.zeros((N,N,3));P[ok]=(V[VI[T[:,:3]]]*bw[ok][...,None]).sum(1);R=np.zeros((N,N),np.int16);R[ok]=fs[T[:,3]];X,Y,Z=P[...,0],P[...,1],P[...,2];X=np.abs(X)
    bk=np.load(W+f'bake_{s}.npz');n0=bk['n'].astype(np.float32)/65535*2-1;ao=bk['ao'].astype(np.float32)/65535
    head=np.zeros((N,N),bool);head[:1040,:1040]=True;head&=ok&np.isin(R,(1,2,3,4,5,17,22));H=J['top'][2]-J['chin'][2];chin=J['chin'];eye=J['eye_L'];S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    bl=lambda p,r,f=(1,1,1):np.exp(-(((X-p[0])/f[0])**2+((Y-p[1])/f[1])**2+((Z-p[2])/f[2])**2)/r**2)*ok
    def noise(cell,seed,oct=1):    # smooth noise in space: no seams between the pieces
        q=P/cell;r=np.random.default_rng(seed);o=0;k=1
        for _ in range(oct):
            t=r.random((32,32,32)).astype(np.float32);i=q*k;o=o+map_coordinates(t,[i[...,a].ravel()%32 for a in range(3)],order=1,mode='grid-wrap').reshape(N,N)/k;k*=2
        return (o-o[ok].mean())/o[ok].std()
    def cells(size,seed):     # round hollows, one a cell: pores. distance to the nearest of scattered points
        d=P[ok];r=np.random.default_rng(seed);q=np.floor(d/size).astype(np.int64);best=np.full(len(d),9.,np.float32)
        for a in range(-1,2):
            for b in range(-1,2):
                for c in range(-1,2):
                    k=q+[a,b,c];h=(k[:,0]*73856093)^(k[:,1]*19349663)^(k[:,2]*83492791);o=np.stack([((h*m)%1009)/1009 for m in(31,57,91)],1);best=np.minimum(best,np.linalg.norm((k+o)*size-d,axis=1)/size)
        o=np.ones((N,N),np.float32);o[ok]=best;return o
    nose=V[np.unique(F[fs==17])];nose=nose[(np.abs(nose[:,0])<.02)];seam=V[np.intersect1d(np.unique(F[fs==7]),np.unique(F[fs==17]))];seam=seam[seam[:,0]>-.001];sz=seam[np.abs(seam[:,0])<.006][:,2].mean();xm=seam[:,0].max();nose=nose[nose[:,2]>sz+.018];tip=nose[nose[:,1].argmin()]
    o=np.argsort(seam[:,0]);lz=np.interp(X,seam[o,0],seam[o,2]);ly=np.interp(X,seam[o,0],seam[o,1])
    # lips: their red by height over and under the line between them, with the dip in the middle of the upper one
    t=np.clip(X/xm,0,1.2);hu=.0083*np.clip(1-t**2.1,0,1)**.75*(1-.24*np.exp(-(t/.13)**2));hl=.0102*np.clip(1-t**2.4,0,1)**.8;dz=np.hypot(Z-lz,(Y-ly)*.35)*np.sign(Z-lz);front=(Y<seam[:,1].max()+.004)
    lip=np.where(dz>0,1-S(hu*.88,hu*1.1+.0004,dz),1-S(hl*.85,hl*1.12+.0004,-dz))*(t<1.02)*front*head;lip[np.isin(R,(7,8))&ok]=1
    nail=np.isin(R,(67,71,75,79,83)+(87,91,95,99,103))&ok      # (the last bone of each finger: the nail is its back)
    low=noise(.030,1,3);mid=noise(.007,2,2);fine=noise(.0022,3,2)
    L=.5+.014*low+.012*mid+.008*fine-.10*(1-np.clip(ao*1.25,0,1));bd=.44+.030*low+.035*mid;me=.5+.020*low+.030*noise(.012,4,2)
    ck=np.array([eye[0]*1.18,eye[1]+.006,eye[2]-.036]);bd+=.17*bl(ck,.021)+.26*bl(tip+[.006,.008,.002],.014)+.10*bl(tip+[.014,.02,-.002],.010)+.07*bl([0,chin[1]-.01,chin[2]+.016],.018)+.05*bl([eye[0],eye[1],eye[2]+.055],.03)
    ear=np.isin(R,(4,5))&ok;bd+=.24*ear;L-=.03*ear
    lid=np.exp(-(np.linalg.norm(np.stack([X,Y,Z],-1)-eye,axis=-1)/.0185)**4)*ok;bd+=.16*lid;me+=.05*lid;under=bl([eye[0]-.006,eye[1]-.008,eye[2]-.016],.0105,(1.5,2,.8));bd+=.08*under;me+=.16*under;L-=.030*under
    rv=B['ringL'].astype(float);rv[rv<0]=9;rv[np.unique(F[fs==2])]=np.minimum(rv[np.unique(F[fs==2])],0);rg=np.full((N,N),9.);rg[ok]=(rv[VI[T[:,:3]]]*bw[ok]).sum(1);wl=1-S(.35,1.15,rg);bd+=.34*wl;L-=.10*wl;ll=np.exp(-((rg-1.3)/.55)**2)*S(-.002,.002,Z-eye[2]);L-=.11*ll;me+=.14*ll;uq=(1-S(2.5,5,rg))*S(-.001,.003,Z-eye[2]);me+=.16*uq;L-=.05*uq;bd+=.05*uq      # (the wet edge of the lids, and the lashes' dark roots)
    for k in('lowerarm_L','calf_L'):r_=.05 if k[0]=='l' else .07;bd+=.13*bl(J[k]+[0,.03 if k[0]=='l' else -.045,0],r_*.8);me+=.07*bl(J[k]+[0,.03 if k[0]=='l' else -.045,0],r_)
    for f in('index','middle','ring','pinky','thumb'):
        for i,r_ in((1,.011),(2,.009),(3,.007)):q=J[f'{f}0{i}_L'];bd+=.16*bl(q,r_);me+=.10*bl(q,r_*.8)
        bd+=.13*bl(J[f'{f}_tip_L'],.012)
    bd+=.20*bl(J['toes_L'],.05)+.10*bl(J['foot_L']+[0,.05,-.05],.04)
    frk=cells(.0048,11);face=np.clip(bl([eye[0]*.8,eye[1],eye[2]-.02],.05)+bl([.15,.03,J['upperarm_L'][2]],.12),0,1);keep=noise(.011,12)>.35;me+=.34*(1-S(.06,.15,frk))*face*keep*.55;me+=.9*(1-S(.035,.05,cells(.055,13)))      # (freckles, a few moles)
    L=np.where(lip>0,L*(1-lip*.15)+lip*.0,L);bd=bd*(1-lip)+lip*(1.02+.05*mid);me=me*(1-lip)+lip*.66
    wr=J['hand_L'];vein=np.zeros((N,N))      # (veins on the back of the hand and inside the wrist: a little cooler)
    zone=bl((wr+J['middle01_L'])/2,.055)+bl(wr*[1,1,1]+[-.02,0,.05],.05);v1=np.abs(noise(.021,21,1));vein=(1-S(.02,.22,v1))*np.clip(zone,0,1);bd-=.10*vein;L-=.018*vein
    # hair's ground: stubble, scalp, eyebrows
    cy=(J['top'][1]+J['head'][1])/2;az=np.degrees(np.arctan2(X,-(Y-cy)));hz=(Z-chin[2])/H
    HL=([0,18,32,45,56,66,76,84,92,104,118,140,160,180],[.805,.805,.80,.765,.69,.60,.47,.40,.40,.40,.28,.17,.13,.12]) if s=='M' else ([0,18,32,45,56,66,76,84,92,104,118,140,160,180],[.79,.79,.775,.735,.67,.58,.49,.45,.43,.40,.27,.15,.11,.10])
    hl_=np.interp(az,*HL);edge=(hz-hl_)*H;scalp=S(-.0025,.011,edge+noise(.004,31)*.0017)*head*~ear
    yf=Y-seam[:,1].min();cheek=np.interp(Y,[seam[:,1].min(),seam[:,1].max(),J['head'][1]-.012],[sz+.004,sz+.006,sz+.062]);jl=np.interp(Y,[chin[1],J['head'][1]],[chin[2]-.022,chin[2]-.006])
    beard=S(-.006,.006,cheek-Z)*S(-.014,.004,Z-jl)*(Y<J['head'][1]+.004);mous=S(.0,.004,dz-hu*.9)*S(0,.005,(tip[2]-.013)-Z)*(1-S(xm*1.0,xm*1.35,X))*front;side_=S(-.004,.004,hl_*H+chin[2]+.02-Z)*((az>68)&(az<88))*S(0,.02,Z-sz-.03);soul=1-.75*bl([xm*.55,ly.max()*0+seam[:,1].min(),sz-.016],.008)
    stub=np.clip(np.maximum(np.maximum(beard,mous*.95),side_)*soul*(1-lip)*(1-ear)*head*(1-S(-.002,.002,-dz+0)*0),0,1);stub*=np.clip(1-lip*1.5,0,1)
    dots=cells(.00105,41);hairdot=(1-S(.16,.34,dots))*.75+.25;rs=stub*hairdot;gs=scalp*(.78+.22*(1-S(.2,.42,cells(.0012,42))))
    # eyebrows, hair by hair: drawn in the picture, each from its root along the brow's own flow
    hp=np.argwhere(head);tr=cKDTree(np.stack([X[head],Y[head],Z[head]],1));px=lambda p:hp[tr.query(p)[1]][...,::-1].astype(float)
    bim=Image.new('L',(4160,4160));d=ImageDraw.Draw(bim);hw=.0 if s=='M' else .0012;cnt=900 if s=='M' else 620
    for i in range(cnt):
        u=g.beta(1.25,1.15);w=g.uniform(-1,1);xx=eye[0]-.019+u*.046;arch=eye[2]+.0148+hw*1.3+.0052*np.sin(np.clip(u/.68,0,1)*np.pi/2)-.0085*max(0,u-.62)/.38;th=(.0044 if s=='M' else .0029)*np.interp(u,[0,.12,.55,1],[.65,1,.85,.22]);zz=arch+w*th
        a=np.radians(np.interp(u,[0,.15,.5,1],[78,48,20,-14])-w*16+g.normal(0,8));le=g.uniform(.0055,.0088)*np.interp(u,[0,1],[.85,.8]);p0=np.array([xx,0,zz]);pts=[]
        for k in range(5):q=p0+np.array([np.cos(a-.10*k),0,np.sin(a-.10*k)])*le*k/4;q[1]=eye[1]-.016+.25*max(0,q[0]-eye[0])**1;pts.append(q)
        P2=px(np.array(pts))
        if np.ptp(P2,0).max()>80:continue
        P2=[(x*4,y*4) for x,y in P2];c=int(g.uniform(90,235))
        for k in range(4):d.line([P2[k],P2[k+1]],fill=c,width=[3,3,2,1][k])
    br=np.zeros((N,N),np.float32);br[:1040,:1040]=np.asarray(bim.resize((1040,1040),Image.LANCZOS),np.float32)/255;br=np.clip(np.maximum(br,G(br,3.0)*.72),0,1)
    # fine relief (height, metres) -> added to the baked normals
    def relief(old):
        p1=cells(.00125,51);fz=head*(1-lip);h=-.000050*(1-S(.10,.38,p1))*(.35+.65*np.clip(bl([.018,tip[1]+.02,tip[2]],.03)+bl([ck[0],ck[1],ck[2]],.03)+bl([0,eye[1],eye[2]+.05],.04)*.6,0,1))*fz
        h+=.000016*noise(.0011,52,2)+.000030*noise(.0028,53)*(~head)
        h+=lip*-.00010*np.abs(noise(.0016,54))*(1+0*t)+(-.00016*S(.55,1,np.abs(np.sin(X*2100+noise(.006,55)*1.2)))*lip)
        ln=lambda q,w:np.exp(-(q/w)**2);k=1 if old else .18;wav=noise(.018,56)*.0016
        fo=S(eye[2]+.030,eye[2]+.040,Z)*(1-S(eye[2]+.066,eye[2]+.078,Z))*(1-S(.035,.055,X))*head
        for i,z in enumerate((.037,.046,.055,.064)):h-=k*.00040*ln(Z-(eye[2]+z)+.10*X**2/.05+wav,.0011)*fo*(1,.8,1,.6)[i]
        r=np.hypot(X-eye[0]-.004,(Z-eye[2]));a=np.degrees(np.arctan2(Z-eye[2],X-eye[0]-.004));cf=S(.014,.018,r)*(1-S(.027,.040,r))*(X>eye[0])*head
        for c in(-34,-17,2,20):h-=k*.00034*ln((a-c)*np.pi/180*r+wav*.5,.0009)*cf
        for rr,kk in((.0165,.6),(.0205,1),(.0245,.55)):h-=k*.00030*kk*ln(np.hypot((X-eye[0])*.80,Z-eye[2]-.002)-rr,.0010)*S(.004,.010,eye[2]-Z)*head
        nl=np.interp(Z,[sz-.018,sz,sz+.022],[xm+.011,xm+.0085,.0175]);h-=(k*.0008+.0001)*ln(X-nl,.0021)*S(sz-.020,sz-.006,Z)*(1-S(sz+.018,sz+.030,Z))*(Y<eye[1]+.02)*head
        mr=np.interp(Z,[chin[2]+.01,sz-.003],[xm+.007,xm+.002]);h-=k*.0006*ln(X-mr,.0018)*S(chin[2]+.008,chin[2]+.02,Z)*(1-S(sz-.006,sz,Z))*head*front
        gl=S(.0,.006,Z-eye[2]-.012)*(1-S(eye[2]+.032,eye[2]+.040,Z))*head;h-=k*.0005*ln(X-.0052-.02*(Z-eye[2]-.02),.0011)*gl
        nk=np.isin(R,(1,17))&(Z<chin[2]-.012)&(Z>chin[2]-.085)&(Y<J['neck'][1]+.01)
        for z in(.030,.050,.069):h-=(k*.0006+.00012)*ln(Z-(chin[2]-z)-.3*X**2/.06+wav,.0014)*nk
        if old:h+=.000034*noise(.0024,57,2)*head+.00006*noise(.004,58)*(~head)+.00003*np.abs(noise(.0013,59))*ok
        return h*1000      # mm
    # millimetres a texel, from the map itself
    dx=np.linalg.norm(np.gradient(P,axis=1),axis=-1);mmt=np.median(dx[head])*1000;mmb=np.median(dx[ok&~head])*1000;px_mm=np.where(head,mmt,mmb);print(s,'mm a texel: head %.2f body %.2f'%(mmt,mmb))
    plate=np.zeros((N,N))      # (the nails: on the back of the fingers' and toes' last regions, where the sculpt has its own plate)
    nv=np.zeros((N,N,3));gx_,gy_=np.gradient(P,axis=1),np.gradient(P,axis=0);nv=np.cross(gy_,gx_);nv/=np.linalg.norm(nv,axis=-1,keepdims=True)+1e-12;nv*=-np.sign(nv[bl(tip,.006)>.5][:,1].mean());print(s,'nose normal',nv[bl(tip,.006)>.5].mean(0).round(2))
    hb=np.cross(J['middle01_L']-J['hand_L'],J['index01_L']-J['pinky01_L']);hb/=np.linalg.norm(hb);hb*=np.sign(hb[0])      # (the back of the hand looks away from the body)
    for f in('index','middle','ring','pinky','thumb'):
        t_,b_=J[f'{f}_tip_L'],J[f'{f}03_L'];u=(t_-b_)/np.linalg.norm(t_-b_);d=hb-(hb@u)*u
        if f=='thumb':d=np.cross(u,np.cross(J['index01_L']-J['thumb01_L'],u));d=hb*.55-d/np.linalg.norm(d)*.45-(hb*.55@u)*u
        d/=np.linalg.norm(d);q=P-t_;al=q@u;sd=q@np.cross(u,d);w_=.0068 if f=='thumb' else .0044 if f=='pinky' else .0053;l_=.0125 if f=='thumb' else .0100;e_=((sd/w_)**2)**1.3+(np.abs(al+l_*.52+.0006)/(l_*.52))**2.6;plate=np.maximum(plate,(1-S(.82,1.06,e_))*(nv@d>.35)*np.isin(R,range(64,84)))
    print(s,'nail texels',int((plate>.5).sum()),'max',float(plate.max()),'back of the hand',hb.round(2));
    L=L+plate*.055;bd=bd*(1-plate*.25)+plate*.06;me=me*(1-.35*plate)
    ro=.50+.02*low-.10*bl([0,eye[1],eye[2]+.055],.035)-.12*bl(tip+[0,.006,.004],.016)+.05*bl(ck,.025)-.20*plate-.13*lip-.05*lid+.05*(~head)+.03*fine;
    sv=lambda a,f,m='RGB':Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8),m).save(W+f)
    for k,old in(('n',0),('o',1)):
        h=relief(old);gy,gx=np.gradient(h);gx,gy=gx/px_mm,gy/px_mm;st=G(ok.astype(np.float32),1.2)>.985;gx,gy=gx*st,gy*st
        nx=n0[...,0]/np.maximum(n0[...,2],.2)-gx;ny=n0[...,1]/np.maximum(n0[...,2],.2)+gy;l=np.sqrt(nx*nx+ny*ny+1);nx,ny=nx/l*ok,ny/l*ok;sv(np.dstack([nx*.5+.5,ny*.5+.5,ro]),f'skin_{s}_{k}.png')
    c=np.dstack([L,bd,me]);c[~ok]=.5;sv(c,f'skin_{s}_c.png');sv(np.dstack([rs,gs,br,lip]),f'skin_{s}_m.png','RGBA')
    np.savez_compressed(W+f'skinpos_{s}.npz',P=P.astype(np.float32),ok=ok);print(s,'done')
if __name__=='__main__':
    for s in sys.argv[1:] or 'MF':main(s)
