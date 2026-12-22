# the shoes: low trainers over his own feet: sole, upper, tongue, eyelets and laces -> parts/shoes.npz, tex/shoes_{d,n,r}.png
import sys,time;from sdf import *
import bpy,cv2,body,head as H,face as F,skin as SK
from mesh import new,arr
from scipy.spatial import cKDTree
J,NM=body.J,body.NAMES;st=lambda x,a,b:H.sst(np.asarray(x,float),a,b)
an,to=J['foot_L'],J['toes_L'];fo=unit((to-an)*V(1,0,1));gx=an*V(1,0,1);side=V(fo[2],0,-fo[0]);Pt=lambda x,y,z:gx+side*cm(x)+fo*cm(z)+V(0,cm(y),0)
def loc(p):q=p-gx;return np.c_[q@side,q[:,1],q@fo]/cm(1)
# the last's outline (cm along the foot, to each side): heel -8.3, toe 19.6
ZL=[-8.4,-7.6,-5.5,-2,3,7,11,14,17,18.8,19.8];IN=[0,2.3,3.3,3.45,3.35,3.9,4.55,4.6,3.9,2.8,1.3];OU=[0,2.4,3.4,3.7,4.2,4.8,4.9,4.5,3.3,2.1,1.0]
from scipy.interpolate import PchipInterpolator as PC
ZT=[-8.5,-6.5,-3,0,3,6,9,12,15,18,20];HT=[7.6,8.3,7.4,6.9,8.6,8.4,6.9,5.6,4.7,4.0,3.0]        # (the upper's height along its top)
def field(e,y0,y1,rnd):
    a,b,h=PC(ZL,np.array(IN)),PC(ZL,np.array(OU)),PC(ZT,HT)
    def f(p):
        q=loc(p);x,y,z=q.T;zc=np.clip(z,-8.4,19.8);wi,wo=a(zc)+.0,b(zc);cx=(wo-wi)/2;hw=(wo+wi)/2;t=np.clip(y/np.maximum(h(zc),1),0,1);return x,y,z,zc,cx,hw,t
    return f
def sole(p):
    x,y,z=loc(p).T;zc=np.clip(z,-8.4,19.8);wi,wo=PC(ZL,IN)(zc),PC(ZL,OU)(zc);cx,hw=(wo-wi)/2,(wo+wi)/2;top=np.interp(z,[-9,-5,4,12,20],[3.1,2.9,2.4,2.3,2.7]);bot=np.interp(z,[-9,-7.2,-5,11,16,20.5],[.7,.1,0,0,.35,1.6]);o=.45;dz=np.maximum(-8.4-z,z-19.8);dx=np.abs(x-cx)-hw;out=np.where(dz>0,np.hypot(np.maximum(dx,0),dz),dx)-o
    dy=np.maximum(bot-y,y-top);g=.10*np.maximum(0,np.cos(z*5.2))*(np.abs(y-1.3)<.5);r=.35;a,b=out+r+g*0,dy+r;return cm(1)*(np.minimum(np.maximum(a,b),0)+np.hypot(np.maximum(a,0),np.maximum(b,0))-r)
def upper(p,e=0.):
    x,y,z=loc(p).T;zc=np.clip(z,-8.4,19.8);wi,wo=PC(ZL,IN)(zc),PC(ZL,OU)(zc);cx,hw=(wo-wi)/2,(wo+wi)/2;h=PC(ZT,HT)(np.clip(z,-8.5,20));cx=cx*(1-.35*np.clip(y/9,0,1));yy=np.clip((y-1.5)/np.maximum(h-1.5,.5),0,1.6);n=np.interp(z,[-8,0,6,20],[3.0,2.5,2.1,2.3]);tw=np.interp(z,[-8,-3,3,8,20],[.0,.05,.10,.0,.0]);w=hw*(1-tw*yy);dz=np.maximum(-8.4-z,z-19.8);u=np.where(dz>0,np.hypot(np.maximum(np.abs(x-cx)-w,0),dz)/3+1,np.abs(x-cx)/np.maximum(w,.8));r=(u**n+yy**n)**(1/n);return cm(1)*(r-1)*np.maximum(np.minimum(w,h-1.5),1.2)*.8-cm(e)
