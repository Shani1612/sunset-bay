# Sunset Bay: notes for a new session

A browser open-world game: `city/index.html` (three.js r128, one big script), models built in Blender by
`blender/make_*.py` into `city/assets/*.glb`. The history of every stage is in `README.md`; read only the part you need.

## Working rules
- Reply to the user in Hebrew. Keep reports short: a few lines and a few screenshots.
- Original designs only: no brands, real logos or real emblems.
- Budget: under 900 draw calls and about 4 ms of JS per frame (`cg_perf.js`).
- Never commit `.claude/settings.local.json`. Don't put model names or the user's details in repo files.
- Commit and push after each working step.

## Where things stand
The game is Tel Aviv at real scale and nothing else (notes in `city/CLAUDE.md`): the streets, Dizengoff Center, the street
shops one walks into, the modular people (`blender/people/`), cars and buses, the beach and jet skis, weather and night,
multiplayer, and guns, the police and free robbery of shops (`city/rob/*.js`, off with `?rob=0`; why it is so: `ROBBERY_LOG.md`; the guns:
`blender/make_guns.py`; how guns are held: the sockets in each gun's file, `blender/guns/hold.py`, `city/rob/hold.js`, `WEAPON_HOLD_LOG.md`, and the test page
`?studio=hold`). The earlier games (an invented city, highway, trains, airport, farms, their police and robberies) were deleted from the code,
the assets, the scripts and the tests; only the git history has them. `city/assets/streetbits.glb` holds the few of their
models still used (lamp, traffic light, hydrant, bin, bench, shrubs, palms) and has no script of its own.

How it stays smooth (`city/index.html`): before Play only what the start needs is loaded; the mall comes after
(`tlvMallLoad`), its walls and people's places from the data at once (`tlvMallSolids`). A new thing in the scene waits
(its layers off) until its textures and shaders are ready, a few ms a frame (`WARM`, `?warm=ms`); reflections are taken a view a
frame (`cubeLater`) in the screen's own encoding, so they need no shaders of their own. On a phone every loaded model goes through
`mobScene`: without it the memory doubles and the page dies (check with `mem_phone.js`, under about 680 MB).

## כבישים
לפני **כל** עבודה על כבישים, צמתים, כיכרות, רמפות, מדרכות או סימונים:
1. לקרוא את `ROADS_RULES.md`. החוקים שם מחייבים, והמספרים ב-`tools/tlv/road_rules.py`.
2. המקור היחיד למקום ולמסלול של כביש הוא OpenStreetMap (`tools/tlv/osm_ref.py`). לא מזיזים כביש ולא מציירים נתיב או סימון ביד.
3. לבנות רק דרך המערכת: `python tools/tlv/roads_build.py -v` (פייתון עם shapely, scipy ו-numpy; כ-5 דקות; ממשיך מהשלב שהשתנה). אף פעם לא שתי בניות במקביל. אחריה `tools/tlv/towers.py` ו-`blender/make_towers.py`.
4. להריץ את הבודק עד **0 שגיאות** לפני commit: `python tools/tlv/roads_check.py tools/tlv/raw-roads-dump.json -v`, ואחריו במשחק עצמו `tools/test/roads_check.sh`. תקלה מסוג חדש: קודם להוסיף אותה לבודק, ואז לתקן את החוק, לא את הכביש הבודד.
5. לראות את הקווים, גבולות הנתיבים והשגיאות (באדום): `?roads=1`. מה נעשה ולמה: `ROADS_LOG.md`.

## נתב"ג והדרך אליו (כבוי לבינתיים, לבקשת המשתמש; פועל רק עם `?airport=1`)
כדי להחזיר: ב-`city/airport/airport.js` להפוך את `on` ל-`!/[?&](airport=0|studio=(?!airport|parking))/`. זה מחזיר גם את החניונים, המחסומים והמפה של האזור. אף קובץ לא נמחק.
האזור שמדרום לעיר, מאיילון ועד 3 ק"מ סביב השדה, הוא עולם נפרד בגובה אמיתי: `city/airport/airport.js` (משבצות של 500 מ'), `stuff.js` (עצים, עמודים, שלטים, בניינים), `studio.js`
(`?studio=airport`: מצלמה חופשית וקפיצה למקומות). הכול נבנה מהמפה, לא ביד, לפי הסדר (ב-`tools/tlv/airport/`): `fetch.py` (הורדה ל-`raw-ap`, לא ב-git) → `dtm.py` → `net.py` → `blds.py` → `props.py` →
`surf.py` (2.5 דקות) → `pack.py`, והבניינים ב-`blender/make_airport.py` ו-`make_airport_kit.py`. לפני commit: `check.py -v` עד 0 שגיאות, ונסיעה במשחק: `tools/test/ap_drive.js`.
המספרים של הכבישים הם של `road_rules.py`. מה נעשה ולמה: `AIRPORT_LOG.md`. המפה של האזור: `mapdata.py` אחרי `pack.py`, `city/airport/map.js`, בדיקה `tools/test/map_ap.js`.
החניונים, המחסומים ושערי הבידוק: `parking.py` (אחרי `blds.py`, לפני `props.py`) ו-`parking_check.py` עד 0 שגיאות, `blender/make_parking.py`, `city/airport/parking.js`, עמוד הבדיקה `?studio=parking`, נסיעות: `tools/test/park_drive.js`. מה נעשה ולמה: `PARKING_LOG.md`.

