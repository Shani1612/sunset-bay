"""The crossings really painted on the streets, and where the streets can't be seen from above, out of the municipality's aerial pictures
(gisn.tel-aviv.gov.il, IView2Ortho2026WM, and 2023 where trees or shade hide it in 2026: zebra_merge.py). Out: zebra_seen.json.gz, for the `cross` step of roads_steps.py: seen / weak [x, z, across x, across z,
length, how even the stripes are 0-1], hid / see: places along the streets that a tree or deep shade hides, or that are in plain view.
A crossing is a white wave of 0.85-1.3 m along a line over the street, in step over 4.5 m of it and over the crossing's own width.
Run: python (numpy, scipy, PIL) tools/tlv/zebra.py PICTURES_DIR [YEAR], then zebra_merge.py   (about 5 minutes; the pictures are kept in the directory, not in the repo)"""

import functools, gzip, json, math, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter1d
D = os.path.dirname(os.path.abspath(__file__)); O = sys.argv[1] if len(sys.argv) > 1 else '.'; YEAR = sys.argv[2] if len(sys.argv) > 2 else '2026'
E = json.load(open(D + '/../../city/assets/tlv/roads.json.txt'))['edges']; SV = 'https://gisn.tel-aviv.gov.il/arcgis/rest/services/WM/IView2Ortho' + YEAR + 'WM/MapServer/'
def fetch():                                       # (squares of 250 m, 2000 pixels each)
    ll = lambda x, z: (34.7741 + x / (111320 * math.cos(math.radians(32.0778))), 32.0778 - z / 110574); m = lambda p: (math.radians(p[0]) * 6378137, math.log(math.tan(math.pi / 4 + math.radians(p[1]) / 2)) * 6378137)
    T = {(math.floor(p[0] / 2500), math.floor(p[-1] / 2500)) for e in E if e['type'] != 'motorway' for p in e['p'] if -1500 < p[0] / 10 < 2600 and -2300 < p[-1] / 10 < 2400}
    def get(t):
        i, j = t; f = '%s/%d_%d.jpg' % (O, i, j)
        if os.path.exists(f) and os.path.getsize(f) > 20000: return
        A, B = m(ll(i * 250, j * 250 + 250)), m(ll(i * 250 + 250, j * 250)); subprocess.run(['curl', '-s', '-m', '60', '-A', 'game-map-builder/1.0', '-o', f, SV + 'export?bbox=%f,%f,%f,%f&bboxSR=3857&imageSR=3857&size=2000,2000&format=jpg&f=image' % (*A, *B)])
    with ThreadPoolExecutor(4) as p: list(p.map(get, sorted(T)))
@functools.lru_cache(40)
def tile(i, j):
    f = '%s/%d_%d.jpg' % (O, i, j); return np.asarray(Image.open(f).convert('L'), dtype=np.float32) if os.path.exists(f) and os.path.getsize(f) > 20000 else None
def samp(X,Z):
    i=np.floor(X/250).astype(int);j=np.floor(Z/250).astype(int);o=np.full(X.shape,np.nan,np.float32)
    for a,b in {(int(a),int(b)) for a,b in zip(i.ravel(),j.ravel())}:
        t=tile(a,b)
        if t is None:continue
        k=(i==a)&(j==b);o[k]=t[np.clip(((Z[k]-b*250)*8).astype(int),0,1999),np.clip(((X[k]-a*250)*8).astype(int),0,1999)]
    return o
TH=.42;K=np.ones(36)/36;KK=[np.exp(-2j*np.pi*np.arange(36)*.125/T)*K for T in(.85,.92,1.,1.08,1.17,1.28)]
def conv(M,k):
    n=M.shape[1]+len(k)-1;F=np.fft.fft(M,n,1)*np.fft.fft(k,n);r=np.fft.ifft(F,axis=1);o=len(k)//2;return r[:,o:o+M.shape[1]]
