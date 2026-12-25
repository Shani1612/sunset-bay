# what fight_clips.py cuts: name, source (c: a CMU recording, frames at 120 a second; g: a clip of the library), from, to;
# hit: the blow's frame, by: the bone it lands with (the clip faces its way), loop: frames blended to meet the start
c='c'
CLIPS=[
 (('Guard','r','ual1','Guard'),dict(face='as',loop=1)),
 (('Jab','g','ual1','Punch_Jab'),dict(face='as',hit=6,fist=1,box=1,warp=[(0,0),(.1,.07),(.2,.2),(.34,.25),(.5,.38),(.87,.62)])),
 (('Cross','g','ual1','Punch_Cross'),dict(face='as',hit=8,fist=1,box=1,warp=[(0,0),(.12,.1),(.33,.267),(.5,.34),(.7,.5),(1,.76)])),
 (('Hook','r','ual1','Hook'),dict(face='as')),
 (('Upper','r','ual1','Upper'),dict(face='as')),
 (('Heavy','r','ual1','Heavy'),dict(face='as')),
 (('Body','r','ual1','Body'),dict(face='as')),
 (('KickLow','r','ual1','KickLow'),dict(face='as')),
 (('Cover','r','ual1','Cover'),dict(face='as',loop=1)),
 (('RHead','r','ual1','RHead'),dict(face='as')),
 (('RSide','r','ual1','RSide'),dict(face='as')),
 (('RGut','r','ual1','RGut'),dict(face='as')),
 (('RLeg','r','ual1','RLeg'),dict(face='as')),
 (('RPush','r','ual1','RPush'),dict(face='as')),
 (('Fall','g','ual1','Death01'),dict(face='as',trim=(0,54))),
 (('Kick',c,'135_04',538,668),dict(hit=584,by='foot_L')),
 (('Round',c,'135_07',62,196),dict(hit=117,by='foot_R')),
 (('Knock','g','ual2','Hit_Knockback_RM'),dict(face='start')),
 (('Cower',c,'76_04',110,410),dict(face='end')),
 (('Duck','r','ual1','Duck'),dict(face='as')),
 (('UpBack','g','ual2','LayToIdle'),dict(face='as')),
 (('UpFront',c,'140_01',150,606),dict(face='end')),
]
