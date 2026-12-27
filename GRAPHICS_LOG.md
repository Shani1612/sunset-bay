# יומן הגרפיקה

המשימה: שהמשחק ייראה הכי קרוב למציאות, על three.js r128. ה-commits מתחילים ב-`graphics:`, והחזרה לאחור מוסברת ב-`CLAUDE.md`.

## בחירות
- **ה-tag:** `before-graphics` נוצר מקומית, אבל שרת ה-git של הענן דוחה push של tags. לכן ה-SHA (`84ac1d7`) כתוב ב-`CLAUDE.md`.
- **8 הנקודות** (`city/graphics/points.json`): אין במפה נהר או נמל, אז במקומם גשר השלום והמרינה. `tools/test/gfx_shots.js` מצלם אותן. "לפני" נמצא ב-`city/graphics/shots/before`.
- **Sky.js:** אותו חישוב פיזור אור (Preetham) נכנס ל-shader השמיים הקיים, כדי לשמור על הלילה, הסערה, הקשת והברקים. השמש מגיעה מ-`sunAt` (32°).
- **HDRI:** השמיים האמיתיים נכנסים כתמונת עננים אחת (`make_clouds.py`), ולא כארבעה HDRI מתחלפים. כך השמש זזה, העננים נעים, ואין קפיצה בין תמונות.
- **PMREM:** ההשתקפויות נלקחות מהשמיים החיים (קובייה עם mipmaps) ומתעדכנות כשהשעה או מזג האוויר משתנים. PMREM היה דורש חישוב חדש בכל עדכון, ומוסיף אור שמיים שכבר קיים ב-`hemi`. בנוסף יש `LightProbe` שנותן לאור השמיים כיוון.
- **physicallyCorrectLights:** פעיל. יחידות השמש והשמיים נשארו כמו שהיו (כפול π), כדי שכל מה שכויל לא ישתנה. רק דעיכת הפנסים של הרכב כוילה מחדש.
- **Water.js:** מצייר את כל הסצנה פעם נוספת, ובחוף זה מכפיל את ה-draw calls. לכן הים כתוב ב-`city/graphics/gfx.js`: גלים, קצף, עומק והשתקפות השמיים, בלי ציור נוסף.
- **fps:** בסביבת הבדיקה אין כרטיס מסך, ולכן לא נרשם fps. נמדדים ציורים, משולשים וזמן JS.

## מקורות (כולם CC0, Poly Haven)
| קובץ | מקור |
|---|---|
| `clouds.jpg`, `clouds_s.jpg` | kloofendal_48d_partly_cloudy_puresky, overcast_soil_puresky |
| `sand_n.jpg`, `sand_v.jpg` | aerial_beach_01 |
| `waves.jpg` | חושב אצלנו (`make_waves.py`) |

## מה היה שונה מהמציאות
- השמיים אפרפרים ושטוחים; במציאות כחול עמוק עם עננים מוגדרים.
- הים חלק וחלבי, בלי גלים וקצף, וקו המים ישר; החול בלי מרקם.
- שדרות רוטשילד: דשא חשוף במקום שתי שורות פיקוסים ושביל מרוצף.
- האספלט כהה מדי, ובלילה הקרקע חומה ואחידה.

