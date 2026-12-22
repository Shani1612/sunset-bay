# out/hum.glb -> city/assets/player.glb: the pictures without alpha as JPEG, the unused bytes dropped
import json,struct,io,os,sys
from PIL import Image
SRCD=os.path.dirname(os.path.abspath(__file__));HERE=os.environ.get('PEOPLE_WORK',SRCD);b=open(HERE+'/out/hum.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:];V=J['bufferViews'];N={}
CUT={'brow','lash','strand'};SZ={'skin':2048,'skin_n':2048,'cloth':1024,'cloth_n':1024,'eye':512,'teeth':256,'tongue01_diffuse':256,'shoes':512,'shoes_n':512,'skin_r':1024,'brow':512,'lash':512}
for i in J['images']:
    v=V[i['bufferView']];o=v.get('byteOffset',0);m=Image.open(io.BytesIO(B[o:o+v['byteLength']]));k=i['name'];s=SZ.get(k)
    if s and m.size[0]>s:m=m.resize((s,s*m.size[1]//m.size[0]),Image.LANCZOS)
    f=io.BytesIO()
    if k in CUT:m.save(f,'PNG',optimize=True)
    else:m.convert('RGB').save(f,'JPEG',quality=86 if k!='skin_n' else 80,subsampling=0 if k.endswith('_n') else 2,optimize=True);i['mimeType']='image/jpeg'
    N[i['bufferView']]=f.getvalue();print(k,m.size,len(f.getvalue())//1000,'KB')
out=bytearray()
for k,v in enumerate(V):
    while len(out)%4:out.append(0)
    d=N.get(k) or B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']];v['byteOffset']=len(out);v['byteLength']=len(d);out+=d
while len(out)%4:out.append(0)
J['buffers'][0]['byteLength']=len(out);js=json.dumps(J,separators=(',',':')).encode();js+=b' '*(-len(js)%4);p=SRCD+'/../../city/assets/player.glb'
open(p,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(out))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(out),0x4E4942)+bytes(out));print(os.path.getsize(p)/1e6,'MB')
