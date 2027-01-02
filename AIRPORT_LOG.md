# AIRPORT_LOG: נתב"ג, הדרך אליו וכל מה שסביבו

יומן העבודה: מה נבנה, מה נבדק, מה הוחלט ולמה, ומאיפה כל מידע. "משוער" = לא נמצא במקור.
פועל במשחק הרגיל; `?airport=0` מכבה. עמוד בדיקה: `?studio=airport`.

## איך העולם בנוי ואיך נתב"ג מתחבר
- **היום:** רשת הרחובות, הקרקע והחוף של תל אביב נבנים בבת אחת בהתחלה; הבניינים נטענים במשבצות של 250 מ' סביב השחקן (עד 900 מ', נזרקים אחרי 1,300 מ'). הכול במישור בגובה 0.
- **האזור החדש** (`city/airport/airport.js`) בנוי ממשבצות של 500 מ' (`city/assets/airport/c_I_J.txt`). כל משבצת נטענת כשמתקרבים ל-1,450 מ' ממנה (900 בטלפון), נבנית ב-4 אלפיות שנייה לפריים, ונזרקת אחרי 1,900 מ'. בתל אביב לא נטען ממנה כלום, חוץ מרשימת המשבצות.
- **החיבור:** הכבישים החדשים מתחילים בדיוק בנקודות שבהן הכבישים של העיר נגמרים (איילון דרום וצפון, הרמפות, המסגר, הרכבת ועוד).

## מקורות
| מידע | מקור |
|---|---|
| כבישים, בניינים, מסלולים, רחבות, שימושי קרקע, מסילות | OpenStreetMap (ODbL) דרך Overture Maps 2026-12-16.0 |
| כל התגים (נתיבים, חיצים, יעדי שלטים, גשרים, גובה, קומות) | קובץ OSM העולמי ב-AWS (`osm-pds`), 1.1.2027 |
| גובה השטח | Copernicus DEM GLO-30 |
| צבעי השדות והקרקע, אביב וקיץ | Sentinel-2, 10.3.2026 ו-24.8.2026, 10 מ' לפיקסל |
| מידות מסלולים, מגדל פיקוח, מבנה הטרמינל | ויקיפדיה באנגלית (שמצטטת את ה-AIP) |

הורדה: `tools/tlv/airport/fetch.py`. Overpass ניתק כל חיבור, ולכן הקובץ העולמי.

## שלב 1: מידות
| פריט | במפה | מקור נוסף |
|---|---|---|
| מסלול 08/26 | 4,055 מ', רוחב 45 | 4,062 מ' |
| מסלול 12/30 | 3,109 מ', רוחב 45 | 3,112 מ' |
| מסלול 03/21 | 2,759 מ', רוחב 60 | 2,772 מ' |
| מגדל הפיקוח | 102 מ', 18 קומות | כ-100 מ' |
| טרמינל 3, אולם מקבלי הפנים | 25,731 מ"ר | אולם הנוסעים היוצאים: מעל 10,000 מ"ר |
| טרמינל 3, המבנה והרוטונדה | 29,570 מ"ר | |
| מזח B / C / D / E | 8,458 / 7,347 / 7,723 / 6,855 מ"ר | 8 שרוולים בכל מזח |
| גובה השדה | 30 עד 39.5 מ' (מודל הגובה) | 41 מ' (נקודת הייחוס) |

## החלטות
1. **גובה 0 של המשחק** = 19.8 מ' מעל הים, הגובה האמיתי של הרחובות בקו החיבור. תל אביב של המשחק שטוחה, ולכן השטח עולה מ-0 לגובה האמיתי לאורך 300 מ' מהגבול. הפרש הגובה בין החיבור לשדה אמיתי.
2. **Copernicus כולל גגות ועצים.** במקום בנוי או נטוע נלקח החמישון הנמוך של הסביבה, ואז החלקה. שטח המסלולים הוחלק למישור אחד.
3. **בונה כבישים נפרד** (`tools/tlv/airport/net.py`, `surf.py`) עם המספרים של `road_rules.py`: הבונה של העיר עובד במישור שטוח ולא מכיר גובה אמיתי. המיקום רק מ-OSM, עד 1 מ' החלקה.
4. **גובה הכבישים** נפתר כבעיה אחת לכל הכבישים: קרוב לקרקע, בלי שבירות, וגשר לפחות 6 מ' מעל כביש ו-7.2 מ' מעל מסילה.
5. **גובה בניינים:** תג גובה, אחרת קומות, אחרת מודל הגובה פחות הקרקע. המקרה האחרון משוער.

