# real photographs to compare with, from Wikimedia Commons (free licences): PW=work python refs.py
#   -> work/ref/NN_topic.jpg and ref.json with title, author, licence (the pictures stay out of the repo; the list goes in the log)
import os,json,time,re,urllib.request as U,urllib.parse as P,urllib.error
W=os.environ['PW']+'/ref/';os.makedirs(W,exist_ok=True);UA={'User-Agent':'LandmarkRefFetcher/1.0 (offline 3D modelling reference)'}
Q={'street':('Tel Aviv street people walking',5),'promenade':('Tel Aviv promenade people',4),'market':('Carmel Market Tel Aviv people',3),'hand':('human hand palm back photograph',5),'fist':('hand fist photograph',2),'foot':('human foot barefoot photograph',3),'ear':('human ear close-up photograph',3),'eye':('human eye close-up brown',4),'nose':('human nose close up photograph',2),'lips':('human lips close up photograph',3),
 'skin':('human skin texture macro',3),'elderly':('elderly man portrait wrinkles',4),'curly':('curly hair woman portrait',3),'straight':('long straight hair woman back',3),'short':('short hair man portrait',3),'bald':('bald man portrait beard',2),'braid':('braid hair back',2),'ponytail':('ponytail hair',2),'jeans':('man t-shirt jeans standing',3),'dress':('summer dress woman street',3),'sneakers':('sneakers shoes worn street',2)}
def get(u):
    for k in range(12):
        try:return U.urlopen(U.Request(u,headers=UA),timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code!=429:raise
            time.sleep(max(60,int(e.headers.get('Retry-After') or 0))+15*k)
    raise OSError('429')
J=json.load(open(W+'ref.json')) if os.path.exists(W+'ref.json') else {}
for t,(q,n) in Q.items():
    have=sum(v['topic']==t for v in J.values())
    if have>=n:continue
    try:R=json.loads(get('https://commons.wikimedia.org/w/api.php?'+P.urlencode(dict(action='query',format='json',generator='search',gsrsearch=q+' filetype:bitmap',gsrnamespace=6,gsrlimit=n+5,prop='imageinfo',iiprop='url|extmetadata|size',iiurlwidth=640))))
    except Exception as e:print(t,e,flush=True);continue
    for p in sorted(R.get('query',{}).get('pages',{}).values(),key=lambda p:p['index']):
        i=p['imageinfo'][0];m=i['extmetadata'];lic=m.get('LicenseShortName',{}).get('value','?')
        if have>=n or p['title'] in J or i['width']<800 or not re.search('CC|Public|PD',lic):continue
        try:
            f=f'{t}{have}.jpg';open(W+f,'wb').write(get(i.get('thumburl') or i['url']));have+=1;J[p['title']]=dict(file=f,topic=t,licence=lic,author=re.sub('<[^>]+>','',m.get('Artist',{}).get('value',''))[:60].strip());json.dump(J,open(W+'ref.json','w'),ensure_ascii=False,indent=1);print(f,lic,flush=True)
        except Exception as e:print(t,e,flush=True)
        time.sleep(8)
    time.sleep(8)
print('DONE',len(J),flush=True)
