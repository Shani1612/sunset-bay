# AIRPORT_LOG: נתב"ג, הדרך אליו וכל מה שסביבו

יומן העבודה: מה נבנה, מה נבדק, מה הוחלט ולמה, ומאיפה כל מידע. "משוער" = לא נמצא במקור.
עובד עם `?airport=1`. עמוד בדיקה: `?studio=airport`.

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