## Stage 2: what stands on the ground, and the field's own buildings
- **Airside** (`tools/tlv/airport/airside.py`): runway, taxiway, shoulder and apron areas, ICAO paint (numbers, thresholds, touchdown and aiming marks, centre and edge lines, holding lines), lights and signs, 18 stands with a bridge and 89 without.
- **Props** (`props.py`): trees by the map's areas and rows, lamps, pylons and wires, fences, signs, car-park bays, signals, stops. Drawn by `city/airport/stuff.js`: near models in pools refilled as one moves (22 m), trees further off as pictures turned to the eye, one drawing a square.
- **Buildings** (`tools/tlv/airport/blds.py` -> `blender/make_airport.py`): 89 houses on their exact outlines: terminal 3 (hall, connector, rotunda with its dish, four piers), the 102 m tower, the old tower, terminal 1, garages, gates, hangars, cargo halls, offices. Walls' pictures are baked once (`blender/airport/tiles.py`, `b_walls.glb`) and shared by all groups; shade is baked into the vertices.
- Decided: no company's sign or emblem anywhere; only the airport's own name on terminal 3.
- Found and put right: the city hides its nameless groups 360 m off, so squares vanished (they are named now); the old backdrop land at -0.35 m covered real ground lower than that (sunk while the area is in view); half the lane lines faced down (`pack.py` turns them up).

## Stage 2b: a checker for the new roads, and what it found
- **Checker** (`tools/tlv/airport/check.py -v`, 15 s, 0 errors before a commit). Rules: there is a way from the city to every goal and back by the lanes' directions; one height at a node (0.12 m) and 0 at the joins with the city; slopes (7% main roads, 10.5% ramps and arterials, 16% yards); 4.6 m of room under every bridge; no house, lamp, tree, sign, stop or post on a lane; lanes as the map has them; no gap between two ends. First run: **802 errors**, now **0**.
- **The biggest find:** 3,800 old ways, the main roads first of all, had come without their tags (the planet file was read from too late a place), and others had the tags of a bus or road *route* instead of their own. So many bridges lay at their crossing's own height. The tags were fetched again (`fetch.py`), a way's own tags come first, and what Overture itself keeps (bridge, tunnel, layer) fills the 90 that are left.
- Slopes: what is over the limit is pulled straight and stays so through the rounds (a single pull sprang back). Houses that overlap a narrow street are cut back to its kerb (1,192), 35 that stood mostly on a road are left out.
- **Drive in the game** (`tools/test/ap_drive.js tools/test 'terminal 3, departures'`): the player's car goes the whole way by the game's own physics and looks for steps, jolts, holes, being stuck or off the way. It found: a tunnel's walls and headwall coming up through the road over it (now kept under that road), and a step where two roads of different heights overlap by their shoulders (the nearer middle now decides).
- Nothing invented where the map is silent, but for these, by rule: wind sock and localizer by each instrument runway (ICAO distances), a guard post at each gate in the fence, the radar by the building the map names so, hoardings each 800 m along the fast roads with pictures of our own, noise walls where homes stand within 60 m of them, dry grass and bushes on the verges.

### The asphalt's own height (rules 7 and 8 of the checker)
The drive in the game found steps that the net's checker could not: the net was right and the surface laid from it was not. So the checker now reads the surface itself: **no steep face in a lane**, and **asphalt under the middle of every road, every 3 m, within 0.5 m of the road's own height**. First run: 587 places. The causes, each put right by a rule:
- A corner's rounding, or the filling between two roads side by side, made one sheet of asphalt between a road at 2 m and one at -1 m. What is filled in and would be steep is left out (`surf.level`); two roads at different heights are parted by 0.4 m, and a shoulder gives way to a lane (`surf.part`).
- A point's height was a mean of the roads near it. Now the road whose asphalt it stands on decides, and one at another height has no say.
- The map ends some bridges too early, and the road goes on over the one below without a bridge (21 places: the elevated road of terminal 3, La Guardia, Ha-Hagana). `net.bridges` makes them bridges as far as they are over the lower road.
- Two roads that cross or lie over one another on the ground with no node in the map had two heights. Now they are held at one.
- A road that bends up or down within 20 m was cut off by big triangles: in such squares the pieces are 10 m.
- **Rule 9: no wall, rail or pier across a lane at a car's height.** First run: 144, among them a parapet along 340 m of the way to the departures, piers of one elevated road on another, and the side walls of two tunnels that part. Each wall is now cut where it would stand in a lane (`surf.clear`), and a pier looks at every road's height, not at the map's layer number.
- A road that goes over into a narrower one does so over the length of ROADS_RULES.md 4, with its edge line and its guard rail (`surf.taper`, 96 places). Before, the rail began at once across the outer lane: that is where the car stuck on the way back.

