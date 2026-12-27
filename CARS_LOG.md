# The new cars: what was wrong, what was done

Nine cars and the taxi (`car/`, built by `car/build.py`, packed by `car/full.py` for a computer and `car/lods.py` for a phone and the distance).
The order asked for: put every car right, then textures, then physics, and only then into the game.

## 1. Faults put right
**All of them**
- Waves in the paint: the skins' normals carried the drawing's small errors. `car/fair.py` evens them along the surface (the shape and the outline do not move; real creases stay). Seen with `tools/test/car_zebra.js`: stripes reflected in the paint, which show every wave.
- Stray white dashes over the number plate: the plate's lamps now sit in a dark bar with their lenses beneath.
- The tyre's lettering read mirrored on both sides (`wheels.side_word`).
- `car/build.py` took a system's cache key after building it: a file changed in the middle left an old part marked as new. The key is taken first.
- The lamps' housings had cut ragged holes in the back door's lining, seen with the boot open (`build.clear`).
- At night (in the game): the tail and brake lamps hardly shone through their dark lens, and where they did the film curve turned the red white; the rims were pure black, having nothing to mirror.

**One by one**
| Car | Put right |
|---|---|
| hatch | the clipped "1.6" badge and the square tow cover are gone |
| crossover | the grille was close to one maker's: now a box net with level bars in a black surround |
| pickup | the crumpled rear bumper with a half sunk plate: now a pressed step bumper with treads; darker grille with level bars; the horn on the headlamp's corner and the tongue behind the front tyre are gone |
| SUV | the ragged flap hanging before each front wheel is gone |
| coupe | the twin grille was one maker's sign: now one wide low mouth with a diamond net and a thin wing |

**Away from the drawing on purpose:** the coupe's, crossover's and pickup's grilles, the pickup's rear bumper and lamp corner, the SUV's flaps.

