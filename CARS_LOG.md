# Eight more cars: log

The hatchback (its own history: `CAR_LOG.md`) and eight more cars made the same way: real parts, a real drawing, a silhouette checked in numbers.

## Part 0: what the cars share
- `car/spec.py` holds every size and choice the shared systems take, with the hatchback's as the default; `car/<name>/spec.py` changes them for one car.
  `CAR=<name> python car/build.py` builds that car; with no `CAR` it is the hatchback.
- Shared, with parameters: the wheel and tyre (`wheels.py`: diameter, width, rim size, six styles of rim), brakes (`brakes.py`), the engine (`engine.py`: 3, 4 or 6
  cylinders, across or along the car), the front struts, twin beam, steering (`suspension.py`), gearbox across the car (`drivetrain.py`), exhaust, floor and cabin,
  materials and motion. New: `rear.py` (multi link, semi trailing arms), `truck.py` (ladder frame, wishbones, solid axle on leaves or coils), `drive.py` (gearbox along
  the car, propeller shaft, final drives, transfer case).
- The shared systems are built once in the hatchback's own frame and `fit.py` sets them into each car: small parts and whole assemblies are moved, long ones stretched.
- Checked: the hatchback's file is the same to the byte after the change (642 parts, 2,537,808 triangles, same md5), so its silhouette is the same too.

## Order of work, as asked on the way
- All nine cars are finished first; the light versions for the game (`car/lods.py`, begun) and the driving come after them.
- In the game a computer shows the full realistic car near the player and light ones far away; a phone shows the light ones.

## How a car's body is made
- `car/sheet.py` reads the drawing (4 views, vector) into lines and closed cells; `car/<name>/lines.py` names the cells (door, window, lamp...); `blueprint_lines.json` holds the result.
- `car/hull.py` makes one surface from the four outlines; `car/coach.py` cuts it into panels with gaps of 3.5 mm, hangs the doors, bonnet and back door, and adds lamps, glass and trim;
  `car/cabin.py` the seats, dashboard and linings. The files are kept packed (Draco), about 10 MB each.
- Checks, each with `CAR=<name>`: `tools/test/car_blueprint.py` (silhouette and windows), `car_dims.py` (sizes), `car_poke.py` (nothing inside comes out).
- The drawings show 6-7 cm round the tyres; 2-4 cm was asked. The asked gap is built, and the ring round the tyre is left out of the silhouette count.
- Photographs (Wikimedia Commons, looked at only, not in the repository): ten each for the city car, sedan, crossover, off-roader, van and coupe. For the estate only about seven of 13 show the car, and for the pickup four of 13. File names: end of this log.
  What they changed: door handles that stand off the door with a hollow behind them (they were flat), dark glass behind on the crossover and the off-roader, black bumpers on the van, a dull chrome one on the pickup, dark wheels on the off-roader and the coupe.

## 1. City car (five doors)
- Drawing: dimensions.com, element/kia-picanto-ja-3rd-gen. Length 3.595, width 1.595, height 1.485, wheelbase 2.400, track about 1.39, tyre 195/45 R16.
- Differs from the hatchback: three cylinders, smaller brakes, four bolts, twin beam with drums' place taken by small discs, no spare wheel, one short bench behind, aerial on the roof, number plate on the bumper line of the back door.
- Silhouette: side 99.15%, front 99.06%, rear 99.01%, top 99.42%; worst point 18.4 mm. Windows, pillars, doors and lamps: 98% within 22 mm. Sizes: 3.592 x 1.605 x 1.485, clearance 18.5 cm, tyre to arch 33-33 mm.
- 606 parts, 2,898,316 triangles.
- Put right after looking at the pictures: a red strip under the windscreen, a step at the bonnet's rear corner, ragged lower edge of the head lamps, saw-tooth edge of the open doors, hinges and struts showing through the skin.
- Left: the drawn line of the back door's lower edge from behind and the bonnet's front edge are further than 3 cm from the cut (not windows or pillars).

