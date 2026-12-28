# BEACH_LOG: חוף תל אביב והטיילת

חזרה למצב הקודם: הסעיף "חזרה לחוף הקודם" ב-`CLAUDE.md` (ה-commit `739b7b5`).

## איך זה בנוי
| קובץ | תפקיד |
|---|---|
| `tools/tlv/beach_src.json.gz` | הנתונים כפי שהורדו: OpenStreetMap והמפה הפתוחה של העירייה, אזור החוף בלבד |
| `tools/tlv/beach_read.py` | מה שנקרא מתצלום האוויר ואינו באף מפה: קו הריצוף, פרגולות, סככות, מיטות שיזוף, מסעדות |
| `tools/tlv/beach.py` | הופך את שניהם ל-`city/assets/tlv/beach.json.txt` ולמשבצות בניינים מצפון ומדרום למפה (`t_*b`) |
| `city/beach/beach.js` | מצייר: קרקע, מדרגות, גבעות, סלעים, והדגמים החוזרים |
| `city/beach/points.json` | 14 נקודות הצילום. `PTS=city/beach/points.json node tools/test/gfx_shots.js tools/test OUT` |

## המרת הקואורדינטות
אותה המרה של כל המפה (`tools/tlv/origin.json`, האפס בכיכר דיזנגוף): `x = (lon − 34.7741) · 111320 · cos(32.0778°)`, `z = (32.0778 − lat) · 110574`. ציר x מזרחה, z דרומה, מטר אחד = יחידה אחת.

## מקורות
| מה | מאיפה | רישיון |
|---|---|---|
| קו החוף, שוברי הגלים, שבילים, חניות, בריכות, בניינים | OpenStreetMap, דרך Overture Maps 2026-12-16 (Overpass ניתק חיבורים) | ODbL |
| עמודי תאורה, עצים לפי מין, מגרשי כדורעף, מתקני כושר, ברזיות, תחנות אופניים, שירותים | המפה הפתוחה של עיריית תל אביב-יפו (`gisn.tel-aviv.gov.il`, IView2) | נתונים פתוחים |
| מיקומי פרגולות, סככות משושות, מפרשי צל, סוכות מציל, מסעדות, שדות כיסאות, קו הריצוף | נקרא ידנית מתצלום האוויר 2026 של העירייה. התצלום עצמו לא במשחק | לעיון בלבד |
| תמונות השוואה | Wikimedia Commons (הרשימה בכל קטע). לא במשחק | לפי כל תמונה |
| דגמים, ריצוף, סלעים | נבנו בקוד ב-`beach.js` | שלנו |