## Test tools (`tools/test/`)
Run these once:
- `tools/test/setup.sh`, which fetches three.js and makes a `bvenv` with bpy;
- `python3 -m http.server 8765` from the repo root, in the background.

Every script takes the tools directory as its first argument (`D=tools/test`), and needs
`NODE_PATH=/opt/node22/lib/node_modules`:

| Command | What it does |
|---|---|
| `python3 tools/test/syn.py city/index.html` | Syntax check; prints `0` when the script is OK |
| `node tools/test/cg_quick.js $D` | Load the game and time a tick; expect `errors []` |
| `node tools/test/cg_perf.js $D` | Draw calls and JS time in four places (about 3 minutes) |
| `node tools/test/cg_view2.js $D OUTDIR 'name\|[x,y,z]\|[tx,ty,tz]\|fov' ...` | Screenshots at 768×432 (set `W` and `H` for bigger ones). Takes about 25 s a view. Output goes to `$D/OUTDIR`. |
| `tools/test/q.sh 'return ...'` | Evaluate code in the running game, with `g` the game and `h=g.hw` |

More: `lag_test.js` (what makes it slow: load, frame times, the worst frames and why; `URL=http://127.0.0.1:8766/` for the
built page, `MOB=1` a phone), `spots.js` (pictures of places, everything loaded), `mem_phone.js` and `soak_phone.js` (a phone's
memory), `shops_test.js` (every street shop), `door_test.js`, `mp_test.js`, `rob_mp_test.js` (two players rob a shop), `debug_test.js` (the Debug game: every gun, jumping about), `jetski_test.js` (an expression, run as it is).

**Blender:** `tools/test/bvenv/bin/python blender/make_X.py [--renders DIR]`.

## Publishing
The artifact is https://claude.ai/artifact/1tgbCpF4tCBQo7dKWxQDtQ.

1. Build the page: `python3 city/build_page.py city/index.html PUB/index.html`.
2. Turn each changed model into text. Use `npx @gltf-transform/cli copy` to take Draco compression off, then
   `gzip -9 | base64 -w0` into `PUB/assets/X.glb.txt` (the page unpacks it; plain base64 works too).
   The people (`assets/npc/*.glb`) have no Draco: base64 them as they are. The copy step drops their all-zero morph
   targets' sparse block, and three.js r128 then reads those targets as null and the person fails to load.
   All of it at once: `tools/test/pub.sh PUB`, then `tools/test/pub_small.py PUB` (numpy, zopfli): Draco for the big geometry, the airport's squares
   sixteen in a file, denser packing. Without the second step the version is over the host's 256 MB and 512 files; it prints both.
3. Check it: serve PUB on port 8766 and run `node tools/test/cg_built.js $D`. Expect `errors []`.
4. Publish with `root=PUB`. Send only the changed `assets/*.glb.txt` files in `files`, with `contentType: text/plain`;
   the files already published stay. List the published files first, and never use `overwrite_unread`.

## חזרה לגרפיקה הקודמת
אם המשתמש כותב 'תחזיר לגרפיקה הקודמת' (או משהו דומה): לעשות git revert, מהחדש לישן, לכל ה-commits שמתחילים ב-graphics: מאז ה-tag before-graphics, כולל מחיקת כל הקבצים שהם הוסיפו. לא לגעת ב-commits אחרים שנעשו אחרי זה. לבדוק שהמשחק נטען ועובד, לצלם שלוש נקודות ולוודא שהן נראות כמו לפני, ולעשות push. בלי force push ובלי reset. אם יש התנגשות עם commit אחר, לפתור אותה כך שהגרפיקה חוזרת לקודמת ושאר השינויים נשמרים. אחרי שהחזרת, למחוק את הסעיף הזה מ-CLAUDE.md.