def scan(e):
    p=e['p'];P=np.array(p,float)[:,[0,-1]]/10
    if e.get('lo') or e.get('tunnel') or len(P)<2:return []
    P=P[np.r_[True,np.hypot(*np.diff(P,axis=0).T)>.01]]
    if len(P)<2:return []
    sg=np.hypot(*np.diff(P,axis=0).T);S=np.r_[0,np.cumsum(sg)];L=S[-1];st=.25;out=[]
    s=np.arange(-6,L+6,st);hw=e['w']/2+4.5
    a=np.clip(s-3,0,L);b=np.clip(s+3,0,L);f=lambda q:np.c_[np.interp(q,S,P[:,0]),np.interp(q,S,P[:,1])]
    D=f(b)-f(a);n=np.hypot(D[:,0],D[:,1]);n[n<1e-6]=1;D/=n[:,None];C=f(np.clip(s,0,L))+D*((s-np.clip(s,0,L))[:,None])
    t=np.arange(-hw,hw,.125)
    for rot in(-36,-24,-12,0,12,24,36):
        # (a crossing turned by rot: sheared rows; the stripes stay along u, square to it)
        r=math.radians(rot);best=None
        # cut into pieces of 60 m so that a bend is followed
        ux=D[:,0]*math.cos(r)-D[:,1]*math.sin(r);uz=D[:,0]*math.sin(r)+D[:,1]*math.cos(r);vx,vz=-uz,ux
        X=C[:,0:1]+vx[:,None]*t;Z=C[:,1:2]+vz[:,None]*t
        G=samp(X,Z)
        if np.isnan(G).mean()>.5:continue
        G=np.nan_to_num(G)
        # the stripe's own way: average 2.2 m along u, taken directly
        M=np.zeros_like(G);V=np.zeros_like(G)
        for d in np.arange(-1.1,1.11,.275):
            g=np.nan_to_num(samp(X+ux[:,None]*d,Z+uz[:,None]*d));g=np.clip(g,0,uniform_filter1d(g,17,axis=1)+45);g-=uniform_filter1d(g,17,axis=1);M+=g;V+=g*g
        M/=9;V=uniform_filter1d(V/9,36,axis=1)
        q_=[np.abs(conv(M,k)) for k in KK];q_=np.max(q_,0);A=2*q_*q_/np.maximum(V,9)      # the share of what is seen there that is one even wave, in step over 4.5 m and over the crossing's width
        A=np.where(q_*2>4.5,A,0);W=A>TH
        # the longest run (gaps up to 1 m) in each row
        for i in range(0,len(s),2):
            w=W[i];j=np.flatnonzero(w)
            if len(j)<3:continue
            g=np.split(j,np.flatnonzero(np.diff(j)>10)+1);q=max(g,key=len);ln=(q[-1]-q[0])*.125
            ln+=2.6
            c=float(A[i][q].mean());md=(t[q[0]]+t[q[-1]])/2
            out.append((min(ln,8)*c,ln,c,X[i,0]+vx[i]*(md-t[0]),Z[i,0]+vz[i]*(md-t[0]),vx[i],vz[i],rot,s[i]))
    return out
def job(k):
    return [(k,)+tuple(round(float(v),3) for v in o) for o in scan(E[k])]

def write(keep, hid, see):
    G = lambda f: [[round(o[4], 1), round(o[5], 1), round(o[6], 2), round(o[7], 2), round(o[2], 1), round(o[3], 2)] for o in keep if f(o)]; ok = lambda o: o[2] >= 3.1 and o[3] >= .46 or o[3] >= .52
    d = dict(attribution='Tel Aviv-Yafo Municipality, orthophoto ' + YEAR, seen=G(ok), weak=G(lambda o: not ok(o)), hid=sorted(set(map(tuple, hid))), see=sorted(set(map(tuple, see))))
    with gzip.GzipFile(O + '/zebra_' + YEAR + '.json.gz', 'wb', mtime=0) as f: f.write(json.dumps(d, separators=(',', ':')).encode())
    print({k: len(v) for k, v in d.items()})
def sight():
    B={}
    for k,e in enumerate(E):
        if e['type']=='motorway' or e.get('lo') or e.get('tunnel'):continue
        P=np.array(e['p'],float)[:,[0,-1]]/10;P=P[np.r_[True,np.hypot(*np.diff(P,axis=0).T)>.01]]
        if len(P)<2:continue
        S=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];s=np.arange(0,S[-1]+.01,2);f=lambda q:np.c_[np.interp(q,S,P[:,0]),np.interp(q,S,P[:,1])]
        C=f(s);D=f(np.clip(s+2,0,S[-1]))-f(np.clip(s-2,0,S[-1]));D/=np.maximum(np.hypot(D[:,0],D[:,1]),1e-6)[:,None]
        for c,d in zip(C,D):B.setdefault((int(c[0]//250),int(c[1]//250)),[]).append((c[0],c[1],d[0],d[1],e['w']))
    hid=[];see=[]
    for (i,j),L in sorted(B.items()):
        f='%s/%d_%d.jpg'%(O,i,j)
        if not os.path.exists(f) or os.path.getsize(f)<20000:hid+=[(round(l[0]),round(l[1])) for l in L];continue
        T=np.asarray(Image.open(f).convert('RGB'),np.float32);A=np.array(L);t=np.linspace(-.42,.42,13)[None,:]*A[:,4:5]
        bad=np.zeros((len(L),13))
        for o in(-.5,0,.5):
            X=A[:,0:1]-A[:,3:4]*t+A[:,2:3]*o;Z=A[:,1:2]+A[:,2:3]*t+A[:,3:4]*o;q=T[np.clip((Z-j*250)*8,0,1999).astype(int),np.clip((X-i*250)*8,0,1999).astype(int)]
            g=q[...,1]-np.maximum(q[...,2],q[...,0]);bad+=(q.max(-1)<48)|(q[...,1]-q[...,2]>9)&(q.max(-1)<120)
        h=(bad>=2).mean(1)>.45
        for l,b in zip(L,h):(hid if b else see).append((round(l[0]),round(l[1])))
    return hid,see


if __name__ == '__main__':
    fetch(); ids = sorted((k for k, e in enumerate(E) if e['type'] != 'motorway'), key=lambda k: int(E[k]['p'][0][0] // 5000))
    with Pool(4) as p: R = [o for r in p.imap_unordered(job, ids, chunksize=12) for o in r]
    R.sort(key=lambda o: (-o[1], o[4], o[5])); keep = []
    for o in R:
        if not any((o[4] - q[4]) ** 2 + (o[5] - q[5]) ** 2 < 16 for q in keep): keep.append(o)
    write(keep, *sight())