## החלטות
- **קו המים** הוא x אחד לכל z (כל 5 מ'), כמו במשחק. שוברי הגלים הם מצולעים נפרדים.
- **הגובה:** הטיילת היא הקרקע של העיר (0). החול היבש 1.55 מ' מתחתיה והים 2.6 מ' מתחתיה, כדי שיהיו מדרגות ישיבה אמיתיות.
- **גן העצמאות** הורם עד 11 מ' והעיר העתיקה ביפו עד 21 מ'. הגבהים הם הערכה: העיר במשחק שטוחה, והגבעה יורדת לאפס ליד כבישים ובניינים.
- **שביל האופניים** אפור-כהה. אדום לא, לפי בקשה קודמת.
- **כבישים** לא הוזזו ולא צוירו ביד.
- **עונות ושעות:** בלילה השמשיות מקופלות, המיטות מוערמות ותריסי סוכות המציל סגורים.
- **fps** לא נרשם: בסביבת הבנייה אין כרטיס מסך. נמדדים ציורים, משולשים וזמן JS.

## מה רואים בתמונות, ומה נבנה
### 1. צ'רלס קלור ויפו ברקע
- **בתמונות:** מדשאות גדולות עם שבילים בהירים מתפתלים, קבוצות דקלים ואשלים, פסיפס גלים בשחור-לבן לאורך הים, סלעי כורכר חומים-זהובים, חניון ארוך מלא ברכבים, בריכות עגולות, מגדלי מלונות ממזרח, גבעת יפו באופק.
- **נבנה:** כל אלה. הדשא, השבילים, הבריכות והמגרשים מ-OpenStreetMap, העצים והפנסים מהמפה של העירייה. במשבצות החניון חונים רכבים. כביש קויפמן והרחובות עד יפו נבנו לפי הקווים של OpenStreetMap, ברוחב לפי סוג הרחוב. אין עליהם תנועה או סימונים. גבעת יפו, הבתים ומגדל השעון נראים ברקע.
- **נוסף בליטוש:** פרגולת הכבלים (מקומה הערכה), סככות מעל גני המשחקים, מדשאות וגינות ברחובות יפו לפי OpenStreetMap.
- **לא נבנה:** לוחות הזיכרון.

### 2. הדולפינריום ובננה ביץ'
- **בתמונות:** חוף פתוח וטיילת במקום הבניין שנהרס, סככות משושות מעץ, מסעדת חוף, מגרשי כדורעף, סוכת מציל על רגליים עם גג אדום.
- **נבנה:** כל אלה, במקומות שבתצלום האוויר. המבנה הישן לא נבנה, כי הוא כבר לא קיים.

### 3. ירושלים, אביב והמלונות
- **בתמונות:** לוחות אפורים גדולים ובתוכם עיגולים של אבן שבורה, פרגולות שטוחות כהות, ספסלי פסים שחורים, ושינגטוניות עם "חצאית" חומה, ארבע מדרגות ישיבה ארוכות אל החול, שביל אופניים כהה עם קו לבן מקווקו.
- **נבנה:** כל אלה.

### 4. בוגרשוב, פרישמן, גורדון והמרינה
- **בתמונות:** שדות של כיסאות ושמשיות, מפרש צל, בריכת גורדון עם שורות שמשיות לבנות, שני רציפים ארוכים ואחד שחוצה ביניהם, סירות משני הצדדים, שובר גלים בהיר ורחב.
- **נבנה:** כל אלה. הרציפים נקראו מתצלום האוויר, והסירות עומדות עם הירכתיים אליהם.

### 5. הילטון, גן העצמאות ומציצים
- **בתמונות:** מפרץ בין שני שוברי גלים, מצוק עם שיחים, מעקה נוטה של כבלים, שביל אופניים לרגלי המצוק, סככות בד צבעוניות של מתרחצים.
- **נבנה:** כל אלה. גובה המצוק הוא הערכה.
- **נוסף בליטוש:** פרחים סגולים בשיחי המצוק, שמשיות צבעוניות במציצים וצפונה, מגרשים כחולים ליד הילטון.
- **לא נבנה:** חדר הכושר הפתוח בצורתו המדויקת.

### 6. נמל תל אביב
- **בתמונות:** דק עץ אפור-חום רחב, מעקה עץ וכבלים, מחסנים עם חזיתות זכוכית מוארות, מחרוזות נורות, חניונים מלאים, ארובת רדינג בצפון, השתקפויות של אורות במים.
- **נבנה:** כל אלה. הפנסים על הדק הם שורה אחת כל 21 מ', כי אין להם רשימה פתוחה.
- **נוסף בליטוש:** הדק עולה ויורד באמת, עד חצי מטר, והולכים עליו. שבעת האנגרים בקווי המתאר ובגבהים שלהם, עם גגות פח, חזיתות זכוכית, תריסים וסוככים; צורת החזיתות היא הערכה מהתמונות.
- **לא נבנה:** הגשר על הירקון.

## המודלים (בלנדר)
כל מה שעומד על החוף נבנה בבלנדר, לא בקוד של המשחק: `blender/make_seafront.py` עם `blender/seafront/` (`kit.py` הצורות, `models.py` החפצים, `port.py` האנגרים, `front.py` מרפסות, פנסים וסירות), אל `city/assets/seafront.glb`.
- **מה נבנה שם:** שמשיות עץ ובד, מיטות שיזוף, סוכות מציל, מסעדות חוף, קיוסקים, מקלחות, ספסלים, פחים, מעקה, מתקני כושר, מגרשי כדורעף, גני משחקים, אופניים וקורקינטים, דקלי ושינגטוניה, אנגרי הנמל, מרפסות המלונות (חמישה סוגים), פנסי הטיילת, ויאכטות המרינה (שתי מפרשיות וסירת מנוע).
- **הדשא:** עלים אמיתיים בקוטר של כ-20 מ' סביב השחקן (8 מ' בטלפון), והלאה הטקסטורה. כתמי האדמה החשופה צומצמו.
- **עקבות בחול:** השחקן, שחקנים אחרים ואנשים קרובים משאירים טביעת סוליה בכל צעד. הטביעה נבנתה ונאפתה בבלנדר (`blender/make_footprints.py`): שקע רך עם שוליים בחול היבש, וסימני סוליה חדים בחול הרטוב. ביבש היא דוהה אחרי כ-5 דקות, ליד המים אחרי שניות. הקצב והמשך הם הערכה.
- **לכל דגם שתי רמות:** מפורטת מקרוב ופשוטה מרחוק. הצל שבתוך החריצים אפוי בצבע הנקודות.
- **הסלעים:** סריקות אמיתיות מ-Poly Haven (CC0), `namaqualand_boulder_03`, `04`, `05`, מדוללות.
- **נשארו בקוד:** הקרקע, המדרגות והקיר לאורך הטיילת, כי הם נבנים מקווי המפה. הם לובשים את אותם חומרים מצולמים.
- **הערכות:** סוג המרפסת של כל מלון ומספר הקומות נקבעו לפי נתוני הבניין, לא לפי צילום של כל בניין.

