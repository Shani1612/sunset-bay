import json,urllib.request,sys,os
from concurrent.futures import ThreadPoolExecutor
H={'User-Agent':'LandmarkRefFetcher/1.0 (offline 3D modelling reference)'}
def g(u):return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60).read()
def one(n):
    d=json.loads(g('https://api.polyhaven.com/files/'+n));o=[n]
    for k,s in (('Diffuse','d'),('nor_gl','n'),('Rough','r')):
        if k in d:
            r='1k' if '1k' in d[k] else sorted(d[k])[0];f=d[k][r].get('jpg') or d[k][r].get('png');open('%s_%s.jpg'%(n,s),'wb').write(g(f['url']));o.append(s)
    i=json.loads(g('https://api.polyhaven.com/info/'+n));o.append(i.get('dimensions'));return o
with ThreadPoolExecutor(5) as e:
    for r in e.map(one,['cotton_jersey','denim_fabric','stretch_poplin','waffle_pique_cotton','jogging_melange','fabric_leather_01','gingham_check','rough_linen','scuba_suede','poly_wool_herringbone']):print(r)
