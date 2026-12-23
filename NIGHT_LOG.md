# יומן עבודת הלילה

כל משימה: מה נעשה, מה הוחלט, מה לא הספקתי. התמונות האמיתיות שהשוויתי אליהן רשומות כאן עם קישור ורישיון; הן לא במשחק.

## בסיס (לפני הלילה)
- גודל המשחק בקישור: כ-256MB, צמוד למגבלה.
- **30 fps בטלפון:** במחשב הבדיקה אין כרטיס מסך, ולכן אי אפשר למדוד כאן fps אמיתי. אני מודד draw calls, זמן JS וזיכרון. את ה-fps צריך לאשר בטלפון עצמו.

## משימה 1: דלתות
**מה נעשה**
- `blender/make_doors.py` → `assets/doors.glb`: דלת לכל כניסה, עם הציר בקצה המשקוף.
  - 101, 103, 105 (פיצוצייה, פלאפל, אופניים): אלומיניום וזכוכית. 104, 106 (מאפייה, פרחים): עץ ישן עם זכוכית וצבע מתקלף.
  - 20 (טלפונים): הזזה אוטומטית לשני הצדדים, עם חיישן. 14, 19 (בית קפה, בגדים): כנפי זכוכית.
- תריס גלילה עם קופסה, סף, שלט "פתוח/סגור", מדבקות ושעות על הזכוכית, השתקפות של הרחוב.
- נפתחת כשמישהו מתקרב ונסגרת אחריו. סגורה ונעולה חוסמת; מי שבפנים תמיד יכול לצאת.

**מה הוחלט**
- דלתות של שתי כנפיים, כמו ברוב חנויות הרחוב בתל אביב.
- דוכן המיצים (102) פתוח לרחוב, ולכן הוא מקבל תריס רחב בלי דלת.
- שלטים, שולחנות ואופניים שעמדו מול הפתח הוזזו.

**באגים שנמצאו בדרך**
- שלטים ריקים, תקרות חסרות וקיר חסר: הקוד שמפנה את הדלפק לקופה מחק משולשים ממאגר שכמה חלקים חולקים. תוקן במקור.
- התאורה האפויה של חנויות הרחוב מעולם לא הגיעה למשחק (הקבצים לא נוצרו). עכשיו היא קיימת, ומנוקה מרעש.

**10 ההבדלים מול התמונות ומה תוקן**
1. בתמונות יש קופסת תריס מעל כל פתח → נוספה. 2. ידיות מוט ארוכות באלומיניום → נוספו. 3. דלתות מכוסות מדבקות ושעות פתיחה → נוספו.
4. דלת עץ ישנה מתקלפת וגוון הצבע לא אחיד → צבע מתקלף. 5. סף אבן שחוק → נוסף. 6. הזכוכית משקפת את הרחוב → השתקפות.
7. השלט "פתוח" תלוי על חוט → נוסף. 8. הדלפק והשלטים חסמו את הפתח → הוזזו. 9. הפנים היה חשוך ושטוח → תאורה אפויה. 10. חותמות צל כהות סביב כל חפץ → הוחלשו בתוך החנויות.

**בדיקה:** שמונה דלתות נבדקו בפועל: פתוחה מכניסה, נעולה חוסמת, נסגרת אחרי האדם. הכנף לא נכנסת בקיר.

## משימה 2: דוכן המיצים
**מה נעשה:** הדוכן הישן נמחק ונבנה מאפס (`blender/street_juice.py`, `fruit_kit.py`): תפוזים, רימונים, אננס, מנגו, אבטיחים חתוכים, בננות תלויות, גזר ולימונים לפי סריקות אמיתיות, בפירמידות על מדפים משופעים; מקרר בקבוקים, מסחטה, כוסות, לוח תפריט בכתב יד, גגון פסים, שרשרת נורות, דלפק לבנים פתוח למדרכה וארגזים.

