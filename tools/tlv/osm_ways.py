"""OpenStreetMap's own tags (lanes, bus lanes, turn lanes, pavements) of the ways round Azrieli, read out of the public planet file on
Amazon S3 by range requests: the ways' part of the file is in order of id, so each way's block is found by an interpolation search
(about 9 minutes, 0.5 GB). Overture's streets keep the way ids but not the lanes. Data (c) OpenStreetMap contributors, ODbL.
Run in an empty folder with ids.txt (way ids, spaces): osm_ways.py URL SIZE, for example
https://osm-planet-eu-central-1.s3.eu-central-1.amazonaws.com/planet/pbf/2026/planet-261214.osm.pbf 96463946993
W0 and W1 are where that file's ways begin and end. The result, ways.pkl, is tools/tlv/raw-az-osm.json ({id: tags})."""
import urllib.request,struct,zlib,pickle,sys,re,os,time
from concurrent.futures import ThreadPoolExecutor
import threading
URL,SIZE=sys.argv[1],int(sys.argv[2])
tl=threading.local()
import http.client,ssl
def get(a,b):
    for k in range(5):
        try:
            r=urllib.request.Request(URL,headers={'Range':'bytes=%d-%d'%(a,min(b,SIZE)-1)}); return urllib.request.urlopen(r,timeout=30).read()
        except Exception as e: err=e; time.sleep(0.5*(k+1))
    raise err
def vi(b,i):
    s=r=0
    while 1:
        c=b[i];i+=1;r|=(c&127)<<s;s+=7
        if c<128:return r,i
def fields(b):
    i=0;n=len(b)
    while i<n:
        k,i=vi(b,i);w=k&7
        if w==0:v,i=vi(b,i)
        elif w==2:l,i=vi(b,i);v=b[i:i+l];i+=l
        elif w==1:v=b[i:i+8];i+=8
        else:v=b[i:i+4];i+=4
        yield k>>3,v
def blob(off):   # -> (type, blockdata, next offset)
    h=get(off,off+4096);n=struct.unpack('>I',h[:4])[0];d=dict(fields(h[4:4+n]));sz=d[3];s=off+4+n
    b=h[4+n:4+n+sz] if 4+n+sz<=len(h) else h[4+n:]+get(off+len(h),s+sz)
    return b,s+sz
def dec(b):
    d=dict(fields(b))
    if 1 in d:return d[1]
    if 3 in d:return zlib.decompress(d[3])
    raise Exception('comp %s'%list(d))
def block(off):
    b,nx=blob(off);raw=dec(b);st=[];gr=[]
    for k,v in fields(raw):
        if k==1:st=[x for _,x in fields(v)]
        elif k==2:gr.append(v)
    kind=None;W={};first=None
    for g in gr:
        for k,v in fields(g):
            if k==2:kind='n';break
            if k==1:kind='n';break
            if k==4:kind='r';break
            if k==3:
                kind='w';f={}
                for a,c in fields(v):
                    f[a]=c
                    if first is None and a==1:first=c
                    if a==1 and c not in WANT:break
                if f[1] in WANT:
                    def pk(x):
                        o=[];i=0
                        while i<len(x):q,i=vi(x,i);o.append(q)
                        return o
                    ks=pk(f.get(2,b''));vs=pk(f.get(3,b''));rf=[];p=0
                    for q in pk(f.get(8,b'')):p+=(q>>1)^-(q&1);rf.append(p)
                    W[f[1]]=({st[a].decode():st[c].decode() for a,c in zip(ks,vs)},rf)
                last=f[1]
        if kind!='w':break
    if kind!='w':return kind,None,None,nx,W
    return kind,first,last,nx,W
def sync(off):  # next blob start at or after off
    a=off
    while 1:
        d=get(a,a+160000)
        i=0
        while 1:
            i=d.find(b'\x0a\x07OSMData',i)
            if i<0:break
            if i>=4:
                n=struct.unpack('>I',d[i-4:i])[0]
                if 10<n<64:return a+i-4
            i+=1
        a+=160000-20
OUT={};IDX={}  # off->(first,last,next)
WANT=set()

import multiprocessing as mp,bisect
W0,W1=64673353620,95529185379
def probe(o):
    s=sync(o);k,f,l,nx,W=block(s);OUT.update(W);return s,k,f,l,nx
def work(a):
    ids,pts,n=a;WANT.update(ids);WANT.update(ALL);pts=list(pts)
    def find(w):
        for t in range(26):
            if w in OUT:return 1
            i=bisect.bisect_right(pts,(w,1<<62))-1
            if i<0:return 0
            f0,s0,e0,n0=pts[i];b=pts[i+1] if i+1<len(pts) else (1<<62,W1,0,0)
            if w<=e0 or n0>=b[1]:return 0
            fr=(w-e0)/max(1,b[0]-e0) if b[0]<1<<61 else .5
            g=n0+int((b[1]-n0)*min(.98,max(0.,fr)))-120000 if t%4!=3 else (n0+b[1])//2
            s=n0 if g<=n0 else sync(g)
            if s>=b[1]:s=n0
            k,f,l,nx,W=block(s);OUT.update(W)
            if k!='w':return 0
            q=(f,s,l,nx)
            if q not in pts:bisect.insort(pts,q)
        return -1
    with ThreadPoolExecutor(5) as ex:R=list(ex.map(find,ids))
    pickle.dump((OUT,pts),open('part%d.pkl'%n,'wb'));return len(OUT),R.count(-1),R.count(0)
ALL=[int(x) for x in open('ids.txt').read().split()]
def P(o):
    WANT.update(ALL);return probe(o),dict(OUT)
if __name__=='__main__':
    t=time.time()
    if not os.path.exists('pts.pkl'):
        with mp.Pool(16) as p:R=p.map(P,[W0+i*((W1-W0)//600) for i in range(600)],4)
        pickle.dump(sorted((r[0][2],r[0][0],r[0][3],r[0][4]) for r in R if r[0][1]=='w'),open('pts.pkl','wb'));print('pts',time.time()-t,flush=True)
    pts=pickle.load(open('pts.pkl','rb'));C=[ALL[i:i+12] for i in range(0,len(ALL),12)]
    J=[(c,pts,i) for i,c in enumerate(C) if not os.path.exists('part%d.pkl'%i)]
    with mp.Pool(14) as p:
        for i,r in enumerate(p.imap_unordered(work,J)):
            if i%8==0:print(i,len(J),r,round(time.time()-t),flush=True)
    O={}
    for i in range(len(C)):O.update(pickle.load(open('part%d.pkl'%i,'rb'))[0])
    pickle.dump(O,open('ways.pkl','wb'));print('found',len(O),len(ALL),flush=True)