(ה-tag `before-graphics` הוא ה-commit `84ac1d791b5123f438443c1267c967f1d6f55fd6`. שרת ה-git של סביבת הענן חסם push של tags, אז אם ה-tag חסר, להשתמש ב-commit הזה.)

## חזרה לחוף הקודם
אם המשתמש כותב 'תחזיר לחוף הקודם' (או משהו דומה): git revert, מהחדש לישן, לכל ה-commits שמתחילים ב-beach: מאז ה-tag before-beach, כולל מחיקת הקבצים שהם הוסיפו. לא לגעת ב-commits אחרים. לבדוק שהמשחק עובד ולעשות push, בלי force push ובלי reset. אחרי זה למחוק את הסעיף הזה מ-CLAUDE.md.

(ה-tag `before-beach` הוא ה-commit `739b7b5212ce62e1138b517c8cf7b3495c2b16ca`. אם ה-tag חסר בשרת, להשתמש ב-commit הזה.)

## חזרה לשוק הקודם
אם המשתמש כותב 'תחזיר לשוק הקודם': להחזיר את כל הקבצים שהשתנו בעבודת שוק הכרמל למצב של התגית before-carmel, למחוק את כל הקבצים, המודלים והטקסטורות החדשים שנוספו בשבילה, לבדוק שהמשחק עולה ועובד, לעשות commit ו-push. לא לגעת בשינויים שאינם של שוק הכרמל.

(ה-tag `before-carmel` הוא ה-commit `645790dcb133d6a9e61627d313ad03c6869d246a`. אם ה-tag חסר בשרת, להשתמש ב-commit הזה. כל ה-commits של העבודה מתחילים ב-`carmel:`; הדרך: git revert שלהם מהחדש לישן, בלי force push ובלי reset.)

## חזרה להתנגשויות הקודמות
אם המשתמש כותב 'תחזיר להתנגשויות הקודמות', תחזיר את כל הקוד של ההתנגשויות עם אנשים למצב שב-hash שב-BUMP_LOG.md, תמחק את כל מה שנוסף במשימה הזו, ותעשה commit ו-push. (הדרך: git revert לכל ה-commits שמתחילים ב-`bump:`, מהחדש לישן, בלי force push ובלי reset. אחרי זה למחוק את הסעיף הזה.)

## חזרה להחזקה הקודמת
אם המשתמש כותב 'תחזיר להחזקה הקודמת': git revert, מהחדש לישן, לכל ה-commits שמתחילים ב-`hold:` (המצב הקודם הוא ה-commit `1352ca3f59214415fde3ce47c69602774d091f5d`), בלי force push ובלי reset ובלי לגעת ב-commits אחרים. לבדוק שהמשחק עולה ועובד, לעשות push, ואז למחוק את הסעיף הזה.

## חזרה למודלים הקודמים
אם המשתמש כותב 'תחזיר למודלים הקודמים': git revert, מהחדש לישן, לכל ה-commits שמתחילים ב-`models:` (המצב הקודם הוא ה-commit `201cbc1`), בלי force push ובלי reset ובלי לגעת ב-commits אחרים (החניונים, `parking:`, נשארים). לבדוק שהמשחק עולה ועובד, לעשות push, ואז למחוק את הסעיף הזה. מה נעשה ולמה: `MODELS_LOG.md`.

## דם, פצעים ותלישה
מה כל נשק עושה לגוף: כל המספרים ב-`city/rob/damage.js`. הקוד: `city/rob/gore.js` (אזורי פגיעה לפי עצמות, פצעים, דם, תלישה, נפילה), משטחי החתך: `blender/make_gore.py`. עמוד הבדיקה: `?studio=damage` (גם מהקוד: `GOREST`), מטריצת הבדיקות: `tools/test/gore_matrix.js`, עומס: `gore_phone.js` (טלפון, או `pc`). כיבוי: `?gore=0`, או "דם ופגיעות" בהגדרות. מה נעשה ולמה: `DAMAGE_LOG.md`.

## חזרה לפגיעות הקודמות
אם המשתמש כותב 'תחזיר לפגיעות הקודמות': git revert, מהחדש לישן, לכל ה-commits שמתחילים ב-`gore:` (המצב הקודם הוא ה-commit `adf5ee0`), בלי force push ובלי reset ובלי לגעת ב-commits אחרים. לבדוק שהמשחק עולה ועובד, לעשות push, ואז למחוק את שני הסעיפים האלה.