**10 ההבדלים מול התמונות ומה תוקן**
1. הפירות היו כדורים צבעוניים → סריקות עם קליפה אמיתית. 2. אין פרי חתוך → חצאי אבטיח ורימון. 3. דלפק חלק מדי → לבנים ועץ. 4. שלטי מחיר זוהרים בכתב יד → נוספו. 5. חסר ארגז על הרצפה → נוספו. 6. אמצע החנות ריק → אי ארגזים. 7. קיר חום → אריחים לבנים. 8. בלי בננות תלויות → נוספו. 9. הצד התחתון של הפירות היה שחור → תוקן בתאורה. 10. רצפה אפורה → מרצפות מצוירות.

**הוחלט:** פירות ברישיון CC BY מופיעים עם קרדיט ב-`CREDITS.md`.

## משימה 3: עוד פרטים בכל החנויות
**מה נעשה** (`blender/street_detail.py`, `goods.py`: כ-70 מוצרים מודפסים עם שמות בדויים)
- חזית: מזגנים עם צינור ניקוז עד המדרכה, צרור כבלים, ארון חשמל, מצלמה, מנורות מעל השלט, עציצים בפחים, פח, קרטונים, שטיחון, גגון לכל חנות, נזילות לכלוך, צבע מתקלף, מדבקות וכתובת.
- משותף בפנים: מטף, מזגן עילי, מאוורר קיר, רישיון ולוח שנה ממוסגרים, שלט יציאה, מתגים, מצלמה, מטאטא ודלי.
- פיצוצייה: סיגריות מאחורי הדלפק, עיתונים, מגזינים, כרטיסי גירוד, עמדת הגרלה, מכונת קפה, סוכריות על מקל, לחם, מים, גלויות.
- פלאפל: מנדף, צנצנות חמוצים, קופסאות שימורים, סכינים, מצקות, שקי חומוס, ג'ריקני שמן, רטבים, מגשים, שולחן ארוך.
- מאפייה: עוגות תחת פעמון, שקיות נייר, משקל, סלי בגטים, מיקסר, שקי קמח, ריבות, קופסאות עוגה, שולחן לחמים.
- אופניים: קסדות, משאבות, פנימיות, בקבוקים, מנעולים, פנסים, מדחס, ארגז כלים, גלגלים תלויים, קרטוני אופניים.
- פרחים: סרטים, מספריים, אגרטלים, משפכים, שקי אדמה, זרעים, זרים עטופים, במה עגולה, עלי כותרת על הרצפה.

**10 ההבדלים ומה תוקן (סבב 2)**
1. מרכז החדרים ריק → שולחנות, במה, אופניים, מים. 2. שלט היציאה הפוך → תוקן. 3. להבי המאוורר מנוקדים → תוקן. 4. חזית הדלפקים חלקה → אריחים ומחירים. 5. קירות עליונים ריקים → שלטים בכתב יד. 6. שלטים חופפים → הוזזו. 7. קסדות נראו כדורים → עוצבו. 8. דופן המקרר ריקה → מודעות. 9. קירות הבתים עם כתמי הסוואה → קילוף קטן ומשונן. 10. לשתי חנויות לא היה גגון → נוסף.

## משימה 4: עיצוב
- רצפה שונה לכל חנות: פיצוצייה כוכבים אפור-חום, מיצים פרח ירוק, פלאפל שחמט אדום, מאפייה עיגולים חומים, אופניים שחמט אפור, פרחים ירוק-ורוד.
- קיר תחתון בצבע שמן, צבע שונה לכל חנות. תאורה 2700K (מאפייה) עד 4000K (אופניים). התקרות היו חומות → אור חוזר.
- חזיתות: אדום, ירוק, צהוב, חום, כחול, בורדו.
- **אור שנשפך למדרכה:** שדה אור אחד (`LAMPF`) שמאיר מדרכה, קירות, מכוניות ואנשים, בלי עלות לכל פנס.

**באג ישן שנמצא:** בכל תל אביב היו 0 פנסי רחוב, 0 פחים ו-0 ברזי כיבוי (הקוד דחה כל מקום ליד אבן השפה). עכשיו 4616 פנסים, 2545 פחים, 1191 ברזים.