## 2. Family sedan
- Drawing: dimensions.com, element/toyota-corolla-e210. Length 4.640, width 1.780, height 1.440, wheelbase 2.700, tyre 205/55 R16.
- Differs from the hatchback: a boot lid on goose necks with the rear window fixed, a small fixed window behind the rear door, tail lamps split between body and lid, fin aerial, a wide slatted mouth.
- Silhouette: side 98.78%, front 98.79%, rear 98.63%, top 99.31%; worst point 18.0 mm. Windows, pillars, doors and lamps: 98% within 23 mm. Sizes: 4.641 x 1.792 x 1.440, clearance 16.7 cm, tyre to arch 39-39 mm.
- 619 parts, 3,200,292 triangles.
- Put right after looking at the pictures: a saw-tooth seam of the lid under the lamp, the bonnet's inner panel showing inside the head lamp, the bumper's corners too narrow from above, painted flaps hanging under the bumper, the floor 2 cm too high.
- Left: the bonnet's front corner by the lamp and the lid's upper corner are further than 3 cm from the drawn line (not windows or pillars).

## 3. Family estate, and the taxi
- Drawing: dimensions.com, element/toyota-corolla-touring-e210. Length 4.650, width 1.790, height 1.460, wheelbase 2.700, tyre 205/55 R16.
- Differs from the sedan: a long roof with rails, a long rear side window, a large back door on gas struts, a flat load floor with a cover, its own bumpers.
- Taxi: the same car with a yellow sign on the roof and a meter on the dashboard (parts `taxi/*`, hidden until the button in the viewer is pressed). The sign says "taxi" in Hebrew and English and belongs to no company.
- Silhouette: side 98.74%, front 98.28%, rear 98.27%, top 99.32%; worst point 19.0 mm. Windows, pillars, doors and lamps: 98% within 20 mm. Sizes: 4.650 x 1.802 x 1.460, clearance 17.0 cm, tyre to arch 34-35 mm.
- 643 parts, 3,357,718 triangles.
- Put right after looking at the pictures: struts of the back door outside the skin, wavy roof rails, the aerial across the back door's gap, ragged paint underneath, 47 mm between tyre and arch.

## 4. Compact crossover
- Drawing: dimensions.com, element/kia-seltos-sp2. Length 4.370, width 1.800, height 1.595 (1.61 with the rails), wheelbase 2.630.
- Differs from the hatchback: black cladding round the arches and along the sills, roof rails, a honeycomb grille from lamp to lamp, a black band across the back door, dark glass behind the front doors.
- Silhouette: side 99.01%, front 98.31%, rear 98.39%, top 99.48%; worst point 18.1 mm. Windows, pillars, doors and lamps: 98% within 22 mm. Sizes: 4.373 x 1.819 x 1.595, clearance 20.6 cm, tyre to arch 29-29 mm.
- 637 parts, 3,229,460 triangles.
- Put right after looking at the pictures: the grille stood out of the bonnet, the cladding ended in the air at the bumpers, the rails floated above the roof, the band across the back door was cut by the lamps.

## 5. Large off-roader, seven seats
- Drawing: dimensions.com, element/toyota-land-cruiser-j250. Length 4.920, width 1.980, height 1.872 (1.93 with the rails), wheelbase 2.850.
- Differs from the hatchback: a ladder frame with wishbones in front and a solid axle on coils behind, four driven wheels with a transfer case, a diesel along the car, three rows of seats, upright glass, square lamps, a narrow side step, dark wheels.
- Silhouette: side 98.30%, front 98.29%, rear 98.28%, top 99.44%; worst point 19.6 mm. Windows, pillars, doors and lamps: 98% within 29 mm. Sizes: 4.922 x 1.995 x 1.872, clearance 27.3 cm, tyre to arch 37-37 mm.
- 588 parts, 3,669,395 triangles.
- Put right after looking at the pictures: holes in the bumper's step, ridges along the shoulders, no floor under the third row, a crack by the mud flap, bent ends of the rails, the radiator showing in the grille, the spare wheel under the bumper.
- Choices: the axles, springs, exhaust and spare wheel hang below the body and are not in the drawing: left out of the silhouette on both sides. A thin side step was added (the photographs have one).

