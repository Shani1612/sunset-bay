import numpy as np
def read(p):
    b=open(p,'rb').read();i=b.index(b'\n\n')+2;j=b.index(b'\n',i);d=b[i:j].split();h,w=int(d[1]),int(d[3]);o=j+1;a=np.frombuffer(b,np.uint8);out=np.zeros((h,w,4),np.uint8)
    for y in range(h):
        assert a[o]==2 and a[o+1]==2;o+=4
        for c in range(4):
            x=0
            while x<w:
                n=int(a[o]);o+=1
                if n>128:out[y,x:x+n-128,c]=a[o];o+=1;x+=n-128
                else:out[y,x:x+n,c]=a[o:o+n];o+=n;x+=n
    e=out[...,3].astype(np.float32);return out[...,:3].astype(np.float32)*np.exp2(e-136)[...,None]
