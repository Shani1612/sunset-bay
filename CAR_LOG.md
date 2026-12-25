# יומן בניית הרכב

האצ'בק משפחתי 5 דלתות בעיצוב מקורי, בלי יצרן, שם או לוגו. הנעה קדמית, מנוע 1.6 ליטר 4 צילינדרים בניצב, תיבה אוטומטית.
המנחים: כל חלק הוא אובייקט עם שם, יושב במקומו ותלוי בהורה הנכון. היחידות במטרים; נקודת ה-0 על הקרקע, באמצע בין ארבעת הגלגלים.

## חלק 0: מחקר ותוכנית

### מידות הרכב
| מידה | ערך | | מידה | ערך |
|---|---|---|---|---|
| אורך | 4.30 מ' | | צמיגים | 205/55R16 (רדיוס 316 מ"מ) |
| רוחב | 1.80 מ' | | מפסק גלגלים | 1.54 מ' |
| גובה | 1.45 מ' | | מרווח גחון | 0.15 מ' |
| בסיס גלגלים | 2.65 מ' | | קדח × מהלך | 77 × 85.4 מ"מ (1,591 סמ"ק) |
| שלוחה קדמית / אחורית | 0.86 / 0.79 מ' | | משקל | 1,290 ק"ג |

### מקורות
- מקפרסון, מה מחובר למה: [Altair, Front MacPherson Strut](https://help.altair.com/hwdesktop/hwx/topics/motionview/front_macpherson_strut_1pc_lca_t.htm), [Firgelli](https://www.firgelliauto.com/blogs/mechanisms/macpherson-strut), ותמונות [ויקיפדיה](https://en.wikipedia.org/wiki/MacPherson_strut).
- קורת פיתול, ומיכל הדלק והמפלט שעוברים לידה: [ויקיפדיה](https://en.wikipedia.org/wiki/Twist-beam_rear_suspension) (צילומים מלמטה, על מעלית), [SEAT](https://www.seat.com/car-terms/t/torsion-beam-rear-axle), [kfz-tech](https://www.kfz-tech.de/Engl/Verbundlenker-Radaufhaengung.htm).
- שמות חלקי השלדה ומה מחזיק מה: [I-CAR](https://support.i-car.com/download/2389), [Skill-Lync BIW](https://resources.skill-lync.com/courses/biw-fundamentals/components).
- מנוע 1.6: קדח ומהלך מ[ספר הרכב של Kia](https://ownersmanual.kia.com/full_webhelp/CD/2022/en_GB/topics/chapter9_1.html), מבנה מ[GM Family 1](https://en.wikipedia.com/wiki/140I), רצועת העזר מ[ויקיפדיה](https://en.wikipedia.org/wiki/Serpentine_belt).
- דיסק קדמי 280×22 מאוורר: [Brembo 09.7012](https://www.bremboparts.com/catalogue/09-7012-1S). מפלט: [ויקיפדיה](https://en.wikipedia.org/wiki/Exhaust_system).
- תמונות הייחוס שימשו להשוואה בלבד ולא נכנסו לריפו.

**מה לא נמצא במקורות:** עובי חוט הקפיץ, אורך הגוש, מידות תת-השלדה והמיכל, והדיסק האחורי. המידות האלה בטבלאות מסומנות **(ה)**: הערכה הנדסית שלי לרכב בגודל כזה, לא נתון מדוד.

### עץ החלקים (לפני הבנייה)
```
car
├─ chassis    floor_pan, tunnel, front_rail_L/R, rear_rail_L/R, sill_inner_L/R, crossmember_1..3, firewall, strut_tower_L/R,
│             front_subframe, bumper_beam_front/rear, radiator_support, spare_wheel_well, spare_wheel, engine_mount_R/L/rear,
│             heat_shield_tunnel/rear, undertray_front/L/R, jack_point ×4, brake_line ×4, fuel_line ×2, line_clip ×n,
│             fuel_tank, fuel_tank_strap ×2, filler_neck
├─ suspension
│  ├─ strut_FL/FR           top_mount, bump_stop, rod, spring, dust_boot      (הבית של הבולם על הפרק)
│  ├─ lower_arm_FL/FR       arm, bushing ×2, ball_joint                         ציר: תת-השלדה
│  ├─ upright_FL/FR         knuckle, strut_body, spring_seat, caliper…          עולה ויורד, מסתובב עם ההיגוי
│  ├─ stabilizer            bar, bushing ×2, link_L/R
│  ├─ rear_beam             beam, arm_RL/RR, bushing ×2                         ציר: תושבות הרצפה
│  └─ spring_RL/RR, damper_RL/RR (body, rod)
├─ steering   wheel, column, intermediate_shaft, u_joint ×2, rack_housing, rack_bar, boot_L/R, tie_rod_L/R, tie_rod_end_L/R
├─ wheel_FL/FR/RL/RR   tire, rim, bolt ×5, center_cap, valve, hub, bearing, brake_disc   (מסתובבים)
├─ brakes     caliper, bracket, piston, pad_inner/outer, hose, dust_shield              (לא מסתובבים)
├─ engine     block, head, valve_cover, oil_cap, coil ×4, intake_manifold, throttle, airbox, intake_hose, exhaust_manifold,
│             alternator, ac_compressor, water_pump, crank_pulley, tensioner, belt, oil_pan, oil_filter, dipstick, radiator,
│             radiator_hose_upper/lower, fan, battery, cables, coolant_tank, washer_tank, brake_booster, brake_reservoir, fuse_box
├─ drivetrain gearbox, bellhousing, cooler, driveshaft_L/R (shaft, inner_joint, outer_joint, boots)
├─ exhaust    front_pipe, flex, catalyst, mid_pipe, mid_muffler, rear_pipe, rear_muffler, tip, hanger ×5, clamp ×2
├─ body       shell, roof, hood, fender_L/R, door_FL/FR/RL/RR (skin, inner, seal, hinge ×2, handle, trim), tailgate, bumper_front/rear,
│             sill_L/R, mirror_L/R, wiper ×3, antenna, plate_front/rear, fender_liner ×4, fuel_door, grille
├─ glass      windshield, rear_window, door glass ×4, quarter ×2, frit
├─ interior   dashboard, cluster (מחוגים), screen, vent ×4, steering buttons, shifter, handbrake, pedal ×2, seat ×2, rear_bench,
│             headrest ×5, belt ×5, carpet, console, door cards, mirror, headliner, dome_lamp, visor ×2
└─ lights     headlamp_L/R (housing, reflector, projector, bulb, lens), tail_L/R, brake_high, indicator, reverse, plate_lamp, fog
```

### חלקים, מידות וחומרים
| מערכת | חלק עיקרי | מידה | חומר | הורה |
|---|---|---|---|---|
| chassis | floor_pan | 1.36×2.3 מ', עובי 1.2 מ"מ, צלעות 8 מ"מ | פלדה צבועה + אבק | car |
| chassis | front_rail | 60×95 מ"מ, אורך 1.25 מ' (ה) | פלדה | car |
| chassis | front_subframe | 0.95×0.38 מ' (ה) | פלדה שחורה | car |
| chassis | fuel_tank | 50 ליטר, 0.98×0.48×0.19 מ' (ה) | פוליאתילן שחור | car |
| suspension | spring קדמי | חוט 12.5 מ"מ, קוטר 145, 5.5 כריכות (ה) | פלדת קפיצים מצופה | strut |
| suspension | strut rod | 22 מ"מ | כרום קשה | strut |
| suspension | lower_arm | 0.36 מ' מציר לג'וינט (ה) | פלדה כבושה | subframe |
| suspension | rear_beam | פרופיל V, 1.15 מ' (ה) | פלדה | floor |
| suspension | spring אחורי | חוט 11 מ"מ, קוטר 110, 6 כריכות (ה) | פלדת קפיצים | floor |
| steering | rack_housing | 0.62 מ', קוטר 48 (ה) | אלומיניום | subframe |
| wheels | tire / rim | 205/55R16 / 6.5J×16, 5×112 | גומי / סגסוגת | hub |
| brakes | brake_disc | קדמי 280×22 מאוורר, אחורי 262×10 מלא (ה) | ברזל יצוק | hub |
| engine | block + head | 0.48×0.24×0.42 מ' (ה) | אלומיניום יצוק | mounts |
| drivetrain | gearbox | 0.36×0.36×0.34 מ' (ה) | אלומיניום יצוק | engine |
| exhaust | pipe | קוטר 50 מ"מ | נירוסטה | hangers |
| body | panels | מרווחים 3.5 מ"מ | פלדה, צבע ולכה | hinges / shell |
| glass | windshield | 5 מ"מ | זכוכית שכבות | shell |

### החלטות
1. **הגיאומטריה נבנית בפייתון (`car/*.py`), לא בדפדפן.** אותן צורות (סיבוב, שיחול, צינור, משטחים מעוקלים), אבל את המרכב מחשבים כמשטח חלק וחותכים לפאנלים, וזה כבד מדי לטלפון. התוצאה נשמרת כ-glb, והתנועה (`car/car_rig.js`) משותפת לדף הצפייה ולמשחק.
2. **שני קבצים:** לצפייה, כל חלק לבד; למשחק, אותם חלקים ממוזגים לפי מה שזז ביחד.
3. **הנעה שמאלית** (הגה בשמאל), כמו בישראל. המנוע נוטה לאחור, היניקה מלפנים והפליטה מאחור, לכיוון המנהרה.

## חלק 1: ערכת הבנייה ודף הצפייה
`car/kit.py` (צורות: סיבוב, שיחול, צינור, קפיץ, פח כבוש, יציקה), קובץ לכל מערכת, `car/build.py` (בנייה במקביל, כ-4 שניות), `car/car_rig.js` (תנועה וחומרים, משותף למשחק), `car/car_viewer.html` (דף הצפייה), `tools/test/car_shots.js` (צילומים), `tools/test/car_joints.js` (בודק שהמפרקים לא מתנתקים).

חמישה דברים שלא נראו אמיתיים, ומה נעשה:
1. הרצפה של האולפן שרופה ללבן -> אפור רך יותר, ערפל קרוב, תאורה מלמטה במצב מעלית.
2. לכלוך בכתמי הסוואה -> שכבת אבק רכה, חזקה יותר למטה ובצד שפונה לכביש.
3. חלודה כתומה מדי -> חומה וכהה, רק על ברזל יצוק.
4. מרקם הפלסטיק גס (אבנים של 6 מ"מ) -> גרעין של 2 מ"מ.
5. רעמת הקצוות של פח חתוך -> מידת הרשת הוקטנה והקצה נבנה כשפה עם עובי.

## חלק 2: שלדה ותחתית
1. שוקת הגלגל הרזרבי נראתה כמו וילון קרוע -> נבנתה כחלק נפרד, כבוש וסגור עם צלעות.
2. המגן התחתון נראה כמו בד הסוואה -> פלסטיק אחיד עם צלעות, חורי ניקוז וקליפסים.
3. צינורות הבלם ריחפו -> הולכים לאורך הרצפה בתפסנים.
4. קורת הרדיאטור בעור -> פלסטיק חלק.
5. מגן החום היה פח ישר -> רדיד מוטבע עם שוליים.

## חלק 3: מתלים והגה
1. ציר התפוח התנתק ב-3 מ"מ במהלך מלא -> הפרק זז על הקשת של הזרוע; הבודק מראה 0 מ"מ.
2. המוט המייצב היה חתיכה אחת והקישורים נמתחו 80 מ"מ -> שני חצאים, כל אחד עם הגלגל שלו; 14 מ"מ (המוט מתפתל).
3. עמוד ההגה לא הגיע למסרק -> ציר מסרק עם אוגן ומפרק צולב.
4. אקרמן נמדד: 40.5 ו-29.7 מעלות, ההפרש מתאים בדיוק למפסק 1.54 מ'.
5. קפיץ אחורי ישב באוויר -> צלחות תחתונה ועליונה עם גומי.

## חלק 4: גלגלים ובלמים
1. חישורים גושיים ומחוספסים -> דקים יותר, קעורים אל הטבור, רשת צפופה.
2. סוליה של טרקטור -> חריצים היקפיים וחריצונים דקים של צמיג כביש.
3. דופן שטוחה -> פרופיל דופן מעוקל עם פס הגנה לחישוק.
4. דיסק חלק -> קידוחים בספירלה, תעלות אוורור, תוף חלוד.
5. הכיתוב כמעט לא נראה -> גובה 1.6 מ"מ וגוון בהיר מעט.

## חלק 5: מנוע ותיבה
1. צינור המזגן עבר ישר באוויר -> מכופף לאורך הדופן הימנית.
2. צמת החשמל ריחפה -> עוברת על קיר האש ויורדת ליחידת הבלמים.
3. המצבר בלי תמיכה -> מגש עם שתי רגליים אל הקורה.
4. המגן של סעפת הפליטה היה לוח ישר -> קמור, עם צלעות.
5. צינור הוואקום עשה קשת גבוהה מעל המנוע -> נמוך וצמוד.

## חלק 6: מפלט
1. צבע ורוד -> נירוסטה אפורה-חומה, הממיר כהה יותר מחום.
2. קופסאות גליליות -> אליפסות עם שוליים מגולגלים ופסי חיזוק.
3. בלי תלייה -> חמש טבעות גומי עם ווים.
4. הגמיש היה צינור חלק -> אקורדיון קלוע בין שני שרוולים.
5. הצינור חתך את הקורה האחורית -> עולה מעליה ונמוך שוב לפני המשתיק.

# המרכב מחדש, לפי שרטוט
## חלק 1: השרטוטים
שלוש האצ'בקים משפחתיות אמיתיות, 2018 ומעלה. כל שרטוט כולל צד, חזית, אחור ומלמעלה בקנה מידה, ומקורו ב-dimensions.com:
- A: פולקסווגן גולף דור 8 (2019): https://www.dimensions.com/element/volkswagen-golf-cd1-8th-gen
- B: טויוטה קורולה האצ'בק E210 (2018): https://www.dimensions.com/element/toyota-corolla-hatchback-e210
- C: מאזדה 3 האצ'בק דור 4 (2019): https://www.dimensions.com/element/mazda3-hatchback-bp-4th-gen

הציורים עצמם שייכים לאתר ולכן **לא נשמרים במאגר**: `car/blueprints.py` מוריד אותם אל `car/.cache` ומכייל כל אחד לפי בסיס הגלגלים. במאגר יש רק קווי מתאר שנמדדו מהם, במטרים (`car/blueprints.json`). בדף הצפייה: "השוואה לשרטוט" מניח את השרטוט על הרכב באותו קנה מידה, במבט ישר מהצד, מהחזית, מאחור ומלמעלה, וכפתור צללית מראה את הרכב שחור על לבן. בלי הציורים מופיעים קווי המתאר.

| נמדד מהשרטוט | גולף | קורולה | מאזדה |
|---|---|---|---|
| בליטה קדמית / אחורית | 0.90 / 0.78 | 0.93 / 0.81 | 0.94 / 0.84 |
| שמשה קדמית מהאנך | 61° | 65° | 63° |
| גובה מכסה המנוע ב-x=1.9 / 2.1 | 0.85 / 0.73 | 0.83 / 0.75 | 0.89 / 0.82 |
| קצה אחורי בגובה 0.9 / 1.2 | -2.02 / -1.80 | -2.03 / -1.69 | -2.11 / -1.82 |
| רוחב בגובה 1.2 / 1.4 | 1.41 / 1.22 | 1.36 / 1.13 | 1.45 / 1.24 |

## חלק 2: המידות
נמדדות מהמודל הבנוי ב-`tools/test/car_shape.py`, שנכשל אם אחת מחוץ לטווח.

| מידה | יצא | טווח |
|---|---|---|
| אורך | 4.306 m | 4.28 עד 4.32 |
| רוחב בלי מראות | 1.805 m | 1.785 עד 1.815 |
| גובה | 1.449 m | 1.435 עד 1.465 |
| בסיס גלגלים | 2.650 m | 2.645 עד 2.655 |
| בליטה קדמית | 0.876 m | 0.85 עד 0.9 |
| בליטה אחורית | 0.780 m | 0.75 עד 0.8 |
| קוטר צמיג | 0.632 m | 0.625 עד 0.637 |
| מפסק | 1.551 m | 1.545 עד 1.555 |
| מרווח מעל הצמיג הקדמי | 3.102 cm | 2 עד 4 |
| צמיג קדמי פנימה מהכנף | 1.610 cm | 0 עד 2 |
| מרווח מעל הצמיג האחורי | 3.104 cm | 2 עד 4 |
| צמיג אחורי פנימה מהכנף | 1.326 cm | 0 עד 2 |
| מרווח גחון | 0.140 m | 0.13 עד 0.152 |
| קצה מכסה מנוע מקדימה | 0.755 m | 0.75 עד 0.8 |
| מכסה מנוע ליד השמשה | 0.978 m | 0.95 עד 1 |
| קו חלונות קדמי | 0.964 m | 0.95 עד 1 |
| קו חלונות אחורי | 0.997 m | 0.95 עד 1 |
| עלייה לאחור | 0.033 m | 0.01 עד 0.05 |
| שמשה קדמית מהאנך | 60.163 deg | 58 עד 62 |
| בסיס השמשה מאחורי הציר הקדמי | 0.145 m | 0 עד 0.25 |
| נקודת הגג הגבוהה (x, המושב הקדמי -0.35 עד 0.15) | -0.060 m | -0.35 עד 0.15 |
| ירידת הגג לאחור | 0.114 m | 0.05 עד 0.13 |
| שמשת תא המטען מהאנך | 29.187 deg | 20 עד 30 |
| רוחב תא הנוסעים בגובה 1.20 | 1.395 m | 1.35 עד 1.45 |