## 2. Textures
`car/skins.py` makes one picture for all the cars, `city/assets/car/skins.jpg`: eight squares of 512 (plastic grain, leather, cloth, carpet, brushed metal, cast metal, headliner, the paint's own skin).
Leather and headliner: Poly Haven, `leather_white` and `scuba_suede`, CC0. The rest is drawn in the script. The game lays them on by the direction of each face, in metres, so no part needs a texture map of its own.
Paint: flakes under the lacquer on the metallic colours, none on the plain ones; a very shallow orange peel in the lacquer. Dust: low on the doors and bumpers, in the arches and the seams, a different amount on each car. A phone keeps the plain materials.

Not perfect: the reflections along the bumper's ledge (sedan, hatch, crossover) still waver a little up close, and the pickup has a 2 cm nub at the arch's lower end.

## 3. Driving, springs, doors
Measured by `tools/test/car_physics.js` (in the open game, `live.js`):

| | 0-100 s | 100-0 m | turning circle m | bend at 80 km/h g | lean deg |
|---|---|---|---|---|---|
| hatch | 10.2 | 39.9 | 9.4 | 0.94 | 1.9 |
| city | 11.7 | 40.6 | 8.5 | 0.94 | 2.2 |
| sedan | 12.0 | 39.7 | 9.3 | 0.94 | 1.9 |
| wagon, taxi | 12.6 | 39.8 | 9.2 | 0.94 | 2.0 |
| crossover | 10.6 | 40.9 | 9.1 | 0.94 | 2.3 |
| SUV | 10.6 | 41.3 | 10.0 | 0.88 | 2.5 |
| pickup | 13.3 | 42.7 | 10.7 | 0.87 | 2.4 |
| van | 13.0 | 42.2 | 11.2 | 0.88 | 2.5 |
| coupe | 6.7 | 37.9 | 9.7 | 1.03 | 1.4 |

The same at 20 frames a second as at 60. A sudden lock from side to side at 90 km/h spun every car (50 to 75 degrees off its way); with a little understeer and stability control it is about 4. The handbrake still slides the tail.
Springs: each wheel climbs a curb over its own radius, the road's small bumps stay in the wheels, the body leans up to about 2.5 degrees and settles without bouncing.
Doors: every door, the boot and the bonnet are parts of their own on the whole model (a computer, close by); they swing with weight, stop at a wall, a post or another car, and shut when the car drives off. `O` opens and shuts the one he stands by. He walks round to the driver's door, it opens, he sits down, it shuts. On a phone only the driver's door opens.
In a game together, what is open on the host's standing cars is seen by all; a guest who opens a boot sees it alone.

Tests: `tools/test/car_doors.js` (every door of every car, also beside a standing car), `car_physics.js`, `car_zebra.js`, with `car_dims.py`, `car_poke.py`, `car_blueprint.py`, `car_joints.js` as before.

## 4. Into the game
- **Computers:** the whole cars (doors, textures) for the nearest three, the light ones for all others; every car in the city is one of the nine (and the taxi).
- **Phones:** `car/phone.py` makes `<car>_m.glb`: about 17,000 triangles for the body instead of 50,000, no whole cars, no textures. Half the download.
- **The page:** all light cars in one text file and the phones' in another (`tools/test/pub.sh`), because the page may hold 512 files. The export must keep each
  vertex attribute apart (`--vertex-layout separate`): mixed, the far cars could not be merged and the page failed.

## 5. The street in the paint (computers)
- A picture of the street round the player (`STREET`, `carEnv` in `city/index.html`): six views, one a frame, taken again after 8 m on foot or about a second's
  drive, the old fading into the new. It shows in the lacquer, the glass and the chrome of the near cars; where the sky is, the sky's own brighter picture stays.
- Alloy rims are painted metal, not a mirror (they were nearly black by day), and dark in the depth behind the spokes.
- White paints a shade darker: they burnt out in the sun and lost their shape.

## 6. Steady, far, and a second look (computers)
What was wrong, and what was done:
- **The graphics went off and on.** The automatic quality jumped at every hitch, and climbed back. Now a level is found once and kept (`pcQuality`), the
  effects stay on at every level but the very last, and the next visit starts at the level found. Test: `tools/test/quality_test.js`.
- **The reflections went missing.** Their picture waited until nothing was loading, and on a drive something always is; and two quality levels turned it off. Neither now.
- **Plain cars from afar.** The good model to 46 m whatever the quality (it was 25 to 36), then a new middle model (`_lod0`, about 20,000 triangles, one draw a kind) to 160 m
  with the street in its paint, its plates, bright rims and the same paint as the near one; the old two only beyond.
- **Ripples in the reflections** on doors and bumpers: the surface's directions were stored in steps of half a degree; now a tenth (`pack.py`, `glb_round.py`). A hard
  horizon drew zigzags on nearly flat panels: the lacquer's picture is a little softer.
- Sparks of sun inside the seams; a leather grain like a lizard's; the passenger's grab handle hanging in front of the windscreen (seven cars); whites that burnt out in the sun.
- People sit beside the driver in about a third of the cars near by.
- Pictures of every side: `tools/test/car_detail.js`.
- The passengers stopped the game (no look of their own to ask for a seat's height) and some of them, and some drivers, were policemen: found by `cg_perf.js` and by eye. Both fixed;
  each person's seat is now set to their height, so no head is at the roof or behind the wheel.
- The number plate stayed hanging in the air when the boot opened: it goes with the lid where it is on it (sedan, estate, crossover, 4x4, van, coupe).
- The street's picture was read while it was drawn (the browser then dropped the draw), and could wait behind other pictures for 90 m: at most 28 m now. Test: `tools/test/reflect_drive.js`.
- Speed after it all: 543 draws and 3.6 ms at the most (`cg_perf.js`).

## 7. Dark paints, nothing on the roofs, no mirrors (the user's wish: as in the big city games)
- Nothing is carried on a roof any more (box, bicycle, surfboard: their code is gone), and the 4x4 lost its high roof bars. The taxi keeps its sign.
- Paints: first only dark ones, which was too dark; now mostly deep lively colours (reds, blues, greens, orange), greys and silvers, few blacks and whites; white taxis, teal buses.
- The street's picture in the paint is off (`?street=1` brings it back; `reflect_drive.js` needs it). Of the sky a soft sheen is left (`carSky` in `carEnv`: the sky's light alone, brightest low down, dark under the horizon, on the paint and the glass), and the sun's glint on the lacquer; the layer under
  the lacquer shines little, or a dark car looks milky.
- The whole textured model for the five nearest cars, to 22 m (the three nearest, to 14 m, at the lower quality levels).
- The traffic really steers (`tlvDrive`): the front wheels turn towards the way a little ahead, no faster than a hand turns a wheel, and the car goes where they point; it slows to
  the turn's sharpness and signals. Before, a car took the direction of each straight bit of its way at once, and its wheels turned for one frame. `tools/test/traffic_turn.js`: 0 sudden turns
  (most 1.4 rad/s), most 1.7 m off its lane in a turn. The far models' wheels roll and steer too (`FAR_WHEEL`, in the shader).
- Night: the glow points sat at one fixed place for every car, beside its lamps. Now the lamps shine themselves, a faint glow sits on the lamp's own middle (`lampAt`), white light falls on the road ahead
  and red behind, stronger when braking.
- The black jagged patches on doors, roofs and windows were the car's shade on itself (the sun's map has a point every 7 cm): `CAR_SHADE` looks the shade up off the surface.
- The estate and the crossover lost their roof rails, which looked as if they floated.
- Computers: driving cars to 680 m (270 of them, the main streets the busiest) and parked ones to 460 m (330); before 380 m, 100, 200 m, 110. `cg_perf`: at most 599 calls, about 4 ms.