def shoe():
    ax=J['foot_L']
    def f(p):
        q=loc(p);x,y,z=q.T;s=sole(p);u=upper(p);
        # the opening for the foot, its padded collar; the throat with the tongue under the laces
        op=np.hypot((x-.1)/3.05,(z+2.2)/4.5)-1;col=cm(1)*op*3.0;inside=np.minimum(-col,(y-4.6)*cm(1));u2=smax(u,inside,cm(.45));wth=np.interp(z,[1,5,10.5],[1.75,1.55,.9]);th=np.maximum(np.abs(x-np.interp(z,[0,10],[.0,.15]))-wth,np.maximum(z-10.4,1.2-z))*cm(1);u2=smax(u2,-np.maximum(th,-(u+cm(.50))),cm(.12))
        # panels standing out a millimetre: the toe cap, the heel's counter, the lace row
        toe=st(z+.12*x**2*.25,13.2,13.45);heel=st(-z+.25*(y-3),4.2,4.45);row=(1-st(np.abs(x-.1),wth+1.25,wth+1.45))*st(z,.8,1.)*(1-st(z,11.4,11.6))*st(y,3,3.4);u2=u2-cm(.11)*np.maximum.reduce([toe,heel,row]);
        t=np.maximum(np.abs(x-.1)-2.1,np.maximum(z-10.6,-.6-z))*cm(1);tg=np.maximum(np.maximum(t,upper(p,-.42)),-upper(p,-.85));tg2=ell(Pt(.1,8.6,1.2),cm([2.1,2.0,.45]),frame(unit(fo*.55-V(0,1,0)),fo)).f(p)
        g=cm(.05)*(np.abs(y-np.interp(z,[-9,-5,4,12,20],[2.6,2.4,1.9,1.8,2.2]))<.07);return np.minimum(np.minimum(s+g,u2),smin(tg,tg2,cm(.3)))
    class C_:
        __call__=staticmethod(f);mesh=Clay.mesh;
    lo=np.min([Pt(a,-.5,b) for a in(-7,7) for b in(-10.5,22)],0);hi=np.max([Pt(a,11.5,b) for a in(-7,7) for b in(-10.5,22)],0);return C_().mesh(lo,hi,.0021,b=16)
def laces():
    """flat cords crossing over five pairs of holes, and a bow"""
    L=[];zs=[2.0,4.0,6.0,8.0,9.8]
    def top(x,z,e=.30):
        y=np.linspace(12,2,300);d=upper(np.array([Pt(x,a,z) for a in y]));return y[np.argmax(d<0)]+e
    def cord(P,r=.23):
        P=np.array(P,float);from scipy.interpolate import CubicSpline as CS;d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t=np.linspace(0,d[-1],max(6,int(d[-1]/.45)));return CS(d,P)(t),r
    w=lambda z:np.interp(z,[1,5,10.5],[2.25,2.05,1.45])
    for i,z in enumerate(zs):
        a=w(z)
        if i==len(zs)-1:L.append(cord([(-a+.1,top(-a,z,.02),z),(-a*.5,top(-a*.5,z),z),(.1,top(.1,z,.34),z),(a*.5,top(a*.5,z),z),(a+.1,top(a,z,.02),z)]));continue
        z2=zs[i+1];b=w(z2)
        for s in(1,-1):k=.12 if s>0 else .40;L.append(cord([(s*b+.1,top(s*b,z2,-.05),z2),(s*b*.55,top(s*b*.55,z2*.75+z*.25),z2*.75+z*.25),(.1,top(.1,(z+z2)/2,.22+k),(z+z2)/2),(-s*a*.55,top(-s*a*.55,z*.75+z2*.25),z*.75+z2*.25),(-s*a+.1,top(-s*a,z,.02),z)]))
    z=1.7;y=top(.1,z,.55)
    for s in(1,-1):
        L.append(cord([(.1,y,z),(s*1.6,y+.35,z+.5),(s*3.2,y-.6,z+1.5),(s*3.5,y-1.5,z+2.3),(s*2.4,y-.7,z+1.9),(s*1.0,y+.05,z+.7),(.1,y,z)],.2));L.append(cord([(.1,y,z),(s*1.2,y+.1,z+1.3),(s*2.1,y-.8,z+3.2),(s*2.9,y-1.9,z+4.2)],.2))
    L.append(cord([(-.35,y-.05,z),(.1,y+.3,z+.1),(.55,y-.05,z)],.32));V_,f=[],[];b=0
    for P,r in L:
        T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);up=V(0,1,.25);S=np.cross(T,up);S/=np.maximum(np.linalg.norm(S,axis=1,keepdims=True),1e-6);N=np.cross(S,T);m=6
        for j in range(m):a=2*np.pi*j/m;V_.append(P+S*np.cos(a)*r*1.25+N*np.sin(a)*r*.55)
        n=len(P)
        for i in range(n-1):
            for j in range(m):a,c=b+j*n+i,b+((j+1)%m)*n+i;f+=[[a,a+1,c+1],[a,c+1,c]]
        b+=m*n
    v=np.concatenate(V_);v=gx+side*cm(1)*v[:,:1]+fo*cm(1)*v[:,2:]+V(0,1,0)*cm(1)*v[:,1:2];return v,np.array(f)