## החומרים המצולמים
רצועה אחת של שכבות (`city/beach/make_tex.py`, `city/assets/beach/mat_*.jpg`) מ-Poly Haven, הכול CC0: חול, ריצוף, בטון, עץ, סלע, מצוק, אספלט, טיח, בד, עלים וקליפת דקל (`palm_tree_bark`). השמות המלאים של כל שכבה רשומים ב-`make_tex.py`.

## אנשים
ביום אנשים שוכבים, יושבים ועומדים על החול ובמים הרדודים. בטיילת הולכים, רצים ורוכבים על אופניים וקורקינטים חשמליים: 64 הולכים ורצים במחשב ו-20 בטלפון, 60% מזה ביום ורבע בלילה מאוחר. בערב יושבים במסעדות החוף. המודלים של האנשים לא השתנו.

## רוכבים, שביל ובגדי ים
- **השביל:** קו אחד מהנמל ליפו (4.9 ק"מ), רוחב 2.6 מ', אפור-כהה עם קו מקווקו באמצע. המקור: שכבת שבילי האופניים בנתונים הפתוחים של עיריית תל אביב-יפו (שכבה 577), מוצמד ל-OpenStreetMap (ODbL) היכן שהמרחק ביניהם קטן מ-11 מ'. בונה אותו `tools/tlv/beach.py`.
- **הערכה:** במקומות שבהם הקו נפל על האספלט של המשחק או בתוך בית הוא הוזז עד 11 מ' לכיוון הים. כ-220 מ' עוברים על כביש (חציות וקטע משותף ליד הנמל) ושם לא מצויר שביל. ספסלים, פחים וציוד רחוב לא עומדים עליו.
- **הרוכבים:** הגוף מחושב בכל פריים מול הכלי עצמו (`city/beach/ride.js`): כפות הרגליים על הדוושות או על המשטח, הישבן על האוכף והידיים על הכידון, בכל גובה. באופניים מדוושים ומדי פעם מתגלגלים; בקורקינט עומדים ודוחפים ברגל. הכלים מבלנדר (`rideF`, `rideW`, `rideC`, `rideP`, `scotF`, `scotW`).
- **שוכבים:** חמש תנוחות (ברך כפופה, ידיים מאחורי הראש, על המרפקים, על הבטן, על הבטן עם רגליים באוויר). נושמים, מזיזים ברך וראש, ועוברים מתנוחה לתנוחה כל 17 עד 31 שניות. המגבות והאנשים שוכבים לפי שיפוע החול.
- **בגדי ים:** `blender/people/swim.py` גוזר אותם מהגוף של אותם אנשים: בגד ים שלם, ביקיני ומכנסי שחייה, חלק או פרחוני.

## לילה
החול כמעט חשוך, תריסי סוכות המציל סגורים, השמשיות מקופלות. אורות הטיילת והחלונות משתקפים בים ובחול הרטוב (`CITYL` ב-`city/graphics/gfx.js`): הקרן המוחזרת מהגל פוגעת בשורת הפנסים והבתים שעל החוף.

## תקלות שנמצאו ותוקנו
- שכבת המילוי שמאחורי המדרכות כיסתה את הטיילת וגלשה על החול בהילטון. היא נחתכת עכשיו לפי קו הטיילת, בלי לשנות את נתוני הכבישים (`fx` ב-`beach.json.txt`).
- פסים אופקיים במבט מגבוה: רעש של ההצללה הסביבתית. היא דורשת עכשיו הפרש גדול יותר ככל שהמשטח רחוק.
- 954 ציורים ליד הירקון: יותר מדי רכבים מפורטים בבת אחת. עכשיו עד 30 במחשב ו-14 בטלפון, והשאר מצוירים יחד. באותו מקום: 707.
- בניין צף בים ליד יפו: קופסאות של קו הרקיע הרחוק, מלפני שהיו משבצות חוף. כל קופסה שייכת עכשיו למשבצת החוף שלה ונעלמת כשהבתים שלה נטענים, ואין קופסאות בים או על החול.
- רכבים על הטיילת בהילטון: ב-OpenStreetMap היא רשומה כ"רחוב הולנדי", ובתצלום האוויר אין בה אף רכב. הרחוב נשאר במקומו, אבל רכבים לא נוסעים ולא חונים בו (`e.foot`).
- מחסני הנמל זהרו בלבן אחיד בלילה: עכשיו שתי קומות חלונות.

## בדיקות
בודק הכבישים במשחק 0 שגיאות; ירידה ברגל מהטיילת לחול ב-179 חתכים, כל 10 מ', בלי נפילה או חסימה; אופנוע ים תקין; הדף הבנוי בלי שגיאות; זיכרון בטלפון (הדמיה) בארבע נקודות בחוף כ-580MB, מתחת ל-680.

## גלריה: המשחק ליד המציאות
התמונות האמיתיות מ-Wikimedia Commons ונטענות משם. לחיצה פותחת את דף הקובץ, ובו הצלם והרישיון.

**s1_clore**

| יום | שקיעה | לילה | מציאות |
|---|---|---|---|
| ![day](city/beach/shots/s1_clore_day.jpg) | ![sunset](city/beach/shots/s1_clore_sunset.jpg) | ![night](city/beach/shots/s1_clore_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/99603_tel_aviv_-_dolphinarium_PikiWiki_Israel.jpg?width=480)](https://commons.wikimedia.org/wiki/File:99603_tel_aviv_-_dolphinarium_PikiWiki_Israel.jpg) |

**s1_jaffa**

| יום | שקיעה | לילה | מציאות |
|---|---|---|---|
| ![day](city/beach/shots/s1_jaffa_day.jpg) | ![sunset](city/beach/shots/s1_jaffa_sunset.jpg) | ![night](city/beach/shots/s1_jaffa_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/143482_jaffa_PikiWiki_Israel.jpg?width=480)](https://commons.wikimedia.org/wiki/File:143482_jaffa_PikiWiki_Israel.jpg) |

**s2_dolph**

| יום | שקיעה | לילה | מציאות |
|---|---|---|---|
| ![day](city/beach/shots/s2_dolph_day.jpg) | ![sunset](city/beach/shots/s2_dolph_sunset.jpg) | ![night](city/beach/shots/s2_dolph_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/Kites_in_Charles_Clore_Park.jpg?width=480)](https://commons.wikimedia.org/wiki/File:Kites_in_Charles_Clore_Park.jpg) |

**s2_banana**

| יום | שקיעה | לילה | מציאות |
|---|---|---|---|
| ![day](city/beach/shots/s2_banana_day.jpg) | ![sunset](city/beach/shots/s2_banana_sunset.jpg) | ![night](city/beach/shots/s2_banana_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/20260117_125326_January_2026_in_Tel_Aviv-Yafo.jpg?width=480)](https://commons.wikimedia.org/wiki/File:20260117_125326_January_2026_in_Tel_Aviv-Yafo.jpg) |

**s3_jerus**

| יום | שקיעה | לילה | מציאות |
|---|---|---|---|
| ![day](city/beach/shots/s3_jerus_day.jpg) | ![sunset](city/beach/shots/s3_jerus_sunset.jpg) | ![night](city/beach/shots/s3_jerus_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/20240922_112603_September_2024_in_Israel.jpg?width=480)](https://commons.wikimedia.org/wiki/File:20240922_112603_September_2024_in_Israel.jpg) |

**s3_prom**

| יום | שקיעה | לילה | מציאות |
|---|---|---|---|
| ![day](city/beach/shots/s3_prom_day.jpg) | ![sunset](city/beach/shots/s3_prom_sunset.jpg) | ![night](city/beach/shots/s3_prom_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/Shlomo_Lahat_Promenade%2C_Tel_Aviv_-_2018-11-02_-_IMG_1854.jpg?width=480)](https://commons.wikimedia.org/wiki/File:Shlomo_Lahat_Promenade%2C_Tel_Aviv_-_2018-11-02_-_IMG_1854.jpg) |

**s4_beach**

| יום | שקיעה | לילה | מציאות |
|---|---|---|---|
| ![day](city/beach/shots/s4_beach_day.jpg) | ![sunset](city/beach/shots/s4_beach_sunset.jpg) | ![night](city/beach/shots/s4_beach_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/20260422_115857_April_2026_in_Tel_Aviv.jpg?width=480)](https://commons.wikimedia.org/wiki/File:20260422_115857_April_2026_in_Tel_Aviv.jpg) [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/Night_Tel_Aviv_beach_%2814858172099%29.jpg?width=480)](https://commons.wikimedia.org/wiki/File:Night_Tel_Aviv_beach_%2814858172099%29.jpg) |

**s4_marina**

| יום | שקיעה | לילה | מציאות |
|---|---|---|---|
| ![day](city/beach/shots/s4_marina_day.jpg) | ![sunset](city/beach/shots/s4_marina_sunset.jpg) | ![night](city/beach/shots/s4_marina_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/Tel_Aviv_Marina_aerial_photo.jpg?width=480)](https://commons.wikimedia.org/wiki/File:Tel_Aviv_Marina_aerial_photo.jpg) |

**s4_masts**

| יום | שקיעה | לילה | מציאות |
|---|---|---|---|
| ![day](city/beach/shots/s4_masts_day.jpg) | ![sunset](city/beach/shots/s4_masts_sunset.jpg) | ![night](city/beach/shots/s4_masts_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/20161007_101308_October_2016_in_Tel_Aviv.jpg?width=480)](https://commons.wikimedia.org/wiki/File:20161007_101308_October_2016_in_Tel_Aviv.jpg) |

**s5_hilton**

| יום | שקיעה | לילה | מציאות |
|---|---|---|---|
| ![day](city/beach/shots/s5_hilton_day.jpg) | ![sunset](city/beach/shots/s5_hilton_sunset.jpg) | ![night](city/beach/shots/s5_hilton_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/Hilton_Beach_on_the_Tel_Aviv-Yafo_coastline%2C_2013.jpg?width=480)](https://commons.wikimedia.org/wiki/File:Hilton_Beach_on_the_Tel_Aviv-Yafo_coastline%2C_2013.jpg) [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/Night_in_Tel-Aviv.jpg?width=480)](https://commons.wikimedia.org/wiki/File:Night_in_Tel-Aviv.jpg) |

**s5_cliff**

| יום | שקיעה | לילה | מציאות |
|---|---|---|---|
| ![day](city/beach/shots/s5_cliff_day.jpg) | ![sunset](city/beach/shots/s5_cliff_sunset.jpg) | ![night](city/beach/shots/s5_cliff_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/Hilton_Beach_IMG_0817.JPG?width=480)](https://commons.wikimedia.org/wiki/File:Hilton_Beach_IMG_0817.JPG) |

**s6_deck**

| יום | שקיעה | לילה | מציאות |
|---|---|---|---|
| ![day](city/beach/shots/s6_deck_day.jpg) | ![sunset](city/beach/shots/s6_deck_sunset.jpg) | ![night](city/beach/shots/s6_deck_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/Boardwalk_Tel_Aviv.jpg?width=480)](https://commons.wikimedia.org/wiki/File:Boardwalk_Tel_Aviv.jpg) [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/147557_tel_aviv_-_jaffa_-_port_PikiWiki_Israel.jpg?width=480)](https://commons.wikimedia.org/wiki/File:147557_tel_aviv_-_jaffa_-_port_PikiWiki_Israel.jpg) |

**s6_port**

| יום | שקיעה | לילה | מציאות |
|---|---|---|---|
| ![day](city/beach/shots/s6_port_day.jpg) | ![sunset](city/beach/shots/s6_port_sunset.jpg) | ![night](city/beach/shots/s6_port_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/94744_tel_aviv_port_promenade_PikiWiki_Israel.jpg?width=480)](https://commons.wikimedia.org/wiki/File:94744_tel_aviv_port_promenade_PikiWiki_Israel.jpg) [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/Tel_aviv_port_at_night.jpg?width=480)](https://commons.wikimedia.org/wiki/File:Tel_aviv_port_at_night.jpg) |

## ביצועים
מחשב, איכות גבוהה. ציורים לתמונה ביום / בשקיעה / בלילה. "לפני" נמדד בנקודה הקרובה, רק היכן שנמדד. fps לא נמדד: אין כאן כרטיס מסך.

| נקודה | לפני | אחרי | משולשים (יום) | JS ביום, ms |
|---|---|---|---|---|
| s1_clore | 115 / – / 123 | 651 / 645 / 648 | 9.0M | 3.3 |
| s1_jaffa | – | 220 / 208 / 215 | 4.2M | 1.8 |
| s2_dolph | 380 / – / 399 | 767 / 770 / 781 | 12.7M | 3.6 |
| s2_banana | – | 739 / 730 / 721 | 12.7M | 4.3 |
| s3_jerus | 409 / – / 421 | 552 / 548 / 571 | 9.8M | 3 |
| s3_prom | – | 689 / 678 / 682 | 12.9M | 3.5 |
| s4_beach | – / – / 359 | 493 / 493 / 502 | 9.8M | 3.1 |
| s4_marina | 251 / – / – | 352 / 351 / 356 | 5.5M | 2.3 |
| s4_masts | – | 263 / 260 / 266 | 5.5M | 2.8 |
| s5_hilton | – | 320 / 313 / 317 | 4.4M | 2.5 |
| s5_cliff | – | 404 / 395 / 404 | 5.6M | 3 |
| s6_deck | – / – / 97 | 397 / 398 / 407 | 3.8M | 2 |
| s6_port | – | 186 / 179 / 184 | 2.9M | 1.8 |

`cg_perf.js` בעיר: עד 666 ציורים, 3.1 עד 5 ms JS, בלי שגיאות.

## כל התמונות שנבדקו
- [100205_tel_aviv_promenade_hotels_PikiWiki_Israel.jpg](https://commons.wikimedia.org/wiki/File:100205_tel_aviv_promenade_hotels_PikiWiki_Israel.jpg)
- [111364_twilight_activity_PikiWiki_Israel.jpg](https://commons.wikimedia.org/wiki/File:111364_twilight_activity_PikiWiki_Israel.jpg)
- [111721_gordon_pool_and_marina_PikiWiki_Israel.jpg](https://commons.wikimedia.org/wiki/File:111721_gordon_pool_and_marina_PikiWiki_Israel.jpg)
- [113416_charles_clore_garden,_tel_aviv-jaffa_PikiWiki_Israel.jpg](https://commons.wikimedia.org/wiki/File:113416_charles_clore_garden%2C_tel_aviv-jaffa_PikiWiki_Israel.jpg)
- [115047_tel_aviv_-_the_port_complex_PikiWiki_Israel.jpg](https://commons.wikimedia.org/wiki/File:115047_tel_aviv_-_the_port_complex_PikiWiki_Israel.jpg)
- [127298_the_dolphinarium_in_tel_aviv_PikiWiki_Israel.jpg](https://commons.wikimedia.org/wiki/File:127298_the_dolphinarium_in_tel_aviv_PikiWiki_Israel.jpg)
- [133937_tel_aviv_promenade_PikiWiki_Israel.jpg](https://commons.wikimedia.org/wiki/File:133937_tel_aviv_promenade_PikiWiki_Israel.jpg)
- [143482_jaffa_PikiWiki_Israel.jpg](https://commons.wikimedia.org/wiki/File:143482_jaffa_PikiWiki_Israel.jpg)
- [146476_tel_aviv_port_PikiWiki_Israel.jpg](https://commons.wikimedia.org/wiki/File:146476_tel_aviv_port_PikiWiki_Israel.jpg)
- [147557_tel_aviv_-_jaffa_-_port_PikiWiki_Israel.jpg](https://commons.wikimedia.org/wiki/File:147557_tel_aviv_-_jaffa_-_port_PikiWiki_Israel.jpg)
- [150614_tel_aviv_port_PikiWiki_Israel.jpg](https://commons.wikimedia.org/wiki/File:150614_tel_aviv_port_PikiWiki_Israel.jpg)
- [20161007_101308_October_2016_in_Tel_Aviv.jpg](https://commons.wikimedia.org/wiki/File:20161007_101308_October_2016_in_Tel_Aviv.jpg)
- [20200801_161929_Charles_Clore_Beach,_Tel_Aviv-Yafo_anagoria.jpg](https://commons.wikimedia.org/wiki/File:20200801_161929_Charles_Clore_Beach%2C_Tel_Aviv-Yafo_anagoria.jpg)
- [20240922_112603_September_2024_in_Israel.jpg](https://commons.wikimedia.org/wiki/File:20240922_112603_September_2024_in_Israel.jpg)
- [20240922_113037_September_2024_in_Israel.jpg](https://commons.wikimedia.org/wiki/File:20240922_113037_September_2024_in_Israel.jpg)
- [20260117_125326_January_2026_in_Tel_Aviv-Yafo.jpg](https://commons.wikimedia.org/wiki/File:20260117_125326_January_2026_in_Tel_Aviv-Yafo.jpg)
- [20260422_115857_April_2026_in_Tel_Aviv.jpg](https://commons.wikimedia.org/wiki/File:20260422_115857_April_2026_in_Tel_Aviv.jpg)
- [20260718_182308_July_2026_in_Tel_Aviv-Yafo.jpg](https://commons.wikimedia.org/wiki/File:20260718_182308_July_2026_in_Tel_Aviv-Yafo.jpg)
- [94744_tel_aviv_port_promenade_PikiWiki_Israel.jpg](https://commons.wikimedia.org/wiki/File:94744_tel_aviv_port_promenade_PikiWiki_Israel.jpg)
- [99603_tel_aviv_-_dolphinarium_PikiWiki_Israel.jpg](https://commons.wikimedia.org/wiki/File:99603_tel_aviv_-_dolphinarium_PikiWiki_Israel.jpg)
- [A_Friday_morning_05_(6654288691).jpg](https://commons.wikimedia.org/wiki/File:A_Friday_morning_05_%286654288691%29.jpg)
- [Beach_from_Jaffo_-_panoramio.jpg](https://commons.wikimedia.org/wiki/File:Beach_from_Jaffo_-_panoramio.jpg)
- [Boardwalk_Tel_Aviv.jpg](https://commons.wikimedia.org/wiki/File:Boardwalk_Tel_Aviv.jpg)
- [Charles_Clor_IMG_0838.JPG](https://commons.wikimedia.org/wiki/File:Charles_Clor_IMG_0838.JPG)
- [Charles_Clore_Park_in_Tel_Aviv_2022-10-27.jpg](https://commons.wikimedia.org/wiki/File:Charles_Clore_Park_in_Tel_Aviv_2022-10-27.jpg)
- [HaYarkon_street_and_Frishman_Beach_Panorama.jpg](https://commons.wikimedia.org/wiki/File:HaYarkon_street_and_Frishman_Beach_Panorama.jpg)
- [Hilton_Beach_IMG_0817.JPG](https://commons.wikimedia.org/wiki/File:Hilton_Beach_IMG_0817.JPG)
- [Hilton_Beach_IMG_3798.JPG](https://commons.wikimedia.org/wiki/File:Hilton_Beach_IMG_3798.JPG)
- [Hilton_Beach_on_the_Tel_Aviv-Yafo_coastline,_2013.jpg](https://commons.wikimedia.org/wiki/File:Hilton_Beach_on_the_Tel_Aviv-Yafo_coastline%2C_2013.jpg)
- [Kites_in_Charles_Clore_Park.jpg](https://commons.wikimedia.org/wiki/File:Kites_in_Charles_Clore_Park.jpg)
- [New_Gordon_pool.JPG](https://commons.wikimedia.org/wiki/File:New_Gordon_pool.JPG)
- [Night_Tel_Aviv_beach_(14858172099).jpg](https://commons.wikimedia.org/wiki/File:Night_Tel_Aviv_beach_%2814858172099%29.jpg)
- [Night_in_Tel-Aviv.jpg](https://commons.wikimedia.org/wiki/File:Night_in_Tel-Aviv.jpg)
- [Shlomo_Lahat_Promenade,_Tel_Aviv_-_2018-11-02_-_IMG_1852.jpg](https://commons.wikimedia.org/wiki/File:Shlomo_Lahat_Promenade%2C_Tel_Aviv_-_2018-11-02_-_IMG_1852.jpg)
- [Shlomo_Lahat_Promenade,_Tel_Aviv_-_2018-11-02_-_IMG_1854.jpg](https://commons.wikimedia.org/wiki/File:Shlomo_Lahat_Promenade%2C_Tel_Aviv_-_2018-11-02_-_IMG_1854.jpg)
- [Shlomo_Lahat_Promenade,_Tel_Aviv_-_2018-11-02_-_IMG_1857.jpg](https://commons.wikimedia.org/wiki/File:Shlomo_Lahat_Promenade%2C_Tel_Aviv_-_2018-11-02_-_IMG_1857.jpg)
- [Tel_Aviv_Marina_aerial_photo.jpg](https://commons.wikimedia.org/wiki/File:Tel_Aviv_Marina_aerial_photo.jpg)
- [Tel_Aviv_Port_Lowshot.jpg](https://commons.wikimedia.org/wiki/File:Tel_Aviv_Port_Lowshot.jpg)
- [Tel_aviv_port_at_night.jpg](https://commons.wikimedia.org/wiki/File:Tel_aviv_port_at_night.jpg)