### Rule 3b: roads that run along over one another
The drive back from the arrivals found two elevated roads inside one another, in front of terminal 3. The map has three storeys there (arrivals on the ground, public transport on layer 2, departures on layer 3), drawn 2 to 4 m apart and over 700 m long; their lines cross only twice, and the heights were held apart only at those two points. Between them one deck went from 13 to 28 m and through the other.
- `net.stacked`: wherever the lanes of two roads of different layers lie over one another, and they do not meet within 160 m by road, the upper one is over the lower all the way (about 1,000 points in the region). The checker measures the same (rule 3b, 4.4 m).
- A bridge is drawn tight between what holds it. Before, it swung like a spline. It never goes under the ground, and layers 2 and 3 are a second and a third storey (5.4 m each) but for the ramp at each end.
- Now: arrivals 15 m, public transport 20.5 m, departures 26 m. The three footbridges into the hall take their height and length from the departures road itself.

## Stage 3: what the pictures of the real place added
Reference: photographs of the terminals, the towers, the piers, Airport City and Highway 1, and the Sentinel-2 pictures. Nothing of them is in the game; each was looked at and then modelled.
1. Terminal 3's front: a glass wall standing back behind round stone columns, with a long roof bent like a wave on forked struts.
2. Stone portals with tall dark slits on the hall's long sides, and a band of windows between them.
3. Rows of raised skylights across the hall's roof.
4. Glazed footbridges over the railway and the arrivals road to the departures storey.
5. The rotunda with its white upturned dish on a ring of glass, and the seams in the dish.
6. Piers: a service floor below, glass above, and a roof that arches up over the head.
7. Boarding bridges: a fixed corridor, a round head, and a telescopic tunnel on a wheeled bogie.
8. The control tower, 102 m: a ribbed shaft drawn in at its waist and opening to a crown, and the older tower beside it.
9. Apron masts of 25 m, banded red and white.
10. Terminal 1: long low wings with white ribs over the front.
11. Airport City: stone and glass blocks of 4 to 6 floors with a stone corner tower and ribbon windows.
12. The gantries of Highway 1: green boards in three languages with the lane's arrow.
13. Noise walls by the homes along the highway, and concrete barriers in its middle.
14. Lattice pylons in two sizes, with their wires, across the fields.
15. Dry yellow grass, thistles and bushes on the verges; eucalyptus and cypress rows by the fields.
16. Orange groves in rows, with dark low crowns.
17. Guard posts on splayed legs inside the fence.
18. Tug trains with covered carts, steps, belt loaders, fuel and catering lorries, and apron buses at the stands.
19. The station under the terminal's roads: an island platform with a yellow line, a seamed roof on columns, and glass stair heads.
20. The taxis' rank: white cars with a yellow roof light along the service lane of the arrivals.

## Stage 4: the squares
`AIRPORT_SQUARES.md` has all 450 squares: what the map has there, what stands in the game, errors, and what was seen. 436 were set beside the satellite's picture from above. That picture is a plan drawn from the same built files the game loads (roads, houses, trees, ground), not a picture from the game; pictures from the game were taken in chosen squares only.
What the comparison changed:
- Taxiways and shoulders were too dark: made paler. The ground beside big bright roofs was white: roofs and main roads are now left out of the ground's colour, and it is filled in from the open ground beside them.
- Villages and suburbs had too few trees: 4,000 garden trees added where the picture is greener than a roof.
- The map calls most houses only 'yes', so industrial areas and the airfield's huts looked like blocks of flats with shops. They now follow the land they stand on: industrial, trade, farm, airfield (2,450 houses).
- Still unlike: new neighbourhoods south of Lod and east of Yehud that were still being built in the picture, and the new railway near (21,23), which has no track there either.