## 8. Every car close up again
`tools/test/car_quick.js`: one car from six sides in the open game (`window.NR=1`: the middle model, the one a car wears when it is not among the nearest).
- Paint: it looked like matt plastic, as the colour was so light that it covered the lacquer. `CAR_TONE` deepens it, `carSky` lays a clean sheen of the sky on the lacquer (no picture of the street). Seams are dark
  lines (their dust was lighter than the paint). Silver, white and the taxis are darker. Rims are metal, not chalk.
- Rear windows: the heater's copper threads were thinner than a pixel and drew broken white dashes: not drawn.
- The middle models (`car/lods.py`): closed wheel wells, no chips of the lining through the doors, no sliver across the wheels, plates in front of the bumper, the pickup's bed open and its bumper whole.
  Up to 6 whole cars nearby at the two best qualities (5 before).
- The bus (`blender/make_bus.py`): round lamps with bowls and lenses in black housings (they were flat coloured squares), louvres and an engine door, flaps with joints and catches, rubber lips round the wheels, marker lamps.
- Night: the deep paint is let go of after dark (it was black under the street lamps); the bus's red lamps burn red, not orange.
- Phone memory (`mem_phone.js`): at shop 109 GPU 259 + JS 166 + backing 215 MB. Further on, once the tour has crossed to the other side of the city, it rises to about 345 + 170 + 270 and stays there:
  above the 680 MB aim. Not the cars (their phone models are the same size as before); open.
- Middle models, second round (`car/lods.py`): a folded lip round every wheel opening (`lips`: the net's cut was a row of teeth), cast spokes with a round back, bolts, ribs on the tyre, deeper grille bars,
  the insides in the car's own colour (they were red in every van), dark reflectors. Their sheen has a softer horizon (a crisp one ran in scallops), and what faces the road gets no sun.
- The jet ski and the motorboat (`blender/make_beach.py`) are sculpted now: they were boxes on a hull. Sizes, seat and bars stay where the rider needs them.

## 9. The whole models round every side, and what was never seen close
- Whole models (`car/full.py`): the panels' edges are dark inside the shut lines (a pale dashed line ran between the doors); the floor gets no sun; the bumper's reflectors are dark red glass.
- Roofs of the city car and the estate (`car/coach.py`, `car/city/lines.py`): the drawing's aerial was cut out of the city car's roof as a hole, and the spoiler, taken from the rear view alone, also took
  the estate's roof sides. The spoiler now starts where the top view starts it.
- Parked mopeds, kick scooters, bicycles and their racks (`blender/make_tlvstreet.py`): rebuilt. One lamp unit with two lenses, a curved screen, digits on the plate, round spoked wheels, mudguards, chain, brakes, basket.
  Their surface photos are CC0 (Poly Haven), as in the rest of the street kit.
- The change of model as a car comes near (pictures at 22, 25, 67 and 73 m): the lighter models differed. Their bright metal is now worn by the skin itself (`BRIGHT`, separate strips came out crumpled), the grille
  and the lamp bowls are as dark as the whole model's, the amber glass is amber, the plates no longer sink into the bumper, the mirrors keep more of their shape. Window frames are satin, not glossy (a pale ragged line).
- Phone memory: the Center's inside (50 MB of points on the card) stayed for good once one had passed it. It is now put away from 300 m and brought back under 240 m, its textures too (as small pictures, 2 MB) (`MPK`, `tools/test/mall_park.js`: the same
  pictures before and after); its normals take a byte each; the far cars', far shops' and signs' arrays are freed once uploaded. Who holds memory: `mem_phone.js` with `OWN=1` or `SNAP=FILE`, then `heap_who.py FILE`.

