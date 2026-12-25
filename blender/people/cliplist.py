# what fight_clips.py cuts: name, source (c: a CMU recording, frames at 120 a second; g: a clip of the library), from, to;
# hit: the blow's frame, by: the bone it lands with (the clip faces its way), loop: frames blended to meet the start
c='c'
CLIPS=[
 (('Guard',c,'14_03',1831,1951),dict(loop=14,key=1761,by='hand_R')),
 (('Jab',c,'14_03',1096,1142),dict(hit=1126,by='hand_L')),
 (('Cross',c,'14_03',1134,1206),dict(hit=1152,by='hand_R')),
 (('Hook',c,'14_03',5379,5452),dict(hit=5397,by='hand_L')),
 (('Heavy',c,'14_01',4452,4562),dict(hit=4487,by='hand_R')),
 (('Kick',c,'135_04',538,668),dict(hit=584,by='foot_L')),
 (('KickLow',c,'111_19',690,836),dict(hit=768,by='foot_R')),
 (('Round',c,'135_07',62,196),dict(hit=117,by='foot_R')),
 (('Hook2','g','ual2','Melee_Hook'),dict(face='start')),
 (('HitHead','g','ual1','Hit_Head'),dict(face='start')),
 (('HitChest','g','ual1','Hit_Chest'),dict(face='start')),
 (('Knock','g','ual2','Hit_Knockback_RM'),dict(face='start')),
 (('Back',c,'76_11',84,372),dict(face='mid')),
 (('Cower',c,'76_04',110,410),dict(face='end')),
 (('Duck',c,'76_03',444,600),dict(face='start')),
 (('UpFront',c,'140_01',150,606),dict(face='end')),
 (('UpBack',c,'140_08',236,664),dict(face='end')),
 (('UpSide',c,'140_03',150,600),dict(face='end')),
 (('Bump',c,'22_12',0,200),dict(face='end')),
 (('Land','g','ual1','Jump_Land'),dict(face='start')),
 (('Push','g','ual1','Push_Loop'),dict(face='start')),
]