## 6. Double cab pickup
- Drawing: dimensions.com, element/toyota-hilux-double-cab-an110-an120-an130. Length 5.330, width 1.855, height 1.815, wheelbase 3.090.
- Differs from the hatchback: a ladder frame, leaf springs behind, an open bed with a ribbed liner, tie-down hooks and a tailgate that drops, steps along the cab, a separate rear bumper in dull chrome.
- Silhouette: side 98.56%, front 98.66%, rear 98.81%, top 98.90%; worst point 19.0 mm. Windows, pillars, doors and lamps: 98% within 24 mm. Sizes: 5.345 x 1.861 x 1.815, clearance 27.0 cm, tyre to arch 38-38 mm.
- 568 parts, 3,142,351 triangles.
- Put right after looking at the pictures: the bed's sides sagged, black caps showed through the paint, a gap in the bed's floor, saw-teeth along the bumper, the step above the bumper was filled in.
- Choices: the frame, springs, exhaust and mud flaps below the body are left out of the silhouette on both sides. The drawing's bonnet and rear door lines differ from the cut in places (not windows or pillars).

## 7. Panel van
- Drawing: dimensions.com, element/mercedes-benz-metris-van. Length 5.140, width 1.928, height 1.910, wheelbase 3.200.
- Differs from the hatchback: a closed load space with ribs, a ribbed floor and wheel boxes, a door that slides back on a rail, two back doors hinged at the sides, a bulkhead behind the seats, steel wheels, black bumpers and mirrors.
- Silhouette: side 99.12%, front 99.42%, rear 99.41%, top 99.49%; worst point 18.1 mm. Windows, pillars, doors and lamps: 98% within 19 mm. Sizes: 5.142 x 1.946 x 1.910, clearance 20.5 cm, tyre to arch 38-38 mm.
- 578 parts, 3,396,266 triangles.
- Put right after looking at the pictures: the back doors opened inwards, their upper edge was ragged, a gap at the edge of the floor, a horn at the corner of the bumper.
- Choices: the drawing is of the van with side windows: they are blanked here with body-colour panels, as on the goods van. The doors are parted at the line the view from above gives.

## 8. Sports coupe, two doors
- Drawing: dimensions.com, element/bmw-2-series-g42-2nd-gen. Length 4.537, width 1.838, height 1.390, wheelbase 2.741.
- Differs from the hatchback: an engine along the car driving the back wheels, struts in front and a multi link axle behind, two long doors, two seats behind, a boot lid, wide low tyres on dark ten-spoke wheels.
- Silhouette: side 98.80%, front 99.00%, rear 98.97%, top 99.42%; worst point 20.0 mm. Windows, pillars, doors and lamps: 98% within 28 mm. Sizes: 4.535 x 1.849 x 1.390, clearance 14.9 cm, tyre to arch 21-23 mm.
- 565 parts, 2,865,589 triangles.
- Put right after looking at the pictures: the boot's seal was tangled, the dashboard came through the windscreen, a grey patch on the pillar, shoulders too narrow and the doors too wide under the windows.
- Choices: the drawing's two grilles are the mark of one maker: here there is a single wide one of another shape.

## Lamps, built again
Why: the first lamps were a flat grey plate with a white edge round it. Each lamp is now real parts in the opening the body has for it
(`car/lamps.py`; what each car has: `car/<name>/lamp.py`, read off the photographs listed below). The outline stays the drawing's own lamp
line, so it goes on with the bonnet, wing and bumper lines as the drawing has them.
- Opening: 3.6 mm of gap all round (was 2.4), the body's edge rolled in, the cover flush with the body.
- Named parts of each lamp: housing (black box, 9-21 cm deep), bezel (glossy black inner frame, with channels and steps), low / high (projector: domed
  lens, chrome ring, bowl, cut-off shield; or a bright bowl with bulb and socket; or square LED eyes), drl (light guide in a chrome channel),
  indicator, tail, brake, reverse with their reflectors, lens (clear, red, amber or smoked, in zones).