def main():
    t=time.time();bpy.ops.wm.read_factory_settings(use_empty=True);v,f=shoe();print('shoe',len(v),len(f),round(time.time()-t,1));lv,lf=laces();np.savez(W+'/shoe_high.npz',v=v,f=f,lv=lv,lf=lf)
    o=new('s',v,f);m=o.modifiers.new('d','DECIMATE');m.ratio=3000/len(f);bpy.ops.object.modifier_apply(modifier='d');a,b=arr(o);k=len(a);nl=len(b);a=np.r_[a,lv];b=np.r_[b,lf+k];n=F.normals(a,b)
    # nothing seen from inside: the sole's top under the foot goes
    q=loc(a[b].mean(1));fn=np.cross(a[b[:,1]]-a[b[:,0]],a[b[:,2]]-a[b[:,0]]);o2=new('u',a,b);me=o2.data;me.uv_layers.new(name='UVMap');bpy.ops.object.select_all(action='DESELECT');o2.select_set(True);bpy.context.view_layer.objects.active=o2;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.25,island_margin=.004);bpy.ops.object.mode_set(mode='OBJECT')
    u=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',u);u=u.reshape(-1,3,2);S=1024;P,ix=SK.raster(u,b,np.c_[a,n],S);M=ix>=0;isl=ix>=nl;p=P[...,:3];q=loc(p.reshape(-1,3)).reshape(S,S,3);x,y,z=q[...,0],q[...,1],q[...,2]
    hn=F.normals(v,f);d,k=cKDTree(v).query(p[M],k=4);w=1/(d+1e-5);w/=w.sum(1,keepdims=True);N=P[...,3:6].copy();g=(hn[k]*w[...,None]).sum(1);N[M]=np.where(isl[M][:,None],N[M],g);N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9
    n1=SK.fbm(q.astype(np.float32),3,4,5);n2=SK.fbm(q.astype(np.float32),.25,3,9);topy=np.interp(z,[-9,-5,4,12,20],[3.1,2.9,2.4,2.3,2.7]);so=(y<topy+.02)&~isl;wth=np.interp(z,[1,5,10.5],[1.75,1.55,.9])
    toe=st(z+.12*x**2*.25,13.2,13.4);heel=st(-z+.25*(y-3),4.2,4.4);row=(1-st(np.abs(x-.1),wth+1.25,wth+1.4))*st(z,.8,1.)*(1-st(z,11.4,11.6))*st(y,3,3.4);pan=np.maximum.reduce([toe,heel,row]);base=np.array([.27,.29,.32])
    knit=.5+.5*np.sin(x*38+np.sin(z*19)*.6)*np.sin(z*19*2);c=base*(1+.10*n1+.10*n2+.10*(knit-.5))[...,None];c=c*(1-pan[...,None])+np.array([.36,.37,.385])*(1+.06*n1+.05*n2)[...,None]*pan[...,None]
    ed=np.minimum.reduce([np.abs(z+.12*x**2*.25-13.55),np.abs(-z+.25*(y-3)-4.55)]);edge=np.exp(-(ed/.07)**2);stc=np.exp(-((ed-.22)/.045)**2)*(np.sin((x+y*1.0)*16)>-.3);c*=(1-.35*edge)[...,None];c=c*(1-stc[...,None]*.6)+.62*stc[...,None]*.6
    inn=(np.hypot((x-.1)/3.05,(z+2.2)/4.5)<1.0)&(y>3.)&~isl;c=np.where(inn[...,None],c*.45,c);tong=(np.abs(x-.1)<wth-.02)&(z>1)&(z<10.4)&~isl&(y>3);c=np.where(tong[...,None],base*.75*(1+.08*n2)[...,None],c)
    sc=np.array([.74,.725,.69])*(1+.05*n1+.03*n2)[...,None];dirt=np.clip(st(-y,-1.5,-.1)*.40+.25*np.clip(n1,0,1),0,.6);sc=sc*(1-dirt[...,None]*[.42,.47,.55]);sc=np.where((y<.45)[...,None],np.array([.20,.20,.20])*(1+.2*n2)[...,None],sc);gr=np.exp(-((y-(topy-.5))/.07)**2);sc*=(1-.35*gr)[...,None];c=np.where(so[...,None],sc,c)
    c=np.where(isl[...,None],np.array([.80,.79,.76])*(1+.07*n2+.10*np.sin((x+z)*24)*np.sin((x-z)*24))[...,None],c)
    # eyelets
    for zz in(2.0,4.0,6.0,8.0,9.8):
        for s in(1,-1):
            a_=np.interp(zz,[1,5,10.5],[2.25,2.05,1.45]);d=np.hypot(np.abs(x-.1)*1-a_,z-zz)+(~((np.sign(x-.1)==s)&(y>3)&~isl))*9;c=np.where((d<.30)[...,None],np.array([.10,.10,.10]) if 1 else c,c)
    c*=(1-.25*st(-y,-topy.mean()-1.0,-topy.mean()+.1)*(~so)*(~isl))[...,None]*1.
    # the bumps -> tangent space
    h=(knit-.5)*.10*(1-pan)*(~so)*(~isl)+stc*.12-edge*.18+n2*.04+isl*.10*np.sin((x+z)*24)*np.sin((x-z)*24);np.savez(W+'/_shoe.npz',a=0);tn=tangent(a,b,u,N,P[...,3:6],h,ix,S);ro=np.where(so,.62,np.where(isl,.85,.80-.15*pan))
    SKs(c,tn,ro,M,'shoes');wv,wi=weigh(a);a2=a*[-1,1,1];b2=b[:,::-1]+len(a);V2=np.r_[a,a2];sw={NM.index(k):NM.index(k.replace('_L','_R')) for k in NM if k.endswith('_L')};i2=np.vectorize(lambda t:sw.get(t,t))(wi);np.savez(W+'/parts/shoes.npz',v=V2,n=np.r_[n,n*[-1,1,1]],f=np.r_[b,b2],uv=np.r_[u,u[:,::-1]],i=np.r_[wi,i2],w=np.r_[wv,wv]);print('shoes',len(V2),2*len(b),round(time.time()-t,1),'s')