**ביצועים אחרי משימות 1–4:** 580–690 draw calls מול החנויות ובתוכן (חנות הפרחים ירדה מ-960 ל-637). JS כ-1.3ms לעדכון. מודלים של העיר הישנה כבר לא נטענים.

**תמונות ייחוס לחנויות (משימות 1–4)**
- [ירקן](https://commons.wikimedia.org/wiki/File:ירקן.jpg) · Aharon mizrahi · CC BY-SA 4.0
- [Photography Shop on Allenby st. Tel Aviv - panoramio](https://commons.wikimedia.org/wiki/File:Photography_Shop_on_Allenby_st._Tel_Aviv_-_panoramio.jpg) · Anatoli Axelrod · CC BY 3.0
- [Allenby-st.TelAviv-July 2014](https://commons.wikimedia.org/wiki/File:Allenby-st.TelAviv-July_2014.jpg) · Rakoon · CC0
- [Shops on on Florentin st. Tel Aviv - panoramio](https://commons.wikimedia.org/wiki/File:Shops_on_on_Florentin_st._Tel_Aviv_-_panoramio.jpg) · Anatoli Axelrod · CC BY 3.0
- [Kiosk on Dereh Shlomo in Tel Aviv - panoramio](https://commons.wikimedia.org/wiki/File:Kiosk_on_Dereh_Shlomo_in_Tel_Aviv_-_panoramio.jpg) · Anatoli Axelrod · CC BY 3.0
- [Hardware3488](https://commons.wikimedia.org/wiki/File:Hardware3488.JPG) · יעקב · CC BY-SA 3.0
- [DSC0540-tel-aviv-sheinkin-november-2017](https://commons.wikimedia.org/wiki/File:DSC0540-tel-aviv-sheinkin-november-2017.jpg) · Rakoon · CC0
- [20230510 111637 May 2023 in Tel Aviv](https://commons.wikimedia.org/wiki/File:20230510_111637_May_2023_in_Tel_Aviv.jpg) · Rakoon · CC0
- [Juice Stand in Herzl Street P1080363](https://commons.wikimedia.org/wiki/File:Juice_Stand_in_Herzl_Street_P1080363.JPG) · Deror Avi · CC BY-SA 3.0
- [Juice Stand in Herzl Street P1080364](https://commons.wikimedia.org/wiki/File:Juice_Stand_in_Herzl_Street_P1080364.JPG) · Deror Avi · CC BY-SA 3.0
- [Fruitshop1134](https://commons.wikimedia.org/wiki/File:Fruitshop1134.JPG) · עדירל · CC BY-SA 4.0
- [FruitshopEvenGvirol364](https://commons.wikimedia.org/wiki/File:FruitshopEvenGvirol364.jpg) · יעקב · CC BY-SA 3.0
- [Juice center](https://commons.wikimedia.org/wiki/File:Juice_center.jpg) · Kullatan Kin · CC0
- [Fruit juice stand (4080338565)](https://commons.wikimedia.org/wiki/File:Fruit_juice_stand_%284080338565%29.jpg) · Joe Goldberg from Seattle, WA, USA · CC BY 2.0
- [מכולת במגדל המים](https://commons.wikimedia.org/wiki/File:מכולת_במגדל_המים.JPG) · Evelyn Rosenthal · CC BY-SA 4.0
- [ארגזי חטיפים מחברון בחנות מכולת ביפו](https://commons.wikimedia.org/wiki/File:ארגזי_חטיפים_מחברון_בחנות_מכולת_ביפו.jpg) · Gveret Tered · CC BY-SA 4.0
- [Barber1689](https://commons.wikimedia.org/wiki/File:Barber1689.JPG) · יעקב · CC BY-SA 3.0

## משימה 5: מחיקת החנויות המצוירות
**מה נמחק:** 2318 חזיתות מצוירות (6638 חנויות ציור, כ-38.3 ק"מ של ציור) מ-1823 בניינים ב-120 רחובות. נמחקו גם ויטרינות וגגונים מודבקים של אותן חנויות. קוד הציור הוסר לגמרי מהשיידר ומערכת החלקים.

**במקומן:** קומת קרקע רגילה: חלונות עם מסגרת, סורגים ותריסים, כניסה לבניין, או קומת עמודים עם אריחי פסיפס, ארונות מונים, בלוקי אוורור וחלונות גבוהים.

| רחוב | קירות | חנויות ציור |
|---|---|---|
| אבן גבירול | 116 | 487 |
| הירקון | 161 | 468 |
| דיזנגוף | 179 | 464 |
| בן יהודה | 141 | 336 |
| ז'בוטינסקי | 91 | 271 |
| גורדון | 87 | 264 |
| שדרות רוטשילד | 107 | 258 |
| החשמונאים | 60 | 247 |
| פרישמן | 85 | 238 |
| שלמה המלך | 99 | 226 |
| שדרות דוד בן גוריון | 85 | 193 |
| המלך ג׳ורג׳ | 80 | 188 |
| יהודה הלוי | 73 | 184 |
| בוגרשוב | 83 | 162 |
| מנחם בגין | 43 | 154 |
| ארלוזורוב | 45 | 147 |
| שדרות ח"ן | 53 | 141 |
| ריינס | 57 | 136 |
| המסגר | 45 | 126 |
| הרברט סמואל | 35 | 118 |
| עוד 100 רחובות | 593 | 1830 |

**10 ההבדלים מול התמונות ומה תוקן (2 סבבים)**
1. שלטים מודבקים בלי אותיות → נמחקו. 2. גגונים מרחפים מעל קיר → נמחקו. 3. חלונות הקרקע היו שטוחים → מסגרת, אדן ותריס בתלת-ממד. 4. קיר חום חלק מאחורי העמודים → אריחי פסיפס ולכלוך. 5. אין ארונות חשמל ומים → נוספו. 6. אין פתחי אוורור → נוספו. 7. בניינים גבוהים שסומנו "חניון" או "בנייה" נראו לבנים בלי חלונות → קיבלו חלונות. 8. שדרת עמודים באבן גבירול → נשארה, עם קיר וחלונות מאחור. 9. הקיר היה כהה מדי → הואר. 10. חסרים גרפיטי, כבלים ומודעות → נדחה למשימה 7.

**הוחלט:** חזיתות החנויות של דיזנגוף סנטר נשארו, כי הן חלק ממודל הקניון ולא ציור על בית. קומת הקרקע נשארה מגורים ולא תריסי חנויות סגורות, כי ביקשת קיר רגיל.

**בדיקה:** 350–820 draw calls ברחובות שנבדקו, `errors []`.

## דלתות שנפתחות ביד (בקשה מהלילה)
**מה ביקשת:** כמו ב-GTA 6: מתקרבים, הדמות מרימה יד ודוחפת את הדלת לפי ההליכה, בלי אנימציה שנועלת את השחקן.

**מה נמצא:** לפי [ראיון עם Rockstar](https://www.techradar.com/gaming/there-are-close-to-a-thousand-animation-sets-for-ambient-activities-how-rockstars-gameplay-animation-makes-gta-6-a-fully-living-and-breathing-world-from-breathtaking-foot-chases-to-details-like-how-characters-open-a-door) ו-[Creative Bloq](https://www.creativebloq.com/news/rockstar-spent-months-on-one-detail-in-gta-6-lucia-opening-a-door-with-her-hip), יש שם פתיחה שונה לשתי ידיים פנויות, ליד ימין, ליד שמאל, ודחיפה עם הגוף כשהידיים תפוסות. לא מצאתי פירוט טכני, ולכן ההתנהגות נבנתה לפי התיאור ולא הועתקה.

**מה נבנה:** זווית הכנף נקבעת רק ממיקום הדמות (היד שומרת אותה במרחק זרוע, הגוף לא חודר אותה). עומדים: הדלת עומדת. רצים: שתי הכנפיים נדחפות. יוצאים: הדלת נפתחת החוצה. קפיץ סוגר אותה אחרי שעוברים. המהירות לא משתנה בשום רגע (1.4 מ' לשנייה בהליכה, 4.2 בריצה). גם לקוחות דוחפים ביד. הדלת האוטומטית בחנות הטלפונים נשארה אוטומטית.

**בדיקה:** `tools/test/door_test.js`: כל הדלתות עוברות, דלת נעולה חוסמת.

## משימה 6: ארבע חנויות חדשות
| חנות | רחוב | חזית |
|---|---|---|
| מספרת הסלסול | שינקין | כחול כהה, עמוד מספרה מסתובב, ספסל |
| המכולת בפינה | בן יהודה | כחול, גגון פסים, דוכן ירקות |
| גלידת הגל | הרברט סמואל, מול הים | ורוד, גגון ורוד-מנטה, גביע ענק, ספסל |
| ספרים יד שנייה | אלנבי | טורקיז כהה, דלת עץ, ארגזי ספרים במבצע |

הכיסאות במספרה מסתובבים כשעוברים לידם. 12 טעמי גלידה, כ-3,000 ספרים בודדים, מדפים עד התקרה במכולת. לכל חנות קופה, מוכר ולקוחות.

**תמונות להשוואה**

- [Barber1689](https://commons.wikimedia.org/wiki/File:Barber1689.JPG) · יעקב · CC BY-SA 3.0
- [Barber1689](https://commons.wikimedia.org/wiki/File:Barber1689.JPG) · יעקב · CC BY-SA 3.0
- [Tel Aviv The Haircut (4249119072)](https://commons.wikimedia.org/wiki/File:Tel_Aviv_The_Haircut_%284249119072%29.jpg) · Yoni Lerner from Tel Aviv, Israel · CC BY 2.0
- [Tel-aviv-hair-design-shop-february-2015](https://commons.wikimedia.org/wiki/File:Tel-aviv-hair-design-shop-february-2015.jpg) · TLV and more · CC BY 2.0
- [PikiWiki Israel 51349 allenby street](https://commons.wikimedia.org/wiki/File:PikiWiki_Israel_51349_allenby_street.jpg) · Van Der Poll · Public domain
- [מכולת במגדל המים](https://commons.wikimedia.org/wiki/File:מכולת_במגדל_המים.JPG) · Evelyn Rosenthal · CC BY-SA 4.0
- [ארגזי חטיפים מחברון בחנות מכולת ביפו](https://commons.wikimedia.org/wiki/File:ארגזי_חטיפים_מחברון_בחנות_מכולת_ביפו.jpg) · Gveret Tered · CC BY-SA 4.0
- [Fruitshop1134](https://commons.wikimedia.org/wiki/File:Fruitshop1134.JPG) · עדירל · CC BY-SA 4.0
- [FruitshopEvenGvirol364](https://commons.wikimedia.org/wiki/File:FruitshopEvenGvirol364.jpg) · יעקב · CC BY-SA 3.0
- [Makolet](https://commons.wikimedia.org/wiki/File:Makolet.jpg) · Gveret Tered · CC BY-SA 3.0
- [Grocery-store-december-2015-ramat-gan](https://commons.wikimedia.org/wiki/File:Grocery-store-december-2015-ramat-gan.jpg) · Rakoon · CC0
- [Grocery-store-israel-2014-3344](https://commons.wikimedia.org/wiki/File:Grocery-store-israel-2014-3344.jpg) · Rakoon · CC0
- [20180219-093927-grocery-shop-ramat-gan-2018](https://commons.wikimedia.org/wiki/File:20180219-093927-grocery-shop-ramat-gan-2018.jpg) · Rakoon · CC0
- [Pitzutzia](https://commons.wikimedia.org/wiki/File:Pitzutzia.jpg) · miss pupik · CC BY 2.0
- [חנות ספרים משומשים מרתף הספר בסירקין 3 חיפה 01](https://commons.wikimedia.org/wiki/File:חנות_ספרים_משומשים_מרתף_הספר_בסירקין_3_חיפה_01.jpg) · Hanay · CC BY-SA 3.0
- [חנות ספרים משומשים מרתף הספר בסירקין 3 חיפה 02](https://commons.wikimedia.org/wiki/File:חנות_ספרים_משומשים_מרתף_הספר_בסירקין_3_חיפה_02.jpg) · Hanay · CC BY-SA 3.0
- [חנות ספרים משומשים מרתף הספר בסירקין 3 חיפה 03](https://commons.wikimedia.org/wiki/File:חנות_ספרים_משומשים_מרתף_הספר_בסירקין_3_חיפה_03.jpg) · Hanay · CC BY-SA 3.0
- [חנות ספרים משומשים מרתף הספר בסירקין 3 חיפה 04](https://commons.wikimedia.org/wiki/File:חנות_ספרים_משומשים_מרתף_הספר_בסירקין_3_חיפה_04.jpg) · Hanay · CC BY-SA 3.0
- [BookShopHaifa3899](https://commons.wikimedia.org/wiki/File:BookShopHaifa3899.JPG) · יעקב · CC BY-SA 4.0
- [Tel Aviv, Israel 43928 (14494740962)](https://commons.wikimedia.org/wiki/File:Tel_Aviv,_Israel_43928_%2814494740962%29.jpg) · Ted Eytan · CC BY-SA 2.0
- [108677 tel aviv - ice cream bar kochba PikiWiki Israel](https://commons.wikimedia.org/wiki/File:108677_tel_aviv_-_ice_cream_bar_kochba_PikiWiki_Israel.jpg) · פרנק שולטן · Public domain
- [Stara Zagora, Bulgaria - Gelato](https://commons.wikimedia.org/wiki/File:Stara_Zagora,_Bulgaria_-_Gelato.jpg) · Sharon Hahn Darlin · CC BY 2.0
- [Eissalon Casal Itzehoe](https://commons.wikimedia.org/wiki/File:Eissalon_Casal_Itzehoe.jpg) · Giorno2 · CC BY-SA 3.0
- [Ciao Bella Gelato](https://commons.wikimedia.org/wiki/File:Ciao_Bella_Gelato.jpg) · Gary Soup · CC BY 2.0
- [Farggi . Passeig de Gràcia](https://commons.wikimedia.org/wiki/File:Farggi_._Passeig_de_Gràcia.JPG) · Jordiferrer · CC BY-SA 3.0

**10 ההבדלים ומה תוקן (2 סבבים)**
1. מדפי המכולת היו כהים → לבנים, כמו בצילום. 2. מוצרים בעומק המדף כמעט שחורים → האור הוגבה. 3. דלפק המכולת היה ריק → לחמים, ביצים, ניירות, חטיפים תלויים. 4. לא היו שישיות מים ליד הדלת → נוספו. 5. במספרה חסרה גלימה כתומה → שלוש על ווים. 6. מגבת עם כיתוב מוזר → מגבת פסים. 7. בחנות הספרים לא היו שלטי נושא → כרטיסים על הארונות. 8. הכורסה נראתה חדשה → בד צהוב ישן. 9. דשא ממש מול הכניסות → ריצוף אבן עד המדרכה. 10. כיתוב משנה זעיר ואותיות לא קריאות בגלידרייה → הוגדל, אותיות בורדו.

**נשאר שונה:** בצילומי חנות הספרים יש נאון לבן וצינורות אוורור; בחרתי מנורות חמות, כי ביקשת מנורה צהובה.

**בדיקה:** 430–660 draw calls, `errors []`, מכירה בקופה ולקוחות בכל ארבע, הדמיית טלפון 220–395 draw calls. קובצי כל החנויות הוקטנו בשליש. הקישור עודכן (גרסה 113).
