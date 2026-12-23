# Sunset Bay

A low-poly open-city game that runs in the browser (desktop and phone).

Play: open the GitHub Pages link of this repository (`index.html` opens the game, which is in `city/`), or serve the repository locally.

## Sunset Bay, the white city (`city/`)

A second game built entirely from Blender models, in Hebrew. Open `city/` on the GitHub Pages link. It's a Mediterranean
city by the sea on a sunny day:
- **The city:** 6 × 5 blocks (about 730 × 390 m) of white Bauhaus buildings (long balconies with rounded ends, ribbon
  windows, shutters, AC units, solar water heaters, shops with Hebrew signs) and white classic buildings, and a
  district of glass towers (four blocks), with more towers on the skyline.
- **The seafront:** a promenade with palms, benches and beach showers; a beach with striped umbrellas, teak sun
  loungers, deck chairs and lifeguard towers; in the sea, the swimming area's floats, a rock breakwater, yachts
  heeling under sail, motor boats, jet skis, kayaks and a cargo ship on the horizon.
- **The streets:** palms and trees, lamps, crosswalks and traffic lights, and things on the sidewalks: bins, hydrants,
  bollards, benches, café tables and chairs, planters, bottle recycling cages, mailboxes, street signs, guard rails by
  the crossings, dumpsters, and road works with steel barriers and cones. They break, fly or fall over when a car hits
  them (see below).
- **Cars and people:** a hatchback, a sedan and a crossover with Israeli number plates, and people: 320 cars in
  traffic on two lanes each way, 450 parked and 1,200 people (120, 180 and 400 on phones). Traffic stops at red lights
  and signals before it turns, cars park and pull out, pedestrians cross with the lights, and you can walk, take any
  car, fight, and do delivery and taxi jobs (paid in shekels).
- **Life everywhere:** people sit on the benches and at the cafés, stop on the phone, talk in twos and threes, look in
  the shop windows and wait at the crossings; on the beach they lie on the loungers and swim. Drivers turn the wheel
  and look about. The palms and trees sway in the wind, flags wave on the promenade, gulls circle over the beach and
  the waves run up the sand in foam.

The assets come from `blender/export_city_assets.py` (`city/assets/city.glb` and the textures in `city/assets/tex/`),
`blender/export_game_assets.py` (`city/assets/actors.glb`), `blender/make_cars.py` (`city/assets/cars.glb`),
`blender/make_props.py` (`city/assets/props.glb`) and `blender/make_beach.py` (`city/assets/beach.glb`). Like the cars and people in the first game, they load
from a web server: to play locally, run `python3 -m http.server` in the repository and open `http://localhost:8000/city/`.

On desktop the cars and people are detailed models made in Blender (`assets/sunset_bay.glb`, built by
`blender/export_game_assets.py`): a Hyundai i20 (the SUVs), a sedan, and six people who walk, run and aim.
They load from the web server, so to see them locally serve the folder (for example `python3 -m http.server`)
rather than opening the file directly. On phones, or if the models can't load, the game uses its simple models.

## The city's layout: taller buildings, gaps, alleys, a park, painted curbs

- **New buildings, modelled in Blender** (`blender/sunset_bay_city.py`, exported by `export_city_assets.py`):
  - eight residential towers of 9 to 16 floors (`residence()`): a stone-clad base, then plaster or Jerusalem stone;
    balconies with glass railings, either staggered floor by floor or stacked either side of a projecting middle
    band; sliding doors behind them and AC units; small windows in the side walls; a pergola terrace, the lift room,
    solar water heaters and an antenna on the roof. The ground floor is either shops or a lobby set back behind stone
    columns, with a hedge in planters;
  - four "Tama 38" blocks (`bauhaus(..., tama=True)`): an old block with a tower of steel balconies bolted on at each
    end and a new floor on the roof, set back behind a terrace under a pergola;
  - three new wall finishes, baked like the others: warm sand plaster, light grey render, and Jerusalem stone.
- **Where they stand** (`fillRun`, `run`, `buildBuildings` in `city/index.html`):
  - the residential towers are more likely toward the middle of the city, so the skyline rises there;
  - shops are mostly on the main streets (two east-west streets and one north-south street). The other streets are
    mostly flats, with only some shops;
  - about half of the neighbouring buildings have a 3–6 m gap between them;
  - about half of the blocks are cut by a 5 m paved alley, with a dumpster and a lamp in it, which leads into the
    block's courtyard, where there is a row of trees;
  - each building is its own solid, so you can walk into the gaps, the alleys and the courtyards;
  - one block is a park (`buildLawns`): four lawns (a mown lawn baked in Blender, `blender/make_grass.py`), paths
    crossing them, trees, palms, benches and lamps.
- **Painted curbs** (`blender/make_curb_paint.py`, `buildCurbPaint`), marked as on Israeli streets:
  - red and white, where no one may stop: within 13.5 m of each crossing, 3 m either side of a hydrant, and along a
    few whole block sides;
  - blue and white along the paid parking;
  - bare concrete on some sides, where parking is free;
  - the paint is baked in 1 m stripes, with ragged ends, chips where tyres and shoes rub, gutter grime and sun
    fading;
  - parked cars keep off the red and white: their whole length must be clear of it.

## The highway, the bridge and the interchange (`city/assets/roads.glb`, `roads_big.glb`)

East of the city, past open ground, a highway runs north–south with four 3.6 m lanes each way. The city's street
along `CZ` leaves through a gap in the east row of buildings, rises on a fill between retaining walls, crosses the
highway on a bridge 7 m up, and comes down on the far side. There it becomes a two-lane country road.

- **Modelled in Blender** (`blender/make_roads.py`, with `propkit.py`). One baked texture set per file.
  - `roads.glb`: the small things.
    - an F-shape concrete median barrier;
    - a W-beam guard rail;
    - a noise wall with ribbed steel panels;
    - a 12 m two-armed lighting column;
    - a retaining-wall panel;
    - a rubber speed bump;
    - a fuel pump island, a price pylon and the station's shop.
  - `roads_big.glb`: the big things.
    - the bridge deck with its box girder and parapets;
    - a hammerhead pier;
    - a lattice sign gantry;
    - the filling station's canopy.

  ```
  python blender/make_roads.py [--size 2048] [--renders DIR]
  ```
- **In the game** (`buildHighway()`):
  - **Road surfaces:** the asphalt and markings are drawn along polylines.
    - Lanes are dashed. The inner edge is yellow and the outer edge white, broken where the ramps join.
  - **Models:** the Blender modules are laid as instances, with whole matrices (`modM`).
    - The retaining walls and the fill's parapet are sheared to follow the road's slope.
    - The deck segments and the pier are scaled to the span and the deck height.
  - **Signs:** four gantries carry green Hebrew/English boards, drawn on one canvas atlas:
    - destinations;
    - "יציאה 12 · 1 ק״מ" ("Exit 12 · 1 km") before the exit;
    - "מפרץ השקיעה ↗" ("Sunset Bay ↗") at it.

    A "כביש 2 / Highway 2" sign points the way out of the city.
  - **Interchange:** a diamond with four ramps, which meet the street at grade in T junctions on either side of the
    bridge.
  - **Filling station:** beyond the east junction.
- **The bridge is layered.** `groundY(x, z, hint)` returns the deck's height over the highway only for what was already
  up there a moment ago (`hint`: the car's or the player's height).
  - Cars on the highway pass under the deck, and cars on the deck drive over it.
  - Solids carry `yMin`/`yMax`, so the parapets stop only what is on the deck and the pier only what is under it.
  - The highway's thin solids don't push the camera.
- **Highway traffic** (`mode 'hw'`): cars at 90–115 km/h.
  - Each keeps its distance from the car ahead (the intelligent driver model).
  - They change lanes to pass and drift back to the right.
  - Past either end of the highway (out of sight in the fog) a car comes round again.
  - **Leaving by an exit:** some take an exit down the ramp and turn into the city's street. From there they are
    city traffic, stopping at the lights.
  - **Joining from the city:** a third of the city's cars that can turn east at the city's edge do so. They go up an
    entrance and merge: from the outer lane to the south-bound side, from the inner lane over the bridge to the
    north-bound side.

### The winding highway, the river and the cable-stayed bridge (`bridge.glb`, `trucks.glb`)

- **The alignment** (`HWA`): a 1 m table of the centreline over 13.2 km. The country holds 6.6 km of it; the rest
  runs on into the far land.
  - It is straight by the interchange. North and south of it, reverse curves of radius 600–900 m swing the road
    east and back.
  - It rolls gently, and is banked up to 4.5% in the curves.
  - `hwPt(s, v)` gives a point on the road, `hwRoadY` its height, and `hwSV(x, z)` turns a point back into (s, v).
    The walls, rails, lights, gantries, markings and line solids are all laid along it.
- **The land** (`TERR`): a 5 m height grid of gentle hills around the highway.
  - Cuts and fills follow the road.
  - A river valley crosses it (see "The river" below).
  - `groundY` uses it outside the city.
- **The bridge:** a cable-stayed bridge about 940 m long carries the highway over the river.
  - Two 85 m inverted-Y pylons, each with two fans of 10 stays.
  - A steel-box deck on approach piers every 40 m, with abutments at the ends.
  - The deck crests 3 m over its middle.
  - Modelled in Blender (`blender/make_bridge.py`): the deck segment, the pylon, the viaduct column and its cap,
    the abutment, and a truss span and pier.
- **Trucks** (`blender/make_trucks.py`, all original designs):
  - three conventional (long-nose) tractors (red, white, blue) with box, reefer and tanker trailers;
  - a box truck;
  - an intercity coach.

  Trucks drive the right lanes at 80–95 km/h. The trailer turns about its kingpin. They are solid but kinematic:
  cars bump off them. (Rebuilt in more detail later: see "The trucks, rebuilt" below.)
- **More traffic:** 130 cars and 42 trucks on the highway (54 and 16 on phones).

### Service plazas with a walk-in store (`GasMart` in `roads_big.glb`)

There are four plazas, a pair facing each other across the highway north of the city and another pair south of
the bridge. The highway was lengthened to 6.6 km to make room for them. The road runs level and unbanked past each
plaza (`PLAZAS`, in the plaza's own coordinates `a` along the traffic, `w` out from the pavement).

- **Layout:**
  - a slip road off the outer lane: a deceleration lane along the shoulder, then curving out, with the edge line
    broken where it leaves;
  - two fuel canopies with eight pump islands (twelve places to stop), a price pylon at the way in;
  - the store, its front of clear glass toward the highway, a red sign "מרכול הדרך · 24/7", with marked parking in
    front;
  - a trucks' lot with rigs parked side by side, lights over the lot;
  - a slip road back with an acceleration lane;
  - blue "שירותי דרך" (services) signs: one about 1 km before, one at the way off.
- **The store is a real shop:** the city's shop system furnishes it as a grocery (shelves, fridges, the counter and
  the shopkeeper) when you come near, and you walk in through the open sliding door.
- **Traffic:** a share of the highway's cars want to stop.
  - They move to the outer lane, take the slip road and drive to a free pump. The pumps' lanes work as queues: a
    car takes the farthest place it can reach and leaves only when the places ahead of it are free.
  - They wait 18–50 s, then drive out through the lot at a walking pace and merge back.
  - At the start about half the pumps are taken and a few cars are parked at the store.

### The farm country (`farm.glb`, `tex/fields_*.jpg`)

East of the highway and north and south of the city, the land is farmed the way the American Midwest is (`FARM`):