### What the second round of drives found
- The last piece of each test route ran the wrong way, so the car was sent through a wall: a fault of the test (`check.py`'s paths), not of the road.
- A lamp or a tree on the road below stopped a car on the bridge above, for posts had no height. The airport's posts now carry their base and height (`postsNear` in `city/index.html`); the city's own are as they were.
- Barriers stood in the middle of the lane with the arm down, as the map's point has them. The post is now at the kerb and the arm is up.
- One-lane bridges had 0.45 m from the lane to the rail. They have a shoulder of 1.3 m now.
- `ap_drive.js` says what the car is stuck on (`why`: wall, post or solid, with its heights).

## סבב התיקונים לפי צילומי ה-studio
- **שולי הגשר מול טרמינל 3 היו חתוכים כמסור**: החיתוך של כביש שעובר 10 מ' מתחת נעשה גם על הגשר. עכשיו כל קומה נחתכת רק לפי שכנות שבאותה קומה, הקצה מוחלק, ובבודק יש כלל חדש (a rail cut in teeth). אחרי הבנייה: 0 שגיאות.
- **בטון**: לגשרים, למעקות ולעמודים היה צבע אחיד. עכשיו יש תפרי יציקה כל 3 מ', חורי קשירה, נזילות גשם וגרעיניות.
- **בתים**: בלי כתובות ריסוס ומודעות קרועות בכל האזור; מבנים קטנים בתוך השדה הם משרדים ולא חנויות.
- **לילה**: תקרת הגג של טרמינל 3, מפלס היוצאות והחניונים מוארים מלמטה; הכביש שלפני הטרמינל מקבל את האור.
- **תנועה**: בכביש מהיר 80-95 קמ"ש ובכבישים פתוחים לפי המהירות המותרת (היה כ-65). האוטובוסים באותו קצב.
- **גינון**: בכל כיכר, ובאיים שבין הרחובות ליד הטרמינלים ובאיירפורט סיטי: דשא, שיחים, דקלים ועצי זית.

## הבדיקות האחרונות (הדפדפן כאן מצייר בלי כרטיס מסך, לכן ה-fps עצמו לא נמדד; נמדד זמן ה-JS לפריים)
| בדיקה | תוצאה |
|---|---|
| `check.py -v` | 0 שגיאות |
| כבישי תל אביב עם השדה ובלעדיו | אותם נתונים בדיוק, `roads_check` 0 שגיאות |
| נסיעה לטרמינל 3 בלילה (21:30) | 16.7 ק"מ, 0 תקיעות, JS חציון 1.5-2.4 ms |
| אותה נסיעה כטלפון | 0 תקיעות, JS חציון 0.7-0.9 ms |
| אותה נסיעה עם תנועה | מגיעה. נהג הבדיקה לא בולם ולכן נתקע מאחורי מכוניות; התנועה עצמה זורמת, 1-3 אוטובוסים ברדיוס 250 מ' |
| זיכרון טלפון ליד טרמינל 3, איירפורט סיטי ומחלף שפירים | GPU עד 290 MB, JS כ-200 MB |
| ציורים בפריים ב-studio | 102-512 (המגבלה 900) |
| המשחק הרגיל אחרי ההפעלה | 398-620 ציורים, 3.5-5.5 ms |
| עמוד בנוי (`build_page.py`) עם השדה | נטען, בלי שגיאות ובלי קבצים חסרים |

## מה חסר או פשוט מהמציאות
- ההשוואה של 450 המשבצות נעשתה מול תוכנית מלמעלה מהנתונים ומול צבעי לוויין, לא מול Street View של כל משבצת.
- בתי הערים הרחוקים נבנים מקו המתאר והגובה האמיתיים, עם חזיתות כלליות.
- אין תחנת אוטובוסים בנויה במפלס התחבורה הציבורית, ואין פנים לטרמינלים.
- **פרסום**: `tools/test/pub_small.py` מכווץ את העמוד בלי שינוי במראה (Draco למודלים הגדולים עם המפענח בתוך העמוד, משבצות השדה 16 בקובץ, zopfli): 249.6 מתוך 256 MiB ו-497 מתוך 512 קבצים, כולל השדה. הושווה למקור בסנטר, ברחוב, בהשלום, במכונית מקרוב ובטרמינל: אותה תמונה.

## כבוי לבינתיים (2 בינואר 2027)
המשתמש ביקש להוריד בינתיים את נתב"ג ואת כל מה שסביבו. האזור, החניונים, המחסומים והמפה שלו פועלים רק עם `?airport=1`. הקבצים נשארו. איך מחזירים: `CLAUDE.md`.

## השדה על המפה (ינואר 2027)
- המפה הגדולה מגיעה עד השדה: כפתור ✈️, מסלולים, טרמינלים, כבישים, חניונים ובתים, שמות המקומות והיישובים, ואפשר לשים שם יעד ולקבל דרך בכבישים (מכיכר דיזנגוף לטרמינל 3: כ-23 ק"מ). גם המפה הקטנה מציירת את האזור.
- הכול בקובץ קל אחד, `city/assets/airport/map.txt` (1 MB), מ-`tools/tlv/airport/mapdata.py` (להריץ אחרי `pack.py`). הקוד: `city/airport/map.js`. משבצות המשחק עצמן לא נטענות בשביל המפה, כדי שהטלפון יעמוד בזה; היכן שהן כבר עומדות, המפה משתמשת בהן.
- הנתונים מאותו מקור של העולם (OpenStreetMap ו-Overture). שמות של חברות לא הוכנסו.
- בדיקה: `tools/test/map_ap.js` (תמונות, יעד, טלפון, לילה). 114 עד 484 ציורים בטלפון.