## חלק 1: צבע ואור (ועם ים, חול ושדרות מחלקים 4 ו-6)
- שמיים מפיזור אור, עננים אמיתיים, חשיפה לפי שעה, אור שמיים עם כיוון, ואורות העיר בהשתקפויות בלי קפיצה.
- ים: אדוות, גלים שנשברים, קצף, עומק ושקיפות ליד החוף, וחול רטוב שמשתנה עם הגלים.
- שדרות (רוטשילד, בן גוריון, ח"ן, בן ציון): שתי שורות פיקוסים, שביל מרוצף וספסלים.
- מבנים על החול שגובהם לא ידוע: קומה אחת.

## חלקים 2 עד 7: מה נעשה ולמה
| חלק | מה נעשה | למה כך |
|---|---|---|
| 2 צללים | נשארו שתי מפות הצל של המשחק: קרובה (150 מ', 2048, ו-4096 כשבוחרים "גבוה") ורחוקה (1.3 ק"מ, מתעדכנת לאט) | CSM של r128 מצייר את הסצנה מחדש בכל פריים לכל מדרגה (3 עד 4 פעמים). המפה הרחוקה כאן מצוירת רק כשהשמש זזה, ונותנת אותו טווח בפחות ציורים |
| 3 חומרים | אספלט בהיר יותר (כמו אספלט ישן), אבני שפה של מטר עם מישקים, שברים וסימני צמיגים, אבן משתלבת פחות לבנה, גגות בגוונים אמיתיים | ההבדלים מהתמונות ברשימה שלמעלה |
| 4 אווירה | שלוליות קטנות לפי רעש, וכביש רטוב שמשקף את מה שבתמונה (קרן לפי העומק, `GFX.SSR`); בטלפון נשארת ההשתקפות הפשוטה | בלי ציור נוסף של הסצנה. על רכבים אין השתקפות, כמו שהמשתמש ביקש |
| 4 לילה | פחות אור אחיד בכל מקום, כתמים ברורים מתחת לפנסים, גוון פחות כתום | "יש יותר מדי אור בכל מקום" |
| 5 עיבוד תמונה | נשארה השרשרת של המשחק: AO, bloom, קרני שמש, חשיפה מסתגלת, תיקון צבע, vignette והחלקת קצוות פי 4 | EffectComposer של r128 לא תומך בהחלקת הקצוות הזאת בלי שינוי, והיה מוסיף SMAA שמטשטש. לשרשרת הקיימת כבר יש כל השלבים שביקשו |
| 6 פרטים | המרינה: שובר גלים ורציף לפי OpenStreetMap (`make_marina.py`), סלעים, רציפים צפים וסירות משלושה סוגים; דודי שמש, חדרי מדרגות, מזגנים ותרנים על כל הגגות גם מרחוק (2 ציורים); עצים בחצרות בין הבתים | הנתונים לא כוללים אותם, ומלמעלה העיר הייתה ריקה |
| 7 איכות | בתפריט: אוטומטי, נמוך, בינוני, גבוה. הבחירה נשמרת במכשיר | |

## גלריה: לפני, אחרי ומציאות
התמונות האמיתיות מקושרות ל-Wikimedia Commons ולא נשמרות בפרויקט. שם הצלם כתוב ליד כל אחת, והרישיון בדף הקובץ. לא נמצאה תמונה פתוחה לכל שעה ומזג אוויר, ולא תמיד מאותה זווית; "—" מסמן שאין.

### חוף פרישמן
| | לפני | אחרי | מציאות |
|---|---|---|---|
| יום | ![לפני](city/graphics/shots/before/beach_day.jpg) | ![אחרי](city/graphics/shots/after/beach_day.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/Tel_Aviv_Promenade_panoramics.jpg?width=480)](https://commons.wikimedia.org/wiki/File:Tel_Aviv_Promenade_panoramics.jpg)  |
| שקיעה | ![לפני](city/graphics/shots/before/beach_sunset.jpg) | ![אחרי](city/graphics/shots/after/beach_sunset.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/%D7%9E%D7%91%D7%98_%D7%90%D7%9C_%D7%97%D7%95%D7%A3_%D7%94%D7%99%D7%9D_%D7%9E%D7%97%D7%95%D7%A3_%D7%91%D7%95%D7%92%D7%A8%D7%A9%D7%95%D7%91_%D7%A6%D7%99%D7%9C%D7%9D-_%D7%93%D7%A8%D7%95%D7%A8_%D7%90%D7%9C%D7%95%D7%9F.jpg?width=480)](https://commons.wikimedia.org/wiki/File:%D7%9E%D7%91%D7%98_%D7%90%D7%9C_%D7%97%D7%95%D7%A3_%D7%94%D7%99%D7%9D_%D7%9E%D7%97%D7%95%D7%A3_%D7%91%D7%95%D7%92%D7%A8%D7%A9%D7%95%D7%91_%D7%A6%D7%99%D7%9C%D7%9D-_%D7%93%D7%A8%D7%95%D7%A8_%D7%90%D7%9C%D7%95%D7%9F.jpg) היידן |
| לילה | ![לפני](city/graphics/shots/before/beach_night.jpg) | ![אחרי](city/graphics/shots/after/beach_night.jpg) | — |
| גשם | ![לפני](city/graphics/shots/before/beach_rain.jpg) | ![אחרי](city/graphics/shots/after/beach_rain.jpg) | — |

### שדרות רוטשילד
| | לפני | אחרי | מציאות |
|---|---|---|---|
| יום | ![לפני](city/graphics/shots/before/boulevard_day.jpg) | ![אחרי](city/graphics/shots/after/boulevard_day.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/Entamu_del_bulevar_Rothschild.jpg?width=480)](https://commons.wikimedia.org/wiki/File:Entamu_del_bulevar_Rothschild.jpg) Esguil |
| שקיעה | ![לפני](city/graphics/shots/before/boulevard_sunset.jpg) | ![אחרי](city/graphics/shots/after/boulevard_sunset.jpg) | — |
| לילה | ![לפני](city/graphics/shots/before/boulevard_night.jpg) | ![אחרי](city/graphics/shots/after/boulevard_night.jpg) | — |
| גשם | ![לפני](city/graphics/shots/before/boulevard_rain.jpg) | ![אחרי](city/graphics/shots/after/boulevard_rain.jpg) | — |

### צומת עזריאלי
| | לפני | אחרי | מציאות |
|---|---|---|---|
| יום | ![לפני](city/graphics/shots/before/junction_day.jpg) | ![אחרי](city/graphics/shots/after/junction_day.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/Azrieli_Towers_july_2019.jpg?width=480)](https://commons.wikimedia.org/wiki/File:Azrieli_Towers_july_2019.jpg) (אלכסיי בוגוסלבסקי) Alexey Bogoslavsky |
| שקיעה | ![לפני](city/graphics/shots/before/junction_sunset.jpg) | ![אחרי](city/graphics/shots/after/junction_sunset.jpg) | — |
| לילה | ![לפני](city/graphics/shots/before/junction_night.jpg) | ![אחרי](city/graphics/shots/after/junction_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/Azriely_Towers_in_the_night.jpg?width=480)](https://commons.wikimedia.org/wiki/File:Azriely_Towers_in_the_night.jpg) פארוק |
| גשם | ![לפני](city/graphics/shots/before/junction_rain.jpg) | ![אחרי](city/graphics/shots/after/junction_rain.jpg) | — |

### רחוב ביאליק
| | לפני | אחרי | מציאות |
|---|---|---|---|
| יום | ![לפני](city/graphics/shots/before/bauhaus_day.jpg) | ![אחרי](city/graphics/shots/after/bauhaus_day.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/18_Bialik_St_-_round_balconies_from_left.jpg?width=480)](https://commons.wikimedia.org/wiki/File:18_Bialik_St_-_round_balconies_from_left.jpg) Marsupium |
| שקיעה | ![לפני](city/graphics/shots/before/bauhaus_sunset.jpg) | ![אחרי](city/graphics/shots/after/bauhaus_sunset.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/HaYarkon_96.jpg?width=480)](https://commons.wikimedia.org/wiki/File:HaYarkon_96.jpg)  |
| לילה | ![לפני](city/graphics/shots/before/bauhaus_night.jpg) | ![אחרי](city/graphics/shots/after/bauhaus_night.jpg) | — |
| גשם | ![לפני](city/graphics/shots/before/bauhaus_rain.jpg) | ![אחרי](city/graphics/shots/after/bauhaus_rain.jpg) | — |

### גשר השלום
| | לפני | אחרי | מציאות |
|---|---|---|---|
| יום | ![לפני](city/graphics/shots/before/bridge_day.jpg) | ![אחרי](city/graphics/shots/after/bridge_day.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/Azrieli_Towers_Sept.2007.JPG?width=480)](https://commons.wikimedia.org/wiki/File:Azrieli_Towers_Sept.2007.JPG) Trigonella at English Wikipedia |
| שקיעה | ![לפני](city/graphics/shots/before/bridge_sunset.jpg) | ![אחרי](city/graphics/shots/after/bridge_sunset.jpg) | — |
| לילה | ![לפני](city/graphics/shots/before/bridge_night.jpg) | ![אחרי](city/graphics/shots/after/bridge_night.jpg) | — |
| גשם | ![לפני](city/graphics/shots/before/bridge_rain.jpg) | ![אחרי](city/graphics/shots/after/bridge_rain.jpg) | — |

### נתיבי איילון
| | לפני | אחרי | מציאות |
|---|---|---|---|
| יום | ![לפני](city/graphics/shots/before/highway_day.jpg) | ![אחרי](city/graphics/shots/after/highway_day.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/%D7%A0%D7%AA%D7%99%D7%91%D7%99_%D7%90%D7%99%D7%99%D7%9C%D7%95%D7%9F%2C_2018.jpg?width=480)](https://commons.wikimedia.org/wiki/File:%D7%A0%D7%AA%D7%99%D7%91%D7%99_%D7%90%D7%99%D7%99%D7%9C%D7%95%D7%9F%2C_2018.jpg) Adir Benyamini |
| שקיעה | ![לפני](city/graphics/shots/before/highway_sunset.jpg) | ![אחרי](city/graphics/shots/after/highway_sunset.jpg) | — |
| לילה | ![לפני](city/graphics/shots/before/highway_night.jpg) | ![אחרי](city/graphics/shots/after/highway_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/AyalonFreewayNight.jpg?width=480)](https://commons.wikimedia.org/wiki/File:AyalonFreewayNight.jpg) Urilei |
| גשם | ![לפני](city/graphics/shots/before/highway_rain.jpg) | ![אחרי](city/graphics/shots/after/highway_rain.jpg) | — |

### המרינה
| | לפני | אחרי | מציאות |
|---|---|---|---|
| יום | ![לפני](city/graphics/shots/before/marina_day.jpg) | ![אחרי](city/graphics/shots/after/marina_day.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/Tel_Aviv-Yafo_Marina.jpg?width=480)](https://commons.wikimedia.org/wiki/File:Tel_Aviv-Yafo_Marina.jpg) Amos Meron |
| שקיעה | ![לפני](city/graphics/shots/before/marina_sunset.jpg) | ![אחרי](city/graphics/shots/after/marina_sunset.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/Tel_Aviv_marina.JPG?width=480)](https://commons.wikimedia.org/wiki/File:Tel_Aviv_marina.JPG) Remi Jouan |
| לילה | ![לפני](city/graphics/shots/before/marina_night.jpg) | ![אחרי](city/graphics/shots/after/marina_night.jpg) | — |
| גשם | ![לפני](city/graphics/shots/before/marina_rain.jpg) | ![אחרי](city/graphics/shots/after/marina_rain.jpg) | — |

### מבט מלמעלה
| | לפני | אחרי | מציאות |
|---|---|---|---|
| יום | ![לפני](city/graphics/shots/before/overview_day.jpg) | ![אחרי](city/graphics/shots/after/overview_day.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/Above_Tel-Aviv_%28119529360%29.jpg?width=480)](https://commons.wikimedia.org/wiki/File:Above_Tel-Aviv_%28119529360%29.jpg) Niv Singer from Tel-Aviv, Israel |
| שקיעה | ![לפני](city/graphics/shots/before/overview_sunset.jpg) | ![אחרי](city/graphics/shots/after/overview_sunset.jpg) | — |
| לילה | ![לפני](city/graphics/shots/before/overview_night.jpg) | ![אחרי](city/graphics/shots/after/overview_night.jpg) | — |
| גשם | ![לפני](city/graphics/shots/before/overview_rain.jpg) | ![אחרי](city/graphics/shots/after/overview_rain.jpg) | — |

## מספרים: לפני ואחרי
כל המעברים של פריים אחד (תמונה, צללים, עומק), אחרי שהסצנה נטענה. fps לא נמדד, כי כאן אין כרטיס מסך.

| נקודה | ציורים לפני | אחרי | משולשים לפני | אחרי | JS לפני (ms) | אחרי |
|---|---|---|---|---|---|---|
| חוף פרישמן, יום | 255 | 275 | 2.9M | 3.7M | 2.7 | 2.2 |
| חוף פרישמן, שקיעה | 260 | 280 | 2.9M | 3.7M | 2.2 | 2 |
| חוף פרישמן, לילה | 267 | 287 | 2.9M | 3.7M | 1.9 | 2.2 |
| חוף פרישמן, גשם | 257 | 276 | 2.9M | 3.7M | 2.3 | 2.7 |
| שדרות רוטשילד, יום | 862 | 874 | 17.2M | 21.2M | 2.7 | 4 |
| שדרות רוטשילד, שקיעה | 850 | 876 | 17.1M | 21.7M | 2.8 | 4.4 |
| שדרות רוטשילד, לילה | 855 | 905 | 17.1M | 21.7M | 2.9 | 4.2 |
| שדרות רוטשילד, גשם | 872 | 894 | 17.2M | 21.8M | 3 | 3.8 |
| צומת עזריאלי, יום | 597 | 703 | 8.1M | 11.1M | 4 | 3.7 |
| צומת עזריאלי, שקיעה | 632 | 752 | 8.2M | 10.5M | 3.7 | 4.3 |
| צומת עזריאלי, לילה | 629 | 732 | 8.5M | 10.4M | 3.9 | 4.9 |
| צומת עזריאלי, גשם | 621 | 750 | 8.2M | 10.5M | 3.4 | 4.4 |
| רחוב ביאליק, יום | 550 | 572 | 12.7M | 16.9M | 2.7 | 4.9 |
| רחוב ביאליק, שקיעה | 552 | 574 | 12.7M | 16.8M | 2.9 | 3.4 |
| רחוב ביאליק, לילה | 562 | 584 | 12.7M | 16.9M | 2.7 | 3.6 |
| רחוב ביאליק, גשם | 553 | 575 | 12.7M | 16.9M | 3.2 | 3.5 |
| גשר השלום, יום | 543 | 550 | 7.4M | 8.3M | 5.4 | 4.7 |
| גשר השלום, שקיעה | 541 | 579 | 6.9M | 8.4M | 4.7 | 4.3 |
| גשר השלום, לילה | 534 | 583 | 5.8M | 8.0M | 3.9 | 4.3 |
| גשר השלום, גשם | 528 | 559 | 6.2M | 8.9M | 3.7 | 4.3 |
| נתיבי איילון, יום | 592 | 693 | 8.1M | 9.5M | 4.1 | 5.5 |
| נתיבי איילון, שקיעה | 634 | 724 | 8.8M | 9.6M | 3.9 | 4.4 |
| נתיבי איילון, לילה | 636 | 672 | 8.5M | 9.8M | 4.1 | 4.3 |
| נתיבי איילון, גשם | 638 | 671 | 8.5M | 10.2M | 4 | 4.5 |
| המרינה, יום | 230 | 245 | 2.1M | 2.8M | 1.5 | 1.7 |
| המרינה, שקיעה | 236 | 254 | 2.1M | 2.8M | 1.7 | 2.2 |
| המרינה, לילה | 242 | 260 | 2.1M | 2.8M | 2 | 2 |
| המרינה, גשם | 232 | 248 | 2.1M | 2.8M | 1.7 | 3 |
| מבט מלמעלה, יום | 446 | 470 | 11.7M | 16.6M | 3.1 | 3.2 |
| מבט מלמעלה, שקיעה | 506 | 530 | 11.9M | 16.7M | 3.1 | 2.9 |
| מבט מלמעלה, לילה | 479 | 503 | 11.8M | 16.7M | 2.3 | 3.6 |
| מבט מלמעלה, גשם | 449 | 473 | 11.8M | 16.6M | 2.1 | 5 |

### לפי רמת איכות (ביום)
| רמה ונקודה | ציורים לפני | אחרי | משולשים לפני | אחרי | JS לפני (ms) | אחרי |
|---|---|---|---|---|---|---|
| גבוה: צומת עזריאלי | 597 | 703 | 8.1M | 11.1M | 4 | 3.7 |
| גבוה: מבט מלמעלה | 446 | 470 | 11.7M | 16.6M | 3.1 | 3.2 |
| בינוני: צומת עזריאלי | 558 | 551 | 7.4M | 8.0M | 3 | 3.2 |
| בינוני: מבט מלמעלה | 416 | 433 | 11.2M | 15.3M | 2.2 | 2.2 |
| נמוך: צומת עזריאלי | 467 | 516 | 5.8M | 7.0M | 2.6 | 2.9 |
| נמוך: מבט מלמעלה | 366 | 392 | 7.0M | 10.8M | 1.6 | 2 |
| טלפון: צומת עזריאלי | 413 | 424 | 2.9M | 3.2M | 1.3 | 1.6 |
| טלפון: מבט מלמעלה | 314 | 342 | 4.1M | 5.7M | 0.9 | 1 |

## רשימת ה-commits
- `6222d88` graphics: how to go back to the graphics before this task
- `e400fe7` graphics: real sky and clouds, sea with waves and foam, sand, light by the hour, ficus boulevards
- `7790ac6` graphics: the marina's boats, breakwater and quay, wet streets that mirror the city, lamp pools, roofs with solar heaters, kerbs, lighter asphalt, a quality menu
- `42a91e4` graphics: trees in the yards, the log of parts 2 to 7
- `a657291` graphics: the performance check waits until everything is in
- `c713e72` graphics: softer sun shafts at sunset, a phone's daylight not burnt out
- `5dfc8dd` graphics: the sea and the horizon in the rain
- `ebd19cd` graphics: lamps along the boulevards, runs under the sills, car lamps, steadier pictures

## ניסיון חזרה
`git revert` לכל ה-commits שמתחילים ב-`graphics:`, מהחדש לישן, נוסה בעותק נפרד: בלי התנגשויות, וחוזר לקוד שלפני המשימה (פרט ל-commit האריזה `1f6dc57`, שאינו גרפיקה).