- **Section roads:** gravel roads on a 400 m grid wherever the land is open (not over the highway's ground, the
  river's valley, the city, the interchange or the plazas). Each road has a crowned carriageway 7 m wide, ditches
  either side, and a profile that follows the land smoothed over 60 m.
- **Fields:** 200 m squares between the roads, each a crop with its rows one way or the other:
  - corn, soybeans, wheat;
  - plowed ground;
  - pasture;
  - hay.

  Grassy headlands run along the roads. The textures are baked in Blender (`blender/make_fields.py`, eight
  tileable tiles in one atlas). The ground shader picks each point's crop from a data texture, grades its colour,
  and breaks up the tiling with low noise.
- **Real grass and crops near you:** about 8,000 clumps of blades round the camera (on a phone, fewer and closer),
  each standing on the ground at its own place, its kind from the same data. The wind sways them.
  - corn 2.3 m tall in its rows;
  - soybeans in theirs;
  - golden wheat;
  - pasture and verge grass;
  - the hay's stubble.

  Nothing grows on the roads, the yards, the paving or the water.
- **16 farmsteads** by the roads, midway between the crossroads (`blender/make_farm.py`, original designs). Each
  has:
  - a gravel drive with a mailbox;
  - a house on its lawn behind a white board fence, either a two-storey farmhouse (lap siding, a porch with its
    rail and swing, shutters, a chimney) or a ranch house with its garage;
  - a red gambrel barn with white trim, X-braced doors, a hay door and a cupola;
  - a concrete stave silo;
  - two or three galvanised grain bins;
  - a steel machine shed;
  - a windmill;
  - a green tractor;
  - oaks, and a double windbreak of spruces behind it all;
  - a few round bales.

  Everything is solid: the buildings are boxes along their sides, the round things are posts.
- **Pastures** are fenced with three wires on timber posts and have black cattle grazing in them. Round bales lie
  in the hay fields.
- **Power lines:** timber poles with crossarms every 45 m along the north–south roads, their three wires sagging
  between them.

### The river (`river.glb`, the willows and cottonwoods in `palms.glb`)

The river runs about 8.6 km from beyond the south edge, under the highway's cable-stayed bridge, and out east into
the far land (`RIVER`: points every 20 m).

- **Its course:** it meanders, swinging up to 40 m either side of its old line about every 900 m, but not near the
  highway's bridge.
  - Its water is 48–112 m wide and changes slowly along it.
  - `riverQ(x, z)` gives a point's distance from the water's edge and where it lies along the river.
- **Its banks** (`riverProfile`):
  - The bed is 3 m deep in the middle and shelves up quickly to the edge.
  - A beach sits just above the water: narrow on the outer side of a bend, and a wide sand or pebble bar on the
    inner side.
  - A bank rises 5 m over 22 m to the floodplain, which meets the rolling land over 150 m more.
- **The ground by the water:** sand, pebbles on the bigger bars, and dark mud under the shallows and under the
  reeds. The edges blend smoothly between the ground's 5 m points.
- **The water** is a ribbon across the whole river, 14 strips wide, and runs 4 m under the beaches on either side
  so its edge never shows. Each point carries its distance from the edge, the depth over the bed, and the river's
  direction. The shader gives:
  - clear brown-green water in the shallows and deep green-blue in the middle;
  - the sky reflected more as the eye looks along it (tinted, so it never turns white);
  - ripples that run downstream with the current;
  - foam along the banks;
  - a soft fade where it meets the sand.
- **Reeds** grow in long runs along the banks without bars, from 4 m out in the water to 4 m up the beach. They are
  a ninth kind of the real grass, 1–2.5 m tall, and sway in the wind.
- **Trees** stand along both banks in groves:
  - weeping willows near the water: a leaning trunk, arching limbs, and a curtain of hanging cards of narrow-leaved
    strands;
  - tall cottonwoods higher up.

  They are made in `blender/make_palms.py` with the street trees, with full detail near you and a light version
  further off, and they sway in the wind.
- **Things by the river** (`blender/make_river.py`, original designs):
  - **A suspension footbridge** for walkers, 116 m long. Green steel portal towers stand 100 m apart with arched
    tops. Two main cables hang between them and are stayed back to the abutments, with a hanger every 2.5 m. The
    deck is 2.2 m of grey planks between wire rails. It stands where both ends are level on the floodplain, and
    you can walk across it.
  - **Two fishing docks** on plank decks over round posts, each with a ladder, cleats and a bench. A rowboat is
    tied alongside each one, and there is a picnic table on the bank. You can walk out on them.
  - A canoe drawn up on a bar, river stones on the beaches and in the shallows, boulders, and driftwood logs.
  - **Families of mallards**, four to seven ducks each, paddle slowly along the banks and turn back after a while.
- **The far land:** beyond the country's ground, to the north, south and east, the land goes on past the fog. It is
  a mesh of 25 m squares with the land's own heights, the river's valley and the highway's cuttings.
  - The shader draws a patchwork of the same crops on it: 200 m squares with headlands, and gravel roads every
    400 m.
  - There is plain grass along the river and the highway.
  - The highway's pavement and its lines carry on out to it (its alignment now runs 13.2 km).

### Highway 6 and its two bridges (`bridges2.glb`)

A second highway crosses the country's north, about 8.2 km long (`H6`). It comes in from the far land in the east,
with a few long, gentle swings out there. It passes over Highway 2 and over the river, then turns toward the coast
round a curve (300 m radius at its tightest) and runs along it out into the far land again.

- **Its road:**
  - two lanes each way, 3.6 m wide;
  - a 1.2 m inner shoulder by a concrete median barrier, and a 3 m outer shoulder;
  - a yellow inner edge line, white dashes, and a white outer edge line;
  - guard rails where the ground falls away, in the curve and on the bridges' approaches;
  - lights on the median only near the bridges (it is a country road);
  - green signs to two made-up towns at its ends.
- **Its alignment** has the same arrays as Highway 2's (`alAt`, `alPt`, `alSV`). It turns too much to look its
  points up by z, so (x, z) → (s, v) uses a 40 m grid of its 10 m pieces instead.
  - Its profile follows the land, smoothed over 240 m.
  - It rises on eased vertical curves to cross Highway 2, and stays level 15.4 m over the river.
  - It banks up to 4% into the curve.
  - Highway 2's own line, its traffic and its plazas are untouched.
- **The ground** treats it the way it treats Highway 2:
  - cuttings and embankments with 1 in 2.2 slopes;
  - under the bridges, only cones of fill before the abutments, with the ground kept clear under the decks;
  - fields, farmsteads, trees and power poles stay off it (the wires span it);
  - the far land carries it on.
- **Two farm roads cross it at grade:** the north–south road at x = 1350 (east of Highway 2) and the east–west road
  on the coast stretch. Each crossing has a gap in the median barrier, stop lines and red stop signs (עצור) on the
  farm road, and the gravel eased to the pavement's height. Elsewhere the farm roads it cuts end before it.
- **Bridge A over Highway 2** (`TiedArch`, `blender/make_bridge2.py`, original design):
  - a white steel network tied arch, 124 m between bearings;
  - two box ribs rising 24 m and leaning 9° toward each other, joined over the road by struts and K-braces;
  - inclined hangers that cross each other in a net;
  - tie girders along the deck's edges, steel floor beams under a concrete slab, and a steel railing;
  - a pale LED line along each rib;
  - abutments with wing walls at its ends (`ArchAbut`).

  Its deck sits 9.3 m over Highway 2's highest pavement under it, which leaves 6.3 m clear under the ties.
  Highway 2's median lights are left out under it.
- **Bridge B over the river** (`ArchSpan`, `ArchPier`, `DeckAbut`): a concrete open-spandrel deck arch, three spans
  of 84 m with the middle one over the river.
  - Each span has twin arch ribs springing 14.5 m under the deck, spandrel columns every 7 m with cap beams, the deck
    slab with cornices, a stone balustrade of turned balusters, and lamp posts every 21 m.
  - Stone-faced piers with cutwaters stand from the springing down to the bed; the game scales them to the ground.
  - At its ends the arch ribs run into the banks, and stone abutments with wing walls hold the fill.
- **Its traffic:** 42 cars and 18 trucks (16 and 8 on a phone). They keep to their lanes (the faster cars inside, the
  trucks outside), follow the one ahead, brake for you, and come round again past the ends out of sight.
  - The trucks are Highway 2's rigs, tankers, box trucks and coaches.
  - Either highway's traffic ignores what is on the other one, over it or under it.
  - Cars only collide with what is at their own height, so you can drive over Highway 2's traffic on the bridge.
- **Collisions:** the median barrier, the rails and the bridges' parapets are solid at their own height, as are the
  abutments' faces and the piers under the decks.
- **More country to explore:** the farmland west of Highway 2, between the city's ends and the north and south edges
  (the river's west bank, the west farm roads, the coast stretch), used to be closed off behind an invisible wall left
  from the first city. That wall now stops at the city's skyline (705 m past its ends).

- **Speed bumps:** yellow and black, on a few of the quieter streets.
  - Cars slow to a crawl over them.
  - The suspension rides over their 5.5 cm.
  - No one parks on them.

### The trucks, rebuilt (`trucks.glb`)

The trucks were made of plain boxes. `blender/make_trucks.py` now builds them from lofted, rounded shapes:

- **The tractors:**
  - a rounded hood sloping down to a chrome grille, with flared front fenders over the steer wheels and the
    headlamps in them;
  - a wrapped chrome bumper, air cleaners on the cowl, hood mirrors;
  - a cab with a raked two-piece windscreen in a rubber frame, doors with their windows, handles and grab bars,
    west-coast mirrors on arms, a sun visor and five marker lamps;
  - a mid-roof sleeper whose roof fairing rises from the windscreen, side extenders, and an accent stripe in each
    tractor's own colour (silver, blue or gold);
  - chrome fuel tanks on straps, steps, a tool box, twin exhaust stacks with heat shields, air horns;
  - quarter fenders and mud flaps over the drive tandem, the fifth wheel and the air lines.
- **The 53' vans:**
  - composite side panels between logistic posts, rails, aerodynamic side skirts, and red-and-white reflective tape;
  - a sliding tandem on air bags, landing gear with its crank, crossmembers under the floor;
  - the rear frame with two swing doors (locking bars, handles, hinges), the lamps, and an under-ride bumper;
  - the reefer van's unit has its grilles and panel, and its fuel tank hangs under the floor.
- **The tanker:** an elliptical stainless barrel with stiffening rings, manholes inside rollover rails, a catwalk,
  hose tubes, a valve cabinet, a rear ladder, and fenders over the tandem.
- **The box truck:** a rounded cab over the front axle with a big windscreen, an aluminium box with rub rails, and a
  roll-up door.
- **The coach:** a rounded front with a raked windscreen and a destination sign, a band of tinted side windows,
  real wheel arches, luggage bays, bug-eye mirrors, and the air-conditioning on the roof.
- **The wheels** are lathed: tyres with rounded shoulders, dished rims, hubs and lug nuts, with duals on the drive
  axles.
- **Checks in the script:**
  - the coupled rig's trailer nose (and the reefer unit) clears the tractor's back;
  - nothing on the tractor reaches up into the trailer's floor over the fifth wheel;
  - nothing goes below the ground.

**Fixes in the game:**
- **Trailers follow the tractor.** The trailer's axles were recomputed from the kingpin's new place along the
  trailer's old heading, so the trailer never turned. On Highway 6's 90° curve the trailer stayed pointing the old
  way, across the road. Now its axles are dragged after the kingpin, so it follows the tractor through the bends and
  cuts slightly inside them.
- **No more cars inside trucks:**
  - The search for the vehicle ahead covered only what was within about 24 m of a single point, because the cars'
    grid has 16 m cells. A car close in front of a truck, or a truck close in front of a car, could be missed, and
    the follower drove into it. The search now runs along the whole stretch of the lane.
  - The same applied to the check that a lane is clear before moving into it.
  - A vehicle that is changing lanes now counts as being in both lanes. Before, a car and a truck could move into
    the same gap at the same time.
- Each model's length and offset in the traffic code match the new models.

### Grass everywhere, the plazas, the way out of the city, and more in the country (`country.glb`)

`blender/make_country.py` builds `city/assets/country.glb` with propkit. All the designs are original:
- **plaza buildings:** a picnic shelter with two tables, and a restroom block;
- **signs:** a roadside billboard (the game puts the picture on its face), and a stone wall with a planter (the
  game writes the town's name on it);
- **wind turbine:** the tower with its nacelle, and the rotor. The script asserts that the blades clear the tower.

**Grass.** The near ring of blades (30 m) is now followed by a far layer of broad clumps that reaches 165 m (70 m on
phones). It fades in as the near ring fades out, so no edge shows.

The far land has grass too. `buildFarLand` keeps its 25 m grid as a texture for the grass shader. For each grid
point the texture holds:
- the mesh's own height;
- the verges' weight;
- the distance to pavement or water.

The shader then rebuilds the far land's fields with the same hash its ground uses, so the crops and roads match.

**The service plazas:**
- **Lawns:** a planted strip along the highway, a picnic lawn with the shelter and pines, and a lawn with the
  restroom block. Each lawn has a flush concrete border.
- **Planting:** oleanders, shrubs and cypresses, and a ring of trees round the lots.
- **The grass round the plazas:** the mask now keeps only the paving bare. The rest is mown lawn, where before the
  whole zone was bare.
- **A check:** the pumps still fill and empty in a simulation.

**The way out of the city:**
- **North and south of the city:** the 700 m of grey asphalt is now a park. The skyline's towers stand on paved
  squares among lawns and groves, and the minimap shows it green.
- **The east edge:** a belt of eucalyptus, pine and cypress runs along it.
- **The street to the interchange:** palms line it, and a stone wall at the city's door reads "ברוכים הבאים למפרץ
  השקיעה".
- **The interchange's infields:** drifts of oleanders and shrubs, with cypresses standing among them.
- **The highway's edge:** it no longer shows a black band. The skirt under the pavement's edge now slopes out
  1.5:1 and is lit from above.

**In the country:**
- **Billboards:** six along Highway 2 and Highway 6, carrying four original Hebrew adverts.
- **Windbreaks:** rows of cypress or eucalyptus on the headland of some farm roads. In the country they stand west
  of the road, away from the power line. They also run out into the far land.
- **Woods and groves:** woods along the river's far reaches, and groves on the open ground beside the highway.
- **A wind farm:** twelve turbines on the rise east of the country. Their noses face the sea wind, and the rotors
  turn.

Everything is placed through one check, `xClear`. It keeps things off:
- the highways and the ramps;
- the plazas;
- the farm roads;
- the farmsteads;
- the river;
- the skyline's towers;
- what already stands there (the `POSTS` and the new things' own spots).

Everything is instanced and culled by distance.

### The country's trees and grass, remade (`trees.glb`)

**The trees** are card trees now, like the city's palms and street trees, in place of the smooth balls they were.
`blender/make_trees.py` (with its helpers in `blender/treekit.py`) builds `city/assets/trees.glb`.

Each tree:
- has limbs of tapered rings with a bark texture;
- has a crown of leaf cards cut out by their texture's alpha;
- has the cards' normals turned out from the crown's centre, so a crown shades as one mass of leaves, not as flat
  cards;
- comes in a near version and a light far version (`...L`);
- has its textures painted in numpy.

The six designs, all original:

| Model | Height | Bark | Leaves |
|---|---|---|---|
| A river red gum | 19 m | Pale and mottled. | An open crown of hanging clumps of sickle leaves. |
| An Aleppo pine | 12 m | Red-brown plates. | A flat umbrella of needle tufts. |
| An Italian cypress | 10 m | — | A slim flame of scale foliage, never black now. |
| An olive | 6 m | Grey. | A silvery crown. |
| A shrub | 1.6 m | — | — |
| An oleander | 2.4 m | — | Pink and white flowers. |

The script asserts, for every model:
- each leaf texture's coverage and brightness;
- each model's height and face count;
- that nothing reaches below the ground.

**In the game,** the trees are drawn like the palms, by `lodInstanced`:
- near and far versions, in the wind, with alpha-cut shadows;
- each kind out to its own reach (eucalyptus 2.2 km, shrubs 500 m);
- each set kept in 128 m cells, and each frame walks only the cells in view;
- a per-tree scale.

A card seen from behind keeps the crown's outward normal. The farmsteads' windbreaks are cypresses now, and their
house trees are an LOD set too.

**Placement:**
- the interchange's infields have clumps of bushes, with no lone cypresses;
- the windbreaks mix gums and cypresses, with gaps;
- the plazas have olives on the picnic lawn;
- the park's groves mix gums, pines, olives and cypresses.

**The grass:**
- **Near blades:** clumps of 18 thin curved blades (1–2 cm wide), dark at the foot and light at the tip. Their
  normals point mostly up, so the meadow shades as one surface and its facets don't flash.
- **Colour:** each clump is tinted by the ground's own variation (the same noise as the field texture under it), and
  by patches of lush and dry grass, so the blades and the ground vary together.
- **Far layer:** clumps of nine narrow blades with gentle growth with distance, where before there were broad
  spikes.
- **Wheat:** a layer of its own. Tillers of golden stalks with nodding ears grow in the field's rows, and they sway.
- **The park:** the park round the skyline's towers has mown lawn blades now, except on the towers' squares.

### A bigger city: nine rows of blocks

The city now has **9 rows of blocks** where it had 5: two new rows on the north side and two on the south side,
54 blocks in all. It reaches from z −359 to +359 m.

The grid is still laid out at runtime from `NX`, `NZ`, `Xs` and `Zs`, so the change is mostly in the numbers:
- `JC=(NZ-1)/2` is the middle row, and its street `CZ=Zs[JC]` is still the exit street to the highway.
- `J0=2` is the first of the old rows. The towers, the park block, the commercial streets and the speed bumps are
  placed relative to it, so the old centre stands where it stood.
- Four new street names, all made up for this city.
- The skyline park around the city now has one fixed outer edge, `PARK_Z=905`. Only its inner edge moves out with the
  city.
- More life to fill the streets: 390 moving cars, 560 parked cars and 1420 people (140, 220 and 460 on phones).

**Draw calls.** More blocks would mean more far meshes. The far blocks are merged into 420×300 m regions, one mesh
per material. When a block in a region is close enough to be drawn in full, the region's mesh skips that block with
draw groups: each run of far blocks is one group. A full street view stays at about 800 draw calls.

## The police (`city/assets/police.glb`)

`blender/make_police.py` builds `city/assets/police.glb`, all original designs with no real emblem:

| Model | What it is |
|---|---|
| `PoliceStation` | A three-storey station, 44 × 20 m: white with a blue band and a blue fin, ribbon windows, an entrance canopy on two posts with steps and a ramp, a blue lantern, a radio mast on the roof, and a board on the parapet for its sign. |
| `FlagPole` | A pole with a plain blue flag. |
| `Fence`, `Gate` | A 10 m run of railings; a guard booth with a red and white barrier. |
| `Lightbar`, `LightbarLens` | A patrol car's roof bar; its lenses, red on the left and blue on the right. |
| `PushBar` | A push bar for the patrol car's nose. |

The script asserts each model's size and that nothing reaches below its origin. Everything is baked into one atlas.

**The stations.**
- **In the city:** the station takes a whole block in the new northern rows. The building faces the street, with the
  sign "תחנת משטרה" written on its board by the game. East of it is a fenced yard with a barrier at its gate and two
  rows of parked patrol cars.
- **In the country:** a second station stands south of the country road, east of the interchange. Its ground is
  levelled, and the farms, trees and grass keep clear of it.

**The patrol cars** are sedans with:
- a white paint with a blue band, and "משטרה" on the front doors, painted by a shader on the body's own coordinates;
- the lightbar, which flashes red and blue in turns while chasing;
- the push bar.

Far away they are drawn instanced like the other cars, lightbar included. Ten patrol cars drive in the city's
traffic and four on the highways.

**The wanted level: one to five stars**, shown under the clock. Crimes raise it, and more so when police see them:

| Crime | Weight |
|---|---|
| Running over a pedestrian | 1 |
| Taking a car from its driver | 1 |
| Knocking someone out in a fight | 1 |
| Hitting an officer, ramming a patrol car, taking a patrol car | 2 |

**The chase.**
- Patrol cars near by join the chase first. Then cars come from a pool: up to 2, 3, 4, 6 and 8 cars for 1–5 stars.
- A car from the pool appears out of sight, 150–320 m back along the player's track. Without a track (the player
  stands still), it appears at a crossing 150–300 m away.
- A chasing car follows the player's track (a crumb every 6 m, cutting the loops it can see across). Off the track,
  in the city, it goes from crossing to crossing along the streets. In open country it goes straight for the player.
  It slows for the track's bends, and backs off and turns when it gets stuck.
- Near and in sight, it goes for the player. From three stars it rams a car that is still moving; otherwise it pulls
  up beside the player.
- **On foot:** when a chasing car stops near the player, two officers in navy get out and run after him. From three
  stars they punch.
- A siren (a swept oscillator) gets louder as the nearest chasing car comes.

**Caught:**
- in a car, standing still with a police car within 7.5 m for 3 s;
- on foot, held by an officer for 2 s;
- or knocked down near the police.

The fine is 10% of the money (at least ₪200, and never more than the player has). The screen fades, and the player
stands at the nearest station's door.

**Getting away:** out of every police car's and officer's sight for 8 + 4 s per star, the stars blink and one goes,
then the next.

**Collisions.** The game's solids are kept in a 32 m grid, so a car's or a person's collision test looks only at what
is near it. A five-star chase stays under 4 ms of script per frame.

Not done yet: roadblocks, traffic pulling over for a siren, and a station lobby to walk into.

## The railway and its trains (`city/assets/rail.glb`, `city/assets/train.glb`)

**The line.** About 3.9 km of double track, its centres 4.5 m apart. It runs:
- **Central (מרכז):** a terminus north of the city at (−175, −960). The buffer stops are at its west end with a
  station building across them; the platform is on the north side.
- **West leg:** east along z = −960, climbing at up to 1.7% to cross Highway 2 on one 64 m through-truss span, its
  rails 6.6 m over the pavement.
- **The curve:** radius 430 m, then south along x = 1150.
- **Airport station (שדה התעופה):** a platform on the east side with a small glass building. It is ready for the
  airport, which comes next.
- **Level crossings:** gates and lights on the country road east of the interchange, and on the gravel roads at
  z −838.5 and z 361.5. The other farm roads end short of the line.
- **River:** a viaduct of four 64 m truss spans on concrete piers, the rails level over the valley.
- **The end:** a tunnel portal at z 1470 into a hill raised over it. The track ends inside, where the trains turn back
  unseen.

The line has its own alignment (1 m samples, like Highway 6's). The game shapes the land to it:
- a formation 0.78 m under the rails' top, with cuttings and embankments at 1 in 2 (1 in 1 into the hill);
- the ground under the bridges kept clear;
- levelled yards beside the platforms.

Fields, farm roads, trees, grass, power lines and the river's things keep clear of it. Ballast, sleepers (one every
0.65 m) and rails are built at load, instanced.

**`blender/make_rail.py`** builds `rail.glb`, all original designs:

| Model | What it is |
|---|---|
| `TrussSpan` | One 64 m span of a Pratt through truss, 7.7 m tall, with a ballasted deck, walkways and railings |
| `Pier`, `Abutment` | A concrete pier between two spans; a bridge's end with its wing walls |
| `Platform`, `Canopy` | 20 m of platform (0.6 m over the rails, its edge 3.9 m from the line's centre); 20 m of winged canopy with benches |
| `HeadHouse` | Central's building, 52 × 28 m: a glazed vaulted hall between two stone wings, a clock, a sign board ("תחנה מרכזית") |
| `AirportStop` | The airport station's glass building with its sign ("שדה התעופה") |
| `TunnelPortal` | An arched portal, 11.2 × 7.4 m, with a 40 m lined bore dark at its end |
| `LCPost`, `LCLamp`, `GateBase`, `GateArm` | A level crossing's post with a cross board and two lamps; the barrier's cabinet and its red and white arm |
| `BufferStop`, `Signal` | A track's end; a three-lamp signal |

**`blender/make_train.py`** builds `train.glb`. Every car has a far version (`_L`, a few dozen faces), and the script
asserts each one's width, height, length and face count:

| Car | Length | What it is |
|---|---|---|
| `LocoF`, `LocoP` | 21 m | A diesel-electric locomotive with a full-width cab and a long hood, in a freight livery (orange) and a passenger one (white, a teal band) |
| `Hopper`, `Boxcar`, `Tank`, `Flat` | 16–18.5 m | A covered hopper, a boxcar with a sliding door, a tank wagon, a flat wagon with two plain containers |
| `Coach`, `CabCar` | 26.4 m | A double-deck coach; the same coach with a driving cab |

**The trains.**
- **Passenger:** a cab car, four coaches and a locomotive pushing, on the platforms' track. It runs at up to 30 m/s
  and 25 m/s round the curve, and brakes on a braking curve. Its round is:
  1. Central;
  2. the airport (30 s);
  3. the tunnel's end (45 s, out of sight);
  4. the airport;
  5. Central (50 s).
- **Freight:** two locomotives and 14 wagons on the other track, at 22 m/s, between Central and the tunnel.
- Each car is placed from its two bogies on the line, so it follows the curve and the grades. Near cars are drawn in
  full and far ones (over 380 m) in their far version, instanced per model.

**The crossings.** The lamps start flashing when a train is under 25 s away. The arms come down 5 s later, over 6 s,
and go up 3 s after the train has gone.

**The train is solid.**
- Standing on the track: the player is pushed aside and, if the train is moving, hurt and knocked down.
- A car on the track is shoved off it.

**Riding the passenger train.**
1. When it stands at a platform, walk up beside it and press **F** (the same key as for cars) to board.
2. The camera rides over the roof, behind your car, turned the way the train goes.
3. At the next station, press **F** to get off onto the platform.

The minimap shows the line (dark, dashed white) and its platforms.

**Changes from the plan:**
- The route stays inside the country's grid, where the ground has real heights for physics. The planned route,
  south-east to x 4200, would have left it. So there is no overbridge under Highway 6, the river crossing is on
  x = 1150, and the tunnel is in a hill raised for it.
- The steepest grade is 1.7%, not 1.5%. At 1.5% the line could not climb from Central over Highway 2 in time.
- No station access road yet: the stations are reached across the fields.
- The bridges, platforms and buildings have no far versions; they are few and cheap.
- No bell sound at the crossings.
- No car waits at the gates, because no traffic drives the country road east of the interchange yet. A car that
  stops on the track is shoved off by the train.

## Polish before the airport (v30)

I played the game through before the airport stage: the city, both highways, the plazas, a ride on the train and a
walk on the beach. These are the faults I found and fixed, and the models I rebuilt in Blender.

**Faults fixed:**
- **The sea and the coast.** Seen from low over the sea, a green strip of land stood in the water. The far land's
  western column was drawn in the sea. It now starts at the promenade. The sand runs the whole length of the coast,
  the land blends down to it, and the sea and its foam reach 7 km either way.
- **Grass on hard surfaces.** One test, `hardAt(x, z, margin)`, now says where grass may not grow. It covers:
  - the ramps and the plazas' paths;
  - the farm roads and the country road;
  - both highways (not under their bridges);
  - the plazas' paving;
  - the railway's formation.

  The grass is masked with a 3.6 m margin, because a blade can sit anywhere in its 5 m cell. A scripted audit tests
  every grass position, about 171,000 of them, against the same surfaces: no hits.
- **Crops in the park.** The fields and their farm road no longer reach into the park band round the towers.
- **Black backs.** Metal parts baked with a high metalness (the gantries' and signs' backs, the canopies' soffits)
  looked black away from the sun. The game now caps their metalness at 0.4; glass is not changed.
- **Dark patches on the models (all Blender kits).** The baking tool, `blender/propkit.py`, baked all of a kit's
  models in one place, at the origin, so they shaded each other's ambient occlusion. That is the dark band on the
  middle of the tied arch's girder, where a pier stood during the bake. The tool now sets the models apart while
  it bakes and puts them back for the export. Every kit is baked again with it.

**Vegetation:**
- **Trees** (`blender/make_trees.py`, `treekit.py`). The near versions have 2.2 times the leaf cards at 0.7 times
  the size, so the crowns are full rather than blotchy. Other changes:
  - the cypress has a ragged edge;
  - the eucalyptus has more twigs;
  - the normals face outward from the crown.
- **Leaf edges.** The leaf textures bleed their colour under the transparent pixels. That removes the white fringes
  on the trees and the black edges on the palms and willows (`make_palms.py`).
- **Leaf material.** In the game the leaves are matte, with a weak specular and a little light through them. They
  use alpha-to-coverage where there is MSAA.
- **Grass.**
  - 26 blades a clump, thinner, tapered, of mixed heights and leans.
  - Greener: the dry tint only in rare patches.

**The train** (`blender/make_train.py`):
- **Windows.** Rubber frames, tinted glass, seat backs behind them and a mullion. The window bands are dark.
- **Livery.** A lime pinstripe with the teal band.
- **Doors.** Framed and glazed, with grab rails.
- **Roof and ends.** Air-conditioning units with grilles on the roofs; bellows between the cars.
- **Locomotives.** Horns, an aerial, rubber-framed cab windows, and hood hatches with louvred grilles.
- **Platform.** A departures screen hangs under the canopy, and a timetable board stands by a column.

**The filling stations** (`blender/make_roads.py`), an original brand in teal and lime:
- **Pumps.** A teal head, a lit pump number, card readers, small digit displays, hoses and nozzles.
- **Price pylon.** A teal top, and three prices in LED digits on both faces.
- **Canopy.** A light soffit with lit strips, a teal and lime fascia, columns on stone bases.
- **Shop.** Timber cladding at the sides and back, windows and wall lamps, a back door, the brand's band.
- **Kiosk** (at the city's exit). The same brand: timber sides, a canopy on posts, an ice chest.
- **`EVCharger`** (new). A post with screens on both faces, plugs and cables, and two bollards.
- **The plaza's empty lot.** It now has two rows of 19 stalls each beyond the pumps, nose to nose across a planted
  strip with olives and shrubs. About half the stalls hold parked cars. There are three chargers at the strip's end
  and a lamp over it.

**The railway, rebuilt** (`blender/make_rail.py`, `buildRailway` and `railLineside` in the game):
- **Track.** Concrete sleepers with rail pads, cast shoulders and clips, in 6.5 m `TrackSeg` pieces that follow the
  grade (about 1,100 of them, drawn instanced and culled beyond 450 m). The rails have a flat-bottomed profile: a
  bright running head, the web and foot in rust.
- **Ballast.** Coloured across the line: grey at the shoulders, darker and rust-brown under each track. A gravel
  cess walk runs each side, with concrete cable-trough covers on one side.
- **Lineside.** A post-and-wire fence at 12 m each side, telegraph poles every 50 m with four sagging wires,
  kilometre posts and relay cabinets by the signals and crossings. They stop at the bridges, the stations, the
  level crossings and the tunnel.
- **Stations.** Canopies along most of each platform, lamps on the open ends, a railing along the platform's back.
  The track crew's shed stands across the line from Central's platform.

**The filling stations' surroundings:**
- **The yard.** A drive-through car wash (`CarWash`), three vacuum posts and an air and water post.
- **The store.** A raised walk round its sides and back, a propane-cylinder cage on its side, a café terrace with
  four tables under teal parasols, flower beds and a bike rack, and a painted crossing from the pumps to its door.
- **The way in.** Three flagpoles and flower beds by the price pylon.
- **The slip roads.** Two staggered rows of trees on the outer side, shrubs between them and the highway.
- **The lawn.** Five groves of olives and eucalyptus round picnic tables, and a row of trees along the back.

**Changes from the plan:**
- **Grass.** It stays procedural: blades built in the game, not a baked Blender atlas. The game's blades already
  taper and vary, and they cost nothing to load.
- **Train lamps and numbers.** The head and tail lamps are not emissive, and the cars have no numbers.
- **Plazas.** The paving was not reduced; the lot is filled instead.
- **Railway.** No siding at the crew's shed, and no dog run on the plazas' lawn.

## Two more interchanges, things along the highway, the way out of the city (v31)

### Two new interchanges

| | Where |
|---|---|
| **North** | On Highway 2, where the farm road z = CZ−2400 crosses it |
| **South** | On Highway 6's coast leg, where the farm road z = CZ+2800 crosses it |

Each is a diamond like the city's:
- **The road.** The farm road climbs a fill between retaining walls and crosses the highway on a short bridge, 7 m
  up.
- **The ramps.** Four ramps meet the road at grade in T junctions.
- **The highway and the ground.** The highway runs level and unbanked through the interchange, and the ground round it
  is levelled to match.
- **Signs.** Exit signs.
- **Traffic.** Cars leave and join the highway through all eight new ramps.

### Things along the highway (`blender/make_roadside.py` → `roadside.glb`, `roadside_big.glb`)

All the models are original designs, built in Blender:

| File | Models |
|---|---|
| `roadside.glb` | Cone, barrier, arrow board, excavator, roller, site trailer, work light, speed camera, binoculars, truck fuel island |
| `roadside_big.glb` | Diner, arc sculpture, lookout deck, LED billboard, fountain, gateway wall, strip mall, drive-through, car showroom |

**Diner and truck stop** (north interchange, north-east corner):
- **The diner.** A retro diner with a neon sign, "דיינר הצומת" (the Junction Diner). It is open all day.
- **The car park.** Marked stalls with parked cars, two driveways from the interchange's road, and a walk and picnic
  tables by the door.
- **The trucks.** A yard with five parked rigs and a fuel island for trucks.

**River lookout:**
- **Location.** West of Highway 2 at d = CZ+1870, looking over the river and the cable-stayed bridge.
- **The hill.** It rises 11 m on a flat top 26 m across.
- **On top:**
  - **The sculpture.** About 21 m high, made of five interlocking painted steel arcs, all standing on a stone
    plinth.
  - **The rest.** A timber viewing deck, three binoculars and picnic tables.
- **From the highway.** A paved lay-by off the +s carriageway, with a sign, "תצפית הנהר" (River Lookout). The edge
  barriers and lamps stop for it, and a gravel path climbs from the lay-by to the top.

**Road works** (the −s carriageway, s 1840–2340):
- **What's there:**
  - the outer lane is closed off with cone tapers and a line of barriers;
  - a blinking arrow board stands before the closure;
  - an excavator, a roller, a site trailer and work lights;
  - a milled strip on the closed lane.
- **How traffic behaves** (`updateHW`):
  - No car changes into the closed lane in the last 700 m before it, or inside it.
  - A car already in that lane moves out when there is room. If it can't, it slows to stop before the taper, and
    inside the works it is moved out regardless.

**LED screens:**
- **Billboards and gantries.** Three LED billboards and two LED screens on gantries.
- **Messages.** One canvas texture, redrawn every 2.5 s, shows:
  - travel times;
  - "סע בזהירות" (drive carefully);
  - a warning of the road works ahead;
  - original adverts for the new places.
- **Speed cameras.** Four poles along the verges.

### The way out of the city

**West (between the city and the interchange):**
- **Gateway wall.** "ברוכים הבאים למפרץ השקיעה" (Welcome to Sunset Bay) in stone letters, with lamps and flower beds.
- **Fountain plaza.** A three-tier fountain, a paved ring, flower beds, a ring of trees, and a walk to the street.

**East (on the country road):**
- **North side.** A strip mall with five shops (bakery, pharmacy, café, toy shop, greengrocer) and a burger
  drive-through, with a shared car park and cars.
- **South side.** A car showroom, "מכוניות השקיעה" (Sunset Cars), with cars on display and flagpoles.

### How it is built (`city/index.html`)

**Zones and terrain.** The flat ground for the places is a list of zones, `RSZ`, each levelled with an eased edge. The
lookout is `RSL`: its hill and its lay-by. Each zone is wired into the rest of the game:

| Where | What it does there |
|---|---|
| `terrRaw` | The ground's height |
| `countryY` | The lay-by's surface |
| `FARM.out` | No fields or farmsteads on it |
| `hardAt` | Its grass mask |
| `xClear` | Nothing else is placed on it |

The highway's edge barriers and lamps stop at the lay-by.

**Building it.** `buildRoadside()` places the models instanced and distance-culled, with solids for collision. The
paving and stalls are draped over the ground. The signs come from one canvas atlas. The parked cars are ordinary
parked cars, so you can take them.

**Each frame.** `updateRoadside()` redraws the LED screens and blinks the arrow board.

**Tests:**
- grass on hard surfaces: 0 hits out of 170,046;
- road works: no car in the closed lane inside the works, none stuck, no NaN;
- interchanges: cars exit and enter at all of them, none stuck;
- trains, riding and collisions;
- `groundY` continuous over the lots, the hill and the lay-by;
- performance: 467–772 draw calls, about 4–4.5 ms of JS.

**Changes from the plan:**
- **Placement.** The diner is at the north interchange, not the south one.
- **Old sign.** The old welcome sign stays, next to the new wall.
- **Not done.** The building backs at the city's edge were not given a new facade.


## The airport and a flyable plane (v32)

### Where
East of the airport rail station (x 1176–1488, z −2395..−112), levelled to the station yard's height.
- **Runway 36/18:** north–south at x 1440, z −2300..−300 (2000 × 45 m), with edge lights, PAPIs and a windsock.
- **Taxiway:** parallel at x 1370, with four links to the runway.
- **Apron:** x 1238–1353, z −820..−265, with a taxilane at x 1325 and four stands with jet bridges.
- **Landside:** the terminal faces the station (a walk from the platform to its doors), plus a car park and an access road with a gate.
- **Other buildings:** a control tower, two hangars and a fuel farm.
- **Fence:** around the airside.
- The farm roads, farmsteads and windbreaks inside the area were removed.

### Models
- `blender/make_airport.py` → `airport.glb` and `airport_big.glb`:
  - lights, PAPIs, the windsock, signs and the gate house;
  - ground vehicles: baggage tugs with carts, a fuel truck and a stairs truck;
  - the terminal and its four jet bridges, the tower, the hangars and the fuel farm.
- `blender/make_planes.py` → `planes.glb`, original designs in a made-up airline's livery:
  - a twin-jet narrow-body (38 m);
  - a regional turboprop (27 m);
  - a four-seat light plane with a cockpit inside;
  - two propellers that turn.

### AI airliners
Three jets and a turboprop fly a full cycle, landing and taking off northbound on runway 36.
1. A straight-in approach on a 3° glide path.
2. A flare and touchdown.
3. Rollout, then exit at the north link.
4. Taxi south to the apron and park at a stand. Jets park at the bridges, with the bridge cab at the front door.
5. A turnaround of 60–90 s.
6. Pushback.
7. Taxi to link −320.
8. Line-up and take-off, then the climb away north.

**Locks.** Two locks keep planes apart:
- **Runway lock.**
  - An arrival holds it from 3 km out until it has passed the exit's holding line.
  - A departure holds it from its holding line until it is 50 m up.
  - A departure lines up only when the next arrival is beyond 7.5 km.
  - Arrivals are 7 km apart.
  - No new arrival appears while a departure waits at the holding line.
- **Apron lock.** One plane moves on the apron at a time.

**Go-around.** If the runway is not the arrival's at 1 km out, or someone stands on it, the arrival goes around.

**Taxiing.** Taxiing planes stop for a plane, the player or a car ahead. On the ground, planes push away whatever is in their way; a moving plane knocks the player down.

**Sound.** One shared engine roar, as loud as the nearest moving plane is close.

**Drawing.** The planes are drawn each frame, like the trains.

### The light plane
It is parked by the north hangar. F gets in.

**Flight model:** arcade but grounded.
- Thrust that falls off with speed, lift from the angle of attack, a stall past 16°, drag and a side force.
- Control rates grow with speed. The nose weathervanes into the airflow, and the wings level when the stick is let go.
- On the ground: rolling, brakes and nose-wheel steering. The nose comes up only once the plane is fast enough.
- Liftoff at about 27 m/s, stall at about 23 m/s, top speed about 150 km/h.

**Crashes.** The plane crashes when it:
- comes down too hard, too banked or nose first;
- lands in the sea;
- flies into a building, a turbine or an airliner.

After a crash, the plane goes back by its hangar and the player is put by it.

**World edge:** past it, the plane banks back by itself.

**Controls:**
- **Keys:** W/S throttle, the arrows pitch (up: nose down) and roll, A/D rudder, B brakes, V the cockpit view.
- **Touch:** the stick pitches and rolls; + and − set the throttle.

**HUD and minimap.**
- The HUD shows speed, throttle and height.
- The minimap zooms out while flying. It shows the airport, the planes, the trains and the police cars.

**Police.** They can't chase a plane in the air. The chase goes on after landing.

### Checks
- **`tools/test/ap_soak.js`:** an hour of simulated time gave 17 landings and 18 take-offs. It had:
  - 0 runway violations;
  - 0 planes stuck;
  - 0 go-arounds;
  - the closest two planes on the ground 39 m apart: a jet on the taxilane passing the turboprop's stand.
- **Go-around:** with the player on the runway, the arrival goes around.
- **Taxiing:** a taxiing plane stops 14 m before the player and goes on once the player moves away.
- **`tools/test/fly_test.js`:** an autopilot run.
  - It takes off and flies round the city at 260 m.
  - It lands on runway 36's centreline and stops.
  - A dive into the fields crashes, and so does a low pass into a building.
- **Other tests:**
  - grass audit: 0 hits;
  - trains and train collisions pass;
  - planes cost about 0.001 ms of JS per frame;
  - `cg_perf`: 488–757 draw calls, 3.8–4.7 ms of JS (as in v31); 576 calls flying over the city.
- **Interactions:**
  - the light plane parked on the runway sends an arrival round again;
  - the player flying 200 m over the runway does not;
  - the obstacle list stays at 1885 boxes after a drive round the city.

**Changes from the plan:**
- **Site.** The airport is east of the airport rail station, not in Region A: the north interchange and the diner had taken part of that area.
- **Far models.** The planes have no `_L` versions; there are only a few of them.
- **Not built:**
  - landing lights;
  - a second police station on the access road.
- **After a crash** the player is put by the hangar, not at the hospital.
- **Pitch keys.** ↑ pushes the nose down, as in a real plane.

## v33: plane detail and phones

### Plane detail (`blender/make_planes.py`)
The planes now carry the detail of real airliners, in the made-up airline's own livery (no real airline, mark or
country prefix):
- **Paint.** The skin material `skin()` draws:
  - faint panel joints and rows of rivets, and grime streaked along the airflow;
  - the cheat line, its orange pinstripe and the grey belly, painted on rather than added as boxes.
- **Doors.** Door outlines and the overwing exits lie on the curved skin; the jet has cargo doors on the right.
- **Windows.** The windows are rounded. The flight deck has side panes and a middle post.
- **Engines.** The jet's engines have:
  - an open intake with a light lip;
  - 18 fan blades and a spinner;
  - reverser seams;
  - a core cowl, a hot nozzle and a plug.
- **Lights and antennas.** Red and green navigation lights, red beacons, a white tail light, a taxi light and blade
  antennas.
- **Lettering.** The title "SUNSET BAY" and made-up registrations: Q-SBAY, Q-SBTP and the light plane's Q-SBLP.
  The letters are cut into small faces so they follow the curved fuselage.

### Phones
The game did not open on phones: it needed about 2.3 GB of GPU memory, about 1.5 GB of it in textures.

What changed:
- **Textures.** When `MOBILE` is set, loaded textures are shrunk:
  - colour maps to 1024 px, and the other maps to 512;
  - the ground textures to 512 and 256.
- **Geometry.** On phones, chunk and region meshes pack their normals to 8 bits, and their CPU copies are freed once
  they are on the GPU.
- **All platforms.** The chunks' far copies are dropped after `buildRegions`. The regions draw them, so nothing showed
  them.

Under phone emulation (`tools/test/mob_test.js`), scene textures are about 150 MB and the CPU copies of geometry about
320 MB. The game reaches play with no errors. The desktop view is unchanged.

## v34: real-looking planes, seven types

Every plane was rebuilt after the proportions of real types (looked up on the web), in made-up liveries:

- **Shapes** (`blender/make_planes.py`, which no longer uses lathed tubes and slab wings):
  - **Bodies** are lofted from sections: a drooped nose whose top rounds in over a longer run than its bottom (the
    windscreen's slope), and an upswept tail cone ending at the APU's exhaust.
  - **Wings, fins and tailplanes** are airfoils lofted between stations: taper, 15% thick down to 10%, sweep,
    dihedral, the jet's trailing-edge crank, blended winglets or a raked tip.
  - **Turbofans** are lathed: a rounded intake lip, a fan with its blades and spinner, cowl seams, and the core cowl,
    hot nozzle and plug out of the back. They hang on forward-swept pylons.
  - **Flight deck glass:** six panes and a middle post that follow the nose.
  - **The nose** (revised after the first version looked like a round bulb): each of its sides rounds in along a
    super-ellipse with its own exponent, so the radome tapers to a tip a little below the axis. The flight deck's
    glass is set by height on the body (its lower edge at 30% of the half-height above the axis), so the windows are
    large and sit where real ones do.
  - **Windows, doors and lettering** lie on the skin.
  - **Paint:** the skin's panel lines are faint, and the control surfaces' seams are drawn on the wings.
- **Types:**

  | Type | Model | Livery |
  |---|---|---|
  | narrow-body twin, 37.6 m, 35 m span with sharklets | `Jet` | Sunset Bay, at the jet bridges |
  | wide-body twin, 63 m, 60 m span, four-wheel bogies | `Widebody` | Sunset Bay |
  | narrow-body freighter, no windows, a main-deck cargo door | `Freighter` | Northcove Cargo, red and grey |
  | rear-engined regional jet with a T-tail, 32 m | `RegionalJet` | Alderwind, green |
  | business jet, rear engines, T-tail, 20 m | `BizJet` | private, grey and gold |
  | high-wing turboprop with a T-tail, 27 m, six-bladed propellers | `Turboprop` | Alderwind |
  | four-seat trainer, 8.3 m, its cabin furnished | `LightPlane` | white with red and blue stripes |

  `planes.glb` holds the first three; `planes2.glb` holds the rest, so each gets a 2048 atlas.
- **The airport:** the four jet bridges take the narrow-bodies. The others nose in at five remote stands north of the
  terminal (x 1255–1270, z −790 to −565), with their tails clear of the taxilane's wingtips. They push back south and
  taxi out north, along the parallel taxiway to the runway. The fuel and stairs trucks moved off those stands. The
  fleet is ten planes (nine airliners and the light plane).
  - A taxiing plane no longer stops for the parked ones. The stands are clear of the routes, and a wide plane's box
    reached over them.
- **Checks:**
  - `ap_soak` (30 minutes): no runway conflicts, nothing stuck, every type cycles.
  - The new `ap_clear` draws the planes in plan as segments, heights ignored. The closest a moving plane came to
    another in 20 minutes was 11.4 m.
  - `cg_perf`: street 745 calls / 3.85 ms, high 486 / 4.04 ms, sea 558 / 4.31 ms.

## v36: a detailed airport

The airport got what a real one has around its runway and apron (all original designs; the only name is the made-up
"Sunset Bay Airport"):

- **New models** (`blender/make_airport.py`): `airport_gse.glb` holds the vehicles and the field's equipment, and
  `airport_big.glb` gained the fire station and the cargo shed.
  - **Ground vehicles:** a towbarless pushback tug, belt loaders, a catering hi-lift truck, a ground power unit,
    container dollies with LD3s, a follow-me car, crash tenders, apron buses and cones.
  - **Navigation aids and lights:** approach-light barrettes, green threshold, red runway-end and green taxiway
    centre-line lights, the ILS localizer array and glide-slope mast, a surveillance radar whose head turns, red
    runway holding signs, blast fences and 25 m floodlight masts.
  - **Landside:** a direction totem.
- **On the field:**
  - **Approach lights:** runway 36 has a barrette every 30 m for 600 m out over the farms. The lamps stay level with
    the runway, so the posts grow taller where the land falls, and the crossbar is 300 m out.
  - **Runway and taxiway lights and signs:** threshold and end lights; taxiway centre-line lights; a holding sign at
    every link; blast fences behind the line-up.
  - **Navigation aids:** the localizer is beyond the far end, the glide slope by the touchdown zone, and the radar
    sits north of the apron.
  - **Fire station** (midfield, opening onto the taxiway), with two tenders and the follow-me car.
  - **Cargo shed,** with container trains and a ground-equipment yard on a new cargo apron north of the stands.
  - **Floodlight masts** by the stands, and apron buses by the terminal.
- **Markings:**
  - The remote stands' lead-ins, stop bars and numbers 5–9.
  - A red safety line round every stand.
  - The service road behind the jets' tails, out to the gate.
  - Double yellow taxiway edges.
  - Centre-line curves (22 m, the planes' own) into the links, the apron and onto the runway. The apron taxilane now
    meets the link at z −320, where departures turn.
- **Landside:** the car park is marked out in bays, with about 170 parked cars (70 on phones). A Hebrew and English
  sign stands at the road in, and a totem at the car park.
- **The turnaround:** once a plane stops at its stand, its ground vehicles drive in. Each comes from the side (clear
  ahead of the swept wing's leading edge or behind its trailing edge) or from behind the tail, under the tailplane:
  - **Narrow-bodies and wide-bodies:** a ground power unit, two belt loaders, a catering truck, a fuel truck ahead of
    the wing, and a baggage train (containers for the wide-body). Cones go down at the wingtips, the engines and the
    tail.
  - **Freighter:** container trains on its cargo-door side, plus the belt loaders, the power unit and the fuel truck.
  - **Regional jet:** stairs at its front door.
  - **Turboprop:** loaded on the left.
  - **Business jet:** power and fuel only.

  They leave before the pushback. The tug waits at the stand's head, drives onto the nose gear, pushes the plane
  back, and drives home. The player is kept out of the vehicles.
- **Checks:**
  - `gse_soak` (40 simulated minutes): every tug goes through its cycle, no vehicle overlaps another at its place,
    and the planes are unchanged (no conflicts, nothing stuck).
  - `grass_audit`: no grass on the new pavement.
  - `cg_perf`: street 819 calls / 3.97 ms, high 496 / 4.27 ms, sea 557 / 3.95 ms.

## v37: real-looking ground vehicles, turning wheels, the car park behind the terminal

- **The ground vehicles, rebuilt from real ones** (`blender/make_airport.py`, `airport_gse.glb`). Every vehicle was
  redrawn from manufacturers' data sheets and photos of its class (original designs, no brands): wheel arches cut
  round each tyre, cabs with raked glass, mirrors, lamps, grilles and bumpers, and two new procedural materials in
  `propkit.py`: a black-and-yellow `hazard` stripe and a red/white `checker`.
  - Towbarless pushback tug: low and wide (8 × 3.8 m), the U-shaped nose-gear cradle at the back, an offset cab.
  - Baggage tug (bonnet, open cab with a roof, ballast) and baggage carts with side curtains (one down, one rolled up).
  - Container dolly with a roller deck and an LD3; a ground power unit with louvres and its cable coil.
  - Belt loader with its boom along the slope; catering truck whose box rises on a scissor lift to the door sill.
  - Fuel truck with a rounded tank, walkway, rails and a hose reel; stairs truck (the cab under the platform).
  - Follow-me car with its roof sign; a 6×6 crash tender with roof and bumper turrets and side shutters; an apron
    bus with three double doors a side.
- **Turning wheels.** Each vehicle's wheels are separate instances of one `GseWheel` (positions stored in the
  model's `wheels` extra) and roll with the distance driven. The highway trucks do the same: `make_trucks.py`
  exports `TkWheel`, `TkWheelC` and `TkDual`, and every truck's wheels roll by its speed.
- **The catering lift** goes up (0.3 m/s) once the truck stops at the plane and comes down (0.5 m/s) before it leaves.
- **The car park moved behind the terminal**, west of the railway, as at real airports: its way in is from the farm
  road at the back (z −430), through a booth with a barrier, past the airport's sign and the totem. Nine rows of
  bays and parked cars, trees round its edges. A glazed, roofed footbridge (deck 7.8 m up, on three piers) crosses the
  railway to the terminal, with stairs at both ends (bollards at their feet). The old car park east of the
  terminal is gone; its road stays as the service road.

## v38: the planes' wheels turn, the gear folds up

- **The gear is its own models** (`blender/make_planes.py`): every airliner, the regional and business jets and the
  turboprop have a nose leg and two main legs as separate objects, each with its hinge at its origin. The wheels are
  one shared `PlaneWheel` (a tyre with grooves and bolted hubs), scaled to each wheel. The airframe's extra `gear` lists
  each leg: its hinge, its fold axis and angle, and its wheels.
- **In the game** (`apGearStep`, `drawPlanes`):
  - The wheels turn by the distance rolled on the ground: forward on landings, taxiing and take-off, backward when
    pushed back. In the air they stop.
  - The gear folds up 10 m after take-off (and on a go-around): the main legs inboard, the nose leg forward, over 8 s.
    The last quarter draws each leg into its bay, and once up it is not drawn. On the approach it comes down from
    200 m, some 50 s before the wheels touch.
  - The light plane keeps its fixed gear, as real four-seat trainers do.
- **Check:** `gear_soak.js` (40 simulated minutes): no landing with the gear not down, no departure with it not up,
  never up on the ground, and the distance each type's wheels rolled forward and back.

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

## v57: robberies

All in one `ROB` block in `city/index.html`, before the police's `crime()`. Loot isn't money yet: it is carried
(the gold "💰 שלל" line under the money) until it is taken to a hideout with no stars.

- **Shop hold-up:** R (the red "שוד" button on a phone) within 3.2 m of a keeper at their counter.
  - The keeper holds the `Guard` pose for 6 s while the player stays within 3.6 m; walking away, getting into a car,
    or being knocked down calls it off.
  - People within 15 m flee. There's a 35% chance of the alarm bell (`crime(2)` at once).
  - **The hand-over** (v57b, v57c), in beats (`RHP`): hands up (`Guard`) → the keeper turns to the counter and bends
    over the till: the left hand in the drawer, the right lifting notes to a pile that grows into the wad → the pile
    squared off in both hands at the chest → they turn, lean over the counter and hold it out. The player takes a
    short step in (to 1.2 m), leans, reaches, takes it and brings it down to the pocket by the hip. If the player
    stays back for 2.2 s, the keeper tosses it to them. No notes fly in the shop and there's no centre flash: the
    take shows in the hint line ("+₪X לשלל").
  - **The till** (v57d, v57e): a cash register modelled in Blender, on both counters (`blender/make_shopkit.py`
    `register()`, kit x 0.28, on the counter's top):
    - the cash drawer's housing: rubber feet, side vents, a cheque slot, and a real pocket the drawer slides in;
    - a keyboard on a console sloped to the keeper: 66 keys (department keys in four colours, numbers, a wide
      total key and a tall cash key, each with its printed legend), a mode lock with its key, two lights;
    - the cashier's screen on a neck and a hinge, tilted back, with a till screen on it (the receipt's lines, a
      keypad, the total);
    - a receipt printer: a lid, the tear bar's teeth, a receipt curling out with printed lines, a feed button and lights;
    - the customer's pole display: a dot-matrix line and the price in seven segments, the right way round for them;
    - a barcode scanner in its cradle with a coiled cord, the card terminal on a swivel (screen, keys, chip slot),
      and the cables down to a grommet in the top.
    The counter's extras `till` hold the points the game uses (a key, each compartment's notes, the pile, the travel).
  - **The drawer:** `TillDrawer` is a separate kit module: a steel tray on runners, a black insert with four note
    compartments, their spring clips flipped up, five coin cups with heaped coins (gold, silver, two-metal, copper),
    and the front (a pull, a lock with its keyway, grooves, a blank plate). `TillCash_0..3` are the notes of each
    compartment (made-up money: a ragged stack, the top notes printed). The shut drawer in each shop is `TillFront`,
    merged into the shop's mesh (`U.tillV`: its vertices). A hold-up (`robTill`) folds those vertices away and adds its
    own mesh (the drawer and the notes still there, `robTillGeo`), slid out 0.24 m; `robTillDrop` puts them back. The
    keeper steps back 0.13 m and 0.05 m aside, away from the drawer.
  - **Textures and money** (v57f): `blender/till_labels.py` adds the till's pictures to the shops' atlas, in the
    strip below what `shop_labels.js` uses (items `till:*`; run it again after `shop_labels.js`): the keys' tops with
    their legends (department keys in Hebrew with their numbers, digits, QTY, VOID, TOTAL, CASH…), the cashier's
    screen (the sale's lines, a keypad, the total), the receipt, the pole display's dot-matrix line, the card
    terminal's screen, a grain for the black and dark plastic, and brushed steel on the drawer. The money is a
    one-dollar bill, at the user's request (`city/assets/tex/dollar.jpg`): the notes in the drawer (`till:dollar` in the
    atlas), the wad, the bills carried and the notes that fly (`ROB.dollar`).
  - **The hands:** `robGrip` curls the fingers (their bones about their own x: −x bends them in) and brings the thumb
    over onto the index finger; `gripBend` undoes its last bend first if the clip didn't set the bone again, so bends
    never add up. `robHold` puts the money with its held end between the thumb's tip and the index finger, flat
    between them and its length out of the hand. While emptying the till the right hand carries three fanned bills
    (`ROB.carry`) from each compartment to the pile in the left hand, which grows a trip at a time.
    `rob_video.js` with env `HANDS=1` adds a close still of the money in a hand.
  - **Hands, again** (v57g). The fingers were always rigged and skinned (`thumb01-03`, `index00-03` … `pinky00-03` a
    side); what was wrong was the pose. Now `robGrip` sets each finger bone from its bind pose (`fingerRest`: from the
    skin's `boneInverses`, so the clip's own finger pose doesn't matter) and bends it a little, the thumb over the top.
    `robHold` lays the money flat on the fingers' inner side, its plane the palm's, lifted till it clears every finger
    joint, its length along the fingers (its held end over the palm, the far end past the fingertips). Typing
    (`robType`): the index finger pointed and the others curled, and the arm reached so the index fingertip, not the
    wrist, is on the key (the wrist aimed at the key less the measured wrist-to-tip reach, put right twice a frame;
    coming in from above while the arm blends in). `tools/test/hand_shot.js SP OUTDIR t1,t2` takes close stills of the
    hand with the money, from the money's own axes.
- **Bigger shops** (v57g): the rooms behind the shopfronts are 10 m deep, not 6 (`SHOP_DEPTH` in
  `blender/sunset_bay_city.py`; the buildings are 16–18 m deep). The city's export no longer comes out Draco-compressed
  (this bpy has no Draco), so `city.glb` is compressed after it with `npx @gltf-transform/cli draco IN OUT
  --quantize-position 14 --quantize-normal 10 --quantize-texcoord 12`; the export also re-bakes the surface textures,
  which aren't wanted (put them back with `git checkout`). New kit modules (`make_shopkit.py`, baked with `--only` and
  spliced in): `CartRow` (four nested shopping carts of chrome wire, red grips, casters), `BasketStand` (red baskets on
  a stand), `AisleSign_*` (an aisle's number and goods, printed both sides, hung on wires over each gondola run),
  `ExitSign` (lit, over the way in), `DoorMat`, `WallClock`, `Pallet` (packs on a pallet, a sale board) and `TrashBin`.
  Their pictures are `shop:*` items in the till strip of the atlas (`till_labels.py`). `layoutShop`: a long gondola
  run is cut by a cross aisle halfway, each run with its end cap and its sign; baskets by the door, carts in a big
  grocery, a pallet in a deep one; a food place keeps its kitchen about 3 m deep behind the counter and fills the room
  in front with rows of tables (a café a bar ledge too) and a bin; bare walls get pictures, a clothes shop more racks
  and tables, a barber more of the waiting side; every shop a mat inside its door, the exit sign and a clock. Anchors
  `hang` and `mat` don't take floor room. A big room's shell light map uses bigger texels (the same count), so a shop
  still builds in about the time it did. `tools/test/shop_shot.js SP OUTDIR grocery,cafe,…` shoots shops from inside
  (env `OUTV=1`: from the sidewalk).
  - Beats: the keeper types three keys (beeps) → the drawer springs out with a ka-ching (`robDing`) and the keeper
    flinches → the right hand takes the notes compartment by compartment to a pile in the left hand, with two nervous
    glances at the player → the pile squared off → held out, trembling. The drawer stays open for the 5 robbed
    minutes (`T.until`) and goes with `dropShop`. Counters without the till keep the points in front of the keeper.
  - Renders as the game shows them (atlas × baked light): `tools/test/bvenv/bin/python blender/render_till.py KIT.glb
    OUTDIR` (env `VIEWS`, `OPEN`, `W`, `H`). A part baked on its own splices in with `--unit=kit` (the kit's light
    unit, not the new bake's noise); `splice_kit.py` adds modules the kit doesn't have yet.
  - Video: `tools/test/rob_video.js $D OUTDIR [seconds]` writes frames stepped at 1/30 s (a wide camera and a close one
    on the register, each picked where rays to the people don't hit the shop); then
    `ffmpeg -framerate 30 -i OUTDIR/f%04d.png -c:v libx264 -pix_fmt yuv420p rob.mp4`.
    With env `STILLS='-1,2.9,5'` it takes stills at those hold-up times instead (−1: before it).
  - The bending is done on the bones after the clip (`robKeeperPose`, `robHeroPose`): `ikArm` is a two-bone reach
    (the elbow bent towards a pole), on top of `aimBone`. Only people with a full model show it (the crowd's baked
    instances don't), so the timeline runs in `robStep` whatever is drawn.
  - The pose is applied only after a fresh clip update (`animNPC` returns whether it updated). Never bend
    `spine01`: the clip doesn't put it back each frame, so a bend there adds up frame after frame.
  - The take is by shop kind (`ROB_PAY`), then `crime(3,'שוד חנות')`. The till stays empty for 5 minutes
    (`ROB.robbed`), and the hint says so.
- **Cash van:** every 3 to 5 minutes an AI car 120–450 m away (an SUV when one is there) is painted near-black,
  with an amber beacon and a gold dot on the minimap.
  - Rams over 6 m/s from the player's car count (the hook is in `collideCar`). Three, or one over 14 m/s, stop it
    with hazards on, spill 5 sacks of ₪300–450 and call `crime(6)`.
  - Sacks are one `InstancedMesh` (a lathe sack with a ₪ burlap texture) and last 45 s.
  - The van goes back to its own colour when it is out of range or emptied (`robVanRelease`).
- **Pickpocketing:** behind a walker (within 1.5 m, within 60° of their back), ₪20–120, once per person; 30% of the
  time they notice (`crime(1)`).
- **Hideouts:** a green ring and beam in the city (mid-block of `blockAt(1,1)`) and in the country town. With stars
  they say "קודם תתחמק מהמשטרה"; without, the loot goes to the money.
- **Losing it:** `busted()` takes all the loot, and being knocked down takes half.
- The notes are one `Points` cloud with a small green-note shader (at most 9 px).
- Test: `tools/test/rob_test.js` (run it as it is, not stringified).

## v58: shops that live, wider streets

### The hold-up
- **The hero takes the money fast** (`robHeroPose`). The hero turns to the keeper, and the hand reaches out only when
  facing them, so the arm never swings behind the body. The money is pocketed within about 0.4 s.
- **The keeper keeps the notes in the right hand** (v58c, `robKeeperPose`). The hand dips into each compartment and
  the wad grows a compartment at a time. The left hand rests flat on the drawer's front. The wad is squared on the
  counter, and nothing passes between the hands.

### Shop interiors
- **No signs over the shopfronts** (`SHOP_SIGNS=false`) and no trolleys.
- **New café and table sets** in `make_shopkit.py`:
  - a bistro chair, and a shell chair on chrome legs;
  - a marble table on a cast base;
  - a laminate table on steel legs.
- **Fewer tables, and a clear way:**
  - at most 3 rows of tables;
  - a kept-clear corridor from the door to the till (`KEEP` in `layoutShop`).
- **Pathfinding in a shop:** `shopPath` does a breadth-first search on a 0.15 m grid, for a person of radius 0.28 m. The
  door bay is never closed by a narrow, scaled door: the open leaf is passed close by.
- **Shelves taller than people** (v58b):
  - gondolas 2.0 m, with 5 levels;
  - wall bays 2.35 m, with 6 levels;
  - fridges 2.15 m.
- **Aisles** (v58b): at least 1.5 m wide, and 1.7 m in a supermarket. A 1.5 m way is kept at the back.
- **Rooms** (v58b): 13 m deep (`SHOP_DEPTH`).

### Supermarkets
- **Where they are:** in a third of the buildings whose first two shop units together are at least 10 m wide, those
  two units are made one. The choice is by `crc32` of the building's name.
- **How they are marked:** the building's extras store `hinge` + 2.
- **What is inside:** 7 fridges, two checkouts (`counter2`) with a cashier each (`U.keeper2`), and up to 6 runs of
  gondolas.

### Shoppers (`SHOPPER`, `updateShoppers`)
- **Going in:** walkers who pass a furnished shop go in through its door. A few are already inside when the shop is
  made.
- **Shopping:** they take a basket (not in the food places). Then they walk to 1–3 shelves, reach into each one, and
  put what they take in the basket.
- **At the till:** they unload onto the counter, and the keeper scans (`keeperServePose`). They pay by card, then leave
  with a bag (paper from the food places).
- **What they carry:** the basket, the bag, the item in the hand and the card are one canvas atlas and one mesh each.
- **Ending early:** a hold-up, a hit or the shop being dropped sends them out.

### Wider streets (v58c)
- **The new cross-section:** the roadway is 21 m between the curbs (it was 15 m).

  | Constant | Value |
  |---|---|
  | `ROAD` | 10.5 |
  | `CURB` | 10.75 |
  | `FAC` | 15.5 |
  | `LANES` (two 3.6 m lanes) | `[2.0,5.6]` |
  | `PARK` | 8.9 |
  | `BX` × `BZ` | 90 × 46 |

  The block pitch is the same, so every street's middle, and everything outside the city, stays in place.
- **Markings, stop lines, crosswalks and the pedestrians' crossings** come from the constants.
- **The street out to the highway** narrows back to its 15 m from `MAXX+22` to the west junction (`ETAPER`, lanes `EL`).
  The highway's entrance and exit paths taper with it.
- **New tests:**
  - `street_soak.js`: cars on their lanes, and people off the road;
  - `east_flow.js`;
  - `shopper_test.js`, `shopper_shot.js`;
  - `shop_size_test.js`.

## v50: fixes after v49

- **The airport's lights** were seen from everywhere. The tower beacon, the approach strobes and the vehicle beacons
  grew with distance, keeping a constant size on screen. The beacon showed up to 6 km away, day or night.
  - They now fade out by 2 km, with a capped size, and are weaker by day.
  - The runway and floodlight-mast lamps fade out too, from `nightPoints`' new `fade` setting.
- **Phones:** the page died while loading on an iPhone.
  - `buildBuildings` kept every chunk's buckets (plain arrays of numbers) until the end, over 2 GB at the peak. Each
    chunk is now made into its meshes as soon as its buildings are placed (`finishChunk`). The city comes out
    identical.
  - On phones only: the glTF parser (which keeps the whole file) is let go, and the models' colour maps are 512 px.
    The people's stay at 1024.
  - Under phone emulation the page now loads with V8 capped at 600 MB. Before, it crashed at 1000.
- **Where the gravel roads meet:**
  - `terrRaw` now sets the farm roads last, after the yards', the town's, the airport's and the railway's levelling.
    Before, those pulled the ground up through the gravel, by up to 5 m by an embankment.
  - The ditches fade out (`farmDitch`) through the town, at the drives, by the crossings and at the roadside places.
  - Where two roads cross, both profiles meet at one flat height, eased over 40 m.
  - Each town street's end narrows over 12 m into the gravel's width, instead of a square end.
  - Checked along every road (69,760 points): before, 1,132 points of ground stood over 10 cm above the gravel; now
    none do.

## v49: the town grows

The town (v46) gets four residential lanes and 74 houses round them. The town is now 300 × 340 m (`TOWN.az` 170).

**The new models** (`blender/make_town.py`, in `town.glb`; their bounds go to `town_report.json` → `bounds`, and from
there into `TOWN`'s table `TB`). Each house is centred on x, with its front (the porch steps) toward −y:

| Model | What it is |
|---|---|
| `Cottage` | a storey and a half, pale blue siding, a steep slate roof with two dormers, a hood over the red door, flower boxes |
| `Bungalow` | one storey, sage siding, the roof running down over a deep porch on tapered columns, a shed dormer, a stone chimney |
| `Foursquare` | two storeys, ochre siding on a brick base, a hip roof with a dormer, a porch with a rail |
| `GableHouse` | two storeys with its gable to the street, grey siding, a red roof, a round attic window, a pediment over the steps |
| `School` | a brick schoolhouse with tall windows, a gabled entrance and a bell cupola |
| `PicketFence`, `Shed`, `Swing` | a 2.4 m panel of white pickets, a red garden shed, a playground swing |

With the farm's `Farmhouse` and `Ranch` that makes six kinds of house.

**The layout** (the `TOWN` IIFE, `home()`):
- **The lanes** run parallel to the main street, 65 and 125 m out on both sides: 6 m of asphalt (at the main street's
  height), to 144 m either way, cut where they cross the cross street. Its walks break at them. A barrier stands at
  each end.
- **The houses** stand on both sides of each lane, facing it, in slots every 22 m from 44 m out. The cross street's
  own houses are inside that. Each front is 10 m from the lane's centre. A lot is dropped if it comes within 2 m of
  anything already there: the square (three lots), the water tower (one lot) and the school (two lots). The kinds
  follow a pattern that never puts two of a kind side by side; a Ranch stands at some lanes' ends.
- **Each house has:**
  - a concrete driveway on one side (the Ranch's runs to its garage) and a front walk to the door;
  - a picket fence 4.5 m from the lane, with a gate at the walk, running on to the neighbour's driveway;
  - a mailbox by the driveway;
  - a tree in the front yard and one behind, and a shed in four back yards of ten.
- **Lamps.** A town lamp stands past every other driveway, staggered from side to side: 32 of them. At night each
  has its glow, a pool of light on the lane and its streak on wet asphalt.
- **The square** gets swings.

**Life.** At night half the front windows of the houses are lit, the old ones' too (a warm pane per window, from the
same instanced set as the shops'). A car stands nose-in on about a third of the driveways. People walk along the
lanes' edges, which have no walks: 34 walkers in the town now (12 on mobile).

**The ground.** `townLane()` (the lanes) and `TOWN.pads` (the driveways and walks) feed `townY` (the lanes' height)
and `townPaved` (no grass).

**Checks:**

| Check | Result |
|---|---|
| Footprint overlaps among the 113 lots | none |
| `grass_audit` | `hits {}` |
| Draw calls, the whole town from above at 630 m | 630 (590 before) |
| Draw calls, street level | 230–330 |
| `cg_perf` | 824 / 532 / 596 |

## v47: all eight people

The four people the published game lacked (`f_ca01`, `f_af01`, `f_as01`, `m_la01`) were built through the whole
pipeline (see "The city's people"):
- bodies, dressing, hair;
- export (about 45 minutes each on four cores; run them one or two at a time);
- shoe fits merged into `shoes.json`.

`npc_manifest.py` now accepts one known small fault, up to 10 mm, at LOD0 only (LOD1's 1 cm check must still pass).
While getting up from a fall, kneeling, the jeans' hem dips into the shoe's collar for about a second; the shoe is
drawn over it. The three women measure 1.5, 3.0 and 9.9 mm.

## v46: a country town, and traffic on the farm roads

### The town, "עמק השיבולים" (`blender/make_town.py` → `city/assets/town.glb`)

**Where.** At the crossroads of the farm roads x = GX + 400 and z = GZ + 4800 (x 150, z 1561.5), in open fields.
The site was picked by a script over every crossroads:
- 300 × 280 m clear of everything `FARM.out` keeps the roads from (Highway 2, Highway 6, the railway, the river,
  the interchanges, the airport, the roadside places);
- as far from the farmsteads as possible (430 m).

**Layout.** `TOWN` in `city/index.html`.
- **Ground.** The land is level over 300 × 280 m, eased back over 40 m. The two farm roads' profiles are levelled
  through it in the same way.
- **Main street (east–west).**
  - Asphalt 13 m wide, with a dashed yellow centre line.
  - Walks 4 m wide with curbs, along the shops.
  - Parked cars along both kerbs.
  - Old-style street lamps, whose lanterns glow at night.
  - Benches, planters, bins, and hydrants at the corners.
- **Cross street (north–south).** Asphalt 10 m wide, with narrow walks, lamps, and houses facing it.
- **Buildings.**
  - **Shops:** 16 along the main street, in three original designs:
    - a red-brick two-storey block with a green awning;
    - a tan-brick block with a steel canopy;
    - a one-storey board shop behind a tall false front, with a porch roof on posts.
  - **Town hall:** white lap siding, its gable to the street, with steps, double doors and a louvred cupola.
  - **Square:** the picnic pavilion, plane trees and benches.
  - **Utilities:** a water tower on four braced legs behind the shops, a small filling station, and a grain
    elevator at the east end (four concrete bins, the head house, the leg and its spout).
  - **Houses:** 19, the farmhouses and ranch houses of `farm.glb`. Each has a mailbox at the street and trees in
    its front yard.
- **Signs.** A stone wall at each end of the main street carries the town's name.

**Grass and the farm's things.** `fieldAt`, `xClear`, the grass data, the river's places and the power line all keep
out of the town:
- no crops, fences, cattle, windbreaks or poles inside it;
- the grass is mown;
- no blade grows on its paving or under its buildings.

**Ground heights.** `countryY` gives the street's asphalt and the raised walks their height (`townY`). People walk
on the walks and cars sit on the asphalt.

**People.** 26 of them (10 on phones) walk up and down the town's walks.

**At night.**
- The lanterns glow and throw pools of light on the walks and the street, with streaks on the wet asphalt.
- The shop windows are lit from inside, and about half the rooms upstairs too.

**Draw calls.** Its streets' meshes are drawn only within 1.3 km.

**A fix for the whole game.** `cullSets` and `updateLOD` used to leave every instanced set in the scene even with
no instance in range: still a draw call, and drawn into the shadow maps too. Such a set is now hidden until
something of it is in range.

### Traffic on the farm roads

30 cars (12 on phones) drive the gravel roads, as mode `hw` with `hwy.farm`, in `updateFarmCar`.
- **Lane and speed.** On the right, 1.75 m out from the middle, at 60–75 km/h; 40 km/h through the town.
- **Following.** The IDM follows the car ahead, or the player.
- **Crossroads.** At each crossroads a car goes straight on or turns left or right, with its indicator on and slowing
  to about 23 km/h for the turn. The turn is a curve across the corner. Only one car is in a crossroads at a time;
  the others wait.
- **Dead ends.** Where a road ends, or meets Highway 6, the railway or an interchange, the car turns round across
  the shoulders and goes back. It never crosses those at grade.
- **Keeping traffic near the player.** While the camera is out in the country, a car more than 1.5 km away comes
  back on a road 500–1100 m from it, out of its view.
- **Exclusions.** The highway's own code ignores farm cars: `hwPos`, and the police's choice of a car to stop.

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

## v40: night

- **Game clock:** `gameHour()` = 10:00 + one game hour per 2 real minutes, so dusk comes after about 16 minutes of play.
  `?hour=22` starts at that hour. The **N** key or the 🌙/☀️ button by the clock jumps to night or day; the change
  fades over a few seconds (`nightFrame`).
- **`nightOf(h)`:** dawn is 5–7 and dusk 18–20:30. `applyNight(n)` blends:
  - the fog, the hemisphere light and the sun (moonlight) toward the `NIGHT.nt` colours, and the exposure;
  - the reflection map, which swaps to a dark one at n 0.5.
- **Sky shader** (`SKYU.night`): a dark gradient, the city's glow on the horizon, stars, a moon and dark clouds.
- **Lights:**
  - street lamps: additive glow points (`nightPoints`) and light pools on the road and pavement (`nightPools`);
  - airport: runway edge, threshold and end lights, taxiway lights, approach bars, floodlight masts with apron pools,
    hangar lamps; the beacons and strobes glow brighter;
  - cars: headlight beams for the nearest 16 cars, brighter tail lights, and an emissive lamp texture on far cars
    (`farLampMat`).
- **Windows:** the flats' glass shader takes `uNight`; about two windows in five are lit at night.
- **Cost:** one draw call for each point set and pool set, and one for the beams. Use `STUDIO` to turn night off.

## v39: real-looking ground vehicles, life at the stands, new places at the airport

- **The vehicles** (`blender/make_airport.py`, `airport_gse.glb`):
  - Every paint is a worn version (`propkit.py` kind `worn`): grime toward the bottom, rain streaks, chipped edges.
    There is also tread plate (`diamond`) and red-white chevrons (`chevron`).
  - Each vehicle has fleet numbers, steps and handles, wipers, exhausts, extinguishers, chocks, reflectors and
    plates. The fuel truck also has the orange hazard plate.
  - The airport's field items moved to `airport.glb`, so the vehicles get the whole atlas.
- **Animations at the stands** (`apxDraw`, `gseX`):
  - The vehicles' beacons turn (amber; red on the fire truck): the lens lights up and glows as the beam sweeps past
    the camera. A model's extra `beacons` lists them.
  - The belt loader's cleats run up the belt while it loads (its extra `belt`).
  - The fuel truck's hose reaches up to the wing's underside, and the power unit's cable runs along the ground to the
    nose. A ray into the plane's model finds each end, once per vehicle.
  - The jet bridges are their own models (`BridgeOuter`, `BridgeInner`, `BridgeCab`). Once a jet has stopped they
    swing out and extend until the cab is on its front door, and they come back before the pushback.
  - A marshaller in a hi-vis vest waves each arrival in, then crosses the wands above the head when it stops.
- **New at the airport:**
  - A helipad by the fuel farm, with an orange tour helicopter (`HELI`, `heliStep`). It lands, waits a few minutes
    with its rotor slowed, takes off, and flies away to the west over the city, at least 25 m above the ground.
  - The south hangar is open (`HangarOpen`): its doors are pushed to the ends. Inside: lamp rows, tool chests, parts
    racks, an engine on its stand, a scaffold, a business jet (from the fleet, parked) and two mechanics.
  - Sequenced strobes run along the approach lights toward the threshold twice a second.
  - The tower has a turning beacon (white and green).
- **Fixed:** the business jet's power unit no longer touches its tug.
- **Checks:** `gse_soak` (no clashes), `ap_soak`, `gear_soak`, `grass_audit`. A heli soak (50 simulated minutes)
  covers its whole cycle, at least 25 m above the ground away from the pad, and never near the tower.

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

## Walk-in shops (`city/assets/shopkit.glb`, `city/assets/tex/labels.jpg`)

Every shop has a glass door you can open and walk through, into a furnished shop with goods on its shelves and a
shopkeeper behind the counter. The designs are all original: Tel Aviv shops with invented Hebrew brands.

- **Storefronts** (`blender/sunset_bay_city.py`): each shop window is split into shop units, 5 to 7.5 m wide, with
  piers between them. Each unit has its own half of the sign and awning, a full-height glass door in an aluminium
  frame (push bar, handle, door closer, a threshold), a stall riser under the glass (mosaic, a two-tone painted band
  or terrazzo), a roll-shutter box with its guide rails, and an empty room 6 m deep carved into the building.
- **Packaging** (`blender/shop_labels.js`, drawn in Chromium on a canvas, Hebrew right to left): an atlas of 588
  designs. It has cereal and crackers, pasta, rice, coffee, tea, chocolate, snacks, soft drinks, water, milk,
  yogurts, hummus and tuna tins, tahini and pickle jars, spices, cleaning products, shampoo, medicines, books, toy
  and shoe boxes and wine labels. It also has price strips in ₪, posters ("מבצע!", "2 ב־₪10"), stickers ("פתוח",
  opening hours, card logos), menu boards, and swatches of the fixtures' surfaces.
- **The kit** (`blender/make_shopkit.py`): 62 fixtures modelled in Blender and UV-mapped into the atlas. Their light
  is baked by Cycles in a lit reference shop into each corner, so a fixture looks the same in any shop. It covers:
  - wall shelving, double-sided gondolas, wine and book shelves;
  - drinks fridges, freezers, counters with a register;
  - glass service counters and the cooks' back counters;
  - produce crates, bread racks, clothes rails, round racks, mannequins, shoe walls;
  - barber stations and chairs, washers and dryers, flower stands and buckets, café tables, potted plants;
  - ceiling panels, the air conditioner and the CCTV camera.

  Each shelf carries light probes. The game fills the shelves with products made on the spot (boxes, cans,
  bottles, jars, bags, cartons, folded and hanging clothes, shoes, flowers, fruit), so no two shelves are the same,
  and lights them by those probes.
- **Kinds:** the sign picks the shop. All 32 names map to an archetype and its goods (`SHOP_KIND`), so the sign,
  the inside and the far view through the glass always agree. The archetypes are grocery, kiosk, greengrocer,
  drinks, pharmacy, housewares, toys, hardware, books, bakery, food counter, café, cakes, ice cream, clothes, shoes,
  glass cases, barber, laundry and florist. `layoutShop` places the fixtures for the unit's exact width, with a
  clear path from the door.
- **Streaming:** the 4 nearest shops within 30 m are furnished, and each is built once and cached. Their glass turns
  clear, while farther shops keep interior mapping (below). The door swings open as you come near. Inside, you
  can't walk through the fixtures or out through the walls, and the camera stays in the room.
- **Outside, by kind:** posters and stickers on the glass (their white backs seen from inside), a blinking LED
  "פתוח" sign in some, a door mat, and grime on the risers. On the sidewalk:
  - crates of produce at a greengrocer;
  - an ice-cream freezer and water packs at a kiosk;
  - flower buckets at a florist;
  - an A-frame menu board and tables at a café or bakery;
  - plastic tables at a falafel place.

```
node blender/shop_labels.js                       (labels.jpg, labels.json)
python blender/make_shopkit.py --report           (bpy; the full bake, about an hour)
python blender/make_shopkit.py --only=Plant --out=part.glb && python3 blender/splice_kit.py part.glb
                                                  (one module rebaked and put into the kit in place of its old one)
```

## Walls, floors and ceilings inside the shops (`city/assets/tex/shop_*.jpg`, `shopwall.jpg`)

The room around the fixtures (the "shell") is modelled on real Israeli shops: a suspended 60×60 ceiling of mineral
tiles with LED panels, terrazzo or porcelain floors, and painted plaster with the wear of years.

- **Surfaces baked in Blender** (`blender/make_shop_surfaces.py`): procedural Cycles materials baked to seamless
  1024 px tiles. Each surface has an albedo (`_a.jpg`) and a second texture (`_n.jpg`) with the normal's slope in
  red and green and the roughness in blue. The albedos are kept physical (white paint about 0.79, a ceiling tile
  0.72, terrazzo 0.46, porcelain 0.53), and `shop_surfaces.json` reports each one's mean albedo and roughness.
  - `floor_terrazzo`: 30 cm tiles, beige cement with stone chips, polished, its grout holding dirt.
  - `floor_porcelain`: 60 cm polished tiles with faint veins.
  - `floor_quarry`: 20 cm matte anti-slip tiles for food counters, bakeries and delis.
  - `wall_paint`: matte paint over plaster (roller stipple, trowel marks, hairline cracks), tinted per shop.
  - `wall_ceramic`: 20 cm glossy white tiles up to 1.8 m in food shops.
  - `ceiling_tile`: a fissured, pinholed mineral tile; `ceiling_gypsum`: painted board with faint joints.
- **Things on the walls** (`blender/shop_walls.js`, Chromium canvas, Hebrew right to left): an atlas with a framed
  business licence, a kashrut certificate, "העישון אסור", a lit "יציאה" sign, "מטף כיבוי", Israeli sockets and
  switches, a breaker-panel door, a clock, a calendar, and decals (water-stain rings, scuffs).
- **The shell in the game** (`buildShell`, `shellMat` in `city/index.html`): one mesh and one shader per open shop.
  - **Floors by kind:** terrazzo in most shops; porcelain in pharmacies, clothes, shoes, cases, cafés, cakes and ice
    cream; quarry tiles in food counters, bakeries and delis. The tiles are laid from the glass with cut tiles at
    the back and sides. Each tile picks its own part of the texture, turned a quarter at random, with a slight
    tint and tilt of its own, so no pattern repeats. The skirting is a 10 cm strip of the floor's tile.
  - **Ceilings:** most shops get the grid: 24 mm T-bars a little below the tiles, an angle along the walls, cut
    tiles at the edges, 60 cm LED panels in its cells, a return-air grille, sprinklers, a smoke detector and a
    speaker. A few tiles are stained, and one is sometimes lifted with the dark plenum above it. Cafés, clothes,
    shoes, cases, cakes, ice cream and pharmacies get smooth gypsum with round downlights.
  - **Walls:** muted paint (white, off-white, cream, light grey, pale mint, pale blue). Some cafés and clothes shops
    get an accent back wall, and food shops get white tiles to 1.8 m. On the walls are the breaker panel with its
    conduits, the switch and its trunking, sockets every 3 m and by the counter, the licence, the clock, the exit
    sign over the door, and the extinguisher by the door with its sign. A door mat lies inside the door.
  - **Light:** a light map per shop (floor at 5 cm, walls at 8, ceiling at 10) holds each point's direct light
    from the panels, its main direction, and the shade of the corners and of every fixture standing on the floor
    or hung on a wall. The shader lights each pixel's own normal by it, so the tiles' grout and the paint's
    stipple catch the light. The ceiling gets only the light bounced up from the room, and the glass lets in the
    day near the front.
  - **Reflections:** the polished floors reflect what the reflected ray meets: the lights where it reaches the
    ceiling, blurred by the roughness and with a haze drawn out toward the eye; the dark goods below the shelves'
    top or the lit paint above it where it meets a wall; and the day where it meets the glass. The glossy
    ceramic tiles reflect the same way. Fresnel's law sets how much, so it grows as you look along the floor.
    The reflection sees each tile's face as flat (its texture's fine relief damped, only the tile's own slight
    tilt kept), as a polished tile is, so the relief's pits don't each catch a light and sparkle.
  - **Wear:** a grime band low on the walls, dirt along the floor's edges, and a dull path worn in from the door.

```
python blender/make_shop_surfaces.py              (bpy; the seven surfaces, shop_surfaces.json)
node blender/shop_walls.js                        (shopwall.jpg, shopwall.json)
```

## The shops behind the shop windows (`city/assets/tex/shops.jpg`)

The shop windows show real shops with depth. `blender/make_interiors.py` builds six shops with `propkit`'s shapes
and materials: a café, a mini-market, a clothes shop, a pharmacy, a bookshop and a shoe shop.

- **The interiors:** counters, shelves full of goods, fridges, rails of clothes, mannequins, bookcases, lamps.
  Their floors, walls and ceilings use the walk-in shops' own textures at the same sizes (above). The market and
  the bookshop have terrazzo and the 60 cm grid ceiling with LED panels in its cells. The café, clothes shop,
  pharmacy and shoe shop have porcelain and gypsum with downlights. The skirting is the floor's tile.
- **The renders:** each shop is lit by its own lamps and the day through its window. Cycles renders it from the
  middle of the room into the six faces of a cube (each a little wider than 90 degrees, so the texture filtering
  has a margin), all six shops in one atlas.
- **In the game:** `shopGlass` in `city/index.html` treats each shop as a box 3.4 m high and 6 m deep. For every
  pixel of the glass it follows the view ray into the box, finds the point the ray hits and looks it up in the
  cube from the room's middle. The interior moves with depth as you walk past ("interior mapping").
- **Shop size:** every shop unit's glass carries its middle and width, so the shop fits the window. Which of the six
  rooms shows is picked by the unit's sign, through its kind (`SHOP_KIND` `far`: a café or food counter, a grocery,
  clothes, glass cases, books and toys, or shoes), so a "צעצועים" sign never shows a pharmacy behind it. Near the
  player the glass turns clear and the real shop is behind it (above).
- **The glass:** it reflects the sky by Fresnel's law and lets the rest through. A lit shop looks a little dimmer
  than the sunny facade.

```
python blender/make_interiors.py -- city/assets/tex 256     (SAMPLES=48: about 3 minutes a shop)
ROOMS=1 python blender/make_interiors.py -- city/assets/tex 256     (the flats' rooms: rooms.jpg)
```

**The flats' windows** use the same approach with six rooms (`rooms.jpg`): a living room, a bedroom, a kitchen,
a study, a dining room and a children's room, each 3.6 x 4.5 x 3 m and lit mostly by its window.

- **One room per pane:** every pane of glass is a separate box in the building's model. The game finds each one
  when it loads (its corners joined by place), and every pane carries its middle, width and height.
- **The room's floor:** under the sill, or at the threshold for a balcony door. A long ribbon window has a room
  about every 3.4 m.
- **At the glass:** sheer curtains at the sides, a blind part way down, or drawn curtains, as each window has them.
  The roll shutters of the model stay in front.
- **By day:** a room behind the glass is dim beside the sky's reflection. The windows with their lights on show
  their lamp-lit rooms.

## Palms and street trees (`city/assets/palms.glb`)

`blender/make_palms.py` builds the city's date palms (8.5, 11 and 13.5 m) and its street trees (6.5 and 8 m), each with
a light version for distance. The textures are drawn in the script.

- **The palm's trunk:** round, wider at the foot, leaning a little. Its bark shows the diamond pattern of the old leaf
  bases, each diamond a little different, as colour and normal maps. Under the crown sit the fibrous "boots" of old
  frond bases.
- **The palm's fronds:** each frond is two strips in a V along its arching midrib, in three tiers (the lower ones
  droop more). The texture is of real leaflets, longest in the frond's middle, on a transparent ground; the game cuts
  it at half alpha, in its shadows too. Under the green fronds hangs a skirt of dry brown ones.
- **The street trees:** a trunk forking into limbs and twigs, with grey bark and shallow cracks. The rounded crown is
  made of leaf-cluster cards facing outward, each a cluster of small broad leaves, lighter toward the outside.
- **In the game:** everything sways in the wind as before; the fronds and the leaves flutter.

## Light in the streets

- **The sky's light in the streets:** the city is a grid, so the shaders know where every facade is. On the
  sidewalks and the asphalt, the walls hide part of the sky: a 25 m street between 16 m houses sees about 60% of it
  in the middle, less under a wall, and the corner itself is shaded within about a metre. On the walls, their foot
  is shaded and the sky they see grows toward the roofs. Only the sky's light is lowered, not the sun's. The tower
  plazas and the promenade have no walls at their edge.
- **Under the cars:** a soft dark patch on the ground under each car within 90 m.

## Wear on the walls and the ground

A city's surfaces aren't new. The wear is computed in the shaders from each point's place in the world, so it never
repeats with the texture tiles. Thin lines (seams, cracks, the sand's wash line) fade with distance instead of
breaking up into dashes.
- **The walls:** dirt splashed up the foot of each wall, and every stretch of wall a slightly different shade. Here
  and there a rain streak runs down, each with its own width and length, fading as it goes down.
- **The sidewalks:** faint spills, and now and then a flattened spot of old gum.
- **The asphalt:** oil down each lane's middle, and the tyre tracks a little darker on either side. Rectangular
  patches of newer asphalt where a trench was dug and filled. The seams where the asphalt was laid lane by lane, and
  cracks across the road every few metres, are sealed with tar in stretches.
- **The sand:** dark and glossy where the waves reach (about 3 m from the water), then damp for a few metres up to
  the broken line the highest waves left. Above it the sand is dry, trodden into lumps by the beach's people.
- The test parameter `?wear=0` turns it off, for comparing.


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

