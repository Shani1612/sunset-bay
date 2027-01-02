# Sunset Bay

A browser open-world game set in Tel Aviv at real scale: https://shani1612.github.io/sunset-bay/

The game is `city/index.html` (three.js r128, one script); its models are made in Blender by `blender/make_*.py` into
`city/assets/`. Notes for working on it: `CLAUDE.md` and `city/CLAUDE.md`. Map data: (c) OpenStreetMap contributors (ODbL).

The earlier games (the first street, then the invented city with its highway, trains, airport, farms, police and
robberies) were taken out; they are only in the git history. The sections below tell how what is still in the game was made.
`city/assets/streetbits.glb` holds the few models kept from them: the lamp, traffic light, hydrant, bin, bench, shrubs, palms.

## v56: phones, a jet ski and fireworks

- **Phones** (`MOBILE` only; the desktop is unchanged). Measured with `tools/test/cg_prof.js` (a CPU profile per frame)
  and `tools/test/cg_draws.js` (draw calls by object), both with `MOB=1`. In the street view, draws per frame went
  from 1,347 to about 1,050, and the main pass from 849 to about 700.
  - The sun's shadow box is 52 m (`SH_EXT`, 75 m on a desktop). Each quality level has 72% of the buildings' detail
    distance and 80% of the trees'.
  - The far regions are 840 m wide (420 m on a desktop), and a region of over 30 chunks is split. The small metal
    details (`DET`: doors, frames, shutter boxes, roof units) share one material.
  - In `instancedM`, small instanced things (under 2.4 m across) cast no shadow, and everything instanced is drawn
    to 70% of its distance.
- **Jet skis** (`buildJetSkis`, `jsStep`): three at the water's edge in front of the start. F gets on and off; you
  can only get off slowly, near the shore.
  - Controls: W throttle, S brake and reverse, A/D steer (touch: the stick).
  - It slides in the turns, lifts its nose, leans in, and throws up spray (one `Points` cloud).
  - The breakwater, the markers, the boats and the swimmers are in its way.
  - The rider sits in the car pose, with the knees bent down (`jsStraddle`).
  - The chase camera stays low over the water. The police can't follow you onto the sea.
  - Test: `tools/test/jetski_test.js`.
- **Fireworks** (`updateFireworks`): at night, a show of 70 s every two minutes (the first starts within 20 s of
  dark), the rockets going up from the breakwater.
  - Seven kinds of shell: peony, two-colour peony, ring, gold willow, glitter, crossette, and a heart turned to the
    beach. The last 8 s are a finale.
  - It is one additive `Points` cloud (3,200 points, 1,600 on phones), so the bloom makes it glow.
  - Each boom is heard after its light, by the distance.
- **The phone's screen** (after a player's screenshot):
  - **Buttons by mode** (`touchButtons`): on foot, jump, run and punch; in a car, the horn and the indicators, in a
    row along the bottom below the car; flying, the throttle.
  - **The big button's label** says what it does now: צא, רכב, אופנוע, מטוס or רכבת.
  - **Speedometer:** it now sits above the joystick.
  - **Quality** climbs back once a phone holds its frame rate. Before, it stuck at the lowest level. The work limit
    for a raise is now 75% of the frame, up from 45%.
  - **Sharpness:** the pixel ratio never goes below 1, and the shadow map is up to 1536.

## v45: umbrellas in the rain

- In rain (`WX.rain` over 0.22), about 60% of the people outside walk under an umbrella: an 8-gore scalloped canopy
  on a shaft, held in the right hand over the head, tilted a little, in one of ten colours kept per person. All of
  them are one instanced mesh (one draw call, plus its shadow), for the people within 120 m who are drawn this frame
  and are outside: not sitting, lying, riding, fighting or busy at a task. Off at the lowest quality level.
- (The cars' brake lights and indicators, dust and wet beads on the paint came earlier: see "The city's cars" and
  v43.)

## v44: vegetation and ground

- **Street trees** (`blender/make_trees.py`: `Ficus`, `Jacaranda`, `Plane`, each with a near and a far version): the
  city's street, plaza, courtyard and park trees are now these, picked by each tree's place (half ficus, the rest
  jacaranda and plane trees), instead of the old round-crowned `Tree0`/`Tree1` (still in palms.glb for the farms).
  Their crowns are many small leaf-card clusters (the treekit pipeline the country's trees use), in the wind. The
  jacaranda's clusters carry lilac flowers.
- **Small green life** (`buildCityVeg`, `VEG`):
  - weeds in the joints: where the pavement meets the kerb and at the foot of the facades, in clumps of one to three;
  - dry leaves fallen round each tree (fewer away from its trunk) and round the palms' feet; a weed in most tree pits;
  - the park's lawns in blades: a field of 96 × 96 tufts 0.5 m apart, wrapped round the camera in the vertex
    shader and shown only on a lawn (its rectangles a uniform) within 22 m.
  - The weeds and leaves are two static meshes whose cards shrink away by distance in the vertex shader (no work
    a frame); none at the last quality level. No weed stands on the asphalt (checked over all 14,000).
- **Auto quality** (from the user's report: the game fell to the last level, without the light's effects, at 45 fps):
  on a computer the picture comes before the frame rate. Down a level only below 40 fps, to the last level only
  below 28; up above 55 (from the last level above 36). A level that fails within 12 s of a raise is not tried again
  for 3 minutes (6, 9...), so the effects don't flick on and off.

## v43: materials and surfaces

- **Side windows** (`sideWinMat`): the side walls' small windows were flat black squares. They are now frosted glass
  in a white or dark frame, two sashes in most, some tilted open (a dark slot at the top), a third lit warm at night.
  They use the flats' pane data (`paneInfo(geo, side)`: a side window's width runs along z). No new draw calls.
