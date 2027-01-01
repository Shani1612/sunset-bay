# יומן: אנשים חדשים ברחובות, נבנים בבלנדר

**נקודת חזרה:** `99b871863202fab2da407fe5c895ce5c7f908563`. כל commit של המשימה מתחיל ב-`people:`.

## איפה זה עומד
| שלב | מצב |
|---|---|
| 0. לפני הכל | בעבודה |
| 1. מחקר ומפרט | |
| 2. גוף | |
| 3. עור | |
| 4. שיער | |
| 5. בגדים | |
| 6. שלד ותנועה | |
| 7. חיים ברחוב | |
| 8. ביצועים | |
| 9. ליטוש | |

## מה היה קודם בקוד (`city/index.html`, אם לא כתוב אחרת)
| תחום | פונקציות | מה הן עושות |
|---|---|---|
| טעינה | `startNPCs`, `loadNPCs`, `ppLoad`, `npcTemplate`, `npcArrived` | טוענות את `assets/people/{M,F}.glb` (שלד ואנימציות) ואת `parts.bin` (כל החלקים) |
| הרכבת אדם | `lookFor`, `pickType`, `ppLook`, `ppSwim`, `ppRng` | מחליטות לפי seed מין, גוף, פנים, עור, שיער, בגדים וצבעים. `PP_TEN` מגביל ל-10 אנשים |
| גאומטריה | `ppMerge`, `ppGeo`, `ppTemplate`, `ppDress` | מחברות את החלקים לרשת אחת לכל רמת פירוט, ומורידות עור מתחת לבגד |
| חומרים | `peopleLook`, `ppMat`, `ppTex`, `ppDepth` | עור, בד, שיער, נעליים; הצל של האנשים ב-`peopleShadowPass` |
| ציור קרוב | `makeNPC`, `ppNPC`, `assignModels`, `takeModel`, `releaseModel`, `placePed`, `npcLOD`, `castShadows` | מאגר של 48 מודלים (16 בטלפון) לקרובים ביותר, עד 36 מ' (24) |
| ציור רחוק | `crowdBake`, `ppCrowdGeo`, `crowdSets`, `drawCrowd`, `CROWD_AS` | instancing עם אנימציה אפויה לטקסטורה |
| אנימציה | `animNPC`, `pedState`, `peopleReal`, `peopleRealInfo` | בוחרות קליפ לפי מהירות ומעשה, ומתאימות את קצב הצעד |
| הליכה | `spawnPed`, `updatePed`, `removePed`, `tlvPeds`, `tlvPedRun`, `tlvPedEnd`, `tlvPedJoin`, `tlvMallPeds` | מדרכות מ-OpenStreetMap, צפיפות לפי אזור ושעה |
| מעברי חצייה | `tlvPedEnd`, `pedLight` | מחכים לירוק ואז חוצים |
| היתקלות | `bump`, `recoil`, `bumpFall`, `bumpRisen`, `bumpMove`, `bumpPose`, `bumpFeet`, `bumpEach`, `solidStep`, `scuttle`, `Doll` | ראה `COLLISION_LOG.md` |
| מכות | `pedAct`, `pedCover`, `pedRisen`, `fightPose`, `Doll` | ראה `COMBAT_LOG.md` |
| חנויות ודוכנים | `stPeople`, `shopperCarry`, `shopperEnd`, `tillPose`, `doorHands`, `STILL` | קונים, מוכרים, עומדים ויושבים במקום |
| גשם | `updateUmbrellas`, `umbrellaGeo` | מטריות |
| רוכבים ונוסעים | `city/beach/ride.js`, `busPeople` | אנשים על אופניים ובאוטובוס |
| הקניון | `ctrPeople`, `ctrDolls` | אנשים בקניון ומהחלונות |
| משחק ברשת | `mpPedWrite`, `mpPedRead`, `mpPedMake`, `mpPedPlace` | שולח seed ומקום בלבד |

כל אלה מוצאים עצמות לפי שם או לפי מקום ברשימה, ולכן השלד החדש שומר על 53 העצמות, השמות והסדר.

## מקורות ורישיונות
| מה | מאיפה | רישיון |
|---|---|---|
| גופי הבסיס (גבר, אישה), ראשים, יד, כף רגל, עיניים | Blender Studio, Human Base Meshes 1.4.1, גופים מאת Dan Ulrich, `download.blender.org` | CC0, כתוב בקובץ על כל פריט |
| Blender 5.3.1 | `download.blender.org` | GPL (כלי בלבד) |

## החלטות
| החלטה | למה |
|---|---|
| הבסיס: הגופים המפוסלים של Blender Studio | לגבר ולאישה אותה טופולוגיה בדיוק (10,582 נקודות, כ-21 אלף משולשים), עם פיסול מפורט ב-3 רמות multires. הניסיון הקודם מאפס נראה כמו בובה |
| סטודיו ב-Cycles ולא ב-Eevee | אין כאן כרטיס מסך. Eevee עובד בתוכנה, אבל לקח 29 שניות לתמונה ריקה, ו-Cycles כ-1.5 שניות |
| פנים מומצאות | התמונות משמשות ללמוד צורה, לא להעתיק אדם אמיתי |
| הגופים תמיד בתחתונים או בגד ים, ילדים תמיד לבושים | |
| בשוק לא מדברים | בקשה קודמת |
