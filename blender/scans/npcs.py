# the garments' colours and the lists of dyes into npcs.json again (after tex.py or people.py, without packing)
from lib import *
from people import P
p=HERE+'/../../city/assets/npc/npcs.json';D=json.load(open(p))
for v in D.values():
    if v.get('scan'):v['own_col']=json.load(open(W+f"/tex/{v['tex']}.json"));v['dye']=P[v['tex']]['dye']
json.dump(D,open(p,'w'),separators=(',',':'))
