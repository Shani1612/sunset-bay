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
- Photographs: Wikimedia Commons answers "too many requests" to this machine and Openverse is outside its network, so the cars so far are compared with the drawings only. To be done when a source opens.

## 1. City car (five doors)
- Drawing: dimensions.com, element/kia-picanto-ja-3rd-gen. Length 3.595, width 1.595, height 1.485, wheelbase 2.400, track about 1.39, tyre 195/45 R16.
- Differs from the hatchback: three cylinders, smaller brakes, four bolts, twin beam with drums' place taken by small discs, no spare wheel, one short bench behind, aerial on the roof, number plate on the bumper line of the back door.
- Silhouette: side 99.16%, front 99.06%, rear 99.01%, top 99.41%; worst point 18.4 mm. Windows and pillars: 98% within 6 mm. Sizes: 3.592 x 1.605 x 1.485, clearance 15 cm, tyre to arch 33 mm.
- 605 parts, 2,490,010 triangles.
- Put right after looking at the pictures: a red strip under the windscreen, a step at the bonnet's rear corner, ragged lower edge of the head lamps, saw-tooth edge of the open doors, hinges and struts showing through the skin.
- Left: the drawn line of the back door's lower edge from behind and the bonnet's front edge are further than 3 cm from the cut (not windows or pillars).

## 2. Family sedan
- Drawing: dimensions.com, element/toyota-corolla-e210. Length 4.640, width 1.780, height 1.440, wheelbase 2.700, tyre 205/55 R16.
- Differs from the hatchback: a boot lid on goose necks with the rear window fixed, a small fixed window behind the rear door, tail lamps split between body and lid, fin aerial, a wide slatted mouth.
- Silhouette: side 98.78%, front 98.79%, rear 98.63%, top 99.31%; worst point 18.0 mm. Windows and pillars: 98% within 6 mm. Sizes: 4.641 x 1.792 x 1.440, clearance 16.7 cm, tyre to arch 39 mm.
- 618 parts, 2,715,576 triangles.
- Put right after looking at the pictures: a saw-tooth seam of the lid under the lamp, the bonnet's inner panel showing inside the head lamp, the bumper's corners too narrow from above, painted flaps hanging under the bumper, the floor 2 cm too high.
- Left: the bonnet's front corner by the lamp and the lid's upper corner are further than 3 cm from the drawn line (not windows or pillars).

## 3. Family estate, and the taxi
- Drawing: dimensions.com, element/toyota-corolla-touring-e210. Length 4.650, width 1.790, height 1.460, wheelbase 2.700, tyre 205/55 R16.
- Differs from the sedan: a long roof with rails, a long rear side window, a large back door on gas struts, a flat load floor with a cover, its own bumpers.
- Taxi: the same car with a yellow sign on the roof and a meter on the dashboard (parts `taxi/*`, hidden until the button in the viewer is pressed). The sign says "taxi" in Hebrew and English and belongs to no company.
- Silhouette: side 98.74%, front 98.28%, rear 98.27%, top 99.32%; worst point 19.0 mm. Windows and pillars: 98% within 6 mm. Sizes: 4.650 x 1.802 x 1.473, clearance 17 cm, tyre to arch 35 mm.
- 642 parts, 2,821,200 triangles.
- Put right after looking at the pictures: struts of the back door outside the skin, wavy roof rails, the aerial across the back door's gap, ragged paint underneath, 47 mm between tyre and arch.