- Glass: what it reflects stays bright however clear it is (`car_rig.js`), so an unlit lamp still reads as glass.
- Lights: drl, low, high, tail, brake, indicators, reverse; each with its own strength. `car_viewer.html` has a night (`VIEW.set({night:1,lamps:{low:1}})`): dark
  street, beams on the road, glow. Pictures: `screenshots/lights/<car>.jpg` (rows: front day, rear day, front night, rear night; front, 45 degrees, side).
- Nothing else stands inside a lamp: the wing's inner panel, the bonnet's inner skin and the washer cap were in the first ones and are cut away there.
- Photographs: Commons stopped answering (429) after a few files, so lamps were read off the 500 px photographs already there, and the few large ones that came. For a lit
  lamp there was one photograph (off-roader) and one of the city car's tail lamp; the other cars' lit shapes follow the light guides seen unlit.

| Car | Head lamp (mm: wide x high, deep) | Inside | Tail lamp | Inside |
|---|---|---|---|---|
| Sedan | 810 x 224, 200 | three LED eyes, J light guide on the lower edge, indicator along the bonnet | 439 x 145 + 623 x 148 on the lid, 120 | guide round the edge, joined by a strip over the lid; brake bars, amber LEDs before a reflector, clear reverse window |
| City car | 577 x 338, 190 | light guide along the bonnet and one down the outer edge, projector over a bowl, thin indicator | 227 x 329, 120 | guide in a hook round a clear reverse block, brake bars outside |
| Estate, taxi | 832 x 237, 200 | J light guide, low and high projectors side by side, indicator along the bonnet | 399 x 204 + 400 x 117, 120 / 100 | guide round the edge over body and tailgate, amber LEDs, clear reverse |
| Crossover | 650 x 265, 200 | long guide on top with the indicator under it, three LED eyes, short guide in the outer corner | 440 x 274, 120 | guide from the shoulder down, clear reverse block, amber below |
| Off-roader | 411 x 196, 200 | square guide round three LED eyes, amber corner behind an amber window | 255 x 345, 130 | guide all round, amber on top, two brake bars, clear reverse, ribs |
| Pickup | 667 x 244, 210 | guide on the lower edge, bowl for high, projector for low, amber bulbs before a reflector | 275 x 368, 130 | guide down the slant, three brake bars, amber window, clear reverse |
| Van | 666 x 341, 210 | grey reflector box, two bowls with bulbs, guide along the bonnet | 140 x 361, 120 | amber on top, brake bars, clear reverse, ribs |
| Coupe | 552 x 173, 200 | two angled light guides round two LED eyes, dark box | 454 x 184, 130 | smoked cover, wide L-shaped guide, chevron brake, red reflector at the end |
| Hatchback | 806 x 234, 200 | as the estate | 358 x 154 + 374 x 92, 120 / 100 | C-shaped guide over body and tailgate, amber LEDs, clear reverse |

Sedan, what the pictures showed and was put right: saw-tooth shading on the inner frame (its edges now cut along the lines); panel pieces showing inside; lit red looked orange; beam blobs on the road.

Put right on the way:
- Gap round a lamp: it was measured in the front view, so where the bumper turns under, 3.6 mm became about 10 and one looked in (coupe). It is now measured along the skin (`coach.true_`); that also took the teeth out of the coupe's lamp corner.
- Bumper reflectors glowed with the tail lamps; they are plain red reflectors now.
- A lit bulb left its bowl dark (van): the bowl now shines too.
- Lit red looked orange, and the red and amber light on the paint was too strong: both weaker.

