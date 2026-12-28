# CARMEL_LOG: שוק הכרמל

חזרה למצב הקודם: הסעיף "חזרה לשוק הקודם" ב-`CLAUDE.md` (ה-commit `645790d`). כל commit של העבודה מתחיל ב-`carmel:`.

## איך זה בנוי
| קובץ | תפקיד |
|---|---|
| `tools/tlv/carmel.py` | קורא את הבניינים, הרחובות ומרשמי העירייה ומחשב איפה כל דוכן, חזית, ברזנט, כבל וסמטה → `city/assets/tlv/carmel.json.txt` |
| `tools/tlv/carmel_reg.json` | כמה דוכנים רשומים בכל 25 מ' ואילו סוגי עסקים. סוגים וכמויות בלבד, בלי שמות |
| `blender/make_carmel.py`, `blender/carmel/` | כל המודלים, בבלנדר: דוכנים, גגונים, סחורה, תריסים, ארגזים, עגלות, קטנוע → `city/assets/carmel.glb`. ערמות הסחורה נאפות מאלפי פריטים לתמונת צבע ונורמל (`city/assets/carmel/goods_*.jpg`) |
| `city/carmel/make_tex.py` | 11 חומרים מצולמים → `city/assets/carmel/mat_*.jpg` |
| `city/carmel/carmel.js` | מקים את השוק במשחק: שעות, סחורה, אור, אנשים, משלוחים, סאונד |
| `city/carmel/points.json` | 18 נקודות צילום. `PTS=city/carmel/points.json node tools/test/gfx_shots.js tools/test OUT` |

## מקורות
| מה | מאיפה | רישיון |
|---|---|---|
| ציר הרחוב, סמטאות, צורות וגבהים של בניינים | OpenStreetMap, דרך Overture Maps (שרתי Overpass ניתקו כל חיבור) | ODbL, הקרדיט על המסך |
| מספר הדוכנים הרשומים לכל קטע, סוגי העסקים, פנסים, עצים, סככות | ה-GIS הפתוח של עיריית תל אביב-יפו (שכבות 925, 964 ואחרות) | מידע פתוח |
| חומרים: פח חלוד, פח ירוק, בד, עץ ישן, קיר מתקלף, אספלט, יוטה, מדרכה, אריחים | Poly Haven | CC0 |
| קרטון וניילון | חושבו ב-`make_tex.py`, כי שרת ההורדות של ambientCG חסום ברשת כאן | שלנו |
| מודלים וערמות סחורה | נבנו בבלנדר | שלנו |
| תמונות השוואה | Wikimedia Commons, הרשימה בסוף. לא נמצאות במשחק | לפי כל תמונה |

**לא נעשה בהן שימוש:** Mapillary (דורש התחברות), Google Maps, Waze ו-Apple Maps.

## החלטות
- **הציר הוא זה של OpenStreetMap.** המפה של המשחק שטוחה, ולכן השיפוע הקל של הרחוב לא נבנה. הכביש עצמו לא הוזז ולא צויר ביד.
- **כמות הדוכנים** לפי מרשם העירייה, ומוגבלת למה שנכנס פיזית לפני הקיר. בקטעים שבהם רשומים יותר דוכנים מהמקום בקיר, השאר עברו לצד או לקטע השכן.
- **מה כל דוכן מוכר** הוא הערכה לפי אופי הקטע: המרשם אומר רק "דוכן לממכר". בגדים ומזכרות ליד אלנבי, תבלינים ופיצוחים באמצע, ירקות, דגים ובשר בהמשך, כמו בתמונות.
- **צבעי הגגונים** נבחרו מהצבעים שבתמונות (אדום, בורדו, כחול, צהוב, ירוק, לבן, פסים) ולא הותאמו דוכן-דוכן.
- **שלטים** אומרים רק מה נמכר. אין שמות של עסקים אמיתיים ואין לוגו.
- **שעות:** ימים א'–ה' 8:00–20:00 בערך, שישי 7:00–15:00, שבת סגור. חלק מבתי האוכל פתוחים עד הלילה. כל דוכן נפתח ונסגר בזמן קצת אחר.
- **דוכן סגור** הוא ארגז פח נעול וצבוע, או מסגרת עם ברזנט, כמו בתמונות 34–35 ו-0–4.
- **בניינים:** צורה וגובה מהמפה. הטיח הישן, הכתמים והקילופים הם סגנון ולא צילום של הבניין המסוים.
- **סאונד:** המולה וקריאות מחושבות בקוד, רק בתוך השוק ובשעות הפתיחה.
- **בגרסת הטלפון** יש פחות סחורה, פחות אנשים וטקסטורות קטנות יותר.
- **נבנה מחדש לפי תמונות מתוך השוק** (14, 15, 16, 20, 47, 51, 64, 66): מעבר של כ-3.5 מ' בלבד, דוכנים רצופים בלי רווחים, שורת גגוני פח כהה, סוככים שכמעט נפגשים באמצע, סחורה בשיפוע תלול עד גובה החזה, ושקיות, בננות, שום ובגדים תלויים מעל הראש.
- **נורות וניאון דולקים גם ביום**, כמו בתמונות. אחרי הסגירה הם כבים.
- **הסמטאות:** אספלט שחוק מקיר לקיר, כבלים מעל, ורוב העצים הוסרו, לפי תמונה 57.
- **פתחים של חנויות וסמטאות** נשארים פנויים: דוכן שחסם דלת הוסר.
- **"קפה" במרשם** הוא במשחק חנות פלאפל וחומוס, כי אין עדיין פנים של בית קפה.

## מה לא נפתח ברשת כאן
שרתי Overpass, אתר OpenStreetMap עצמו ושרת ההורדות של ambientCG חסומים או מנתקים. נתוני OpenStreetMap הגיעו דרך Overture. חלק מהתמונות ב-Wikimedia Commons נחסמו בגלל עומס (429) ודולגו.

## מה נמכר
29 סוגי דוכנים: פירות ×27, ירקות ×24, עשבי תיבול ועלים ×20, פיצוחים ואגוזים ×19, בגדים ×17, הדרים ×17, תבלינים ×15, זיתים וחמוצים ×11, בננות ופירות טרופיים ×11, גרביים ×10, כלי בית ×9, תפוחי אדמה ובצל ×9, שמלות ×8, קצביה ×8, כובעים ×7, לחמים ופיתות ×7, תותים ודובדבנים ×7, תיקים ×6, חלווה ×6, מיץ טבעי ×5, מזכרות וקרמיקה ×5, מכנסיים ×5, נעליים ×5, פירות יבשים ×4, דגים טריים ×4, כרוב וכרובית ×4, עופות ×3, ממתקים, גבינות.

חזיתות בבניינים: תריס סגור ×187, קפה ומאכלים ×58, כלי בית ×27, קצביה ×17, מעדניה ×16, ממתקים ×15, תבלינים ×15, יין ובירה ×14, דגים טריים ×5, מזכרות וקרמיקה ×4, מכולת ×3, ירקות ×3, שמלות ×2, דליים ומטאטאים ×2, פירות ×2, אביזרים לטלפון ×2, מכנסיים, סבונים, צעצועים.

חנויות שנכנסים אליהן: בגדי השוק (בגדים), בגדים מהמפעל (בגדים), חולצות וגלביות (בגדים), פלאפל בשוק (פלאפל וחומוס), מאפיית השוק (מאפייה), מכולת השוק (מכולת), נעלי השוק (נעליים), חומוס וטחינה (פלאפל וחומוס), בגדי הכרם (בגדים), פלאפל בסמטה (פלאפל וחומוס), מיצים בשוק (מיצים), סנדלים ונעליים (נעליים), נעלי הסמטה (נעליים), מעדני הכרם (מכולת).


## הטבלה, קטע אחרי קטע
המרחק נמדד לאורך הרחוב מאלנבי. "קומות מעל" מחושב מהגובה במפה.

### 0–25 מ'

