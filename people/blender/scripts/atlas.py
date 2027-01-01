# the skin's one picture, 2048 square: the sculpt's 24 UV tiles folded (right on left) and packed, the head at four times the body's
# detail -> atlas.npz: uv per face corner (v down, as the game reads it), and for each sex where every texel lies on the body
# run: PW=work python atlas.py
import os,numpy as np
W=os.environ['PW']+'/';B=np.load(W+'base.npz');uv=B['uv'].astype(float);F=B['faces'];fs=B['fs'];L=B['loops'];N=2048
n=np.where(F[:,3]>=0,4,3);FC=np.repeat(np.arange(len(F)),n);mid=np.stack([uv[l:l+k].mean(0) for l,k in zip(L,n)]);tile=np.floor(mid).astype(int);ch=tile[:,0]*2+tile[:,1]%2;side=tile[:,1]//2      # (side 1: the left, +x)
loc=uv-tile[FC];cl=ch[FC];C=sorted(set(ch));S0={0:1135.,1:690,3:690,4:800,5:300,6:620,8:560,10:200,12:200,14:560,16:560,2:200}
box={c:(loc[cl==c].min(0),loc[cl==c].max(0)) for c in C}
def pack(k,pad=7):      # (the largest first, each where it fits closest: "maximal rectangles")
    sz={c:np.ceil((box[c][1]-box[c][0])*S0[c]*(1 if c==0 else k)).astype(int)+2*pad for c in C};out={};free=[(0,0,N,N)]
    for c in sorted(C,key=lambda c:(c!=0,-max(sz[c]))):
        w,h=sz[c];fit=[(min(W_-w,H_-h),x,y) for x,y,W_,H_ in free if w<=W_ and h<=H_]
        if not fit:return None
        _,x,y=min(fit);out[c]=(x,y);new=[]
        for X,Y,W_,H_ in free:
            if x>=X+W_ or x+w<=X or y>=Y+H_ or y+h<=Y:new.append((X,Y,W_,H_));continue
            new+=[r for r in((X,Y,x-X,H_),(x+w,Y,X+W_-x-w,H_),(X,Y,W_,y-Y),(X,y+h,W_,Y+H_-y-h)) if r[2]>20 and r[3]>20]
        new=list(set(new));free=[r for r in new if not any(q!=r and q[0]<=r[0] and q[1]<=r[1] and q[0]+q[2]>=r[0]+r[2] and q[1]+q[3]>=r[1]+r[3] for q in new)]
    return out,sz
k=1.6
while pack(k) is None:k-=.02
out,sz=pack(k);print('scale of the body',round(k,2));U=np.zeros_like(uv)
for c in C:
    m=cl==c;s=S0[c]*(1 if c==0 else k);q=(loc[m]-box[c][0])*s;q[:,1]=(box[c][1][1]-box[c][0][1])*s-q[:,1];U[m]=(np.array(out[c])+7+q)/N
T=np.array([(l,l+i,l+i+1,f) for f,(l,kk) in enumerate(zip(L,n)) for i in range(1,kk-1)]);VI=np.concatenate([F[i][:kk] for i,kk in enumerate(n)]);left=side[T[:,3]]==1;TL=T[left]
tri=np.full((N,N),-1,np.int32);bw=np.zeros((N,N,3),np.float32)
def raster(grow):
    for t,(a,b,c,f) in enumerate(TL):
        p=U[[a,b,c]]*N-.5;x0,y0=np.maximum(np.floor(p.min(0)-grow).astype(int),0);x1,y1=np.minimum(np.ceil(p.max(0)+grow).astype(int)+1,N);d=(p[1,1]-p[2,1])*(p[0,0]-p[2,0])+(p[2,0]-p[1,0])*(p[0,1]-p[2,1])
        if abs(d)<1e-9:continue
        y,x=np.mgrid[y0:y1,x0:x1];u=((p[1,1]-p[2,1])*(x-p[2,0])+(p[2,0]-p[1,0])*(y-p[2,1]))/d;v=((p[2,1]-p[0,1])*(x-p[2,0])+(p[0,0]-p[2,0])*(y-p[2,1]))/d;w=1-u-v;e=grow/np.sqrt(abs(d)) if grow else 1e-4
        m=(u>=-e)&(v>=-e)&(w>=-e)&(tri[y0:y1,x0:x1]<0);q=tri[y0:y1,x0:x1];q[m]=t;bw[y0:y1,x0:x1][m]=np.stack([u,v,w],-1)[m]
raster(0);inside=tri>=0;raster(5)      # (and a margin round every piece)
print('covered',round(inside.mean(),2));np.savez(W+'atlas.npz',uv=U.astype(np.float32),corner=VI,tl=TL,tri=tri,bw=bw,inside=inside,side=side)
