# real photographs to compare with, from Wikimedia Commons (free licences): PW=work python refs.py
#   -> work/ref/NN_topic.jpg and ref.json with title, author, licence (the pictures stay out of the repo; the list goes in the log)
import os,json,time,re,urllib.request as U,urllib.parse as P,urllib.error
W=os.environ['PW']+'/ref/';os.makedirs(W,exist_ok=True);UA={'User-Agent':'LandmarkRefFetcher/1.0 (offline 3D modelling reference)'}
Q={'tee':('man wearing plain t-shirt standing outdoors',3),'jeans':('man wearing t-shirt and jeans standing full length',4),'shirt':('man button shirt street photograph',3),'jacket':('man light zip jacket street portrait',3),'shorts':('man wearing shorts walking street',3),'tank':('man tank top street',2),'skirt':('woman wearing skirt street walking',3),'dress':('woman summer dress walking street',3),'belt':('leather belt jeans waist',2),'sneakers':('sneakers on feet street',2),'sandals':('leather sandals on feet',2),
 'street':('Rothschild Boulevard Tel Aviv pedestrians 2019',3),'market':('Carmel Market shoppers 2018',3),'hand':('back of human hand photograph',4),'curly':('woman with curly hair portrait photograph',3),'straight':('woman long straight hair from behind',3),'short':('man short haircut side view portrait',3),'braid':('hair braid from behind',2),'ponytail':('woman ponytail side view',2),'bald':('bald man portrait beard',2),
 'eye':('human eye brown iris macro',3),'lips':('human lips close-up',3),'ear':('human ear close-up',2),'foot':('human feet barefoot standing',2),'elderly':('elderly man portrait wrinkles face',3),'skin':('human skin pores macro',2)}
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