| | צד שמאל (נחלת בנימין) | צד ימין (כרם התימנים) |
|---|---|---|
| דוכנים | 0 (0 רשומים בעירייה) | 5 (0 רשומים בעירייה) |
| מה נמכר | אין | כובעים ×2, מיץ טבעי, מזכרות וקרמיקה, בגדים |
| גגונים | אין | סוכך זרועות חלק ×3, פח גלי, בלי סוכך, ברזנט מתוח |
| הבניין שמאחור | אין קיר צמוד (כיכר או סמטה) | 14 מ' (3 קומות מעל) |
| חזיתות בבניין | אין | תריס סגור ×5 |

תמונה: [12](https://commons.wikimedia.org/wiki/File:Metropoline_367_51_801%2C_King_George_Street%2C_Tel_Aviv-Yafo%2C_2019_%2801%29.jpg), [23](https://commons.wikimedia.org/wiki/File:Carmel_Market_Entrance_%282008%29_01.jpg), [6](https://commons.wikimedia.org/wiki/File:Carmel_Market%2C_2019_%2801%29.jpg) (הכניסה מכיכר מגן דוד: רואים את הכיכר והשלט).

| יום | ערב | לילה, סגור | מציאות |
|---|---|---|---|
| ![](city/carmel/shots/s016_day.jpg) | ![](city/carmel/shots/s016_eve.jpg) | ![](city/carmel/shots/s016_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/Metropoline_367_51_801%2C_King_George_Street%2C_Tel_Aviv-Yafo%2C_2019_%2801%29.jpg?width=480)](https://commons.wikimedia.org/wiki/File:Metropoline_367_51_801%2C_King_George_Street%2C_Tel_Aviv-Yafo%2C_2019_%2801%29.jpg) |

### 25–50 מ'

| | צד שמאל (נחלת בנימין) | צד ימין (כרם התימנים) |
|---|---|---|
| דוכנים | 7 (0 רשומים בעירייה) | 6 (6 רשומים בעירייה) |
| מה נמכר | בגדים ×2, מזכרות וקרמיקה ×2, מיץ טבעי, כובעים, פיצוחים ואגוזים | כובעים ×3, בגדים, גרביים, פיצוחים ואגוזים |
| גגונים | סוכך זרועות חלק ×5, ברזנט מתוח ×2 | סוכך זרועות מפוספס ×2, פח גלי, בלי סוכך ×2, סוכך זרועות חלק ×2 |
| הבניין שמאחור | 11 מ' (2 קומות מעל) | אין קיר צמוד (כיכר או סמטה) |
| חזיתות בבניין | תריס סגור ×5 | אין |

סמטאות: הלל הזקן.

תמונה: **לא ידוע**. אין תמונה שמיקומה מוכח. סוג הסחורה נקבע לפי הקטע הקרוב עם תמונה (0–25 מ') ולפי האופי של אותו חלק בשוק.

| יום | ערב | לילה, סגור | מציאות (מהשוק, מקום לא ידוע) |
|---|---|---|---|
| ![](city/carmel/shots/s040_day.jpg) | ![](city/carmel/shots/s040_eve.jpg) | ![](city/carmel/shots/s040_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/Carmel_Market%2C_2019_%2801%29.jpg?width=480)](https://commons.wikimedia.org/wiki/File:Carmel_Market%2C_2019_%2801%29.jpg) |

### 50–75 מ'

| | צד שמאל (נחלת בנימין) | צד ימין (כרם התימנים) |
|---|---|---|
| דוכנים | 10 (18 רשומים בעירייה) | 7 (8 רשומים בעירייה) |
| מה נמכר | גרביים ×3, פיצוחים ואגוזים ×2, ממתקים, בגדים, כובעים, תיקים, מזכרות וקרמיקה | בגדים ×2, גרביים ×2, מיץ טבעי, מזכרות וקרמיקה, תיקים |
| גגונים | פח גלי על מסגרת ×10 | פח גלי על מסגרת ×7 |
| הבניין שמאחור | 11 מ' (2 קומות מעל) | אין קיר צמוד (כיכר או סמטה) |
| חזיתות בבניין | תריס סגור ×8 | אין |

תמונה: **לא ידוע**. אין תמונה שמיקומה מוכח. סוג הסחורה נקבע לפי הקטע הקרוב עם תמונה (0–25 מ') ולפי האופי של אותו חלק בשוק.

| יום | ערב | לילה, סגור | מציאות (מהשוק, מקום לא ידוע) |
|---|---|---|---|
| ![](city/carmel/shots/s064_day.jpg) | ![](city/carmel/shots/s064_eve.jpg) | ![](city/carmel/shots/s064_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/Carmel_Market%2C_2019_%2801%29.jpg?width=480)](https://commons.wikimedia.org/wiki/File:Carmel_Market%2C_2019_%2801%29.jpg) |

### 75–100 מ'

| | צד שמאל (נחלת בנימין) | צד ימין (כרם התימנים) |
|---|---|---|
| דוכנים | 7 (7 רשומים בעירייה) | 9 (10 רשומים בעירייה) |
| מה נמכר | כלי בית ×3, פיצוחים ואגוזים, שמלות, מכנסיים, בגדים | בגדים ×3, נעליים ×2, שמלות, מכנסיים, תיקים, כלי בית |
| גגונים | פח גלי על מסגרת ×7 | פח גלי על מסגרת ×9 |
| הבניין שמאחור | 11 מ' (2 קומות מעל) | 4 מ' (0 קומות מעל) |
| חזיתות בבניין | מכנסיים | תריס סגור ×2, שמלות, קפה ומאכלים |

סמטאות: רבי עקיבא.

תמונה: **לא ידוע**. אין תמונה שמיקומה מוכח. סוג הסחורה נקבע לפי הקטע הקרוב עם תמונה (0–25 מ') ולפי האופי של אותו חלק בשוק.

| יום | ערב | לילה, סגור | מציאות (מהשוק, מקום לא ידוע) |
|---|---|---|---|
| ![](city/carmel/shots/s088_day.jpg) | ![](city/carmel/shots/s088_eve.jpg) | ![](city/carmel/shots/s088_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/20161007_113946_October_2016_in_Tel_Aviv.jpg?width=480)](https://commons.wikimedia.org/wiki/File:20161007_113946_October_2016_in_Tel_Aviv.jpg) |

### 100–125 מ'

| | צד שמאל (נחלת בנימין) | צד ימין (כרם התימנים) |
|---|---|---|
| דוכנים | 8 (11 רשומים בעירייה) | 8 (12 רשומים בעירייה) |
| מה נמכר | שמלות ×3, נעליים, מיץ טבעי, תיקים, מכנסיים, בגדים | פיצוחים ואגוזים ×3, בגדים ×2, גרביים, שמלות, מכנסיים |
| גגונים | פח גלי על מסגרת ×5, סוכך זרועות חלק ×2, פח גלי, בלי סוכך | פח גלי על מסגרת ×6, ברזנט מתוח, סוכך זרועות חלק |
| הבניין שמאחור | 13 מ' (3 קומות מעל), 14 מ' (3 קומות מעל) | 4 מ' (0 קומות מעל), 13 מ' (3 קומות מעל), 10 מ' (2 קומות מעל) |
| חזיתות בבניין | כלי בית ×2, ממתקים, שמלות, תריס סגור | קפה ומאכלים ×2, כלי בית ×2, דליים ומטאטאים |

תמונה: **לא ידוע**. אין תמונה שמיקומה מוכח. סוג הסחורה נקבע לפי הקטע הקרוב עם תמונה (175–205 מ') ולפי האופי של אותו חלק בשוק.

| יום | ערב | לילה, סגור | מציאות (מהשוק, מקום לא ידוע) |
|---|---|---|---|
| ![](city/carmel/shots/s112_day.jpg) | ![](city/carmel/shots/s112_eve.jpg) | ![](city/carmel/shots/s112_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/20161007_113946_October_2016_in_Tel_Aviv.jpg?width=480)](https://commons.wikimedia.org/wiki/File:20161007_113946_October_2016_in_Tel_Aviv.jpg) |

### 125–150 מ'

| | צד שמאל (נחלת בנימין) | צד ימין (כרם התימנים) |
|---|---|---|
| דוכנים | 6 (11 רשומים בעירייה) | 8 (5 רשומים בעירייה) |
| מה נמכר | פיצוחים ואגוזים, נעליים, גרביים, תיקים, מיץ טבעי, שמלות | גרביים ×2, בגדים ×2, תיקים, נעליים, שמלות, מכנסיים |
| גגונים | סוכך זרועות חלק ×4, ברזנט מתוח, סוכך זרועות מפוספס | סוכך זרועות חלק ×4, פח גלי, בלי סוכך ×2, סוכך זרועות מפוספס, ברזנט מתוח |
| הבניין שמאחור | 13 מ' (3 קומות מעל), 8 מ' (1 קומות מעל) | 10 מ' (2 קומות מעל), 14 מ' (3 קומות מעל) |
| חזיתות בבניין | ממתקים ×2, כלי בית, תריס סגור | אביזרים לטלפון ×2, כלי בית ×2, קפה ומאכלים, מזכרות וקרמיקה |

סמטאות: רבן גמליאל.

תמונה: **לא ידוע**. אין תמונה שמיקומה מוכח. סוג הסחורה נקבע לפי הקטע הקרוב עם תמונה (175–205 מ') ולפי האופי של אותו חלק בשוק.

| יום | ערב | לילה, סגור | מציאות (מהשוק, מקום לא ידוע) |
|---|---|---|---|
| ![](city/carmel/shots/s136_day.jpg) | ![](city/carmel/shots/s136_eve.jpg) | ![](city/carmel/shots/s136_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/20161007_113946_October_2016_in_Tel_Aviv.jpg?width=480)](https://commons.wikimedia.org/wiki/File:20161007_113946_October_2016_in_Tel_Aviv.jpg) |

### 150–175 מ'

| | צד שמאל (נחלת בנימין) | צד ימין (כרם התימנים) |
|---|---|---|
| דוכנים | 8 (0 רשומים בעירייה) | 8 (9 רשומים בעירייה) |
| מה נמכר | תבלינים ×2, כלי בית ×2, זיתים וחמוצים, פיצוחים ואגוזים, חלווה, ירקות | בגדים, פירות, תבלינים, פיצוחים ואגוזים, חלווה, זיתים וחמוצים, ירקות, כלי בית |
| גגונים | סוכך זרועות חלק ×5, ברזנט מתוח ×2, סוכך זרועות מפוספס | פח גלי, בלי סוכך ×3, סוכך זרועות חלק ×3, סוכך זרועות מפוספס ×2 |
| הבניין שמאחור | 7 מ' (1 קומות מעל) | 11 מ' (2 קומות מעל), 14 מ' (3 קומות מעל) |
| חזיתות בבניין | תריס סגור ×6 | תריס סגור ×2, כלי בית ×2, ממתקים, מזכרות וקרמיקה, דגים טריים |

תמונה: **לא ידוע**. אין תמונה שמיקומה מוכח. סוג הסחורה נקבע לפי הקטע הקרוב עם תמונה (175–205 מ') ולפי האופי של אותו חלק בשוק.

| יום | ערב | לילה, סגור | מציאות (מהשוק, מקום לא ידוע) |
|---|---|---|---|
| ![](city/carmel/shots/s160_day.jpg) | ![](city/carmel/shots/s160_eve.jpg) | ![](city/carmel/shots/s160_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/20161007_114045_October_2016_in_Tel_Aviv.jpg?width=480)](https://commons.wikimedia.org/wiki/File:20161007_114045_October_2016_in_Tel_Aviv.jpg) |

### 175–200 מ'

| | צד שמאל (נחלת בנימין) | צד ימין (כרם התימנים) |
|---|---|---|
| דוכנים | 8 (13 רשומים בעירייה) | 8 (4 רשומים בעירייה) |
| מה נמכר | זיתים וחמוצים ×2, פירות, תבלינים, פיצוחים ואגוזים, חלווה, גבינות, כלי בית | לחמים ופיתות ×2, זיתים וחמוצים ×2, תבלינים, פיצוחים ואגוזים, פירות יבשים, חלווה |
| גגונים | סוכך זרועות חלק ×4, סוכך זרועות מפוספס ×3, ברזנט מתוח | סוכך זרועות מפוספס ×4, סוכך זרועות חלק ×3, פח גלי, בלי סוכך |
| הבניין שמאחור | 14 מ' (3 קומות מעל) | 11 מ' (2 קומות מעל), 11 מ' (2 קומות מעל) |
| חזיתות בבניין | דגים טריים, כלי בית, ממתקים, קצביה, תריס סגור | קצביה, סבונים, תריס סגור, כלי בית |

סמטאות: רבי מאיר, השומר.

תמונה: [38](https://commons.wikimedia.org/wiki/File:PikiWiki_Israel_87403_the_carmel_market_in_tel_aviv.jpg), [39](https://commons.wikimedia.org/wiki/File:PikiWiki_Israel_87404_the_carmel_market_in_tel_aviv.jpg) (קואורדינטות בתמונה).

| יום | ערב | לילה, סגור | מציאות |
|---|---|---|---|
| ![](city/carmel/shots/s184_day.jpg) | ![](city/carmel/shots/s184_eve.jpg) | ![](city/carmel/shots/s184_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/PikiWiki_Israel_87403_the_carmel_market_in_tel_aviv.jpg?width=480)](https://commons.wikimedia.org/wiki/File:PikiWiki_Israel_87403_the_carmel_market_in_tel_aviv.jpg) |

### 200–225 מ'

| | צד שמאל (נחלת בנימין) | צד ימין (כרם התימנים) |
|---|---|---|
| דוכנים | 7 (9 רשומים בעירייה) | 9 (10 רשומים בעירייה) |
| מה נמכר | פירות יבשים ×2, פיצוחים ואגוזים ×2, כלי בית, תבלינים, ירקות | תבלינים ×2, פירות ×2, חלווה ×2, לחמים ופיתות, ירקות, פיצוחים ואגוזים |
| גגונים | סוכך זרועות חלק ×6, סוכך זרועות מפוספס | פח גלי, בלי סוכך ×5, סוכך זרועות מפוספס ×3, ברזנט מתוח |
| הבניין שמאחור | 14 מ' (3 קומות מעל), 14 מ' (3 קומות מעל) | 13 מ' (3 קומות מעל), 8 מ' (1 קומות מעל) |
| חזיתות בבניין | ממתקים ×3, תריס סגור ×2 | תריס סגור ×3, מכולת ×2, ממתקים, קפה ומאכלים |

סמטאות: מל"ן.

תמונה: [38](https://commons.wikimedia.org/wiki/File:PikiWiki_Israel_87403_the_carmel_market_in_tel_aviv.jpg), [39](https://commons.wikimedia.org/wiki/File:PikiWiki_Israel_87404_the_carmel_market_in_tel_aviv.jpg) (קואורדינטות בתמונה).

| יום | ערב | לילה, סגור | מציאות |
|---|---|---|---|
| ![](city/carmel/shots/s208_day.jpg) | ![](city/carmel/shots/s208_eve.jpg) | ![](city/carmel/shots/s208_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/PikiWiki_Israel_87403_the_carmel_market_in_tel_aviv.jpg?width=480)](https://commons.wikimedia.org/wiki/File:PikiWiki_Israel_87403_the_carmel_market_in_tel_aviv.jpg) |

### 225–250 מ'

| | צד שמאל (נחלת בנימין) | צד ימין (כרם התימנים) |
|---|---|---|
| דוכנים | 8 (0 רשומים בעירייה) | 9 (12 רשומים בעירייה) |
| מה נמכר | פירות ×2, עשבי תיבול ועלים ×2, הדרים, תבלינים, זיתים וחמוצים, ירקות | תבלינים ×2, עשבי תיבול ועלים ×2, הדרים ×2, פירות, ירקות, זיתים וחמוצים |
| גגונים | פח גלי, בלי סוכך ×3, סוכך זרועות מפוספס ×2, ברזנט מתוח ×2, סוכך זרועות חלק | פח גלי, בלי סוכך ×4, סוכך זרועות חלק ×3, סוכך זרועות מפוספס ×2 |
| הבניין שמאחור | 14 מ' (3 קומות מעל) | 13 מ' (3 קומות מעל), 7 מ' (1 קומות מעל) |
| חזיתות בבניין | תריס סגור ×4, דליים ומטאטאים | קפה ומאכלים ×2, תבלינים, תריס סגור, ממתקים, כלי בית |

סמטאות: ישכון.

תמונה: **לא ידוע**. אין תמונה שמיקומה מוכח. סוג הסחורה נקבע לפי הקטע הקרוב עם תמונה (175–205 מ') ולפי האופי של אותו חלק בשוק.

| יום | ערב | לילה, סגור | מציאות (מהשוק, מקום לא ידוע) |
|---|---|---|---|
| ![](city/carmel/shots/s232_day.jpg) | ![](city/carmel/shots/s232_eve.jpg) | ![](city/carmel/shots/s232_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/20161007_114543_October_2016_in_Tel_Aviv.jpg?width=480)](https://commons.wikimedia.org/wiki/File:20161007_114543_October_2016_in_Tel_Aviv.jpg) |

### 250–275 מ'

| | צד שמאל (נחלת בנימין) | צד ימין (כרם התימנים) |
|---|---|---|
| דוכנים | 8 (12 רשומים בעירייה) | 10 (7 רשומים בעירייה) |
| מה נמכר | תבלינים ×2, פירות יבשים, הדרים, עשבי תיבול ועלים, ירקות, פירות, לחמים ופיתות | עשבי תיבול ועלים ×3, פירות ×2, לחמים ופיתות, תותים ודובדבנים, ירקות, הדרים, תבלינים |
| גגונים | סוכך זרועות מפוספס ×4, סוכך זרועות חלק ×4 | סוכך זרועות חלק ×6, פח גלי, בלי סוכך ×4 |
| הבניין שמאחור | 10 מ' (2 קומות מעל), 14 מ' (3 קומות מעל) | 9 מ' (2 קומות מעל) |
| חזיתות בבניין | דגים טריים ×2, תריס סגור, קצביה | קפה ומאכלים ×3, כלי בית, מזכרות וקרמיקה, תריס סגור, ממתקים |

סמטאות: רמב"ם.

תמונה: **לא ידוע**. אין תמונה שמיקומה מוכח. סוג הסחורה נקבע לפי הקטע הקרוב עם תמונה (300–325 מ') ולפי האופי של אותו חלק בשוק.

| יום | ערב | לילה, סגור | מציאות (מהשוק, מקום לא ידוע) |
|---|---|---|---|
| ![](city/carmel/shots/s256_day.jpg) | ![](city/carmel/shots/s256_eve.jpg) | ![](city/carmel/shots/s256_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/20161007_114543_October_2016_in_Tel_Aviv.jpg?width=480)](https://commons.wikimedia.org/wiki/File:20161007_114543_October_2016_in_Tel_Aviv.jpg) |

### 275–300 מ'

| | צד שמאל (נחלת בנימין) | צד ימין (כרם התימנים) |
|---|---|---|
| דוכנים | 10 (0 רשומים בעירייה) | 9 (0 רשומים בעירייה) |
| מה נמכר | תותים ודובדבנים ×3, פיצוחים ואגוזים ×3, זיתים וחמוצים, עשבי תיבול ועלים, הדרים, פירות | לחמים ופיתות ×2, הדרים ×2, זיתים וחמוצים, ירקות, עשבי תיבול ועלים, פירות, תבלינים |
| גגונים | סוכך זרועות חלק ×5, סוכך זרועות מפוספס ×4, ברזנט מתוח | פח גלי, בלי סוכך ×5, סוכך זרועות חלק ×3, ברזנט מתוח |
| הבניין שמאחור | 10 מ' (2 קומות מעל), 14 מ' (3 קומות מעל) | 7 מ' (1 קומות מעל), 9 מ' (2 קומות מעל) |
| חזיתות בבניין | תריס סגור ×4, קצביה, מעדניה | תריס סגור ×3, קפה ומאכלים, ירקות, מכולת |

סמטאות: חיים חבשוש.

תמונה: **לא ידוע**. אין תמונה שמיקומה מוכח. סוג הסחורה נקבע לפי הקטע הקרוב עם תמונה (300–325 מ') ולפי האופי של אותו חלק בשוק.

| יום | ערב | לילה, סגור | מציאות (מהשוק, מקום לא ידוע) |
|---|---|---|---|
| ![](city/carmel/shots/s280_day.jpg) | ![](city/carmel/shots/s280_eve.jpg) | ![](city/carmel/shots/s280_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/20161007_114543_October_2016_in_Tel_Aviv.jpg?width=480)](https://commons.wikimedia.org/wiki/File:20161007_114543_October_2016_in_Tel_Aviv.jpg) |

### 300–325 מ'

| | צד שמאל (נחלת בנימין) | צד ימין (כרם התימנים) |
|---|---|---|
| דוכנים | 8 (0 רשומים בעירייה) | 9 (10 רשומים בעירייה) |
| מה נמכר | בננות ופירות טרופיים ×2, הדרים ×2, ירקות, עשבי תיבול ועלים, פירות, קצביה | דגים טריים ×2, תותים ודובדבנים, ירקות, הדרים, פירות, זיתים וחמוצים, תפוחי אדמה ובצל, עשבי תיבול ועלים |
| גגונים | פח גלי, בלי סוכך ×4, סוכך זרועות חלק ×2, סוכך זרועות מפוספס, ברזנט מתוח | פח גלי, בלי סוכך ×5, סוכך זרועות חלק ×3, ברזנט מתוח |
| הבניין שמאחור | 17 מ' (4 קומות מעל) | 7 מ' (1 קומות מעל), 7 מ' (1 קומות מעל), 7 מ' (1 קומות מעל) |
| חזיתות בבניין | תריס סגור ×4 | תריס סגור ×2, ירקות ×2, צעצועים, פירות, ממתקים |

סמטאות: שפ"ר.

תמונה: [46](https://commons.wikimedia.org/wiki/File:20171201_114551_December_2017_in_Tel_Aviv.jpg) (על השלט: 11).

| יום | ערב | לילה, סגור | מציאות |
|---|---|---|---|
| ![](city/carmel/shots/s304_day.jpg) | ![](city/carmel/shots/s304_eve.jpg) | ![](city/carmel/shots/s304_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/20171201_114551_December_2017_in_Tel_Aviv.jpg?width=480)](https://commons.wikimedia.org/wiki/File:20171201_114551_December_2017_in_Tel_Aviv.jpg) |

### 325–350 מ'

| | צד שמאל (נחלת בנימין) | צד ימין (כרם התימנים) |
|---|---|---|
| דוכנים | 10 (4 רשומים בעירייה) | 9 (20 רשומים בעירייה) |
| מה נמכר | הדרים ×3, קצביה ×2, ירקות ×2, תפוחי אדמה ובצל, עשבי תיבול ועלים, פירות | פירות ×2, הדרים ×2, תותים ודובדבנים, ירקות, בננות ופירות טרופיים, עשבי תיבול ועלים, תפוחי אדמה ובצל |
| גגונים | פח גלי, בלי סוכך ×7, סוכך זרועות חלק ×3 | סוכך זרועות מפוספס ×5, סוכך זרועות חלק ×2, פח גלי, בלי סוכך ×2 |
| הבניין שמאחור | 17 מ' (4 קומות מעל) | 7 מ' (1 קומות מעל), 6 מ' (1 קומות מעל) |
| חזיתות בבניין | תריס סגור ×8 | תבלינים, ממתקים, מזכרות וקרמיקה |

סמטאות: תרמ"ב.

תמונה: [50](https://commons.wikimedia.org/wiki/File:20171201_115531_December_2017_in_Tel_Aviv.jpg), [52](https://commons.wikimedia.org/wiki/File:20171201_120924_December_2017_in_Tel_Aviv.jpg) (על השלט: הכרמל 7).

| יום | ערב | לילה, סגור | מציאות |
|---|---|---|---|
| ![](city/carmel/shots/s328_day.jpg) | ![](city/carmel/shots/s328_eve.jpg) | ![](city/carmel/shots/s328_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/20171201_115531_December_2017_in_Tel_Aviv.jpg?width=480)](https://commons.wikimedia.org/wiki/File:20171201_115531_December_2017_in_Tel_Aviv.jpg) |

### 350–375 מ'

| | צד שמאל (נחלת בנימין) | צד ימין (כרם התימנים) |
|---|---|---|
| דוכנים | 10 (0 רשומים בעירייה) | 9 (0 רשומים בעירייה) |
| מה נמכר | ירקות ×3, עשבי תיבול ועלים ×3, דגים טריים ×2, בננות ופירות טרופיים, תפוחי אדמה ובצל | בננות ופירות טרופיים ×3, ירקות ×2, פירות ×2, תותים ודובדבנים, הדרים |
| גגונים | סוכך זרועות חלק ×7, סוכך זרועות מפוספס ×2, ברזנט מתוח | סוכך זרועות חלק ×7, פח גלי, בלי סוכך ×2 |
| הבניין שמאחור | 17 מ' (4 קומות מעל) | 7 מ' (1 קומות מעל), 7 מ' (1 קומות מעל) |
| חזיתות בבניין | תריס סגור ×3, כלי בית ×2, ממתקים, פירות, מעדניה | תריס סגור ×3, קצביה ×2, דגים טריים |

סמטאות: סמטת הכרמל.

תמונה: **לא ידוע**. אין תמונה שמיקומה מוכח. סוג הסחורה נקבע לפי הקטע הקרוב עם תמונה (325–350 מ') ולפי האופי של אותו חלק בשוק.

| יום | ערב | לילה, סגור | מציאות (מהשוק, מקום לא ידוע) |
|---|---|---|---|
| ![](city/carmel/shots/s352_day.jpg) | ![](city/carmel/shots/s352_eve.jpg) | ![](city/carmel/shots/s352_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/20171201_114918_December_2017_in_Tel_Aviv.jpg?width=480)](https://commons.wikimedia.org/wiki/File:20171201_114918_December_2017_in_Tel_Aviv.jpg) |

### 375–400 מ'

| | צד שמאל (נחלת בנימין) | צד ימין (כרם התימנים) |
|---|---|---|
| דוכנים | 7 (1 רשומים בעירייה) | 10 (0 רשומים בעירייה) |
| מה נמכר | פירות ×3, כרוב וכרובית, עופות, ירקות, בננות ופירות טרופיים | תפוחי אדמה ובצל ×3, קצביה, כרוב וכרובית, ירקות, פירות, בננות ופירות טרופיים, עופות, עשבי תיבול ועלים |
| גגונים | סוכך זרועות חלק ×5, סוכך זרועות מפוספס ×2 | סוכך זרועות מפוספס ×4, סוכך זרועות חלק ×4, פח גלי, בלי סוכך ×2 |
| הבניין שמאחור | 17 מ' (4 קומות מעל) | 7 מ' (1 קומות מעל) |
| חזיתות בבניין | תריס סגור | תריס סגור ×8 |

תמונה: [33](https://commons.wikimedia.org/wiki/File:128488_tel_aviv_carmel_market_PikiWiki_Israel.jpg) (קואורדינטות בתמונה).

| יום | ערב | לילה, סגור | מציאות |
|---|---|---|---|
| ![](city/carmel/shots/s376_day.jpg) | ![](city/carmel/shots/s376_eve.jpg) | ![](city/carmel/shots/s376_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/128488_tel_aviv_carmel_market_PikiWiki_Israel.jpg?width=480)](https://commons.wikimedia.org/wiki/File:128488_tel_aviv_carmel_market_PikiWiki_Israel.jpg) |

### 400–425 מ'

| | צד שמאל (נחלת בנימין) | צד ימין (כרם התימנים) |
|---|---|---|
| דוכנים | 5 (0 רשומים בעירייה) | 10 (0 רשומים בעירייה) |
| מה נמכר | בננות ופירות טרופיים, עשבי תיבול ועלים, תפוחי אדמה ובצל, כרוב וכרובית, פירות | ירקות ×3, פירות ×2, קצביה, עופות, תפוחי אדמה ובצל, עשבי תיבול ועלים, כרוב וכרובית |
| גגונים | פח גלי, בלי סוכך ×2, סוכך זרועות חלק ×2, סוכך זרועות מפוספס | סוכך זרועות חלק ×4, פח גלי, בלי סוכך ×4, ברזנט מתוח ×2 |
| הבניין שמאחור | אין קיר צמוד (כיכר או סמטה) | 7 מ' (1 קומות מעל) |
| חזיתות בבניין | אין | תריס סגור ×9 |

תמונה: [33](https://commons.wikimedia.org/wiki/File:128488_tel_aviv_carmel_market_PikiWiki_Israel.jpg) (קואורדינטות בתמונה); [37](https://commons.wikimedia.org/wiki/File:PikiWiki_Israel_87333_the_carmel_market_in_tel_aviv.jpg) (קואורדינטות בתמונה).

| יום | ערב | לילה, סגור | מציאות |
|---|---|---|---|
| ![](city/carmel/shots/s400_day.jpg) | ![](city/carmel/shots/s400_eve.jpg) | ![](city/carmel/shots/s400_night.jpg) | [![מציאות](https://commons.wikimedia.org/wiki/Special:FilePath/128488_tel_aviv_carmel_market_PikiWiki_Israel.jpg?width=480)](https://commons.wikimedia.org/wiki/File:128488_tel_aviv_carmel_market_PikiWiki_Israel.jpg) |

### 425–436 מ'

| | צד שמאל (נחלת בנימין) | צד ימין (כרם התימנים) |
|---|---|---|
| דוכנים | 2 (0 רשומים בעירייה) | 3 (0 רשומים בעירייה) |
| מה נמכר | קצביה ×2 | פירות, בננות ופירות טרופיים, קצביה |
| גגונים | ברזנט מתוח, סוכך זרועות חלק | סוכך זרועות מפוספס ×2, סוכך זרועות חלק |
| הבניין שמאחור | 17 מ' (4 קומות מעל) | 7 מ' (1 קומות מעל) |
| חזיתות בבניין | ממתקים | תריס סגור |

סמטאות: דניאל, קלישר.

תמונה: [37](https://commons.wikimedia.org/wiki/File:PikiWiki_Israel_87333_the_carmel_market_in_tel_aviv.jpg) (קואורדינטות בתמונה).

## התמונות שנבדקו
| מס' | קובץ | צלם | רישיון |
|---|---|---|---|
| [0](https://commons.wikimedia.org/wiki/File:On_the_evening_the_garbage_can_be_seen_at_the_Carmel_Market_%28FL45802412%29.jpg) | On the evening the garbage can be seen at the Carmel Market (FL4580241 | IPPA photographer | CC BY 4.0 |
| [1](https://commons.wikimedia.org/wiki/File:PikiWiki_Israel_37253_Hacarmel_Market_-_End_of_the_day.jpg) | PikiWiki Israel 37253 Hacarmel Market - End of the day.jpg | yuval Segal | CC BY 2.5 |
| [2](https://commons.wikimedia.org/wiki/File:PikiWiki_Israel_51641_hacarmel_market_-_closing_time.jpg) | PikiWiki Israel 51641 hacarmel market - closing time.jpg | גדי מינץ | CC BY 2.5 |
| [3](https://commons.wikimedia.org/wiki/File:PikiWiki_Israel_51642_hacarmel_market_-_closing_time.jpg) | PikiWiki Israel 51642 hacarmel market - closing time.jpg | גדי מינץ | CC BY 2.5 |
| [4](https://commons.wikimedia.org/wiki/File:%D7%A9%D7%95%D7%A7_%D7%94%D7%9B%D7%A8%D7%9E%D7%9C_%D7%91%D7%AA%D7%A7%D7%95%D7%A4%D7%AA_%D7%94%D7%A1%D7%92%D7%A8_%D7%94%D7%A9%D7%A0%D7%99_%D7%91%D7%99%D7%9E%D7%99_%D7%9E%D7%92%D7%A4%D7%AA_%D7%94%D7%A7%D7%95%D7%A8%D7%95%D7%A0%D7%94.jpg) | שוק הכרמל בתקופת הסגר השני בימי מגפת הקורונה.jpg | Eliran t | CC BY-SA 4.0 |
| [5](https://commons.wikimedia.org/wiki/File:Carmel_Market%2C_2019_%2807%29.jpg) | Carmel Market, 2019 (07).jpg | Bahnfrend | CC BY-SA 4.0 |
| [6](https://commons.wikimedia.org/wiki/File:Carmel_Market%2C_2019_%2801%29.jpg) | Carmel Market, 2019 (01).jpg | Bahnfrend | CC BY-SA 4.0 |
| [7](https://commons.wikimedia.org/wiki/File:Carmel_Market%2C_2019_%2802%29.jpg) | Carmel Market, 2019 (02).jpg | Bahnfrend | CC BY-SA 4.0 |
| [8](https://commons.wikimedia.org/wiki/File:Carmel_Market%2C_2019_%2803%29.jpg) | Carmel Market, 2019 (03).jpg | Bahnfrend | CC BY-SA 4.0 |
| [9](https://commons.wikimedia.org/wiki/File:Carmel_Market%2C_2019_%2804%29.jpg) | Carmel Market, 2019 (04).jpg | Bahnfrend | CC BY-SA 4.0 |
| [11](https://commons.wikimedia.org/wiki/File:Carmel_Market%2C_2019_%2806%29.jpg) | Carmel Market, 2019 (06).jpg | Bahnfrend | CC BY-SA 4.0 |
| [12](https://commons.wikimedia.org/wiki/File:Metropoline_367_51_801%2C_King_George_Street%2C_Tel_Aviv-Yafo%2C_2019_%2801%29.jpg) | Metropoline 367 51 801, King George Street, Tel Aviv-Yafo, 2019 (01).j | Bahnfrend | CC BY-SA 4.0 |
| [13](https://commons.wikimedia.org/wiki/File:20161007_113757_October_2016_in_Tel_Aviv.jpg) | 20161007 113757 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [14](https://commons.wikimedia.org/wiki/File:20161007_113946_October_2016_in_Tel_Aviv.jpg) | 20161007 113946 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [15](https://commons.wikimedia.org/wiki/File:20161007_114045_October_2016_in_Tel_Aviv.jpg) | 20161007 114045 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [16](https://commons.wikimedia.org/wiki/File:20161007_114202_October_2016_in_Tel_Aviv.jpg) | 20161007 114202 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [17](https://commons.wikimedia.org/wiki/File:20161007_114406_October_2016_in_Tel_Aviv.jpg) | 20161007 114406 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [18](https://commons.wikimedia.org/wiki/File:20161007_114543_October_2016_in_Tel_Aviv.jpg) | 20161007 114543 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [19](https://commons.wikimedia.org/wiki/File:20161007_114755_October_2016_in_Tel_Aviv.jpg) | 20161007 114755 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [20](https://commons.wikimedia.org/wiki/File:20161007_114820_October_2016_in_Tel_Aviv.jpg) | 20161007 114820 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [21](https://commons.wikimedia.org/wiki/File:20161007_114908_October_2016_in_Tel_Aviv.jpg) | 20161007 114908 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [22](https://commons.wikimedia.org/wiki/File:20161007_115057_October_2016_in_Tel_Aviv.jpg) | 20161007 115057 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [23](https://commons.wikimedia.org/wiki/File:Carmel_Market_Entrance_%282008%29_01.jpg) | Carmel Market Entrance (2008) 01.jpg | Simon Mannweiler | CC BY-SA 4.0 |
| [24](https://commons.wikimedia.org/wiki/File:Shuk_Hacarmel.jpg) | Shuk Hacarmel.jpg | Florai99 | CC BY-SA 4.0 |
| [25](https://commons.wikimedia.org/wiki/File:The_Carmel_Market_november_2017.jpg) | The Carmel Market november 2017.jpg | Rakoon | CC0 |
| [26](https://commons.wikimedia.org/wiki/File:%D7%A9%D7%A2%D7%A8_%D7%91%D7%A9%D7%95%D7%A7_%D7%94%D7%9B%D7%A8%D7%9E%D7%9C.jpg) | שער בשוק הכרמל.jpg | Amikamraz | CC BY-SA 4.0 |
| [28](https://commons.wikimedia.org/wiki/File:137538_a_walk_around_the_market_in_carmel_PikiWiki_Israel.jpg) | 137538 a walk around the market in carmel PikiWiki Israel.jpg | הרווי ספיר | CC BY 2.5 |
| [29](https://commons.wikimedia.org/wiki/File:137539_a_walk_around_the_market_in_carmel_PikiWiki_Israel.jpg) | 137539 a walk around the market in carmel PikiWiki Israel.jpg | הרווי ספיר | CC BY 2.5 |
| [30](https://commons.wikimedia.org/wiki/File:137540_a_walk_around_the_market_in_carmel_PikiWiki_Israel.jpg) | 137540 a walk around the market in carmel PikiWiki Israel.jpg | הרווי ספיר | CC BY 2.5 |
| [31](https://commons.wikimedia.org/wiki/File:137541_a_walk_around_the_market_in_carmel_PikiWiki_Israel.jpg) | 137541 a walk around the market in carmel PikiWiki Israel.jpg | הרווי ספיר | CC BY 2.5 |
| [32](https://commons.wikimedia.org/wiki/File:137542_a_walk_around_the_market_in_carmel_PikiWiki_Israel.jpg) | 137542 a walk around the market in carmel PikiWiki Israel.jpg | הרווי ספיר | CC BY 2.5 |
| [33](https://commons.wikimedia.org/wiki/File:128488_tel_aviv_carmel_market_PikiWiki_Israel.jpg) | 128488 tel aviv carmel market PikiWiki Israel.jpg | ישראל פרקר | CC BY 2.5 |
| [34](https://commons.wikimedia.org/wiki/File:145267_carmel_market_-_during_2026_iran_war_PikiWiki_Israel.jpg) | 145267 carmel market - during 2026 iran war PikiWiki Israel.jpg | ליזי שאנן | CC BY 2.5 |
| [35](https://commons.wikimedia.org/wiki/File:145268_carmel_market_-_during_2026_iran_war_PikiWiki_Israel.jpg) | 145268 carmel market - during 2026 iran war PikiWiki Israel.jpg | ליזי שאנן | CC BY 2.5 |
| [36](https://commons.wikimedia.org/wiki/File:145270_carmel_market_-_during_2026_iran_war_PikiWiki_Israel.jpg) | 145270 carmel market - during 2026 iran war PikiWiki Israel.jpg | ליזי שאנן | CC BY 2.5 |
| [37](https://commons.wikimedia.org/wiki/File:PikiWiki_Israel_87333_the_carmel_market_in_tel_aviv.jpg) | PikiWiki Israel 87333 the carmel market in tel aviv.jpg | ישראל פרקר Israel Preker | CC BY 2.5 |
| [38](https://commons.wikimedia.org/wiki/File:PikiWiki_Israel_87403_the_carmel_market_in_tel_aviv.jpg) | PikiWiki Israel 87403 the carmel market in tel aviv.jpg | ישראל פרקר Israel Preker | CC BY 2.5 |
| [39](https://commons.wikimedia.org/wiki/File:PikiWiki_Israel_87404_the_carmel_market_in_tel_aviv.jpg) | PikiWiki Israel 87404 the carmel market in tel aviv.jpg | ישראל פרקר Israel Preker | CC BY 2.5 |
| [40](https://commons.wikimedia.org/wiki/File:140130-152736_Tel_Aviv_Yafo.jpg) | 140130-152736 Tel Aviv Yafo.jpg | Zeitfixierer | CC BY-SA 2.0 |
| [41](https://commons.wikimedia.org/wiki/File:140130-153700_Tel_Aviv_Yafo.jpg) | 140130-153700 Tel Aviv Yafo.jpg | Zeitfixierer | CC BY-SA 2.0 |
| [42](https://commons.wikimedia.org/wiki/File:140130-154538_Tel_Aviv_Yafo.jpg) | 140130-154538 Tel Aviv Yafo.jpg | Zeitfixierer | CC BY-SA 2.0 |
| [43](https://commons.wikimedia.org/wiki/File:140130-154620_Tel_Aviv_Yafo.jpg) | 140130-154620 Tel Aviv Yafo.jpg | Zeitfixierer | CC BY-SA 2.0 |
| [44](https://commons.wikimedia.org/wiki/File:140130-154704_Tel_Aviv_Yafo.jpg) | 140130-154704 Tel Aviv Yafo.jpg | Zeitfixierer | CC BY-SA 2.0 |
| [45](https://commons.wikimedia.org/wiki/File:20171201_111959_December_2017_in_Tel_Aviv.jpg) | 20171201 111959 December 2017 in Tel Aviv.jpg | Rakoon | CC0 |
| [46](https://commons.wikimedia.org/wiki/File:20171201_114551_December_2017_in_Tel_Aviv.jpg) | 20171201 114551 December 2017 in Tel Aviv.jpg | Rakoon | CC0 |
| [47](https://commons.wikimedia.org/wiki/File:20171201_114700_December_2017_in_Tel_Aviv.jpg) | 20171201 114700 December 2017 in Tel Aviv.jpg | Rakoon | CC0 |
| [48](https://commons.wikimedia.org/wiki/File:20171201_114909_December_2017_in_Tel_Aviv.jpg) | 20171201 114909 December 2017 in Tel Aviv.jpg | Rakoon | CC0 |
| [49](https://commons.wikimedia.org/wiki/File:20171201_114918_December_2017_in_Tel_Aviv.jpg) | 20171201 114918 December 2017 in Tel Aviv.jpg | Rakoon | CC0 |
| [50](https://commons.wikimedia.org/wiki/File:20171201_115531_December_2017_in_Tel_Aviv.jpg) | 20171201 115531 December 2017 in Tel Aviv.jpg | Rakoon | CC0 |
| [51](https://commons.wikimedia.org/wiki/File:20171201_120627_December_2017_in_Tel_Aviv.jpg) | 20171201 120627 December 2017 in Tel Aviv.jpg | Rakoon | CC0 |
| [52](https://commons.wikimedia.org/wiki/File:20171201_120924_December_2017_in_Tel_Aviv.jpg) | 20171201 120924 December 2017 in Tel Aviv.jpg | Rakoon | CC0 |
| [53](https://commons.wikimedia.org/wiki/File:20171201_121453_December_2017_in_Tel_Aviv.jpg) | 20171201 121453 December 2017 in Tel Aviv.jpg | Rakoon | CC0 |
| [54](https://commons.wikimedia.org/wiki/File:20171201_121517_December_2017_in_Tel_Aviv.jpg) | 20171201 121517 December 2017 in Tel Aviv.jpg | Rakoon | CC0 |
| [55](https://commons.wikimedia.org/wiki/File:201712025_123927_December_2017_in_Tel_Aviv.jpg) | 201712025 123927 December 2017 in Tel Aviv.jpg | Rakoon | CC0 |
| [57](https://commons.wikimedia.org/wiki/File:Carmel_Market_5.11.18_%289%29.jpg) | Carmel Market 5.11.18 (9).jpg | Celina Strzelecka (WMPL) | CC BY-SA 4.0 |
| [59](https://commons.wikimedia.org/wiki/File:DSC-0717-carmel-market-tel-aviv-december-2017.jpg) | DSC-0717-carmel-market-tel-aviv-december-2017.jpg | Rakoon | CC0 |
| [60](https://commons.wikimedia.org/wiki/File:DSC-1694-carmel-market-2018.jpg) | DSC-1694-carmel-market-2018.jpg | Rakoon | CC0 |
| [61](https://commons.wikimedia.org/wiki/File:DSC-1700-carmel-market-2018.jpg) | DSC-1700-carmel-market-2018.jpg | Rakoon | CC0 |
| [62](https://commons.wikimedia.org/wiki/File:DSC-1702-carmel-market-tel-aviv-2018.jpg) | DSC-1702-carmel-market-tel-aviv-2018.jpg | Rakoon | CC0 |
| [63](https://commons.wikimedia.org/wiki/File:DSC-1704-carmel-market-2018.jpg) | DSC-1704-carmel-market-2018.jpg | Rakoon | CC0 |
| [64](https://commons.wikimedia.org/wiki/File:IMG_7714-tel-aviv-october-2016.jpg) | IMG 7714-tel-aviv-october-2016.jpg | Rakoon | CC0 |
| [65](https://commons.wikimedia.org/wiki/File:Carmel_Market_5.11.18_%2810%29.jpg) | Carmel Market 5.11.18 (10).jpg | Celina Strzelecka (WMPL) | CC BY-SA 4.0 |
| [66](https://commons.wikimedia.org/wiki/File:Carmel_Market_5.11.18_%2811%29.jpg) | Carmel Market 5.11.18 (11).jpg | Celina Strzelecka (WMPL) | CC BY-SA 4.0 |
| [67](https://commons.wikimedia.org/wiki/File:Carmel_Market_5.11.18_%2812%29.jpg) | Carmel Market 5.11.18 (12).jpg | Celina Strzelecka (WMPL) | CC BY-SA 4.0 |
| [68](https://commons.wikimedia.org/wiki/File:Carmel_Market_5.11.18_%2813%29.jpg) | Carmel Market 5.11.18 (13).jpg | Celina Strzelecka (WMPL) | CC BY-SA 4.0 |
| [69](https://commons.wikimedia.org/wiki/File:Carmel_Market_5.11.18_%2814%29.jpg) | Carmel Market 5.11.18 (14).jpg | Celina Strzelecka (WMPL) | CC BY-SA 4.0 |
| [70](https://commons.wikimedia.org/wiki/File:Carmel_Market_5.11.18_%282%29.jpg) | Carmel Market 5.11.18 (2).jpg | Celina Strzelecka (WMPL) | CC BY-SA 4.0 |
| [71](https://commons.wikimedia.org/wiki/File:Carmel_Market_5.11.18_%283%29.jpg) | Carmel Market 5.11.18 (3).jpg | Celina Strzelecka (WMPL) | CC BY-SA 4.0 |
| [72](https://commons.wikimedia.org/wiki/File:Carmel_Market_5.11.18_%284%29.jpg) | Carmel Market 5.11.18 (4).jpg | Celina Strzelecka (WMPL) | CC BY-SA 4.0 |
| [73](https://commons.wikimedia.org/wiki/File:Carmel_Market_5.11.18_%285%29.jpg) | Carmel Market 5.11.18 (5).jpg | Celina Strzelecka (WMPL) | CC BY-SA 4.0 |
| [74](https://commons.wikimedia.org/wiki/File:Carmel_Market_5.11.18_%286%29.jpg) | Carmel Market 5.11.18 (6).jpg | Celina Strzelecka (WMPL) | CC BY-SA 4.0 |
| [75](https://commons.wikimedia.org/wiki/File:Carmel_Market_5.11.18_%287%29.jpg) | Carmel Market 5.11.18 (7).jpg | Celina Strzelecka (WMPL) | CC BY-SA 4.0 |
| [76](https://commons.wikimedia.org/wiki/File:Carmel_Market_5.11.18_%288%29.jpg) | Carmel Market 5.11.18 (8).jpg | Celina Strzelecka (WMPL) | CC BY-SA 4.0 |
| [78](https://commons.wikimedia.org/wiki/File:DSC-1570-carmel-market-tel-aviv-israel.jpg) | DSC-1570-carmel-market-tel-aviv-israel.jpg | Rakoon | CC0 |
| [79](https://commons.wikimedia.org/wiki/File:DSC-1689-carmel-market-tel-aviv-2018.jpg) | DSC-1689-carmel-market-tel-aviv-2018.jpg | Rakoon | CC0 |
| [80](https://commons.wikimedia.org/wiki/File:DSC-1690-carmel-market-tel-aviv-2018.jpg) | DSC-1690-carmel-market-tel-aviv-2018.jpg | Rakoon | CC0 |
| [81](https://commons.wikimedia.org/wiki/File:DSC-1691-carmel-market-2018.jpg) | DSC-1691-carmel-market-2018.jpg | Rakoon | CC0 |
| [82](https://commons.wikimedia.org/wiki/File:DSC-1692-carmel-market-tel-aviv-2018.jpg) | DSC-1692-carmel-market-tel-aviv-2018.jpg | Rakoon | CC0 |
| [83](https://commons.wikimedia.org/wiki/File:DSC-1693-carmel-market-tel-aviv-2018.jpg) | DSC-1693-carmel-market-tel-aviv-2018.jpg | Rakoon | CC0 |
| [84](https://commons.wikimedia.org/wiki/File:DSC-1695-carmel-market-2018.jpg) | DSC-1695-carmel-market-2018.jpg | Rakoon | CC0 |
| [85](https://commons.wikimedia.org/wiki/File:DSC-1696-carmel-market-january-2018-tel-aviv.jpg) | DSC-1696-carmel-market-january-2018-tel-aviv.jpg | Rakoon | CC0 |
| [86](https://commons.wikimedia.org/wiki/File:DSC-1699-carmel-market-2018.jpg) | DSC-1699-carmel-market-2018.jpg | Rakoon | CC0 |
| [87](https://commons.wikimedia.org/wiki/File:DSC-1701-carmel-market-2018.jpg) | DSC-1701-carmel-market-2018.jpg | Rakoon | CC0 |
| [88](https://commons.wikimedia.org/wiki/File:DSC-1703-carmel-market-2018.jpg) | DSC-1703-carmel-market-2018.jpg | Rakoon | CC0 |
| [89](https://commons.wikimedia.org/wiki/File:DSC-0713-sleepy-cat-tel-aviv-december-2017.jpg) | DSC-0713-sleepy-cat-tel-aviv-december-2017.jpg | Rakoon | CC0 |
| [90](https://commons.wikimedia.org/wiki/File:20161007_113821_October_2016_in_Tel_Aviv.jpg) | 20161007 113821 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [91](https://commons.wikimedia.org/wiki/File:20161007_114016_October_2016_in_Tel_Aviv.jpg) | 20161007 114016 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [92](https://commons.wikimedia.org/wiki/File:20161007_114107_October_2016_in_Tel_Aviv.jpg) | 20161007 114107 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [93](https://commons.wikimedia.org/wiki/File:20161007_114236_October_2016_in_Tel_Aviv.jpg) | 20161007 114236 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [94](https://commons.wikimedia.org/wiki/File:20161007_114528_October_2016_in_Tel_Aviv.jpg) | 20161007 114528 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [95](https://commons.wikimedia.org/wiki/File:20161007_114606_October_2016_in_Tel_Aviv.jpg) | 20161007 114606 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [96](https://commons.wikimedia.org/wiki/File:20161007_1147556_October_2016_in_Tel_Aviv.jpg) | 20161007 1147556 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [97](https://commons.wikimedia.org/wiki/File:20161007_114852_October_2016_in_Tel_Aviv.jpg) | 20161007 114852 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [98](https://commons.wikimedia.org/wiki/File:20161007_114911_October_2016_in_Tel_Aviv.jpg) | 20161007 114911 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [99](https://commons.wikimedia.org/wiki/File:20161007_122833_October_2016_in_Tel_Aviv.jpg) | 20161007 122833 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [100](https://commons.wikimedia.org/wiki/File:20161007_122925_October_2016_in_Tel_Aviv.jpg) | 20161007 122925 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [101](https://commons.wikimedia.org/wiki/File:20161007_122946_October_2016_in_Tel_Aviv.jpg) | 20161007 122946 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [102](https://commons.wikimedia.org/wiki/File:20161007_122958_October_2016_in_Tel_Aviv.jpg) | 20161007 122958 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [103](https://commons.wikimedia.org/wiki/File:20161007_123122_October_2016_in_Tel_Aviv.jpg) | 20161007 123122 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [104](https://commons.wikimedia.org/wiki/File:20161007_123437_October_2016_in_Tel_Aviv.jpg) | 20161007 123437 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [105](https://commons.wikimedia.org/wiki/File:20161007_123537_October_2016_in_Tel_Aviv.jpg) | 20161007 123537 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [106](https://commons.wikimedia.org/wiki/File:20161007_123727_October_2016_in_Tel_Aviv.jpg) | 20161007 123727 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [107](https://commons.wikimedia.org/wiki/File:20161007_123823_October_2016_in_Tel_Aviv.jpg) | 20161007 123823 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [108](https://commons.wikimedia.org/wiki/File:20161007_123827_October_2016_in_Tel_Aviv.jpg) | 20161007 123827 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [109](https://commons.wikimedia.org/wiki/File:20161007_123856_October_2016_in_Tel_Aviv.jpg) | 20161007 123856 October 2016 in Tel Aviv.jpg | Rakoon | CC0 |
| [110](https://commons.wikimedia.org/wiki/File:PikiWiki_Israel_45510_Transport_in_Israel_.JPG) | PikiWiki Israel 45510 Transport in Israel .JPG | shelly broudo | CC BY 2.5 |
| [111](https://commons.wikimedia.org/wiki/File:PikiWiki_Israel_49351_Cities_in_Israel.JPG) | PikiWiki Israel 49351 Cities in Israel.JPG | chen hayek | CC BY 2.5 |
| [112](https://commons.wikimedia.org/wiki/File:PikiWiki_Israel_49358_Cities_in_Israel.jpg) | PikiWiki Israel 49358 Cities in Israel.jpg | chen hayek | CC BY 2.5 |
| [113](https://commons.wikimedia.org/wiki/File:PikiWiki_Israel_51463_carmel_market%2C_tel_aviv.jpg) | PikiWiki Israel 51463 carmel market, tel aviv.jpg | רונן מרקוס | CC BY 2.5 |

## Commits
- `7e2f563` carmel: the way back to the market before this work
- `247dacf` carmel: the market's plan, Blender goods and stalls, and the module that puts them up (first working version)
- `59096c9` carmel: locked tin boxes when shut, street lamps, the evening's bulbs, the entrance's edge
- `97a585a` carmel: delivery scooters, porters, sun shafts, price cards on sticks
- `4441fb3` carmel: lighter on phones
- `72acaa1` carmel: weathered house walls, softer asphalt patches, the segments' viewpoints
- `131a271` carmel: rebuilt from the inside after the photographs: one dark row of roofs, awnings that nearly meet, no gaps, steep counters, goods overhead, a moving crowd
- `231e697` carmel: stalls without gaps, faces and clothes for the crowd, a nearer reflection by the market's shops
- `947d28b` carmel: every shop's door is free of stalls, falafel shops where the photographs show food
- `a19bd14` carmel: the lanes: worn asphalt from wall to wall, more cables, no big trees; counters and shelves in the shop fronts; dark once the stalls are shut
- `740af4c` carmel: a frame that takes a side of a reflection keeps the last shadows, so the worst frame stays under 900 draws
