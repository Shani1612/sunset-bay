# (parked: people from CC-BY scans; stopped when the user asked for one man built by hand. game.patch is the game side.)
# every person: how they are packed (height, which recorded clips, arms that stay as scanned) and textured
#  skin: sex,template for skin.py (none: the scan came with a skeleton)   waist: where the top ends, of the height
#  tol: how far a texel's colour may be from the garment's (top, bottom, shoes) and still be dyed
#  dye: the other colours each garment is seen in (the scan's own is always one)   fix: marks painted out (see tex.py)
SUIT=['#23262d','#2c3347','#3a2f2a','#4a4d52'];JEAN=['#4a6288','#33425c','#6d87a8','#2a2d33','#7d8794','#5b4b3c'];TEE=['#f1efe9','#24344f','#8c3b34','#5f7d6b','#d9a93f','#4a7ba6','#2a2c31','#c98a78','#7d8f4a','#b9b2c8'];BLOUSE=['#f0e6d6','#c9604f','#3e6f86','#d8b24a','#8fae9a','#d9a5a5','#3a3f52','#7a5a7e'];SNK=['#f2f1ec','#2c2f35','#7e8fa6','#8c5a44'];PANT=['#b59f7c','#2f3440','#6b6250','#8a8c90','#4b2f34','#d3c9b4']
P={
'eric':dict(h=1.83,idle=0,walk=0,talk=0,waist=.545,dye=[['#5a4636','#39507a','#6b2f38'],SUIT,['#5a3a26']],tol=[26,26,40]),
'nathan':dict(h=1.79,idle=1,walk=2,talk=1,look=1,waist=.545,dye=[TEE,JEAN,['#8d9097','#5a3a26']],tol=[34,60,30],fix=['shoes']),
'manuel':dict(h=1.84,idle=3,walk=3,talk=2,waist=.54,dye=[TEE,JEAN,SNK],tol=[40,60,40]),
'carla':dict(h=1.69,idle=0,walk=0,waist=.555,dye=[['#7a2235','#2f4a66','#8a7a5e','#3f5a4c'],['#6a6f86','#9a8672','#5a3f46'],['#7a2235','#a88a68']],tol=[30,60,40]),
'claudia':dict(h=1.74,idle=1,walk=2,talk=1,waist=.565,dye=[BLOUSE,PANT,['#23252b','#8c3b34']],tol=[34,34,40]),
'sophia':dict(h=1.69,idle=2,walk=1,talk=2,look=1,waist=.55,dye=[BLOUSE,JEAN,['#23252b','#7a5236']],tol=[34,60,34]),
'ryan':dict(skin=('M','nathan'),h=1.78,idle=2,walk=3,look=1,waist=.445,dye=[TEE,['#4a5140','#33415a','#8b7a5e','#6c6f73'],SNK],tol=[40,34,60],fix=['print','slipon','shorts']),
'afman':dict(skin=('M','nathan'),h=1.8,idle=1,walk=1,talk=1,waist=.47,dye=[['#e8d9b0','#b9d2dc','#e3b6a2'],['#d9cdb6','#3a4a63','#7d8f4a','#c98a78'],SNK],tol=[80,34,60],fix=['shoes']),
'hoodie':dict(skin=('M','eric'),h=1.77,idle=3,walk=4,hold='R',waist=.55,dye=[TEE,JEAN,['#8a5c3a']],tol=[34,60,40],fix=['bright']),
'bizman':dict(skin=('M','eric'),h=1.76,idle=1,walk=4,hold='LR',waist=.55,dye=[['#2c3a52','#6b2f38','#3f5a4c','#2a2c31','#c9b48a'],['#33415a','#6b6250','#8a8c90','#4b3a30'],['#5a3a26']],tol=[30,36,40]),
'blackph':dict(skin=('M','eric'),h=1.86,idle=0,walk=5,hold='LR',talk=2,waist=.44,dye=[SUIT,SUIT,['#4a3222']],tol=[24,26,40],suit=1),
'dennis':dict(skin=('M','eric'),h=1.81,idle=1,walk=1,hold='R',waist=.475,dye=[SUIT,SUIT,['#4a3222']],tol=[22,26,40],suit=1),
'clean':dict(skin=('M','manuel'),h=1.7,idle=2,walk=5,talk=1,waist=.455,dye=[['#8b8d92','#2a2c31','#3f5a4c','#6b2f38','#c9b48a','#33415a'],JEAN,SNK],tol=[42,60,50],fix=['hoodie','cap']),
'lensc':dict(skin=('F','sophia'),h=1.71,idle=4,walk=1,waist=.585,dye=[['#6b2f38','#33415a','#5a6256','#8a7a78','#c9beb0'],['#2b2f38','#4a5140','#5a4636'],['#5a3a26']],tol=[26,26,30],fix=['lift']),
'mei':dict(skin=('F','claudia'),h=1.64,idle=0,walk=2,hold='R',talk=1,waist=.535,dye=[['#f0e6d6','#d9a5a5','#8fae9a','#e0c878'],['#33415a','#5a4636','#6c6f73'],['#7a2235']],tol=[34,26,40]),
'stephanie':dict(skin=('F','sophia'),h=1.63,idle=3,walk=5,hold='LR',waist=.59,dye=[['#1f2126','#b8412f','#6f9184','#dba63a','#7a5a7e'],JEAN,['#2c2f35','#c98a78']],tol=[40,60,50]),
'kanistra':dict(skin=('F','sophia'),h=1.67,idle=1,walk=3,hold='LR',look=1,waist=.585,dye=[['#cfe0e4','#d8c89a','#b9c9a8','#b8a6c8'],['#2f3a52','#2a2d33','#8a8c90'],['#23252b','#8a5c3a']],tol=[46,50,40]),
'afwoman':dict(skin=('F','sophia','skirt'),h=1.62,idle=2,walk=4,hold='LR',waist=.30,dye=[['#6b2f38','#2f5a4c','#5e4f7a','#8a5c3a'],[],['#23252b','#c9a14a']],tol=[24,24,40],dress=1),
}
