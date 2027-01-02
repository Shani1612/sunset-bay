// What each gun does to a body, and what each part of a body takes: every number of the wounds, in one place to tune (the code that uses them: gore.js).
// Where the numbers come from and why: DAMAGE_LOG.md.
window.DMG={
  // a part: he its name; mul how many times the damage counts for the man's life (100); hp how much it takes before it fails him (a leg that gives way,
  // an arm that hangs); tear how much tearing takes it off (none: it never comes off)
  zones:{
    head:{he:'ראש',mul:6,hp:15},neck:{he:'צוואר',mul:3,hp:25},chest:{he:'חזה',mul:1.35,hp:80},belly:{he:'בטן',mul:1,hp:80},pelvis:{he:'אגן',mul:.9,hp:90},
    arm:{he:'זרוע',mul:.55,hp:60,tear:120},fore:{he:'אמה',mul:.45,hp:50,tear:85},hand:{he:'כף יד',mul:.35,hp:28,tear:42,fingers:22},
    thigh:{he:'ירך',mul:.75,hp:75,tear:150},calf:{he:'שוק',mul:.55,hp:55,tear:105},foot:{he:'כף רגל',mul:.4,hp:40,tear:60}},
  // a gun: dmg a bullet's damage close by; near metres with all of it, far where only min of it is left; push the speed (m/s) a bullet gives the body it
  // drops, close by; pNear, pFar, pMin the same for the push; tear a bullet's tearing up to tNear metres, none from tFar on; hole the wound's size (m),
  // exit: how often it goes out at the other side; out that wound's size; blood the drops of a hit; mist the fine spray
  guns:{
    pistol:{dmg:33,near:12,far:60,min:.5,push:.42,pNear:10,pFar:45,pMin:.5,tear:0,tNear:0,tFar:0,hole:.0075,exit:.55,out:.012,blood:7,mist:.5},
    smg:{dmg:23,near:10,far:50,min:.45,push:.30,pNear:8,pFar:35,pMin:.4,tear:0,tNear:0,tFar:0,hole:.007,exit:.5,out:.010,blood:5,mist:.4},
    rifle:{dmg:46,near:40,far:150,min:.65,push:.85,pNear:25,pFar:100,pMin:.55,tear:26,tNear:5,tFar:10,hole:.0065,exit:.95,out:.026,blood:13,mist:1},
    shotgun:{dmg:17,near:6,far:35,min:.3,push:.34,pNear:5,pFar:22,pMin:.25,tear:22,tNear:3,tFar:4.6,hole:.008,exit:.15,out:.012,blood:4,mist:.35}},
  // what a wound does to one who lives on: pace the most he can go (m/s; a healthy man flees at 3.4 to 4.6), bend how far he is doubled over (radians), hold: a hand stays on it
  after:{thigh:{pace:.95,bend:.34,lean:.14,hold:1},calf:{pace:1.15},foot:{pace:1.3},pelvis:{pace:1,bend:.34,hold:1},belly:{pace:1.25,bend:.52,hold:1},chest:{pace:1.6,bend:.30,lean:.14,hold:1},
    neck:{pace:1.5,bend:.16,lean:.10,hold:1},arm:{pace:3.3,lean:.07,hold:1},fore:{pace:3.5,hold:1},hand:{pace:3.7,bend:.12,hold:1}},
  legs:.55,       // (both legs: hardly)
  // (a gun that is not here, and a blast)
  other:{dmg:30,near:10,far:60,min:.5,push:.4,pNear:10,pFar:40,pMin:.5,tear:0,tNear:0,tFar:0,hole:.0075,exit:.3,out:.012,blood:6,mist:.5},
  // the whole push is held to this (m/s), so nobody flies
  pushMax:3.1,
  // how much there may be at once: a computer, a phone
  most:{bodies:[8,4],parts:[10,4],splats:[240,90],pools:[12,6],drops:[170,70],wounds:[12,6]},
  // seconds: a splash on the ground, a pool, and a body lying with nobody near (metres)
  last:{splat:95,pool:150,body:70,away:38}};