def weigh(a):
    """the shoe bends at the ball of the foot"""
    z=loc(a)[:,2];zt=(to-an)@fo/cm(1);t=st(z,zt-1.8,zt+2.2);y=loc(a)[:,1];return np.c_[1-t,t,0*t,0*t],np.tile([NM.index('foot_L'),NM.index('toes_L'),0,0],(len(a),1))
def tangent(v,f,uv,N,Nl,h,ix,S,mm=.001):
    """a surface normal and a height (mm) at each texel -> the tangent-space normal picture"""
    T=v[f];e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0];d1,d2=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0];det=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1];det=np.where(np.abs(det)<1e-14,1e-14,det);tu=(e1*d2[:,1:]-e2*d1[:,1:])/det[:,None];tv=(e2*d1[:,:1]-e1*d2[:,:1])/det[:,None];k=np.maximum(ix,0);Tu,Tv=tu[k],tv[k];lu,lv=np.linalg.norm(Tu,axis=2)+1e-9,np.linalg.norm(Tv,axis=2)+1e-9
    hx=(np.roll(h,-1,1)-np.roll(h,1,1))/2*S*mm/lu;hy=-(np.roll(h,-1,0)-np.roll(h,1,0))/2*S*mm/lv;m=np.abs(hx)>1.2;hx,hy=np.clip(hx,-.8,.8),np.clip(hy,-.8,.8);U,V_=Tu/lu[...,None],Tv/lv[...,None];Nl=Nl/(np.linalg.norm(Nl,axis=2,keepdims=True)+1e-9);Nw=N-U*hx[...,None]-V_*hy[...,None];a=np.stack([U,V_,Nl],-1);dt=np.linalg.det(a);a[np.abs(dt)<.05]=np.eye(3);tn=np.linalg.solve(a.astype(float),Nw[...,None].astype(float))[...,0];tn[...,2]=np.maximum(tn[...,2],.15);tn/=np.linalg.norm(tn,axis=2,keepdims=True);tn[ix<0]=[0,0,1];return tn
def SKs(c,tn,ro,M,n):
    c=np.clip(c,0,1).astype(np.float32);m=M.copy();c[~m]=0;tn=tn.astype(np.float32);ro=np.asarray(ro,np.float32)*np.ones(M.shape,np.float32)
    for _ in range(5):          # (spread over the pieces' edges)
        d=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&~m;w=cv2.blur(m.astype(np.float32),(3,3));q=cv2.blur(c*m[...,None],(3,3));c[d]=q[d]/w[d][:,None];q=cv2.blur(tn*m[...,None],(3,3));tn[d]=q[d]/w[d][:,None];q=cv2.blur(ro*m,(3,3));ro[d]=q[d]/w[d];m|=d
    c[~m]=c[m].mean(0)
    for k,im in(('d',c),('n',tn*.5+.5)):cv2.imwrite(W+f'/tex/{n}_{k}.png',(np.clip(im,0,1)*255+.5).astype(np.uint8)[...,::-1])
    cv2.imwrite(W+f'/tex/{n}_r.png',(np.clip(ro,0,1)*255).astype(np.uint8))
if __name__=='__main__':main()