- **Walls** (`wallWear`, with a per-building tag `bldC` from `bldTag`, hashed from the building's place so the
  city's random draws are unchanged):
  - each building its own tint (warmer, cooler or greyer) and age;
  - the traffic's soot on the ground floors;
  - stains running down from the parapet, in uneven tongues.
- **Roads** (`roadWear`, `paintWear`):
  - the markings worn in the tyres' tracks and patchy along the street, the asphalt's grain showing through
    (the paint is drawn blended, with no depth write);
  - dust and grit along the kerb, a few dry leaves, and a storm drain's iron grate every 23 m or so.
- **Near cars' paint** (`carPaintLook`, desktop): road dust on the sills, bumpers and wheel arches, dulling the
  lacquer (each car its own share, `c.dirt`); in the rain, beads of water on the lacquer, each a glint.
- **Glass towers** (`towerGlass`): a grey-blue glass that takes its colour from the sky (it was a saturated blue),
  each 1.5 × 3.6 m panel a hair off true, so the reflection breaks from panel to panel.
- **Fix (v42's AO):** on ground seen at a glancing angle near the camera, the depth's steps made rows of false
  shade. The normal now comes from a 2-pixel baseline and the occlusion needs a higher rise the more glancing the
  surface.

## v42: real light and shadow

- **Ambient occlusion** (`PP.M.ao`, in the v41 post chain):
  - The scene's MSAA target now carries a depth texture (in r128 the depth is resolved with the colour).
  - At half resolution, for each pixel: its position and normal from depth, then 12 points in a 1.4 m half-ball.
    Each occluder counts by how far it rises above the pixel's own plane (SAO style), so a flat road never shades
    itself, and anything more than 2.2 R away doesn't count (no ring behind a near car).
  - Two depth-aware blurs. It fades out from 60 to 160 m.
  - In the comp it is weaker in direct sun.
  - `?ao=0` turns it off; `?ao=dbg` shows it alone.
- **Far shadows** (`FARSH`, `SUNFAR`, `farShadow`):
  - A second 2048 map (1024 on phones) over 1.36 km ahead of the camera, of the buildings' boxes only (collected in
    `bldAdd`; not the turbines or the masts).
  - It is drawn from a scene of its own by a light that shares `SUNFAR`'s shadow object, so the near map never sees
    the boxes.
  - It refreshes when the camera moves 70 m or the sun moves a quarter of a degree, at most twice a second.
  - The light chunk (`lights_fragment_begin`) takes the near shadow inside its map and fades to the far one past its
    edge (`sunShadow2`); the far light gives no light of its own.
  - `?farsh=0` turns it off; `?farsh=dbg` shows the far map alone.
- **Bounced light** (`BOUNCE`): a light without shadows, from below and opposite the sun, in the colour of warm
  stone times the sun's. Balcony undersides, awnings and the shaded side of a street take light from the sunlit
  street.
- **Real contrast:** sun 3.2 (from 2.7) and sky light 0.8 (from 1.0). The shade is now clearly darker than the sun
  (it used to be about the same).
- **Eye adaptation** (`PP.M.lum`): the picture's average brightness, eased over about a second into a 1×1 half-float
  target. The picture is scaled by 0.86–1.28 by day and less at night. `?adapt=0` turns it off.
- **Haze toward a low sun:** in the comp, the distant air toward the sun brightens in its colour (Mie), strongest at
  sunset.
- **Cost:**
  - 4 more full-screen passes. By `ppRender` the heavy views stay at 781–850 calls.
  - The JS time is unchanged (`cg_perf` 4.67, 4.87 and 4.06 ms).
  - The far map costs one draw on refresh only.

## v41: a real sky, weather and a cinematic camera

- **Sun path** (`sunAt`, `SKY`):
  - The sun rises ENE, peaks at about 62° in the south at 12:45, and sets WNW over the sea at about 19:45.
  - The game starts at 14:30. One game hour lasts 2 real minutes, so the sunset comes after about 9 minutes.
    `?hour=19` starts at that hour.
  - **N** or the button by the clock cycles sunset (19:00), night (21:30) and day (14:30), and the clock runs
    fast to the new time.
  - The shadow light stays at least 7° up; the sun disc follows the true sun.
  - `applySky` blends the colours of the sun, hemi light, fog, sea and exposure for each elevation (golden hour,
    sunset, night) and for the weather.
- **Sky shader:**
  - the sunset palette and the Belt of Venus;
  - a big reddened disc and clouds lit pink and gold from below;
  - overcast and storm decks, a rainbow at 42° as the weather clears, the lightning flash;
  - the v40 night sky, now with the moon on its own arc.
- **Real reflections** (`ENVS`): a cube camera renders only the sky (256 px, 128 on phones) when it changes, at
  most every 0.5 s, so windows, cars and the sea reflect the sunset or the storm.
- **Weather** (`WX`):
  - The states run clear, cloudy, rain, storm and clearing, each lasting a few minutes; rain is about a fifth of
    the time.
  - **T** or the ☁️ button cycles auto, clear, rain and storm. `?weather=rain|storm|clear` sets it.
  - Fog closes in, the sun dims and the sea darkens and roughens. The trees sway harder (`uWindK`) and cars turn
    their lights on.
- **Rain** (`RAIN`):
  - 12000 streaks (4000 on phones) wrapped around the camera, plus 700 splashes;
  - `rainOcc`, a depth map from above (128 m, redrawn when the camera moves 30 m or every 6 s), stops rain
    under roofs, awnings and bridges.
- **Wet ground** (`WETU`, `wetMat`):
  - streets, pavements and the asphalt of the highway, bridges and lay-bys darken and turn glossy;
  - puddles become mirrors with ripple rings; the ground dries slowly after the rain.
  - No new draw calls.
- **Light streaks** (`WREF`): street lamps, masts and car lights leave long reflections on the wet road (1 draw
  call).
- **Lightning and sound:**
  - storm flashes with double flickers, and branching bolts that mostly fall in view, 0.6–1.6 km away;
  - thunder delayed by distance, and a rain hiss (WebAudio).
- **Cinematic camera** (`PP`, WebGL2 desktop only; `?pp=0` turns it off; QL levels 0–1 full, 2–3 bloom, 4 off):
  - an MSAA scene target, then bloom (dual-filter blur), sun shafts (the top level only), drops on the lens in
    rain, a colour grade for each mood (warm at sunset, cool in a storm, blue at night), a vignette and grain.
  - It adds about 14 full-screen draws.
- **Cost** (`cg_perf` street, high, sea):
  - default: 799, 524, 585 calls;
  - sunset 780, 530, 606; storm 816, 540, 605.
  - The JS time sits at 4.5–4.9 ms under the software GPU; each PP pass costs about 0.005 ms of JS.
- **Checks:** a soak of 20000 `nightFrame` steps (every state appears, no NaN, the flash stays ≤ 1);
  `grass_audit`, `train_test` and `gse_soak` are unchanged.

## The city's cars (`city/assets/cars.glb`)

Three original cars, with no brand or model copied, built in Blender from code by `blender/make_cars.py`:

| | Hatchback (`hatch`) | Sedan (`sedan`) | Crossover (`suv`) |
|---|---|---|---|
| Length × width × height | 4.05 × 1.75 × 1.46 m | 4.65 × 1.80 × 1.45 m | 4.50 × 1.86 × 1.66 m |
| Wheelbase, track | 2.58, 1.52 m | 2.70, 1.56 m | 2.68, 1.60 m |
| Overhangs (front, rear) | 0.80, 0.67 m | 0.92, 1.03 m | 0.92, 0.90 m |
| Tyres | 195/55 R16 | 205/55 R16 | 225/60 R17 |
| Ground clearance | 0.16 m | 0.16 m | 0.20 m |
| Wheels | five double spokes | ten spokes | five wide spokes |

```
blender -b -P blender/make_cars.py -- city/assets [--only hatch,sedan,suv] [--renders DIR] [--quick]
```

- **The body** is a subdivision surface over a control cage: rings of points at stations along the car, from the
  middle of the underside up the side to the middle of the roof. The cage's rows are the body's lines (the sill, a
  character line, the shoulder, the windows' seals, the roof rail), as sharp creases. Each face knows its zone (hood,
  windscreen, window, pillar...), so glass, paint and black trim follow the window outlines exactly.
- **The wheel arches** are cut out with cylinders sized to the tyre, with a gap of 4.7–5.5 cm, and the wells are
  deep enough for the tyre at full lock. Around the cuts the panels keep the smooth body's normals.
- **The details** are drawn onto the body's surface by projection, just above it. Lamps, grilles and fog-lamp bezels
  are meshed along their outlines (their columns run from the outline's bottom to its top), so their edges are
  smooth curves, and so are the bands inside them (the light strip, the brake bar):
  - headlamps (a dark lens, a light strip, a projector, an amber indicator) and wrap-around tail lamps (tail,
    brake, indicator, reverse);
  - grilles, fog lamps, the bumpers' black parts, recesses for the number plates;
  - the panel gaps, the handles, the mirrors with their indicators, the wipers;
  - a spoiler, roof rails and arch trims for the crossover, and an antenna.
- **The cabin:** an inner skin under the panels (a light headliner above the windows), the floor, the dashboard with
  the instruments and a screen, the steering wheel and column, two seats, a console with a gear lever, the rear
  bench, a parcel shelf and the mirror. It is fitted to the game's drivers:
  - the script poses the player and the eight people in their Drive animation, as the game seats them;
  - the seat's height is where the longest legs' heels rest on the floor;
  - the steering wheel (41 cm, leaning back 15°) is placed nearest to all their hands.
- **The driver's door** (on the left, as in Israel) is cut out of the body along its lines: around the front arch,
  along the sill and the B-pillar, and above the window's foot with the glass and its frame. Its gap is 4.4 mm all
  round. It has an inside panel with an armrest and a handle, and seals on its edges. It carries its mirror and
  handle, and turns 65° on a hinge at its front edge. The opening has jambs with a seal lip.
- **Three levels of detail:**
  - **The near model:** about 45–55 thousand triangles with the cabin, plus 4.6 thousand per wheel.
  - **The far model (LOD1):** the cage subdivided once, lighter details and wheels, and a simple cabin. About 11–13
    thousand triangles, and its wheels are part of it.
  - **The farthest (LOD2):** the same shape, paint and glass with fewer faces, about 3.7–4.4 thousand triangles.
- **Materials for the game:**
  - `Paint`: each car's colour.
  - `Glass`.
  - `Trim`: everything else, from an 8×8 atlas of colour, roughness and metalness. (The atlases' colour space is set
    before their pixels are written: setting it afterwards turns a generated image black in Blender, which until
    now left the trim, the cabin and the lamps' lenses black and glossy in the game.)
  - `Lamps`: one texel per lamp function, which the game lights per car.
  - `Plate`: where the game puts the number plates.

The script checks every car, and `city/assets/cars_report.json` holds the results (it fails a car on any problem):

- **Dimensions:** length, width, height, overhangs, wheelbase, track and clearance, against the table, within 1 cm.
- **Wheels:**
  - each tyre at least 1.5 cm from the body at every steering angle up to full lock (0.58 rad), at rest and pushed
    up to the suspension's bump stop (2.3, 2.6 and 3.1 cm, the travel the game allows);
  - no tyre sticking out of the body.
- **The mesh:**
  - no degenerate faces;
  - the closed body faces outwards (a positive volume);
  - the details on the body lie 0.8–6.5 mm above it (not sunk in, not floating);
  - nothing of the cabin, near or far model, sticks out of the body (by an odd number of crossings along three
    rays from each point);
  - no rays from inside the cabin escaping (with the door's gap counted as sealed).
- **The door:**
  - its gap is 3–6 mm;
  - it swings to 65° without touching the body, its details or the cabin.
- **The drivers:** for the player and each of the eight people at the wheel:
  - at least 3 cm of head room;
  - nothing of them inside the dashboard, the door, the headliner or the steering wheel;
  - both hands within 6 cm of the rim.
- **The lamps:** every function is there, on its side and at its end (the left indicator on the left, in front,
  behind and on the mirror).

**In the game** (`city/index.html`):
- **Detail:** cars use the near model within 35 m (25 m on phones; less at lower quality, see *Frame rate*). Further
  away, every car of a model is one instance of its far model, with its paint as the instance's colour (one draw call
  per part for all of them), and only those in view or in the sun's shadow box are drawn. From about 3 times that
  distance the far model's lighter version (LOD2, about 3.7–4.4 thousand triangles) is used, with the same paint and
  glass, so a far car looks like a near one. None beyond 330 m.
- **Lamps:** running lights, faint tail lights, brake lights, reverse lights, and indicators blinking at 1.5 Hz.
- **Indicators:**
  - Traffic picks its next turn when it enters a street and signals for the last 30 m before the turn and through it.
  - The player's car signals by itself in a sharp, slow turn.
- **The door:** opens and shuts when someone gets in or out.
- **Seating:** the seat comes from the model.

**Physics** (`city/index.html`): a car is a rigid body on four tyres, stepped 120 times a second. The model's extras
give its mass (1,200, 1,400 and 1,650 kg), its centre of gravity, power and torque, gears and suspension travel.

- **Tyres:**
  - Each tyre's grip comes from its slip angle (a Pacejka curve) and the load on it, within a friction circle.
  - The load shifts forward under braking, back under acceleration, and outward in a corner.
  - A locked wheel slides against its own motion.
- **Engine and gearbox:**
  - A torque curve, an automatic six-speed gearbox and a limiter.
  - The hatchback and sedan drive their front wheels; the crossover all four.
  - Reverse engages on S once the car has stopped.
- **Brakes:** shared 65/35 front to rear. The handbrake locks the rear wheels, so the tail slides out.
- **Measured in the game** (`cg_physics.js`):

  | | 0–100 km/h | Braking from 100 km/h | Cornering | Handbrake slide |
  |---|---|---|---|---|
  | Hatchback | 9.8 s | 40 m | 0.94 g | 62° |
  | Sedan | 9.0 s | 40 m | 0.94 g | 50° |
  | Crossover | 9.4 s | 40 m | 0.92 g | 55° |

  Standing still, a car stays put.
- **Suspension (every car):**
  - Each wheel stands on the ground under it: a curb lifts it 15 cm.
  - The body rides on springs above the four wheels, and leans under braking, accelerating and cornering.
  - Each wheel's travel from the body is held within the model's bump (checked against its arches) and droop.
- **Collisions:**
  - Cars are boxes; buildings are boxes and posts are circles.
  - A hit gives both sides an impulse at the contact point, with friction, so a car hit off its centre spins.
    Momentum is kept (96% in the test, a sedan into a parked hatchback at 30 km/h).
  - At 40 m/s a car still stops at a wall (steps of 37 cm, less than its width).
  - A traffic car stops for a moment when it is nudged, and becomes a free body when it is really hit.
  - A parked car that is hit slides on its locked wheels.
- **Feedback:** the tyres leave marks on the road and squeal when they slide, and the engine's sound follows its
  revolutions. The speedometer shows the gear.

## Things on the street, and what happens to them (`city/assets/props.glb`)

`blender/make_props.py` builds fourteen street things from code with `blender/propkit.py`, each standing on the
ground at its origin:

```
python blender/make_props.py -- city/assets/props.glb [--renders DIR] [--size 2048]
```

| Thing | Mass | | Thing | Mass |
|---|---|---|---|---|
| Street bin (green slats, a domed hood, an ash plate) | 15 kg | | Traffic cone (two reflective collars) | 3 kg |
| Café table (marble top, aluminium foot), chair (woven seat) | 14, 4 kg | | Planter (concrete, a lip, box shrubs) | 160 kg |
| Bottle recycling cage (the bottles inside) | 45 kg | | Mailbox (a rounded top, the slot under a hood) | 22 kg |
| Dumpster (1100 l, lid, castors) | 240 kg | | Steel pedestrian barrier (road works) | 14 kg |
| Street sign (two blades) | 12 kg | | Fire hydrant (flange, bolts, outlets with caps) | 90 kg |
| Bollard (a reflective band) | 40 kg | | Bench (teak slats, cast-iron frames) | 45 kg |
| Guard rail by a crossing (2 m) | 30 kg | | | |

**How they're made** (`propkit.py`, shared with the beach):
- **Shapes:** bevelled boxes, lathed profiles, tubes swept along paths with rounded bends, extruded profiles, lumpy
  spheres for shrubs and rocks. Their edges are rounded, so they catch the light.
- **Materials:** procedural node trees. Paint with a fine orange peel, its edges worn lighter where they stick out
  and dirt in its corners; galvanised steel with its spangle; brushed steel; cast iron; wood with its rings and
  grain; concrete with pores and aggregate; plastics; rubber; reflective sheeting; soil and leaves.
- **One texture set for all of them:** each thing's UVs are projected and packed into its own square of a 2048 px
  atlas (sized by its area, so the texel size is about the same on all of them), and Cycles bakes the materials into
  it: colour (times the ambient occlusion), roughness, metalness and a normal map. One material, so each thing is one
  draw call however many are placed.

Each one's extras carry its size, mass and how it goes when hit: it flies, or (a pole) it tips over.

**Where they stand** (`city/index.html`, placed with the city):
- café tables with a chair either side by some shop fronts, beyond the people's path;
- mailboxes and recycling cages on the line of the lamps;
- planters along the curb, and a guard rail along the curb past the bollards on about half the crossings' corners;
- dumpsters in the parking lane of the side streets;
- road works on a few streets, with steel barriers in the parking lane and cones along the lane;
- a street sign at a corner of each crossing;
- more bins (four along each block's side), a hydrant on each block's side, bollards by the crossings.

**What happens to them** (the city's lamps, hydrants, bins and benches too):
- **Taking one off its spot:** each thing stands as an instance of an instanced mesh, with a circle that cars hit.
  It takes a hit of some speed: 0.4 m/s for a cone, 6 m/s for a lamp, 7 m/s (25 km/h) for a planter. A slower car
  stops against it. A faster one takes it off its spot and loses the momentum it gives it, so a dumpster slows a car
  far more than a cone.
- **Flying:** a thing off its spot is a body of its own, with its mass and turning inertia. Its eight corners land
  on the ground with a little bounce and friction, so it tumbles and slides, and buildings and posts stop it. It
  rests once still for half a second. A car can hit it again; flying fast, it knocks people over.
- **Tipping:** a lamp, a sign or a mailbox falls about its foot, towards the push, and lies on the ground.
- **Hydrants:** a hydrant breaks off and sprays a fountain of water for 24 s.
- **Punches** take light things off their spots too (a jab gives them up to 4.2 m/s, a cross 5.5 m/s), and push the
  ones lying about.
- **Back on their spots:** when the camera is 140 m from a thing and from its spot. At most 48 are off their spots at
  once.

**Measured in the game** (`cg_props.js`):

| Hit | Car's speed | Speed lost | What happened |
|---|---|---|---|
| Lamp | 60 km/h | 11% | it tips over and lies on the ground after 3 s |
| Hydrant | 40 km/h | 9% | off its foot, with the fountain |
| Bin, newspaper box | 30 km/h | 2–4% | they fly |
| A row of 7 cones | 40 km/h | 19% | all 7 fly |
| A punched bin (a jab and a cross) | | | it flies at 3.8 m/s |
| Dumpster | 30 km/h | 18% | it slides 8.7 m |
| Planter | 20 km/h | 83% | it stands: the car stops |
| Planter | 41 km/h | 14% | it goes |

## The beach and the sea (`city/assets/beach.glb`)

`blender/make_beach.py` makes them with `blender/propkit.py`, as the street things (one baked texture set):

```
python blender/make_beach.py -- city/assets/beach.glb [--renders DIR] [--size 2048]
```

- **On the sand:** sun loungers (teak slats on a white frame, the back raised 43° about a hinge 0.45 m behind the
  bed's middle, the bed 0.35 m up: the people's Lounge animation is fitted to these), three striped umbrellas (a
  wooden pole, eight ribs and their stretchers, panels sagging between the ribs, a scalloped valance), deck chairs
  with a striped sling by some of them, lifeguard towers (a hut on steel legs, windows on three sides, a ramp, a flag)
  every 180 m, and showers at the promenade's edge every 60 m.
- **In the sea:** the swimming area's floats in a line 62 m out, red and white markers further out, a rock
  breakwater 135 m out (pieces of heaped rocks with gaps), and boats going along the shore: five yachts heeling
  under sail, three motor boats, two jet skis weaving, three kayaks near the shore and a cargo ship on the horizon.
  Everything afloat bobs, pitches and rolls; the boats wrap round beyond the beach's ends.

## Light in the streets

- **The sky's light in the streets:** the city is a grid, so the shaders know where every facade is. On the
  sidewalks and the asphalt, the walls hide part of the sky: a 25 m street between 16 m houses sees about 60% of it
  in the middle, less under a wall, and the corner itself is shaded within about a metre. On the walls, their foot
  is shaded and the sky they see grows toward the roofs. Only the sky's light is lowered, not the sun's. The tower
  plazas and the promenade have no walls at their edge.
- **Under the cars:** a soft dark patch on the ground under each car within 90 m.

## Fighting

On foot, **Q** or the left mouse button punches (on phones: 👊). With the pointer not locked, a click that doesn't drag
punches. There are no kicks.

- **The punches:** a jab with the left hand, and pressed again while it comes back, a cross with the right: the hips
  and shoulders turn into it and the rear heel comes up. Each fist travels in a straight line from the chin to the
  target and back (the arm is solved with IK, the elbow never bent past 100°, the forearm turning over as it goes).
  A jab lands 0.12 s in (reach 1.05 m), a cross at 0.15 s (1.15 m), on whoever is nearest in front. After a punch the
  player stands in his guard for a few seconds.
- **The people:**
  - A person takes 4 hit points: a jab takes one, a cross two.
  - Hit, they react to where they were hit: a blow to the face snaps the head and chest back with a step back and a
    hand up to the face; a blow to the body doubles them over with both hands to the stomach. Then they run off.
  - On their last point they are knocked down: the head goes back, the knees give, the seat drops to the ground with
    the hands reaching behind, and they lie on their back. After 2.5–4 s they get up: up on the hands, the knees up,
    onto one knee with a hand on the other, and up. Then they run.
  - Everyone within 15 m runs away from the player.
  - About a third of them are tough: hit, they fight back from their guard, a jab now and then and sometimes the
    cross after it. Their blows land only if the player is still in reach and in front, so he can step away. They give
    up after 25 s, or when the player is down, drives off or is 30 m away. A tough one knocked down gets up and comes
    back.
- **The player:**
  - 100 health; a jab takes 8 and a cross 13. He reacts to a blow as the people do.
  - It comes back at 5 a second after 5 s without a blow.
  - The bar shows while it isn't full.
  - At nothing he is knocked down as the people are, the fight ends, and he gets up with full health and a ₪100
    hospital bill. A car that hits him knocks him down too.
- **Taking a traffic car:** its driver is thrown out of it, falls, and gets up. If they are tough and the player is
  on foot nearby, they come back to fight.

## Frame rate

The game aims for the screen's own rate: 120 frames a second (or 144, 165) on such a screen on a computer, 60 on a
phone. It measures the screen's refresh while the city loads.

- **Counter:** at the top, with the quality level and the draw calls. **G** shows or hides it.
- **Quality levels:** five, from the top one down:

  | Level | Pixel ratio | Shadow map | Shadows drawn | Full-detail buildings | Full-detail trees | Full-detail cars | People's own models | The crowd |
  |---|---|---|---|---|---|---|---|---|
  | 5 | 1.5 | 2048 | every frame | 115 m | 110 m | 35 m | 36 m | 260 m |
  | 4 | 1.25 | 2048 | every frame | 100 m | 95 m | 32 m | 32 m | 230 m |
  | 3 | 1.0 | 1536 | every frame | 90 m | 85 m | 28 m | 28 m | 200 m |
  | 2 | 0.9 | 1024 | every 2nd frame | 80 m | 75 m | 25 m | 24 m | 170 m |
  | 1 | 0.8 | 1024 | every 2nd frame | 70 m | 70 m | 22 m | 20 m | 140 m |

  Computers start at level 5, phones at level 3.
- **Going down:** a level, when frames come 15% later than the screen's rate for a second.
- **Going up:** a level, when frames are on time with half the frame's time to spare for 4 s.
  - A level that is raised and soon dropped again is not tried for 30 s.
  - In the test (`cg_quality.js`), frames at under half the screen's rate brought it from 5 to 1 in 5 s, and frames
    on time brought it back to 5.
- **Less to draw:**
  - **Far cars:** instanced (see the cars, above).
  - **Far buildings:** the city's chunks in regions of about 2 × 2 blocks. A region far away is drawn merged, one
    draw call per material.
  - **Signs and awnings:** their colours are per vertex, so each chunk draws all of them in one call each, where
    before each colour had its own.
  - **Street things, lamps, palms and trees:** they are instanced. Each frame only the ones within their distance and
    in view, or in the sun's shadow box, are drawn.

  In the street, at the top level: 347 draw calls and 1.4 million triangles (shadows included) for the city three
  times the size of before, against 235 and 0.55 million then. A frame's work in JavaScript at 120 Hz is 0.6–0.8 ms
  (`cg_perf.js`).

## Dressed character (`characters/`)

`characters/Human.glb` is an MB-Lab character. `blender/dress_character.py`
dresses it in a white T-shirt, jeans, socks and sneakers, rigged to its
skeleton:

- Each garment starts as a copy of the skin it covers, cut along smooth curves:
  crew neck, sleeve ends, hems, waist and the shoe collar. It is then moved off
  the body. It hangs straight below the chest and the knees, and it is smoothed,
  unfolded and pushed out until it keeps a minimum gap from the body and from
  the garment under it.
- The clothes keep the skin's bone weights:
  - the sleeve ends follow the upper arm,
  - the shirt hem follows the jeans,
  - the jeans hem rests on the shoes.
- Body faces under the clothes are hidden by a Mask modifier, so skin cannot
  show through in any pose.
- The script checks every garment in the rest pose and in a walking pose for
  three problems: skin through cloth, one garment through another, and folded
  cloth. The results are in `characters/human_dressed_report.json`, with 0
  problems in both poses.
- It also repairs body material values that were lost on the way to glTF: the
  skin was metallic, and the cornea, iris, pupil and nails had wrong values.
- It raises the rig by the sole thickness, so the shoes stand on z = 0.

```
blender -b -P blender/dress_character.py -- characters/Human.glb characters
blender -b -P blender/render_character.py -- characters/human_dressed.blend characters/renders
```

Outputs:

- `human_dressed.blend`, with procedural fabric materials:
  - denim with gold topstitching, back pockets and fading,
  - cotton jersey with a rib collar,
  - leather and suede sneakers.
- `human_dressed.glb`, for games: skinned, with flat PBR colours.
- `renders/`: studio renders, including the walking test pose.

## The player in the white city (`city/assets/player.glb`)

The dressed character is the player in `city/`. `blender/export_player.py` makes
the game version: the shoes are lighter, the hidden teeth are removed, the
textures are 1024 px, and the cloth is single-layer and double-sided.

**The fabric:** `blender/bake_cloth.py` bakes the clothes' Blender materials (the
T-shirt's knit, ribbed collar, seams and stitched hems; the jeans' slub, fading,
gold double stitching, pockets, yoke and wear) into one atlas,
`city/assets/tex/cloth_*.jpg`:

- **Layout:** the T-shirt is on the left half and the jeans on the right, by the
  body's UV layout, which everyone's clothes share. The people's clothes keep the
  body's UVs for it; their palette slots go in a second UV map.
- **Detail map:** each texel is the fabric's own light relative to the garment's
  mean, so each person's colour multiplies it. The jeans' gold thread keeps its
  colour (the JPEG is saved without chroma subsampling), and the game finds it
  again by its chroma.
- **Normal map:** the relief, at the strength it has in Blender.
- **No moiré:** the bake runs at twice the resolution and is averaged down.
  Patterns finer than a texel (the 2.3 mm twill, the knit, the collar's rib, the
  stitches' dashes) can't be held, so they are baked as their mean, which is
  what they average to at that size.
- **Mean colours:** each garment's mean colour in Blender is in
  `cloth_report.json`; the player wears exactly those.
- **The legs below the ankle:** the jeans continue below the body's ankle
  (`extend_legs`), and the body's UVs don't reach there. `blender/hem_uv.py`
  gives each leg's band its own strip, unwrapped from the reference rest
  positions, so it is the same for everyone. `dress_character.py` calls it on
  every jeans it makes.

**As Blender draws them:** the game draws the player and the people as
`export_player.py`'s comparison views render them in Blender (`LAB_CMP=1`; the
game's `__city.studio(true)` sets up the same sky and sun). The work is in
`peopleLook()` in `city/index.html`:

- **Tone:** the people use Blender's AgX view (three.js r160's version of it).
  The city's ACES turned the skin orange and the clothes harsh. AgX's exposure
  puts mid-grey where the city's ACES puts it.
- **Skin:** roughness 0.48, and the subsurface share of its light (0.15, red
  the farthest) wraps past the shadow line. The sky's reflection on the skin and
  the eyeballs' brightness are lowered for what Blender's path tracing shades
  and the game can't: the eyelids under the brow, the eyes in their sockets.
- **Clothes:** the fabric atlas on each person's colours, plus the gold thread.
- **Sneakers:** the suede toe cap, eyestay and heel, the stitching, the
  perforations and the sole's navy stripe are worked out per pixel, as
  `dress_character.mat_shoe` and `mat_sole` do. They are computed from each
  point's rest position in its foot's frame:
  - `blender/shoe_frames.py` writes the frames to `city/assets/npc/shoes.json`;
  - a person's shoe is the player's fitted to their foot, so each person gets
    a quadratic map back to the rest positions (90% of points within 0.6–3 mm)
    and how far they were stood up off the ground. `npc_manifest.py` puts these
    in `npcs.json`.
- **Shadows on the people:** the city's shadow map is about 7 cm a texel, too
  coarse for the chin's shadow on the neck or the nose's on the cheek. A second
  map of only the people near the camera covers 6 m at 1024 px (about 6 mm a
  texel), with smooth filtering, and darkens the sun's light on them.
  - It is on at the top three quality levels, and off on phones.
  - It costs about 20–30 draw calls and 70–150 thousand triangles a frame
    (the city's frame: about 750 and 5.3 million).
- **Measured:** under the same light, the game's skin, shirt and jeans are
  within a few levels of Blender's render. The exception is the jeans' hollows
  (between the legs), where Blender's path tracing shades the cloth and the
  game has no occlusion.

**The T-shirt's cut:** below the chest only its front hangs from the chest (or
the bust, or a belly); its sides follow the waist, as a T-shirt's side seams are
cut in, and its back falls a little from the shoulder blades (it used to hang
straight down all round, like a tent). The sleeve ends close round the arm.

It adds these animations on the skeleton:

- **Idle:** standing at ease: the weight on one leg (its hip out, the other hip a
  little lower, that knee eased and its foot a little forward), breathing, the
  weight shifting a little, the head turning slowly, the elbows eased and the
  hands half closed.
- **Walk:** about 1.4 m per 1.04 s cycle (113 steps a minute), from the joint
  angles of human gait as gait labs measure them:
  - **the hips** ride each moment as high as gives the leg that carries the
    body its measured knee angle: about 6° as the heel lands, 15° as it takes
    the weight, 6–12° through the stance. That gives the walk's two bumps a
    cycle (about 3.5 cm);
  - **the standing foot** is planted: it lands on its heel with the toes up,
    rolls flat, lifts its heel and pushes off its toes (the toes bend);
  - **the swinging leg** follows the measured thigh and knee angles (the knee
    bends to about 60° to clear the ground), joined to where the foot leaves
    and lands;
  - **the pelvis** sways over the standing foot, turns forward with the
    swinging leg and drops on its side; the trunk turns against it, the head
    stays steady;
  - **the arms** swing with the opposite legs, a little behind them, the elbows
    bending as they come forward (the hand passes in front of the hip), the
    hands half closed.
- **Run:** a jog of about 2.3 m per 0.66 s: a flight between the steps, the foot
  landing under the body on its middle, the knee taking the weight (about 40°),
  the heel coming up behind (the knee to about 100°), the trunk leaning forward,
  the elbows bent about 75–80° and the hands in loose fists.
- **Everyone walks a little differently:** from each person's id, their stride,
  arm swing, elbows, lean and the turn of their head; a woman's steps are
  narrower and her pelvis turns and drops more. `GAIT_LAB=<dir>` with `ONLY=Walk`
  renders the cycles from the side and the front in seconds, with the knees,
  the hips' height and any shortfall of the legs' reach (none) frame by frame.
- **Drive:** sitting, with hands on the wheel.
- **Jump.**
- **Lie:** knocked down (as the city's people, below).
- **Guard**, **Jab** (0.4 s) and **Cross** (0.5 s): from a guard (fists by the chin, the elbows in) the fist goes
  in a straight line to the target and back. The arms are solved with IK, with the elbow never bent past 100°, and
  the forearm turns over as the punch goes out. The jab slides the front foot; the cross turns the hips and shoulders
  square and lifts the rear heel, while the other hand comes back tight to the chin.
- **HitHead** (0.6 s) and **HitBody** (0.7 s), blows taken: the head and chest snap back and turn away, with a step
  back and a hand up to the face; or doubled over, the knees giving, both hands to the stomach.
- **FallBack** (1 s) and **GetUp** (1.6 s), eased between key poses solved on the body:
  - Falling: the head goes back, the knees give, the seat drops to the ground with the hands reaching behind, then
    flat on the back (Lie).
  - Getting up: up on the hands, the knees up, onto the left knee with the right foot out in front and the right hand
    on its knee, and up.
  - The arms come forward by the sides between key poses, so the hands never pass through the body. The ankles are
    kept within a few degrees of their rest angle to the shin, so the shoes stay clear of the jeans' hems.
- **Sit** and **SitPhone** (on a bench or a café chair), **Phone**, **Talk** and **Look** (standing), **Lounge** (on a
  sun lounger), **Tread** (treading water), and **DriveL** / **DriveR** (the hands turned with the steering wheel's
  rim by 40° either way, which the game blends with Drive by the car's steering).
  - Seats: the pelvis is lowered until the seat of the jeans is at 0.45 m, a bench's or a chair's height. On a
    lounger the back rests on its backrest at 43°.
  - Hands resting on the thighs are laid flat: the pitch and roll that lay them lowest on the jeans, with no skin in
    them, are measured.
  - Where to put a seated person (the seat's contact behind the root, a lounger's backrest hinge, the neck's height
    treading water) is measured and goes into the reports for the game.
- **Hips bending far** (sitting, falling, getting up) fold the shirt's front into the jeans' waist. Two shape keys,
  `HipFlex_L` and `HipFlex_R`, push the shirt out there, each weighted by its thigh's flexion from the pelvis (0 below
  40°, 1 from 85°). The game computes the same weight from the bones.

With the arms down, the inner arm rests against the shirt's side. Two shape keys
on the shirt press the cloth under the arms in, just enough to clear the arm and
the sleeve in every frame: `ArmsDown` for Idle and Walk (the hands hang by the
hips), and `ArmsDownRun` for Run (only the upper arm is by the body). Each key is
measured on the cloth's faces as well as its corners. The game sets each key to
the weight of its animations; driving and jumping hold the arms away.

For the game it also fixes two of MB-Lab's textures (the city's people get the
same): the eyelash texture is grey cards with the lashes drawn on them and no
transparency, so it is replaced by dark lashes whose alpha is the lashes (no
white strips along the eyelids); and the skin texture's white background is
filled from the edges of its UV islands, so the smaller mipmaps don't draw light
lines along the seams.

It also adds cloth bones for the back of the shirt's hem, the sleeves and the
jeans legs. Each animation has the cloth swing built in. In the game, springs on
these bones also react to starting, stopping and turning. Each spring is held
within its own limits: the back of the hem swings back freely but hardly forward
(the body is there), and the sleeves and the jeans legs only sway (an arm or a
leg is inside).

The front of the hem rests on the thighs. Two hem bones at the hips carry it up
over a thigh that comes forward; over a thigh that goes back it just hangs.

Every frame of every animation is checked for skin through the clothes and for
the shirt through the jeans. So is every spring at its limits, and the Walk/Run
blends the game plays while speeding up or slowing down. Skin under the cloth
is measured against the cloth that was over it at rest, not a fold pressed
close (as in the armpit). The checks use the same 4 strongest bones per vertex
that glTF keeps. The results are in `player_report.json`:

- 0 problems standing, walking, running and jumping, with the springs at their
  limits, and in the blends.
- When driving, the shirt overlaps the jeans at the lap. That part is hidden by
  the car's door.

```
blender -b -P blender/export_player.py -- characters/human_dressed.blend city/assets/player.glb
```

How the game plays it:

- It blends Idle, Walk and Run by speed: 1.75 m/s walking, 4.4 m/s with Shift
  or the run button.
- It scales the cycles to the speed, so the feet don't slide.
- It switches to Drive in a car and to Jump in the air.
- The punches, the blows taken, falling and getting up play once, timed by the game; the guard, lying down and the
  rest are held.
- It sets `HipFlex_L` and `HipFlex_R` to each thigh's flexion.
- It sets `ArmsDown` to the weight of Idle and Walk, and `ArmsDownRun` to the
  weight of Run.
- If `player.glb` can't load, the game uses its simple figure.

`city/build_page.py` makes the published page.

## The city's people (`city/assets/npc/`)

The pedestrians and drivers are eight realistic characters made the way the
player is: MB-Lab bodies, the player's clothes fitted to each, hair, and the
same animation and checks.

| | Body (MB-Lab phenotype, body type) | Hair |
|---|---|---|
| `f_ca01` | Mediterranean woman, average | chin-length bob, dark brown |
| `f_af01` | African woman, average | full natural curls, black |
| `f_as01` | East Asian woman, slim | high ponytail, black |
| `f_la01` | Latin American woman, rounded | bun, chestnut |
| `m_af01` | African man, athletic | fade, black |
| `m_as01` | East Asian man, slim | short, swept to the side, black |
| `m_ca01` | Nordic man, average | crew cut, dark blond |
| `m_la01` | Central American man, heavy, older | short and combed, grey |

How they are made (`characters/npc/<id>.json` holds each one's eye colour, hair
style and hair colour):

```
blender -b -P blender/make_npc_bodies.py -- <MB-Lab checkout> characters/npc
blender -b -P blender/dress_character.py -- characters/npc/<id>.glb characters/npc/dressed characters/npc/<id>.json
blender -b -P blender/make_hair.py -- <MB-Lab checkout> characters/npc/dressed/<id>_dressed.blend characters/npc/<id>.blend <style> <r,g,b>
blender -b -P blender/export_player.py -- characters/npc/<id>.blend city/assets/npc/<id>.glb --npc
blender -b -P blender/shoe_frames.py -- city/assets/npc/shoes.json player=characters/human_dressed.blend <id>=characters/npc/<id>.blend ...
python3 blender/npc_manifest.py city/assets/npc
```

(`blender/hem_uv.py -- <dressed .blend> ...` gives UVs to the jeans' legs below the ankle in files dressed
before `dress_character.py` did it itself.)

1. **Bodies:** `make_npc_bodies.py` runs [MB-Lab](https://github.com/animate1978/MB-Lab)
   without its interface. Each character gets its template (woman or man), a
   phenotype (face and build of a population), a body type, an age, mass and
   tone. The body is finalized with MB-Lab's skeleton (the player's) and saved
   like `Human.glb`.
2. **Clothes:** `dress_character.py` carries the player's finished T-shirt,
   jeans, socks and sneakers onto the body:
   - The two bodies' skins are matched through MB-Lab's shared UV layout.
   - The clothes move as the skin under them does.
   - They are set off the new body again: the collar, the sleeve ends and the
     waistband keep the player's gaps, and the shirt hangs from the chest.
   - They are checked like the player's.
3. **Hair:** `make_hair.py` builds hair as meshes a game can draw.
   - **Cap:** MB-Lab's scalp region, lifted off the skin by a thickness that
     varies around the head and thins at the hairline.
   - **Shells:** copies of the cap further out, with a strand texture whose
     transparency grows outward, for volume and a soft outline.
   - **Parts per style:** a bob's hanging hair, a ponytail with its hair tie, a
     bun.
   - **Rigging:** the hair is weighted to the head. The scalp under it is hidden
     by the body's mask, as the skin under the clothes is.
4. **Game version:** `export_player.py --npc` uses the player's pipeline. Its
   measures (the hem's height, where the sleeves start, the feet's places) are
   carried to each body by its skeleton's landmarks.
   - **Gait:** the stride scales with the leg length, and the cycle time with its
     square root.
   - **Arms:** they hang as far outside the hips as the player's do.
   - **Animations:** Idle, Walk, Run, Drive, Lie (knocked down: on the back,
     the head, back, seat, arms and heels solved down onto the ground), and all of
     the player's others (except Jump), solved on each body.
5. **Checks:** every frame of every animation and the Walk/Run blends are
   checked as for the player, with the hair as a piece of cloth:
   - no scalp through it, no skin into it, none of it through the shirt;
   - skin under the cloth that would still come out through it is hidden by the
     mask. That covers a heavy body's armpit as the arms come down: up to a few
     dozen skin points, only where the cloth covers them.

   The reports are `city/assets/npc/<id>_report.json`. The only finding is the
   one the player has, at the wheel: the shirt's hem against the jeans in the
   lap, inside the car. `npc_manifest.py` leaves out anyone with other findings.
6. **Two levels of detail in one file, on one skeleton:**
   - **LOD0** (near, 33–37k triangles, 5 draw calls): lighter garments and
     shoes than the player's, with the hems at full detail.
   - **LOD1** (from 22 m, 12 m on phones; about 9k triangles, 3 draw calls):
     the body welded and decimated, with the head kept finer, and one hair layer.
     It is checked with a 1 cm tolerance.
   - **LOD2** (the crowd's: about 2,000 triangles, one draw call): the
     garments, the body and the hair decimated and joined into one mesh, the
     skin's and hair's colours baked into its vertex colours, the garments on the
     palette.
   - **Colours:** the garments, the eyes and the nails share one material: a
     colour per vertex times an 8×1 palette texture (shirt, jeans, shoes). Each
     pedestrian gets their own palette, so their own clothes colours.
   - **File:** skin weights, texture coordinates and colours are stored as
     integers (core glTF), about 1.8–2 MB per person.

In the game (`city/index.html`) the people load after the city, so they don't
delay the start.
- **1,200 people, two ways of drawing them:**
  - **Near the camera** (36 m at the top quality, 20 m on phones): the nearest
    48 (16 on phones) borrow a model of their own body from a pool, coloured as
    they are dressed, with its own skeleton and animation mixer. LOD0 or LOD1 by
    distance, as before; far ones' animations update about 12 times a second.
  - **Everyone else** is the crowd: each body's LOD2 as one instanced mesh,
    skinned on the graphics card. When a body's model loads, every frame of its
    animations is baked once into a float texture (a row a frame, the bones'
    matrices), and each person draws their own row and clothes' colours. The
    near crowd casts shadows, the far one doesn't. (A browser that can't read
    float textures in a vertex shader shows only the people near the camera.)
- **Motion:** like the player, Idle, Walk and Run are blended by speed and timed
  to it, with the `ArmsDown` and `HipFlex` shapes. The walk's phase carries over
  between the model and the crowd, so the feet don't jump when a person changes.
  Each walks near their own body's natural pace (its walk cycle's speed, give or
  take 10%), so the steps play at their own cadence, and the pace drifts a few
  percent as they go; they turn gently.
- **Walking:** round the blocks, along the outer sidewalks and the water's edge,
  across with the lights. Each steps aside for the people ahead (both to their
  right when head on), slowing when it's tight, within the sidewalk's free strip,
  and the corners are rounded.
- **What they do:** now and then someone sits down on a bench or at a café chair
  (some on the phone), stops on the phone, stops to talk with one or two passers-by,
  or looks in a shop window; some wait at the crossings on the phone. On the beach,
  people lie on the loungers and swim.
- **Drivers:** one for each detailed car. They turn the wheel with the car's
  steering and look into turns and about.
- **Fighting and falling:** see Fighting, above. A person hit by a car falls back,
  lies a while and gets up.

MB-Lab's code is GPL3 and its data (the base meshes and textures the bodies
come from) is AGPL3, as for `characters/Human.glb`.

## v64: the user's own people (`blender/import_user_people.py`)
The user's 11 rigged models replace the city's people and the player:
- **The people:** 8 types: `m_u1`, `f_u2`, `m_u3`, `m_u4`, `f_u5`, `m_u6`, `f_u7` and `m_u8`. The first letter is the sex, which `pickType` uses.
- **The officers:** `p_pol1` and `p_pol2`. Ids that start with `p` are for officers only (`civIds`, `officerOut`).
- **The player:** `city/assets/player.glb`, made from the user's main character.

What the converter does:
- It renames the Mixamo bones to the game's names and adds `root`.
- It retargets the clips onto the new rig:
  - each bone points where the source's bone points, with the rest directions aligned first;
  - the hips move by the source's, scaled.
- It decimates the mesh to `LOD0_Body` (15k triangles; the player's 25k), `LOD1_Body` and `LOD2_Crowd` (1.2k).
- It makes the textures light: colour 1024 JPEG and normal 512.

Sources and materials:
- The clips come from the old people, `m_ca01`/`f_ca01` (and the old player, for Jump). Get them from git history at commit 61464d0.
- The material `NPC_Own` is drawn with its own textures and no palette (`T.own`); the crowd uses its map and no tint.

## Tel Aviv (`?city=tlv`): buildings styled from their data
Every building in the OSM tiles is styled automatically from its kind, height and floors (`building:levels`, which
`tools/tlv/build.mjs` now writes as `lv`). Footprints and positions are left exactly as they are.
- `tlvStyle(b)` picks the type: residential (Bauhaus), tower or office, public, or service. It also picks the floor
  height, the colour (white, cream, sand or pale yellow, or `building:colour`), pilotis, ribbon windows and the
  balcony kind. Everything comes from a hash of the building's id, so the same building always looks the same.
- **Windows (shader, no extra draw calls):** walls carry the attributes `sty` and `fuv`, and the shader in `tlvMat()`
  draws from them:
  - the windows by floor, with reveal shade, roller shutters half down, louvred side shutters and ground-floor bars;
  - weathering and floor bands;
  - the dark pilotis floor;
  - shop fronts with signs on walls that face a main street (`TLVR.main`: primary, secondary and tertiary).
- **Detail mesh (`tlvDetail`), one per tile:**
  - what it holds:
    - pilotis columns (the ground floor is set back 1.4 m);
    - balconies: Bauhaus strips, small ones with railings, rounded ones, closed-in ones and solid ones;
    - fabric and shop awnings and air conditioners;
    - a stair house and solar heaters on the roofs.
  - reach and building: it is built within 250 m (160 m on a phone or low quality), over several frames (4 ms a frame,
    2.5 ms on a phone).
  - caps: 60k triangles a tile (35k on a phone), and no shadows on a phone.
- From the user's photos:
  - window panes and frames: two sashes, six panes or sliding, in white, wood or dark grey;
  - sills and plastered surrounds;
  - French balcony railings;
  - a stair bay with narrow windows standing out of the longest wall;
  - cornices at the top and ledges at the floors;
  - arcades: shops behind columns on the main streets;
  - air conditioners with a fan grille;
  - satellite dishes.
- Second pass (more realism, same one material and no extra draw calls):
  - **walls:** a sprayed-plaster detail texture (`blender/make_plaster_tex.py` → `tex/tlvplaster_*.jpg`, 2 m tile,
    colour and normal) times each building's colour; stone cladding in blocks on most towers and some newer blocks
    (flag 16 in the style code); a wider palette by era (60s concrete greys, whites, a few pastels, sand); streaks down
    from the roof and under the sills, a darker foot and a stone plinth;
  - **windows:** the glass set back in the wall (the reveal drawn by the view angle), a room behind it (floor,
    ceiling, back wall, cupboards, curtains), reflection by angle, shutters in several colours; at night about a
    third lit warm (`NIGHT.U`) and some shut;
  - **ground floor:** shops show a lit interior with shelves of goods, a glass door, a sign board with abstract glyph
    blocks (no names) lit at night, and shutters down on some (most at night); residential blocks get a glass entrance
    with a lit lobby and a house number plate; pilotis lobbies are lit;
  - **roofs:** flat roofs sit 0.9 m down inside a parapet (inner face and coping), in white coating, gravel or bitumen
    sheets; AC condensers in rows and TV antennas join the stair house, heaters and dishes; towers over 30 m get a
    grey plant floor set back on top;
  - **far view:** the window pattern fades to its mean by the pixel's size (`fwidth`), so it doesn't shimmer.
- **The facade kit (Blender):** `blender/make_tlvkit.py` (with `propkit.py`: one baked atlas) builds
  `city/assets/tlvkit.glb`, 24 pieces at real size, the origin on the wall's face:
  - window dressing (a frame with depth, a stone sill and drip, the shutter's box), louvred side shutters, split ACs
    on brackets, laundry racks, drainpipes, a moulded cornice;
  - balconies: Bauhaus rounded with a solid parapet and steel rail, iron railings with pot plants, closed in with
    sliding windows and blinds, small French ones;
  - shop fronts (aluminium frame, door and handle, shutter box, sign frame) and awnings in three colours, entrances
    (a concrete canopy, steps, a steel door frame, a lit house number, an intercom), round and square pilotis columns;
  - on the roofs: solar heaters (two tilted collectors and a tank), water tanks, condensers, antennas, dishes,
    pergolas, the stair house's door.
  A piece's plaster parts are a separate object `<piece>_p`, baked white and tinted per instance with the building's
  colour. `tlvDetail` puts the placements (`t.kq`) by the same rules as before (the window dressing only within
  65 m, 35 m on a phone); `tlvKitRebuild` makes one `InstancedMesh` per piece part for all the tiles (about 34 draw
  calls), rebuilt when a tile's detail is rebuilt or let go. Without the kit the old box detail is drawn.
- **Yellow:** a quarter of the residential blocks are painted warm sandy yellow (`tlvStyle`). A darker ochre was
  tried (v88) and taken back at the user's ask.
- **Old blocks:** about a third of the plastered houses look old (`tlvMat`): grime, long dirty streaks, plaster
  peeling off to the grey render under it with a dark rim, hairline cracks and damp at the foot.
- **Sidewalk joins:** the pavers are laid on the world's x, z everywhere (`tlvRoadMeshes`, bucket `walk`), so the
  bands along a street, the corners and the ramps meet with no seam. Before, the bands took their uv along the
  street and the corners took world uv, and the pattern broke where they met.
- **Blender agent:** `.claude/agents/blender.md`, a subagent that builds and renders the models in Blender.

## Tel Aviv (`?city=tlv`): streets, things and life
- **Cross-sections** (`tools/tlv/build.mjs`): each edge gets lanes (`lw`), parking (`pl`/`pr`, from `parking:*` or
  by kind), bike lanes (`cl`/`cr`), sidewalks (`sl`/`sr`), front gardens (`gl`/`gr`) and half a median (`ml`/`mr`).
  They are fitted to the gap to the building fronts (rays every 8 m, the 30th percentile): parking dropped, then
  lanes narrowed to 2.9 m, so a sidewalk of at least 1.5 m fits. A one-way edge with an opposite one-way parallel
  within 40 m is a dual carriageway; each half fills its half of the median. Left and right are as the way is drawn.
- **Drawing** (`tlvRoads`): asphalt from `-hl` to `hr`, sidewalks, lawns for gardens and medians, curbs striped
  blue-white by parking and red-white on main streets and by junctions, lane and parking lines, arrows before lights.
  The asphalt shader (`TLV_ROAD_GLSL`) uses each vertex's lanes for oil, tyre tracks, patches, cracks and manholes.
  Paint wears. Cycleways are red.
- **Things** (`tlvProps`): lamps (with night light), street trees, median rows (palms on narrow ones), garden
  shrubs, bins, hydrants, benches, and traffic lights on the right of each approach. The two axes take turns
  (`light()`), and `tlvLight(e,end)` gives the light for traffic arriving on `e`. Big culled sets are scanned by
  64 m cells.
- **Life** (`tlvLife`, every 0.5 s):
  - 50 cars (30 on a phone) drive the graph in lanes (`tlvDrive`, mode `ai` with `c.td`). They stop at red, keep a
    gap and turn on Bezier curves.
  - Up to 110 parked cars (60) sit in the parking strips near the camera.
  - 80 people (40) walk the sidewalks (`tlvPedRun`). They turn corners and cross at red, or when no car is coming.

### The road sweep, and the start-screen city button
- An audit (`tools/test/tlv_audit_expr.js`, run as `PRE` of `tlv_test.js`) counts, with examples: drawn footways
  and cycleways on the asphalt, drawn sidewalks and medians over another street, things and trees on the road,
  parked cars by junctions, crossings or each other, and, after a minute, cars overlapping or stuck and people on the road.
- Every street's asphalt and every junction go into a 16 m grid (`TLVR.rq`, `tlvRoadAt`). A side's sidewalk,
  median and front garden are drawn only in the stretches that keep off other streets and junction boxes; paths are cut where they cross asphalt.
- Two boulevards crossing (several junctions joined by pieces shorter than 40 m, `e.inJ`) are paved as one box (a hull),
  with no markings or sidewalk corners inside it.
- Things and parked cars keep off every road and junction; cars give way at junctions without lights.
- The start screen has a city choice ("מפרץ השקיעה" / "תל אביב", kept in `sessionStorage` `sb-city`), so the
  published game, which has no address parameter, can open Tel Aviv. With no choice it is Sunset Bay, as before.

### The crossings
- `tools/tlv/build.mjs` keeps each crossing's kind (`k`: `signals`, `marked` or `unmarked`, from OSM's `crossing` and
  `crossing:markings`). All 746 crossing nodes on the car roads reach the data.
- `tlvCrossings` makes one list (`TLVR.xs`, each edge's own in `e.xs`). It starts from the marked and signalled OSM crossings.
  Unmarked ones aren't drawn.
  - A crossing inside a junction's trim moves out to the mouth. One on a piece inside a junction box moves to the street that continues it,
    at the box's edge.
  - Each signalled junction mouth without a crossing within 12 m gets one.
  - Crossings are 4 m wide on the main streets and 3 m on the others.
  - A crossing on a bend, or with its middle in a box, moves up to 6 m (15 m for a box) to clear it; otherwise it is dropped.
  - Two crossings closer than 5 m become one. That left 981 crossings.
- Look: stripes 0.5 m wide, 0.5 m apart, centred between the curbs.
  - Stop lines 1.5 m before a crossing with lights or a stop or give-way sign, across the arriving lanes only.
  - Lane lines stop 0.5 m short of a crossing and don't run over the junction boxes.
  - At each crossing the curb is lowered and plain grey, with a 1 m ramp up to the sidewalk. A median is paved
    across as a refuge.
- Nothing blocks them: the stripes (`'x'`) and each side's landing on the sidewalk (`'l'`) are in the road grid, so
  no tree, lamp, bin or bench stands there.
  - Parked cars keep their middles 8.5 m from a crossing.
  - People cross only on a crossing within 25 m of the junction, at its middle, and wait for the light there.
- Junction boxes are now a hull for each short piece (its two junctions and the piece), not one hull for the whole chain.
  The chain's hull reached 15 m into the streets.
- The audit's new counts: `xOffRoad`, `xInBox`, `xDup`, `xNoCurb_*`, `xBend`, `xBlocked_*`, `pedOffCross`.

### The junctions, and quality on a slow phone

- **One surface per junction.** A piece shorter than its two ends' trims plus 8 m lies inside the junction. Nodes joined by
  such pieces (two boulevards crossing, a staggered junction) are one junction. Its outline:
  - the outer streets' trimmed ends, by angle round the middle;
  - between two ends, the curb's curve.

  It is cut into triangles (earcut). A box whose outline would cross itself falls back to one polygon per node plus a hull
  per piece. The pieces inside draw no asphalt, sidewalk, median or markings.
- **Asphalt shading.** Every road piece uses the world's x, z for its texture. The lanes' wear (attributes `lane`, `laneE`)
  fades out over the last 10 m before a junction, so streets and junctions meet without a seam.
- **Sidewalks.** A side is tested at its inner and outer edges, every 1.5 m, and its ends are found to 0.1 m. The corner
  piece is drawn round each curve, and straight where a street runs on. It is left out where it would lie on another street.
- **Medians.** Each half is drawn as islands with rounded ends (radius up to 2.5 m; the two halves make one nose), with
  asphalt between them:
  - a narrow median (6 m or less) stops 1 m before a crossing, and the stripes carry on across the gap;
  - a wide one is paved across at the crossing.
  - where a boulevard's two carriageways part wider than their medians, the rest of the gap is filled (lawn along the
    islands, asphalt elsewhere), so no bare ground shows; an island wholly between a crossing and the junction, or a
    short one within 8 m of it, isn't drawn.
- **Crossings:**
  - one within 8 m of a junction's mouth goes to the mouth, 0.5 m from the junction;
  - a boulevard's two carriageways are lined up;
  - one over another street's crossing or another junction moves up to 6 m, else it is dropped;
  - stripes and stop lines use clean paint (the `zebra` bucket), and a stop line is never on a crossing.
- **A boulevard's pair of crossings** (two carriageways side by side, at a junction or mid-block) stays one crossing:
  the pair is lined up, the overlap pass never counts one as in the other's way, and the second follows the first if it
  moves (or the first moves back where the second's street ends). The second's stripes keep the first's rhythm and leave
  out the ones the first already drew, so there is no double stripe and no gap where they meet.
- **Stop lines** keep 0.5 m clear of every other crossing and off the junctions (moved back up to 1.5 m, else none);
  the lane lines end where the stop line really is. No line piece under 1 m (dashes under 1.5 m) by a cut.
- **Lane lines** end at the stop line (or crossing, or 0.5 m short of the junction) and start again after the crossing on
  the way out.
- **Audit** (`tlv_audit_expr.js`) adds: `paintInJ`/`zebraInJ`/`stopInJ`, `stopOnX`, `islandOnRoad`, `xOverlap`, and the
  junction counts; then `xMisaligned`, `stopNearX` and `dashStub`.
- **Quality.** Under half the frame rate wanted, quality drops at once, by two levels or straight to the last (a computer
  needs two such half-seconds in a row). A phone still crawling at the last level draws at 0.75 pixel ratio. A Tel Aviv
  street cell is drawn to 1100 m at level 0, down to 500 m at level 4 (70% of that on a phone).
- **The welcome message** fades on the frame's real time in both cities.

### Road signs, as in reality
- `tools/tlv/fetch-signs.mjs` fetches OSM's turn restrictions (relations `type=restriction`) and sign nodes into
  `raw-signs-core.json`. `build.mjs` maps each restriction to its from edge, via node and to edge (`roads.restr`: 156,
  as no left turn 63, no U-turn 59, straight on only 20, no right turn 12, others 2). One via a way is left out.
- `tlvProps` puts up Israel's regulatory signs (a canvas atlas, `tlvSignTex`; one instanced mesh of plates, the back
  grey metal, and one of poles, `tlvSignMeshes`):
  - **no entry** where a one-way street's traffic leaves it into a node another street's traffic comes to, facing that
    way, on both curbs of a street 5.5 m wide or more (1,559);
  - **one-way** arrows at the junction where a one-way street starts, back to back for the street crossing it (2,290 poles);
  - the **turn restrictions** on the right before their junction (behind the crossing's stop line), facing the traffic
    coming up; from a piece inside a junction box, on the street that feeds it (124 poles);
  - OSM's **stop** and **give way** signs (14).
- The cars keep to the restrictions (`tlvNext`): no 'no_' turn, only the 'only_' one.

### Sidewalk pavers
Tel Aviv's sidewalks (the `walk` bucket: sidewalks, corners, refuges) use grey concrete pavers 20 x 20 cm (square) in
running bond, from the user's photo: `blender/make_pavers_tex.py` (plain Python with numpy and PIL) writes
`city/assets/tex/pavers_{albedo,normal}.jpg`, 1024 px for 1.2 m, seamless. They are loaded only in Tel Aviv. The
footpaths keep the cobbles and the open ground its large slabs.

## Guns, the police and robbing shops (`city/rob/`)
On in the regular game, off with `?rob=0`. `guns.js` the four models (`blender/make_guns.py`, `city/assets/guns/`), `hold.js` how a gun is held,
`shoot.js` what a shot does, `rob.js` the player's side and the screen, `gunshop.js`, `police.js` the stars, the cars and the officers, `heist.js`
robbing a shop, `net.js` several players. The story of it, the decisions and the checks: `ROBBERY_LOG.md` (Hebrew). How guns are
held (the sockets in the gun files, the fingers, the stances, the test page `?studio=hold`): `WEAPON_HOLD_LOG.md`.

## Ben Gurion airport and the way to it (`city/airport/`)
In the ordinary game (`?airport=0` turns it off): terminal 3 and everything from the Ayalon to 3 km round the field, 98 km² at its real place, size and ground height.
Built from the map by `tools/tlv/airport/` (the order is in `CLAUDE.md`), the buildings by `blender/make_airport.py` and the things by
`blender/make_airport_kit.py`, into `city/assets/airport/` (450 squares of 500 m, loaded only near the player). `airport.js` the ground and roads,
`stuff.js` trees, lamps, signs and buildings, `studio.js` the test page `?studio=airport`. Checks: `check.py -v` (0 errors) and
`tools/test/ap_drive.js`. The story, the sources and the decisions: `AIRPORT_LOG.md`; square by square: `AIRPORT_SQUARES.md`.
Ground colour: Copernicus Sentinel-2; heights: Copernicus DEM; map: OpenStreetMap, through Overture Maps.