## 10. משימת הלילה: כל רכב מול השרטוט והמראה בכביש (דצמבר 2026)
**השיטה.** הצורה של כל רכב נבנית מקווי השרטוט, לא לפי עין. המידות נבדקו שוב מול דף הדגם ב-dimensions.com (27.12.2026) ותואמות עד 1 ס"מ (הגובה בלי מוטות גג). השרטוטים שייכים לאתר ולא נשמרים במאגר. השם כאן הוא מקור המידות בלבד: הרכב במשחק בעיצוב מקורי, בלי שם ובלי לוגו. הפיקנטו היא דור 2017, שנמכר בארץ גם אחרי 2018.

| רכב | הדגם שלפיו | אורך×רוחב×גובה (מ') | בסיס גלגלים | חפיפה: צד | חזית | אחור | מלמעלה |
|---|---|---|---|---|---|---|---|
| האצ'בק (`hatch`) | [טויוטה קורולה האצ'בק E210, 2019](https://www.dimensions.com/element/toyota-corolla-hatchback-e210) | 4.37×1.79×1.45 | 2.64 | 98.63% | 98.26% | 98.34% | 99.33% |
| סדאן (`sedan`) | [טויוטה קורולה E210, 2020](https://www.dimensions.com/element/toyota-corolla-e210) | 4.64×1.78×1.44 | 2.70 | 98.8% | 98.8% | 98.65% | 99.37% |
| עירונית (`city`) | [קיה פיקנטו JA, דור 3](https://www.dimensions.com/element/kia-picanto-ja-3rd-gen) | 3.595×1.595×1.485 | 2.40 | 99.23% | 99.13% | 99.08% | 99.49% |
| קרוסאובר (`cross`) | [קיה סלטוס SP2](https://www.dimensions.com/element/kia-seltos-sp2) | 4.37×1.80×1.595 | 2.63 | 98.97% | 98.64% | 98.71% | 99.44% |
| ג'יפ גדול (`suv`) | [טויוטה לנד קרוזר J250, 2024](https://www.dimensions.com/element/toyota-land-cruiser-j250) | 4.92×1.98×1.87 | 2.85 | 97.63% | 98.19% | 98.17% | 99.21% |
| סטיישן ומונית (`wagon`) | [טויוטה קורולה טורינג E210, 2020](https://www.dimensions.com/element/toyota-corolla-touring-e210) | 4.65×1.79×1.46 | 2.70 | 98.97% | 98.7% | 98.69% | 99.36% |
| טנדר (`pickup`) | [טויוטה היילקס דאבל קאב, 2021](https://www.dimensions.com/element/toyota-hilux-double-cab-an110-an120-an130) | 5.33×1.855×1.815 | 3.09 | 98.5% | 98.82% | 98.96% | 99.14% |
| ואן (`van`) | [מרצדס מטריס (ויטו)](https://www.dimensions.com/element/mercedes-benz-metris-van) | 5.14×1.928×1.91 | 3.20 | 99.31% | 99.45% | 99.45% | 99.53% |
| קופה (`coupe`) | [ב.מ.וו סדרה 2 G42, 2022](https://www.dimensions.com/element/bmw-2-series-g42-2nd-gen) | 4.537×1.838×1.39 | 2.74 | 98.76% | 98.99% | 98.95% | 99.45% |

החפיפה נמדדת ב-`tools/test/car_blueprint.py`: צללית הרכב מול הצללית של השרטוט, 2 מ"מ לפיקסל. היעד היה 95%.

**מה לא נראה אמיתי, ומה תוקן בכולם**
- **הצבע נראה כמו פלסטיק מט.** עכשיו לכה מבריקה שמשקפת רק שמיים, קו אופק וקרקע כהה, בלי תמונת הרחוב.
- **קווים דקים כהים ונקודות על הדלתות.** הצד הפנימי של הפח, הריפודים וצלעות המטען של הוואן היו צמודים מדי לפח ויצאו דרכו כשהמודל דולל. עכשיו הם 5 מ"מ פנימה (`car/full.py`).
- **כתם כהה מעל הידיות.** הכיוון של שקע הידית נמרח על כל הדלת. עכשיו פנל רחב שומר על האור שלו.
- **חלונות מלוכלכים.** הצללה של המושבים נפלה על הזכוכית. עכשיו הזכוכית נכתבת לעומק.
- **פנסים אחוריים כמעט לבנים.** הזכוכית האדומה כהה ועמוקה יותר, וההחזר עליה חלש.
- **חישוקים שחורים.** הגוון הכהה הובהר, ופחות רכבים מקבלים חישוק שחור.

## 11. סבב שני: כל רכב נמדד ונבדק מחדש (27.12.2026)
בכל תמונה: לפני | אחרי | על השרטוט באותו קנה מידה (קווי השרטוט בכחול, קו המתאר בוורוד).

**מה לא נראה אמיתי, ומה תוקן בכולם**
- **חישוקים.** היו קטנים לצמיג, דקים ובאותו כסף אחיד. עכשיו בגודל של הדגם האמיתי, עם חזית חרוטה מבריקה, כיסים כהים ושפה בהירה (`car/wheels.py`, צבעים `alloy_cut` ו-`alloy_pit`).
- **דף הצפייה.** חסרה בו בחירת רמת פירוט. נוספו ארבע רמות עם מספר המשולשים (`car/car_viewer.html`; בצילומים: `lod:1|2|3` ב-`tools/test/car_shots.js`).

| רכב | צמיג | מה עוד תוקן |
|---|---|---|
| האצ'בק | 225/40 R18 | הרווח בין הצמיג לקשת היה 5 ס"מ, עכשיו 3-4. גל בפח שמעל הגלגל הקדמי הוחלק |
| סדאן | 225/45 R17 | חישוק עשר חישורים חרוט |
| עירוני | 195/45 R16 | פנס אחורי: רובו היה רוורס לבן. עכשיו רוורס קטן ונורות בלם אדומות |
| קרוסאובר | 235/45 R18 | אותו תיקון בפנס האחורי; חישוק של חמישה להבים |
| ג'יפ | 265/70 R18 | חישוק של שש חישורים עם תעלה כהה |
| סטיישן ומונית | 225/45 R17 | חישוק כהה-מבריק של חישורים כפולים וזכוכית אחורית כהה, כמו בתמונות האמיתיות |
| טנדר | 265/60 R17 | חישורים רחבות יותר |
| ואן | 225/55 R17 | שקעים כבושים בצד במקום של החלונות, כמו בוואן מסחרי; חישוקי פלדה כהים; צלעות המטען הורחקו מהפח |
| קופה | 225/40 R18 | חישוק עשר חישורים חרוט |

![hatch](docs/cars/hatch.jpg)
![sedan](docs/cars/sedan.jpg)
![city](docs/cars/city.jpg)
![cross](docs/cars/cross.jpg)
![suv](docs/cars/suv.jpg)
![wagon](docs/cars/wagon.jpg)
![pickup](docs/cars/pickup.jpg)
![van](docs/cars/van.jpg)
![coupe](docs/cars/coupe.jpg)

**חפיפה לשרטוט אחרי הסבב** (`tools/test/car_blueprint.py`, פיקסל מול פיקסל, באחוזים)

| רכב | צד | חזית | אחור | מלמעלה |
|---|---|---|---|---|
| האצ'בק | 98.39 | 98.73 | 98.79 | 99.38 |
| סדאן | 98.80 | 98.99 | 98.85 | 99.37 |
| עירוני | 99.23 | 99.13 | 99.08 | 99.49 |
| קרוסאובר | 98.98 | 98.37 | 98.45 | 99.42 |
| ג'יפ | 97.63 | 98.19 | 98.17 | 99.21 |
| סטיישן ומונית | 98.97 | 98.94 | 98.94 | 99.36 |
| טנדר | 98.50 | 98.82 | 98.96 | 99.14 |
| ואן | 99.31 | 99.40 | 99.39 | 99.53 |
| קופה | 98.76 | 98.99 | 98.95 | 99.45 |

כולן מעל 95%. מה שחסר בג'יפ, בקרוסאובר ובסטיישן הוא מסילות הגג שבשרטוט: הן הושמטו בכוונה, כי ביקשו רכבים בלי דברים על הגג.

**תמונות אמיתיות שהושוו** (Wikimedia Commons, לעיון בלבד; לא במשחק ולא ב-repo). לג'יפ לא חזרו תמונות מ-Commons, ולכן הוא הושווה לשרטוט ולתמונות מהסבב הקודם.

- האצ'בק: [1](https://commons.wikimedia.org/wiki/File:2019_Toyota_Corolla_Hybrid_Hatchback_Interior.jpg) (CC BY-SA 4.0), [2](https://commons.wikimedia.org/wiki/File:Toyota_Corolla_Hybrid_%28E210%29_Leonberg_2019_IMG_0125.jpg) (CC BY-SA 4.0), [3](https://commons.wikimedia.org/wiki/File:Toyota_Corolla_Monrepos_2019_IMG_1901.jpg) (CC BY-SA 4.0), [4](https://commons.wikimedia.org/wiki/File:1988_Toyota_Corolla_FX_in_white,_rear_left.jpg) (CC BY-SA 3.0), [5](https://commons.wikimedia.org/wiki/File:2019_Toyota_Corolla_rear.jpg) (CC BY 2.0), [6](https://commons.wikimedia.org/wiki/File:2019_Toyota_Corolla_XSE_%28MZEA12L%29_in_Blue_Flame,_rear_left.jpg) (CC BY-SA 3.0), [7](https://commons.wikimedia.org/wiki/File:2018_Toyota_Corolla_iM_in_white,_rear_left.jpg) (CC BY-SA 3.0)
- סדאן: [1](https://commons.wikimedia.org/wiki/File:Toyota_Corolla_Hybrid_Sedan,_GIMS_2019,_Le_Grand-Saconnex_%28GIMS1338%29.jpg) (CC BY-SA 4.0), [2](https://commons.wikimedia.org/wiki/File:2019-2022_Toyota_Corolla.jpg) (CC0), [3](https://commons.wikimedia.org/wiki/File:Toyota_Corolla_E180_Hybrid_sedan_02_China_2019-03-14.jpg) (CC BY-SA 4.0), [4](https://commons.wikimedia.org/wiki/File:Toyota_Corolla_E180_Hybrid_E%2B_sedan_03_China_2019-04-03.jpg) (CC BY-SA 4.0), [5](https://commons.wikimedia.org/wiki/File:Toyota_Corolla_E180_and_Toyota_Levin_E180_rear.jpg) (CC BY-SA 4.0), [6](https://commons.wikimedia.org/wiki/File:2004_Toyota_Corolla_Saloon_%28Rear%29.png) (CC BY-SA 4.0), [7](https://commons.wikimedia.org/wiki/File:2020_Toyota_Corolla_Altis_petrol_version_rear.jpg) (CC BY-SA 4.0), [8](https://commons.wikimedia.org/wiki/File:2020_Toyota_Corolla_Sedan_XSE_%28NA%29,_Cleveland_Auto_Show_%28Rear%29.jpg) (CC BY-SA 4.0)
- עירוני: [1](https://commons.wikimedia.org/wiki/File:2018_Kia_Picanto_GT-Line_S_-_Interior_1.jpg) (CC BY-SA 4.0), [2](https://commons.wikimedia.org/wiki/File:2019_Kia_Picanto_1.2_KX_%2821%29.jpg) (CC BY-SA 4.0), [3](https://commons.wikimedia.org/wiki/File:2019_Kia_Picanto_1.2_EX_%2852%29.jpg) (CC BY-SA 4.0), [4](https://commons.wikimedia.org/wiki/File:2017_Kia_Picanto_GT-Line_S_1.2_Front.jpg) (CC BY-SA 4.0), [5](https://commons.wikimedia.org/wiki/File:2017_Kia_Picanto_GT-Line_S_1.2_Rear.jpg) (CC BY-SA 4.0), [6](https://commons.wikimedia.org/wiki/File:2018_Kia_Picanto_S_hatchback_rear.jpg) (CC BY-SA 4.0), [7](https://commons.wikimedia.org/wiki/File:2018_Kia_Picanto_S_hatchback_front.jpg) (CC BY-SA 4.0)
- קרוסאובר: [1](https://commons.wikimedia.org/wiki/File:Kia_Seltos_%28SP3%29_IMG_7812.jpg) (CC BY-SA 4.0), [2](https://commons.wikimedia.org/wiki/File:Kia_Seltos_IMG_9152.jpg) (CC BY-SA 4.0), [3](https://commons.wikimedia.org/wiki/File:%D0%90%D0%BB%D0%BC%D0%B0%D1%82%D1%8B,_Kia_Seltos_%D0%BD%D0%B0_%D0%90%D1%83%D1%8D%D0%B7%D0%BE%D0%B2%D0%B0-%D0%A2%D0%B8%D0%BC%D0%B8%D1%80%D1%8F%D0%B7%D0%B5%D0%B2%D0%B0.jpg) (CC BY-SA 4.0), [4](https://commons.wikimedia.org/wiki/File:Kia_Seltos_%28SP3%29_IMG_7482.jpg) (CC BY-SA 4.0), [5](https://commons.wikimedia.org/wiki/File:Kia_Seltos_IMG_9147.jpg) (CC BY-SA 4.0), [6](https://commons.wikimedia.org/wiki/File:2020_Kia_Seltos_SX_-_Interior_2.jpg) (CC BY-SA 4.0), [7](https://commons.wikimedia.org/wiki/File:2020_Kia_Seltos_SX_-_Interior_1.jpg) (CC BY-SA 4.0), [8](https://commons.wikimedia.org/wiki/File:2020_KIA_SELTOS_INTERIOR_IN_BRUNEI.jpg) (CC BY-SA 4.0)
- סטיישן: [1](https://commons.wikimedia.org/wiki/File:2023_Toyota_Corolla_Touring_Sports_Hybrid_%28E210%29_IMG_7679.jpg) (CC BY-SA 4.0), [2](https://commons.wikimedia.org/wiki/File:2023_Toyota_Corolla_Touring_Sports_Hybrid_%28E210%29_IMG_8123.jpg) (CC BY-SA 4.0), [3](https://commons.wikimedia.org/wiki/File:2024_Toyota_Corolla_Touring_Sports_Hybrid_%28E210%29_IMG_9874.jpg) (CC BY-SA 4.0), [4](https://commons.wikimedia.org/wiki/File:2024_Toyota_Corolla_Touring_Sports_Hybrid_%28E210%29_IMG_9888.jpg) (CC BY-SA 4.0), [5](https://commons.wikimedia.org/wiki/File:Toyota_Corolla_Trek_1X7A0174.jpg) (CC BY-SA 4.0), [6](https://commons.wikimedia.org/wiki/File:Toyota_Corolla_Trek_1X7A0173.jpg) (CC BY-SA 4.0), [7](https://commons.wikimedia.org/wiki/File:Toyota_Corolla_Trek_Hybrid_Genf_2019_1Y7A5587.jpg) (CC BY-SA 4.0), [8](https://commons.wikimedia.org/wiki/File:Toyota_Corolla,_GIMS_2019,_Le_Grand-Saconnex_%28GIMS1340%29.jpg) (CC BY-SA 4.0)
- טנדר: [1](https://commons.wikimedia.org/wiki/File:2017_Toyota_Hilux_Revo_Double-Cab_2.4J_Plus.jpg) (CC BY-SA 4.0), [2](https://commons.wikimedia.org/wiki/File:2018_Toyota_HiLux_%28GUN126R_MY19%29_SR5_4x4_Double_Cab_%282018-10-19%29_02.jpg) (CC BY-SA 4.0), [3](https://commons.wikimedia.org/wiki/File:2018_Toyota_HiLux_%28GUN126R_MY19%29_SR5_4x4_Double_Cab_%282018-10-19%29_01.jpg) (CC BY-SA 4.0), [4](https://commons.wikimedia.org/wiki/File:Wikimania_2018,_Cape_Town_%28P1050550%29.jpg) (CC BY-SA 4.0)
- ואן: [1](https://commons.wikimedia.org/wiki/File:DSC06374_KDF,_Mercedes-Benz_Vito,_Feuerwehr_der_Stadt_Wien,_Front,_2023-10.jpg) (CC BY 4.0), [2](https://commons.wikimedia.org/wiki/File:M%C3%81V-H%C3%89V_Mercedes-Benz_Vito,_2020_Mogyor%C3%B3d.jpg) (CC BY-SA 3.0), [3](https://commons.wikimedia.org/wiki/File:Mercedes_Vito_Foto_2020_Free_image_%2849675678266%29.jpg) (CC BY 2.0), [4](https://commons.wikimedia.org/wiki/File:Mercedes_Vito_Foto_2020_Free_image_%2849675960487%29.jpg) (CC BY 2.0), [5](https://commons.wikimedia.org/wiki/File:2025_Mercedes-Benz_Vito_114_CDI_rear.jpg) (CC BY-SA 4.0), [6](https://commons.wikimedia.org/wiki/File:Mercedes-Benz_Vito_Tourer_W447_R%C3%BCckansicht.jpg) (CC BY-SA 4.0), [7](https://commons.wikimedia.org/wiki/File:2015_Mercedes-Benz_Vito_116_Bluetec_2.1_Rear.jpg) (CC BY-SA 4.0), [8](https://commons.wikimedia.org/wiki/File:2018_Mercedes-Benz_Vito_119_Sport_Bluetec_Automatic_2.1_Rear.jpg) (CC BY-SA 4.0)
- **ביצועים** (`cg_perf.js`, מחשב): התחלה 641 ציורים ו-3.8 מ"ש, השלום 579 ו-3.5, איילון 403 ו-3.8, מרכז 437 ו-3.0. לפני הסבב: 602 ו-4.6, 566 ו-7.9, 380 ו-6.1, 485 ו-5.1.
- קופה: [1](https://commons.wikimedia.org/wiki/File:BMW_G42_M240i_IMG_1914.jpg) (CC BY-SA 4.0), [2](https://commons.wikimedia.org/wiki/File:BMW_G42_M240i_1X7A0842.jpg) (CC BY-SA 4.0), [3](https://commons.wikimedia.org/wiki/File:BMW_G42_M240i_xDrive_Black_Sapphire_Metallic_%2813%29.jpg) (CC BY-SA 4.0), [4](https://commons.wikimedia.org/wiki/File:BMW_G42_M240i_xDrive_Black_Sapphire_Metallic_%2836%29.jpg) (CC BY-SA 4.0), [5](https://commons.wikimedia.org/wiki/File:BMW_G42_M240i_xDrive_Black_Sapphire_Metallic_%2847%29.jpg) (CC BY-SA 4.0), [6](https://commons.wikimedia.org/wiki/File:BMW_G42_M240i_xDrive_Black_Sapphire_Metallic_%2845%29.jpg) (CC BY-SA 4.0), [7](https://commons.wikimedia.org/wiki/File:BMW_G42_M240i_xDrive_Black_Sapphire_Metallic_%282%29.jpg) (CC BY-SA 4.0), [8](https://commons.wikimedia.org/wiki/File:BMW_G42_M240i_xDrive_Black_Sapphire_Metallic_%2810%29.jpg) (CC BY-SA 4.0)

**אחרי הבדיקה במשחק:** החישוקים הובהרו (היו כמעט שחורים בצל), גוון הברונזה הוחלף באפור מתכת, קצות השקעים בוואן רוככו, והזכוכית האחורית של הקופה הוכהתה כמו בתמונות. `car_doors.js`: כל הדלתות, תאי המטען ומכסי המנוע של כל הסוגים תקינים. `car_physics.js`: תאוצה, בלימה ופנייה בטווח של רכבים כאלה (0-100 ב-6.7 עד 13.3 שניות).

**הטלפון** (`mem_phone.js`, בהדמיה, ריצה ברחובות ובחנויות): באותה נקודה בריצה (חנות 110) הזיכרון ירד מ-721 ל-687 מ"ב, אבל זה לא השיא: בריצה מלאה, עם חזרה למקומות שכבר עברו בהם, הוא המשיך לעלות עד כ-865 מ"ב, כי שלטי האוטובוסים, הדגם המפורט של עזריאלי ובניינים רחוקים לא השתחררו. אחרי התיקון (הטלפון משחרר את עזריאלי המפורט ובניינים מעל 1,020 מ', ושלטי האוטובוס בחצי גודל) שיא הזיכרון הגרפי ירד מ-431 ל-375 מ"ב. **היעד של 680 מ"ב עדיין לא מושג בסיבוב ארוך:** אחרי עשרות מקומות הסך הוא 750 עד 830 מ"ב, עם קפיצה רגעית אחת ל-936. סיבוב בן 23 מקומות ברחובות (בלי הסיור בחנויות) הגיע ל-760. מה שנשאר ברובו מטמונים משותפים (תמונות של אנשים, אבן ועזריאלי) ואריחי עיר שעוד לא צוירו, ולא נמצא סוג אחד שגדל בלי סוף. נמדד בהדמיה, לא במכשיר. בטלפון בלבד: שמות המגדלים והמרקמים של הדלתות בחצי גודל, מרקמי תבליט ב-256, צבעי הבניינים בבית אחד לערוץ, והעותק של אנימציות הקהל משתחרר אחרי ההעלאה לכרטיס המסך. fps אמיתי של טלפון לא נמדד כאן, כי אין מכשיר.