The pickup's front, which did not look right: one saw through the thin grille bars into the engine bay, the bonnet's front edge had two bumps, the fog lamps sat in
torn holes, and below the bumper was nothing. Now: five heavy bars before a close honeycomb, a thicker satin frame round it, a straight bonnet edge, a real pocket for each fog lamp,
honeycomb in the lower mouth and a satin plate under it. The overall outline is unchanged. The redrawn lines are in `car/pickup/lines.py` (`REDRAW`).

After the lamps every car was checked again (`car_blueprint.py`, `car_poke.py`, `car_dims.py`): outline, nothing sticking out of the skin, sizes: all pass. Two were put right on the way:
the van's low-beam bowl came 8 mm through its glass (set 12 mm deeper), and the pickup's brake bars 6 mm and its skid plate 31 mm below the outline.

The light versions: a lamp is one face with its picture on it. `lamp_pics.py` photographs each lamp of the full model straight on (512 x 400 a car, 30 KB): one picture as it looks unlit, one
that says what shines when (red: day light or tail, green: beam or brake, blue: indicator, white: reverse), so a far lamp keeps its real light guides and needs no extra draws. The middle and
far versions are one mesh each (colours on the points): one draw a car, 3 before.

## Fronts, built again
Why: the fronts looked worst of all. Beside photographs of the real cars: one saw through the thin, bright nets to the radiator; no opening had a frame; and the bumper's sheet was creased, with a step on each side.
- `car/face.py` (tools: bars, louvres, combs, frames, plates laid on the skin with rounded edges) and `car/<car>/face.py` (each car's own pieces). The openings redrawn: `REDRAW` in `car/<car>/lines.py`.
- Behind each opening is a black wall; bars, combs and frames are near black and thick, as in the photographs.
- The bumper's sheet (`car/hull.py`): the grooves that the side drawing has at the nose (grille and bumper seams) were pressed all the way across the car. `smooth_nose` fills them, and the openings are cut
  in the sheet instead. The step came from the flank cutting the nose; now the nose alone says how wide it is over its last 36 cm.

| Car | What its front has now |
|---|---|
| City car | thin light line between the lamps; wide mouth with louvres, a grey cross-bar, black plate panel, comb, upright hoops at its corners; ribbed air slits at the bumper's ends |
| Sedan | gloss band with a bright line under the bonnet; wide mouth of slanted bars; angular black pockets with the fog lamps |
| Estate, taxi | slanted bars, satin blade along the lower edge |
| Crossover | patterned grille in a satin surround, skid plate, fog pockets with a bracket |
| Off-roader | square grid in a heavy dark frame with slots above, dark panel with the plate, lower grid, skid plate |
| Pickup | heavy bars before a net, thick frame |
| Van | broad louvres with a net behind, narrow slot low in the bumper |
| Coupe | two-part grille with upright fins, wide low mouth, triangular openings with fins at the sides, black lip |
| Hatchback | fine black comb in the wide mouth, plain black band between the lamps |

The band between the lamps (sedan, estate) lies at the height of the lamps' inner ends, slim, from lamp to lamp.

## Backs of the off-roader and the van, built again
Why: beside photographs the off-roader's back door and bumper were bowed and its sides swelled under the windows; the van's bumper flared out and hung in
hooks at the corners, its door seams were hidden by hinges that stuck out. Causes, and what `car/<car>/lines.py` can say now (`car/hull.py`):
- `TAIL`: the back door's own profile. What the drawing shows in the door's middle only (handle bar, hollow for the plate) ran right across the car.
- `TAIL_FALL`: the roof's fall to the sides counted from 0.6 m up, so every level line of the back was bowed; now only in the roof.
- `PLAN`: the back seen from above, flat with tight corners, the same at every height; `low`: the bumper's own.
- `CALM`, `CABIN_UP`: the side without waves behind the wheels, and the cabin let out to the drawn width.
- `tail_lip` (`spec.py`): the bumper keeps its lower edge right across (the cut for the car's underside had taken it away in the middle).
- Off-roader: black bumper with a step, silver guard, handle bar, lamps of two red blocks. Van: one big door with a wiper instead of two (as in the photographs), the plate in the
  middle, the bumper black up to the wheel openings.
- Off the drawing on purpose, by up to 32 mm: the back door's profile over the plate's hollow, and the bumpers' corners from above (the checker says OUT for side and top there).

## In the game
`city/index.html`: the nine cars and a taxi (the estate, white, with its sign) drive and park in the streets (`CAR_MIX`: how many of each). On a computer the nearest three within
14 m, and the player's own, are the whole car (`<car>_full.glb`); the others and a phone show the light one (`<car>.glb`). Pictures of each in a real street: `tools/test/car_street.js`.
Not done: the phone's version was left for later (its memory and speed with these cars not measured); the published page not rebuilt; `city/assets/cars.glb` (the old cars) is no
longer used. The game's own road dust on the cars pales their paint (`c.dirt`), left as it was.

## Photographs looked at (commons.wikimedia.org, File:...)
- city: 2024_Kia_Picanto_(JA)_Rutesheimer_Autoschau_2025_DSC_9198.jpg; '18-'20_Kia_Picanto.jpg; 2017_Kia_Picanto_1_1.0_Front.jpg; 2017_Kia_Picanto_1_1.0_Rear.jpg; 2017_Kia_Picanto_GT-Line_1.0.jpg; 2017_Kia_Picanto_GT-Line_S_1.2_Front.jpg; 2017_Kia_Picanto_GT-Line_S_1.2_Rear.jpg; 2017-03-07_Geneva_Motor_Show_1024.JPG; 2017-03-07_Geneva_Motor_Show_1025.JPG; 2017-03-07_Geneva_Motor_Show_1026.JPG
- sedan: Corolla_Steel_Wheel.jpg; 2019_Toyota_Corolla_Altis_(front).jpg; 2019_Toyota_Corolla_Altis_(rear).jpg; 2019_Toyota_Corolla_Altis_1.6_G_(Cockpit).jpg; 2019_Toyota_Corolla_Altis_1.6_G_(Rear).jpg; 2019_Toyota_Corolla_Altis_1.6_G.jpg; 2019_Toyota_Corolla_Altis_1.8_G_ZRE211R_(20220516).jpg; 2019_Toyota_Corolla_Altis_1.8_V_(front),_West_Surabaya.jpg; 2019_Toyota_Corolla_Altis_1.8_V_(rear),_West_Surabaya.jpg; 2020_Toyota_Corolla_Altis_1.6_engine_view_in_Brunei.jpg
- wagon: City_of_London_Police_Toyota_Corolla_hybrid_response_vehicles.jpg; Les_4_Jours_de_Dunkerque_2025_-_A_Véhicule_Euskaltel-Euskadi.jpg; Les_4_Jours_de_Dunkerque_2025_-_Véhicule_Euskaltel-Euskadi.jpg; Police_vehicles_in_Krakow_01.jpg; Police_vehicles_in_Krakow_02.jpg; 2018_Toyota_Corolla_(MZEA12R)_Ascent_Sport_hatchback_(2018-10-01)_01.jpg; 2024_Toyota_Corolla_Touring_Hybrid_W×B.jpg; 20210425_Liege_Bastogne_Lg024.jpg; 20210425_Liege_Bastogne_Lg199.jpg; Codfathers_fish_and_chip_shop,_Fore_Street,_Saltash,_Cornwall_-_January_2024.jpg; Congestión_de_tráfico_en_Autopista_General_Paz._Septiembre_2025_-_(2).jpg; Congestión_de_tráfico_en_Autopista_General_Paz._Septiembre_2025_-_(3).jpg; Toyota_taxi,_Riga.jpg
- cross: '22_Kia_Seltos_AWD.jpg; '22_Kia_Seltos.jpg; '24_Kia_Seltos.jpg; 0_Kia_Seltos_1.jpg; 0_Kia_Seltos_2.jpg; 0_Kia_Seltos_3.jpg; 0_Kia_Seltos_4_(cropped).jpg; 0_Kia_Seltos_4.jpg; 0_Kia_Seltos_5.jpg; 0_Kia_Seltos_6.jpg
- suv: TLCP_J250_front_(cropped).jpg; 2024_Toyota_Land_Cruiser_Prado_2.4_Turbo_in_Avant_Garde_Bronze,_front_left.jpg; 2024_Toyota_Land_Cruiser_Prado_2.4_Turbo_in_Avant_Garde_Bronze,_rear_left.jpg; 2024_Toyota_Land_Cruiser_Prado_2.4_Turbo_in_Black_Mica,_front_left.jpg; 2025_Land_Cruiser_Prado_Bahrain_rear.jpg; 2025_Land_Cruiser_Prado_Bahrain.jpg; 2025_Toyota_Land_Cruiser_Prado_2.4_Turbo_in_White_Pearl_Mica,_rear_left.jpg; 2025_Toyota_Land_Cruiser_Prado_250_2.4_Turbo_in_White_Pearl_Mica,_front_left.jpg; J25-Front.jpg; J25-Heck.jpg
- pickup: Hughenden,_capital_of_the_Shire_of_Flinders,_rural_Queensland,_Australia_11.jpg; Parqueadero_de_la_Calle_5,_Garzón.jpg; Toyota_HiLux_Invincible_(AN220-AN230)_IMG_8501.jpg; Car_tracks_of_a_Toyota_Hilux_4x4,_on_Namibia_sands_roads.jpg; Cheddi_Jagan_Bio-Diversity_Park_HDR_Lima_Sands_-_panoramio.jpg; FRNSW_Education_and_Training.jpg; Hard_Work!.jpg; Nord_Star_pop-up_camper_(2)_ACC_Berlin_2017.JPG; 18_Toyota_HiLux_back.jpg; 18_Toyota_HiLux.jpg; 1981?_Toyota_pickup_truck,_Golden_Super_Cruise_2026-08-01.jpg; 1983-1988_Toyota_Hilux_(LN56R)_2.4D_4-door_utility_01.jpg; 1983-1988_Toyota_Hilux_(YN58R)_2-door_utility_01.jpg
- van: 2017_Mercedes-Benz_Vito_111_CDi_1.6.jpg; 2015_12_05_Essen_153750_(23442745770).jpg; 2015_12_05_Essen_153804_(23629945312).jpg; 2015_12_05_Essen_153842_(23629945722).jpg; 2015_Mercedes-Benz_Vito_116_Bluetec_2.1_Front.jpg; 2015_Mercedes-Benz_Vito_116_Bluetec_2.1_Rear.jpg; 2018_Mercedes-Benz_Vito_119_Sport_Bluetec_Automatic_2.1_Front.jpg; 2018_Mercedes-Benz_Vito_119_Sport_Bluetec_Automatic_2.1_Rear.jpg; 2019-07-10_15-58-52_tdf-Husseren-les-Chateaux.jpg; 2019er_Mercedes_Benz_Vito_(Wilhelmshavener_Zeitung).jpg
- coupe: BMW_G42_1X7A5766.jpg; 2022_BMW_2_Series.jpg; 2022_BMW_220i_M_Sport_Automatic_2.0_Front.jpg; 2022_BMW_220i_M_Sport_Automatic_2.0_Rear.jpg; 2022-01-29_BMW_220i_G42.jpg; 2022-01-29_BMW_220i-G42_Rearlight.jpg; 2023_BMW_230i_M_Sport_Auto.jpg; 2023_BMW_230i_M_Sport.jpg; BMW_2_SERIES_COUPE_(G42)_China_(2).jpg; BMW_2_SERIES_COUPE_(G42)_China_(3).jpg
- hatchback (front): 2018_Toyota_Corolla_(MZEA12R)_Ascent_Sport_hatchback_(2018-10-01)_01.jpg; Toyota Corolla Hatchback Hybrid (front).jpg
