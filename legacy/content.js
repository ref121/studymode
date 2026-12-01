/* StudyMode – CS10: מערכים (P07) ומחרוזות
   כל התוכן של היחידה: שיעורים, מאגר שאלות, כרטיסיות ומחוללי תרגול.
   שאלה חדשה? הוסיפו לה added: 'YYYY-MM-DD' והיא תופיע 21 יום בכרטיס "✨ חדש!" במסך הבית. */
(function () {
  'use strict';

  /* ---------- שיעורים ---------- */
  const lessons = [
    {
      id: 'arrays',
      title: 'מערכים',
      tag: 'P07',
      blurb: 'תאים, אינדקסים, מעבר בלולאה, צובר, מקסימום, חיפוש ומערך מונים',
      steps: [
        {
          id: 'a1', title: 'מה זה מערך?',
          blocks: [
            { t: 'p', html: 'מערך הוא <b>הרבה משתנים מאותו סוג תחת שם אחד</b>. כל משתנה כזה נקרא <b>תא</b>, ולכל תא יש מספר: <b>האינדקס</b>.' },
            { t: 'code', code: 'int[] grades = new int[5];' },
            { t: 'array', name: 'grades', values: [0, 0, 0, 0, 0] },
            { t: 'list', items: [
              '<code>new int[5]</code> יוצר <b>5 תאים</b>, וכולם מתחילים מ־<b>0</b>.',
              'האינדקסים מתחילים מ־<b>0</b>, ולכן התא האחרון הוא <b>4</b> ולא 5.',
              '<code>grades.Length</code> הוא מספר התאים (5). בלי סוגריים!',
              'אחרי שהמערך נוצר, <b>אי אפשר לשנות את הגודל שלו</b>.'
            ] },
            { t: 'p', html: 'אפשר גם ליצור מערך שכבר יש בו ערכים:' },
            { t: 'code', code: 'int[] a = {7, 2, 9};' },
            { t: 'array', name: 'a', values: [7, 2, 9] },
            { t: 'q', id: 'A-t1' },
            { t: 'q', id: 'A-m1' }
          ]
        },
        {
          id: 'a2', title: 'קריאה וכתיבה של תא',
          blocks: [
            { t: 'p', html: 'כדי לגשת לתא כותבים את שם המערך ואחריו את האינדקס בסוגריים מרובעים. תא במערך מתנהג בדיוק כמו משתנה רגיל.' },
            { t: 'code', code: 'int[] a = new int[4];\na[2] = 7;\na[0] = a[2] + 1;\nConsole.WriteLine(a[0]);   // 8' },
            { t: 'array', name: 'a', values: [8, 0, 7, 0], hl: [0, 2] },
            { t: 'tip', html: 'בתוך הסוגריים אפשר לשים גם משתנה או ביטוי: <code>a[i]</code>, <code>a[i + 1]</code>, <code>a[a.Length - 1]</code>.' },
            { t: 'warn', html: 'אינדקס שלא קיים, למשל <code>a[4]</code> במערך של 4 תאים, <b>מתקמפל</b>, אבל התוכנית <b>עפה בזמן ריצה</b> עם <code>IndexOutOfRangeException</code>.' },
            { t: 'q', id: 'A-c1' },
            { t: 'q', id: 'A-m4' }
          ]
        },
        {
          id: 'a3', title: 'מעבר על המערך עם for',
          blocks: [
            { t: 'p', html: 'כמעט כל עבודה עם מערך היא לולאה שעוברת על כל התאים. משתנה הלולאה <code>i</code> הוא <b>האינדקס</b>, ו־<code>a[i]</code> הוא <b>הערך</b> שבתא.' },
            { t: 'code', code: 'int[] a = {5, 3, 8};\nfor (int i = 0; i < a.Length; i++)\n{\n    Console.WriteLine(a[i]);\n}' },
            { t: 'list', items: [
              'מתחילים מ־<code>i = 0</code>, התא הראשון.',
              'התנאי הוא <code>i &lt; a.Length</code>, עם <b>קטן</b> ולא קטן־שווה.',
              'ככה הלולאה עובדת על מערך בכל גודל.'
            ] },
            { t: 'p', html: 'מעבר מהסוף להתחלה:' },
            { t: 'code', code: 'for (int i = a.Length - 1; i >= 0; i--)\n{\n    Console.Write(a[i] + " ");\n}' },
            { t: 'q', id: 'A-f1' },
            { t: 'q', id: 'A-p2' }
          ]
        },
        {
          id: 'a4', title: 'צובר ומונה',
          blocks: [
            { t: 'p', html: '<b>צובר</b> מחבר ערכים, ו<b>מונה</b> סופר כמה תאים עומדים בתנאי. שניהם מתחילים מ־0 <b>לפני</b> הלולאה.' },
            { t: 'code', code: 'int[] a = {80, 95, 70, 88};\nint sum = 0;\nint count = 0;\nfor (int i = 0; i < a.Length; i++)\n{\n    sum = sum + a[i];\n    if (a[i] >= 85)\n    {\n        count++;\n    }\n}\ndouble avg = (double)sum / a.Length;\nConsole.WriteLine(avg + " " + count);   // 83.25 2' },
            { t: 'warn', html: 'בלי <code>(double)</code> החילוק הוא חילוק שלם: <code>333 / 4</code> נותן <b>83</b>, והשבר הולך לאיבוד.' },
            { t: 'q', id: 'A-r1' },
            { t: 'q', id: 'A-p3' }
          ]
        },
        {
          id: 'a5', title: 'מקסימום וחיפוש',
          blocks: [
            { t: 'p', html: '<b>מקסימום:</b> מתחילים מהתא הראשון ומחליפים בכל פעם שמוצאים ערך גדול יותר. בדרך שומרים גם <b>איפה</b> הוא נמצא.' },
            { t: 'code', code: 'int max = a[0];\nint place = 0;\nfor (int i = 1; i < a.Length; i++)\n{\n    if (a[i] > max)\n    {\n        max = a[i];\n        place = i;\n    }\n}' },
            { t: 'warn', html: 'לא מאתחלים <code>max = 0</code>. אם כל המספרים שליליים, המקסימום שיצא יהיה 0, שלא נמצא בכלל במערך.' },
            { t: 'p', html: '<b>חיפוש:</b> האם המספר <code>x</code> נמצא במערך, ובאיזה מקום?' },
            { t: 'code', code: 'int where = -1;\nfor (int i = 0; i < a.Length; i++)\n{\n    if (a[i] == x)\n    {\n        where = i;\n    }\n}\nif (where == -1)\n{\n    Console.WriteLine("not found");\n}' },
            { t: 'tip', html: '<code>-1</code> הוא סימן מוסכם ל"לא נמצא", כי אין אינדקס שלילי.' },
            { t: 'q', id: 'A-b2' },
            { t: 'q', id: 'A-c2' }
          ]
        },
        {
          id: 'a6', title: 'מערך מונים',
          blocks: [
            { t: 'p', html: 'כשרוצים לספור כמה פעמים הופיע <b>כל</b> ערך, משתמשים במערך שבו <b>הערך עצמו הוא האינדקס</b>. למשל, כמה פעמים מופיעה כל ספרה במספר:' },
            { t: 'code', code: 'int[] count = new int[10];\nint n = 3713;\nwhile (n > 0)\n{\n    int d = n % 10;\n    count[d]++;\n    n = n / 10;\n}' },
            { t: 'array', name: 'count', values: [0, 1, 0, 2, 0, 0, 0, 1, 0, 0], hl: [1, 3, 7] },
            { t: 'tip', html: 'הספרה 3 הופיעה פעמיים, ולכן <code>count[3]</code> הוא 2. הספרות 1 ו־7 הופיעו פעם אחת.' },
            { t: 'q', id: 'A-c4' },
            { t: 'q', id: 'A-f5' }
          ]
        }
      ]
    },
    {
      id: 'strings',
      title: 'מחרוזות',
      tag: 'היכרות',
      blurb: 'מחרוזת כרצף תווים: Length, s[i], מעבר בלולאה ובניית מחרוזת',
      steps: [
        {
          id: 's1', title: 'מחרוזת היא רצף של תווים',
          blocks: [
            { t: 'p', html: 'מחרוזת (<code>string</code>) בנויה כמו מערך של <b>תווים</b> (<code>char</code>). גם כאן יש אינדקסים שמתחילים מ־0, ו־<code>Length</code>.' },
            { t: 'code', code: 'string s = "Red Apple";\nConsole.WriteLine(s.Length);   // 9\nConsole.WriteLine(s[0]);       // R' },
            { t: 'array', name: 's', values: ['R', 'e', 'd', ' ', 'A', 'p', 'p', 'l', 'e'], chars: true },
            { t: 'list', items: [
              'גם <b>רווח</b> הוא תו, והוא נספר ב־<code>Length</code>.',
              '<code>s[0]</code> הוא <b>תו</b> (<code>char</code>), לא מחרוזת.',
              'תו כותבים בגרש אחד: <code>\'a\'</code>. מחרוזת כותבים במירכאות: <code>"a"</code>.'
            ] },
            { t: 'warn', html: 'אפשר לקרוא תו, אבל <b>אי אפשר לשנות</b> אותו: <code>s[0] = \'o\';</code> היא שגיאת קומפילציה.' },
            { t: 'q', id: 'S-m1' },
            { t: 'q', id: 'S-c1' }
          ]
        },
        {
          id: 's2', title: 'מעבר על מחרוזת',
          blocks: [
            { t: 'p', html: 'עוברים על מחרוזת בדיוק כמו על מערך. למשל, כמה פעמים מופיעה האות a:' },
            { t: 'code', code: 'string s = "banana";\nint count = 0;\nfor (int i = 0; i < s.Length; i++)\n{\n    if (s[i] == \'a\')\n    {\n        count++;\n    }\n}\nConsole.WriteLine(count);   // 3' },
            { t: 'warn', html: 'משווים תו לתו: <code>s[i] == \'a\'</code>. ההשוואה <code>s[i] == "a"</code> לא מתקמפלת.' },
            { t: 'q', id: 'S-f1' },
            { t: 'q', id: 'S-p1' }
          ]
        },
        {
          id: 's3', title: 'בונים מחרוזת חדשה',
          blocks: [
            { t: 'p', html: 'מכיוון שאי אפשר לשנות מחרוזת, בונים <b>מחרוזת חדשה</b>. מתחילים ממחרוזת ריקה ומוסיפים לה תו בכל סיבוב:' },
            { t: 'code', code: 'string s = "abc";\nstring r = "";\nfor (int i = s.Length - 1; i >= 0; i--)\n{\n    r = r + s[i];\n}\nConsole.WriteLine(r);   // cba' },
            { t: 'warn', html: 'תו ועוד תו הוא <b>מספר</b>, לא מחרוזת: <code>\'a\' + \'b\'</code> נותן 195. כשיש מחרוזת בחיבור, למשל <code>r + s[i]</code>, התוצאה היא מחרוזת.' },
            { t: 'q', id: 'S-r1' },
            { t: 'q', id: 'S-m3' }
          ]
        }
      ]
    }
  ];

  /* ---------- מאגר השאלות ---------- */
  const T = { arrays: 'arrays', strings: 'strings' };
  const questions = [
    /* ===== אמריקאיות ===== */
    { id: 'A-m1', type: 'mcq', topic: T.arrays, prompt: 'מה ערכו של <code>a.Length</code>?', code: 'int[] a = new int[6];',
      options: ['5', '6', '7', '0'], answer: 1, explain: 'יצרנו 6 תאים. האינדקסים הם 0 עד 5, אבל יש 6 תאים.' },
    { id: 'A-m2', type: 'mcq', topic: T.arrays, prompt: 'מה יש בתאים של המערך מיד אחרי השורה הזו?', code: 'int[] a = new int[4];',
      options: ['0 בכל התאים', 'התאים ריקים (null)', 'מספרים אקראיים', 'שגיאת קומפילציה'], answer: 0, explain: 'במערך של int כל תא מתחיל מ־0.' },
    { id: 'A-m3', type: 'mcq', topic: T.arrays, prompt: 'איזו שורה מדפיסה את התא האחרון של המערך <code>a</code>, בכל גודל?',
      options: ['Console.WriteLine(a[a.Length]);', 'Console.WriteLine(a[a.Length - 1]);', 'Console.WriteLine(a[Length - 1]);', 'Console.WriteLine(a[-1]);'], answer: 1, codeOptions: true,
      explain: 'האינדקס האחרון קטן ב־1 מהגודל: <code>a.Length - 1</code>.' },
    { id: 'A-m4', type: 'mcq', topic: T.arrays, prompt: 'מה יקרה כשנריץ את הקוד?', code: 'int[] a = {4, 5, 6};\nConsole.WriteLine(a[3]);',
      options: ['יודפס 6', 'יודפס 0', 'שגיאת קומפילציה', 'התוכנית תעוף בזמן ריצה'], answer: 3,
      explain: 'יש רק אינדקסים 0 עד 2. הקוד מתקמפל, אבל בזמן ריצה נזרקת <code>IndexOutOfRangeException</code>.' },
    { id: 'A-m5', type: 'mcq', topic: T.arrays, prompt: 'מה יודפס?', code: 'int[] a = {7, 2, 9};\nConsole.WriteLine(a);',
      options: ['7 2 9', '729', 'System.Int32[]', 'שגיאת קומפילציה'], answer: 2,
      explain: 'הדפסה של מערך שלם לא מדפיסה את הערכים, אלא את שם הסוג. כדי להדפיס ערכים צריך לולאה.' },
    { id: 'A-m6', type: 'mcq', topic: T.arrays, prompt: 'במציאת מקסימום, איך הכי נכון לאתחל את <code>max</code>?',
      options: ['int max = 0;', 'int max = a[0];', 'int max = a.Length;', 'int max = 1;'], answer: 1, codeOptions: true,
      explain: 'אם כל הערכים שליליים, <code>max = 0</code> ייתן תשובה שגויה. מתחילים מערך שבאמת נמצא במערך.' },
    { id: 'A-m7', type: 'mcq', topic: T.arrays, prompt: 'מה יודפס?', code: 'int[] a = {7, 8};\nint sum = a[0] + a[1];\ndouble avg = sum / a.Length;\nConsole.WriteLine(avg);',
      options: ['7.5', '7', '8', '15'], answer: 1,
      explain: '<code>sum</code> ו־<code>a.Length</code> הם int, ולכן <code>15 / 2</code> הוא חילוק שלם ונותן 7. ההשמה ל־double לא מצילה את השבר.' },
    { id: 'A-m8', type: 'mcq', topic: T.arrays, prompt: 'מה הלולאה מחברת?', code: 'for (int i = 0; i < a.Length; i++)\n{\n    sum = sum + i;\n}',
      options: ['את הערכים שבמערך', 'את האינדקסים 0, 1, 2 וכן הלאה', 'את a.Length', 'כלום, יש שגיאה'], answer: 1,
      explain: '<code>i</code> הוא האינדקס. כדי לחבר ערכים צריך <code>a[i]</code>.' },
    { id: 'S-m1', type: 'mcq', topic: T.strings, prompt: 'מה ערכו של <code>s.Length</code>?', code: 'string s = "Red Apple";',
      options: ['8', '9', '10', '2'], answer: 1, explain: 'יש 8 אותיות ועוד רווח אחד. הרווח הוא תו ונספר.' },
    { id: 'S-m2', type: 'mcq', topic: T.strings, prompt: 'מה הסוג של <code>s[1]</code>?', code: 'string s = "code";',
      options: ['string', 'char', 'int', 'bool'], answer: 1, codeOptions: true, explain: 'תא במחרוזת הוא תו אחד, <code>char</code>.' },
    { id: 'S-m3', type: 'mcq', topic: T.strings, prompt: 'מה יודפס?', code: "Console.WriteLine('a' + 'b');",
      options: ['ab', '195', '"ab"', 'שגיאת קומפילציה'], answer: 1,
      explain: 'תו ועוד תו מחושבים כמספרים: הקוד של \'a\' הוא 97 ושל \'b\' הוא 98, וביחד 195.' },
    { id: 'S-m4', type: 'mcq', topic: T.strings, prompt: 'מה יקרה?', code: 'string s = "hello";\ns[0] = \'H\';',
      options: ['שגיאת קומפילציה', 's יהיה "Hello"', 'התוכנית תעוף בזמן ריצה', 'כלום לא ישתנה'], answer: 0,
      explain: 'במחרוזת אפשר רק לקרוא תווים. השמה ל־<code>s[0]</code> לא מתקמפלת.' },
    { id: 'S-m5', type: 'mcq', topic: T.strings, prompt: 'איך מגיעים לתו האחרון של <code>s</code>?',
      options: ['s[s.Length]', 's[s.Length - 1]', 's.Last', 's[Length]'], answer: 1, codeOptions: true,
      explain: 'בדיוק כמו במערך: האינדקס האחרון הוא <code>Length - 1</code>.' },

    /* ===== נכון / לא נכון ===== */
    { id: 'A-t1', type: 'tf', topic: T.arrays, prompt: 'במערך שנוצר ב־<code>new int[5]</code>, האינדקס של התא האחרון הוא 5.', answer: false,
      explain: 'יש 5 תאים, והאינדקסים שלהם הם 0 עד 4.' },
    { id: 'A-t2', type: 'tf', topic: T.arrays, prompt: 'אחרי שיצרנו מערך, אפשר להגדיל אותו בעזרת <code>a.Length++</code>.', answer: false,
      explain: 'גודל המערך נקבע ביצירה ולא משתנה. את <code>Length</code> אפשר רק לקרוא.' },
    { id: 'A-t3', type: 'tf', topic: T.arrays, prompt: 'כדי לקבל את גודל המערך כותבים <code>a.Length()</code>.', answer: false,
      explain: '<code>Length</code> כותבים בלי סוגריים.' },
    { id: 'A-t4', type: 'tf', topic: T.arrays, prompt: 'השורה <code>a[5] = 3;</code> במערך של 5 תאים לא תתקמפל.', answer: false,
      explain: 'היא מתקמפלת. השגיאה מגיעה רק בזמן ריצה.' },
    { id: 'A-t5', type: 'tf', topic: T.arrays, prompt: 'במערך של int, תא שלא שמנו בו ערך מכיל 0.', answer: true,
      explain: 'זה ערך ברירת המחדל של int.' },
    { id: 'A-t6', type: 'tf', topic: T.arrays, prompt: 'במערך <code>int[]</code> אפשר לשמור גם מספרים וגם מחרוזות.', answer: false,
      explain: 'כל התאים במערך הם מאותו סוג.' },
    { id: 'A-t7', type: 'tf', topic: T.arrays, prompt: 'הלולאה <code>for (int i = 0; i &lt;= a.Length; i++)</code> עוברת על כל התאים בלי בעיה.', answer: false,
      explain: 'בסיבוב האחרון <code>i</code> שווה ל־<code>a.Length</code>, ואין תא כזה.' },
    { id: 'S-t1', type: 'tf', topic: T.strings, prompt: '<code>s[0]</code> היא מחרוזת באורך 1.', answer: false,
      explain: 'זה תו, <code>char</code>.' },
    { id: 'S-t2', type: 'tf', topic: T.strings, prompt: 'רווח נחשב תו ונספר ב־<code>Length</code>.', answer: true,
      explain: 'כל תו נספר, כולל רווחים וסימני פיסוק.' },
    { id: 'S-t3', type: 'tf', topic: T.strings, prompt: 'ב־C# אין הבדל בין <code>\'A\'</code> לבין <code>"A"</code>.', answer: false,
      explain: 'הראשון הוא תו (char), והשני מחרוזת (string).' },

    /* ===== פאזל: סידור שורות ===== */
    { id: 'A-o1', type: 'order', topic: T.arrays, prompt: 'סדרו תוכנית שמדפיסה את ממוצע הציונים:',
      lines: ['int[] a = {80, 95, 70, 88};', 'int sum = 0;', 'for (int i = 0; i < a.Length; i++)', '{', '    sum = sum + a[i];', '}', 'double avg = (double)sum / a.Length;', 'Console.WriteLine(avg);'],
      swaps: [], explain: 'קודם המערך והצובר, אחר כך הלולאה, ורק אחריה החישוב וההדפסה.' },
    { id: 'A-o2', type: 'order', topic: T.arrays, prompt: 'סדרו קוד שמוצא את המקסימום ואת המקום שלו:',
      lines: ['int max = a[0];', 'int place = 0;', 'for (int i = 1; i < a.Length; i++)', '{', '    if (a[i] > max)', '    {', '        max = a[i];', '        place = i;', '    }', '}', 'Console.WriteLine(max + " " + place);'],
      swaps: [[0, 1], [6, 7]], explain: 'מאתחלים לתא הראשון, ועוברים מהתא השני. כשמוצאים ערך גדול יותר, מעדכנים גם את הערך וגם את המקום.' },
    { id: 'A-o3', type: 'order', topic: T.arrays, prompt: 'סדרו קוד שקולט 5 מספרים למערך:',
      lines: ['int[] a = new int[5];', 'for (int i = 0; i < a.Length; i++)', '{', '    a[i] = int.Parse(Console.ReadLine());', '}'],
      swaps: [], explain: 'קודם יוצרים את המערך, ואז קולטים ערך לכל תא.' },
    { id: 'S-o1', type: 'order', topic: T.strings, prompt: 'סדרו תוכנית שסופרת כמה פעמים מופיעה האות a:',
      lines: ['string s = Console.ReadLine();', 'int count = 0;', 'for (int i = 0; i < s.Length; i++)', '{', "    if (s[i] == 'a')", '    {', '        count++;', '    }', '}', 'Console.WriteLine(count);'],
      swaps: [[0, 1]], explain: 'המונה מתאפס לפני הלולאה ומודפס אחריה.' },
    { id: 'S-o2', type: 'order', topic: T.strings, prompt: 'סדרו קוד שהופך מחרוזת:',
      lines: ['string r = "";', 'for (int i = s.Length - 1; i >= 0; i--)', '{', '    r = r + s[i];', '}', 'Console.WriteLine(r);'],
      swaps: [], explain: 'מתחילים ממחרוזת ריקה ומוסיפים את התווים מהסוף להתחלה.' },

    /* ===== מה יודפס? ===== */
    { id: 'A-p1', type: 'output', topic: T.arrays, code: 'int[] a = {4, 7, 1, 9};\nConsole.WriteLine(a[1] + a[3]);', answer: '16',
      explain: '<code>a[1]</code> הוא 7 ו־<code>a[3]</code> הוא 9.' },
    { id: 'A-p2', type: 'output', topic: T.arrays, code: 'int[] a = {5, 3, 8, 6};\nfor (int i = a.Length - 1; i >= 0; i--)\n{\n    Console.Write(a[i] + " ");\n}', answer: '6 8 3 5',
      explain: 'הלולאה מתחילה באינדקס 3 ויורדת עד 0.' },
    { id: 'A-p3', type: 'output', topic: T.arrays, code: 'int[] a = {2, 9, 4, 7, 5};\nint count = 0;\nfor (int i = 0; i < a.Length; i++)\n{\n    if (a[i] > 4)\n    {\n        count++;\n    }\n}\nConsole.WriteLine(count);', answer: '3',
      explain: 'הערכים הגדולים מ־4 הם 9, 7 ו־5. ה־4 עצמו לא נספר, כי התנאי הוא "גדול מ".' },
    { id: 'A-p4', type: 'output', topic: T.arrays, code: 'int[] a = new int[4];\nfor (int i = 0; i < a.Length; i++)\n{\n    a[i] = i * 3;\n}\nConsole.WriteLine(a[2] + a[3]);', answer: '15',
      explain: 'המערך הוא {0, 3, 6, 9}, ו־6 + 9 = 15.' },
    { id: 'A-p5', type: 'output', topic: T.arrays, code: 'int[] a = {10, 20, 30, 40, 50};\nfor (int i = 0; i < a.Length; i += 2)\n{\n    Console.Write(a[i] + ",");\n}', answer: '10,30,50,',
      hint: 'הקלידו בדיוק, כולל הפסיקים.', explain: 'הקפיצה היא 2, ולכן מודפסים האינדקסים 0, 2 ו־4.' },
    { id: 'A-p6', type: 'output', topic: T.arrays, code: 'int[] a = {1, 2, 3, 4};\nfor (int i = 1; i < a.Length; i++)\n{\n    a[i] = a[i - 1] + a[i];\n}\nConsole.WriteLine(a[3]);', answer: '10',
      explain: 'כל תא מקבל את עצמו ועוד התא שלפניו, שכבר עודכן: {1, 3, 6, 10}.' },
    { id: 'S-p1', type: 'output', topic: T.strings, code: 'string s = "Lemon";\nConsole.WriteLine(s.Length + " " + s[2]);', answer: '5 m',
      explain: 'יש 5 תווים, והתו באינדקס 2 הוא m.' },
    { id: 'S-p2', type: 'output', topic: T.strings, code: "string s = \"banana\";\nint count = 0;\nfor (int i = 0; i < s.Length; i++)\n{\n    if (s[i] == 'a')\n    {\n        count++;\n    }\n}\nConsole.WriteLine(count);", answer: '3',
      explain: 'ב־banana יש שלוש פעמים a.' },
    { id: 'S-p3', type: 'output', topic: T.strings, code: 'string s = "abc";\nstring r = "";\nfor (int i = s.Length - 1; i >= 0; i--)\n{\n    r = r + s[i];\n}\nConsole.WriteLine(r);', answer: 'cba',
      explain: 'מוסיפים את התווים מהסוף להתחלה.' },
    { id: 'S-p4', type: 'output', topic: T.strings, code: 'string s = "Hello";\nConsole.WriteLine(s[0] + s[4]);', answer: '183',
      explain: 'תו ועוד תו מחושבים כמספרים: H הוא 72 ו־o הוא 111. מלכודת!' },

    /* ===== השלמת קוד ===== */
    { id: 'A-f1', type: 'fill', topic: T.arrays, prompt: 'השלימו לולאה שעוברת על <b>כל</b> התאים:',
      code: 'for (int i = [[0]]; i [[1]] a.Length; i++)',
      blanks: [{ options: ['0', '1', '-1'], answer: '0' }, { options: ['<', '<=', '>'], answer: '<' }],
      explain: 'מתחילים מאינדקס 0 ומפסיקים לפני <code>a.Length</code>.' },
    { id: 'A-f2', type: 'fill', topic: T.arrays, prompt: 'השלימו לולאה שעוברת מהתא האחרון לראשון:',
      code: 'for (int i = a.Length [[0]]; i [[1]] 0; i--)',
      blanks: [{ options: ['- 1', '+ 1', '(בלי כלום)'], answer: '- 1' }, { options: ['>=', '>', '<'], answer: '>=' }],
      explain: 'מתחילים ב־<code>a.Length - 1</code> וממשיכים כל עוד <code>i &gt;= 0</code>, כדי לא לפספס את התא הראשון.' },
    { id: 'A-f3', type: 'fill', topic: T.arrays, prompt: 'השלימו את עדכון המקסימום:',
      code: 'if (a[i] [[0]] max)\n{\n    max = [[1]];\n}',
      blanks: [{ options: ['>', '<', '=='], answer: '>' }, { options: ['a[i]', 'i', 'a.Length'], answer: 'a[i]' }],
      explain: 'אם הערך הנוכחי גדול יותר, הוא המקסימום החדש. שומרים את הערך, לא את האינדקס.' },
    { id: 'A-f4', type: 'fill', topic: T.arrays, prompt: 'השלימו כך שהממוצע יחושב עם שבר:',
      code: 'double avg = [[0]] / a.Length;',
      blanks: [{ options: ['(double)sum', 'sum', '(int)sum'], answer: '(double)sum' }],
      explain: 'בלי ההמרה זה חילוק שלם.' },
    { id: 'A-f5', type: 'fill', topic: T.arrays, prompt: 'השלימו את ספירת הספרות:',
      code: 'int d = n % 10;\ncount[[[0]]]++;',
      blanks: [{ options: ['d', 'n', 'i'], answer: 'd' }],
      explain: 'הספרה עצמה היא האינדקס של המונה שלה.' },
    { id: 'S-f1', type: 'fill', topic: T.strings, prompt: 'השלימו ספירה של רווחים:',
      code: 'if (s[i] == [[0]])\n{\n    count++;\n}',
      blanks: [{ options: ["' '", '" "', "''"], answer: "' '" }],
      explain: '<code>s[i]</code> הוא תו, ולכן משווים לתו בגרש אחד.' },

    /* ===== מה יש בתא? ===== */
    { id: 'A-c1', type: 'cell', topic: T.arrays, mode: 'value', name: 'a', start: [0, 0, 0, 0, 0], ask: 3,
      code: 'int[] a = new int[5];\na[1] = 4;\na[3] = a[1] * 2;\na[1] = a[1] + 1;', final: [0, 5, 0, 8, 0],
      explain: '<code>a[3]</code> קיבל 4 × 2 = 8. השינוי המאוחר של <code>a[1]</code> לא משפיע עליו.' },
    { id: 'A-c2', type: 'cell', topic: T.arrays, mode: 'tap', name: 'a', start: [3, 9, 4, 9, 1], answer: 1,
      prompt: 'על איזה תא יצביע <code>place</code> בסוף?',
      code: 'int max = a[0];\nint place = 0;\nfor (int i = 1; i < a.Length; i++)\n{\n    if (a[i] > max)\n    {\n        max = a[i];\n        place = i;\n    }\n}',
      explain: 'התנאי הוא "גדול מ" ולא "גדול או שווה", ולכן ה־9 השני לא מחליף את הראשון.' },
    { id: 'A-c3', type: 'cell', topic: T.arrays, mode: 'value', name: 'a', start: [0, 0, 0, 0, 0], ask: 1,
      code: 'int[] a = new int[5];\nfor (int i = 0; i < a.Length; i++)\n{\n    a[i] = a.Length - i;\n}', final: [5, 4, 3, 2, 1],
      explain: 'בסיבוב שבו i = 1, התא מקבל 5 − 1 = 4.' },
    { id: 'A-c4', type: 'cell', topic: T.arrays, mode: 'value', name: 'count', start: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0], ask: 1,
      code: 'int[] count = new int[10];\nint n = 51141;\nwhile (n > 0)\n{\n    count[n % 10]++;\n    n = n / 10;\n}', final: [0, 3, 0, 0, 1, 1, 0, 0, 0, 0],
      explain: 'הספרה 1 מופיעה ב־51141 שלוש פעמים.' },
    { id: 'S-c1', type: 'cell', topic: T.strings, mode: 'tap', name: 's', start: ['S', 'T', 'U', 'D', 'Y'], chars: true, answer: 2,
      prompt: 'הקישו על התא שבו <code>s[i] == \'U\'</code>.', code: 'string s = "STUDY";',
      explain: 'U נמצא באינדקס 2. הספירה מתחילה מ־0.' },
    { id: 'S-c2', type: 'cell', topic: T.strings, mode: 'value', name: 's', start: ['R', 'e', 'd', ' ', 'A', 'p', 'p', 'l', 'e'], chars: true, ask: 4, hideAsk: true,
      code: 'string s = "Red Apple";', final: ['R', 'e', 'd', ' ', 'A', 'p', 'p', 'l', 'e'],
      explain: 'באינדקס 3 יש רווח, ולכן באינדקס 4 נמצא A.' },

    /* ===== ציד באגים ===== */
    { id: 'A-b1', type: 'bug', topic: T.arrays, prompt: 'הקוד אמור לחבר את כל התאים, אבל עף בזמן ריצה. הקישו על השורה הבעייתית.',
      lines: ['int[] a = {4, 8, 1};', 'int sum = 0;', 'for (int i = 0; i <= a.Length; i++)', '{', '    sum = sum + a[i];', '}'], bug: [2],
      explain: '<code>&lt;=</code> מוסיף סיבוב שבו <code>i == a.Length</code>. צריך <code>&lt;</code>.' },
    { id: 'A-b2', type: 'bug', topic: T.arrays, prompt: 'הקוד צריך למצוא את הטמפרטורה הגבוהה, אבל מדפיס 0. הקישו על השורה הבעייתית.',
      lines: ['int[] t = {-5, -2, -9};', 'int max = 0;', 'for (int i = 0; i < t.Length; i++)', '{', '    if (t[i] > max)', '    {', '        max = t[i];', '    }', '}', 'Console.WriteLine(max);'], bug: [1],
      explain: 'כל הטמפרטורות שליליות, ואף אחת לא גדולה מ־0. צריך <code>int max = t[0];</code>.' },
    { id: 'A-b3', type: 'bug', topic: T.arrays, prompt: 'הקוד צריך להדפיס את כל התאים, אבל אחד חסר. הקישו על השורה הבעייתית.',
      lines: ['int[] a = {7, 3, 5};', 'for (int i = 1; i < a.Length; i++)', '{', '    Console.WriteLine(a[i]);', '}'], bug: [1],
      explain: 'הלולאה מתחילה מ־1 ומדלגת על <code>a[0]</code>.' },
    { id: 'A-b4', type: 'bug', topic: T.arrays, prompt: 'הממוצע של 3 ו־4 יוצא 3 ולא 3.5. הקישו על השורה הבעייתית.',
      lines: ['int[] a = {3, 4};', 'int sum = 0;', 'for (int i = 0; i < a.Length; i++)', '{', '    sum = sum + a[i];', '}', 'double avg = sum / a.Length;'], bug: [6],
      explain: 'חילוק של int ב־int הוא חילוק שלם. צריך <code>(double)sum / a.Length</code>.' },
    { id: 'A-b5', type: 'bug', topic: T.arrays, prompt: 'החיפוש מוצא את x רק כשהוא בתא האחרון. הקישו על השורה הבעייתית.',
      lines: ['bool found = false;', 'for (int i = 0; i < a.Length; i++)', '{', '    if (a[i] == x)', '        found = true;', '    else', '        found = false;', '}'], bug: [5, 6],
      explain: 'ה־else מוחק תוצאה שכבר נמצאה. אחרי שמצאנו, לא מחזירים ל־false.' },
    { id: 'S-b1', type: 'bug', topic: T.strings, prompt: 'הקוד לא מתקמפל. הקישו על השורה הבעייתית.',
      lines: ['string s = "hello";', 'int count = 0;', 'for (int i = 0; i < s.Length; i++)', '{', '    if (s[i] == "l")', '    {', '        count++;', '    }', '}'], bug: [4],
      explain: 'משווים תו למחרוזת. צריך <code>\'l\'</code> בגרש אחד.' },
    { id: 'S-b2', type: 'bug', topic: T.strings, prompt: 'הקוד צריך להדפיס את התו האחרון, אבל עף. הקישו על השורה הבעייתית.',
      lines: ['string s = Console.ReadLine();', 'Console.WriteLine(s.Length);', 'Console.WriteLine(s[s.Length]);'], bug: [2],
      explain: 'התו האחרון הוא <code>s[s.Length - 1]</code>.' },

    /* ===== מעקב צעד אחר צעד ===== */
    { id: 'A-r1', type: 'trace', topic: T.arrays, prompt: 'מלאו את ערכו של <code>sum</code> בסוף כל סיבוב:',
      code: 'int[] a = {3, 5, 2, 6};\nint sum = 0;\nfor (int i = 0; i < a.Length; i++)\n{\n    sum = sum + a[i];\n}',
      cols: ['i', 'a[i]', 'sum'], rows: [[0, 3, 3], [1, 5, 8], [2, 2, 10], [3, 6, 16]], askCol: 2,
      explain: 'בכל סיבוב מוסיפים ל־sum את הערך שבתא הנוכחי.' },
    { id: 'A-r2', type: 'trace', topic: T.arrays, prompt: 'מלאו את ערכו של <code>max</code> בסוף כל סיבוב:',
      code: 'int[] a = {4, 1, 6, 3, 8};\nint max = a[0];\nfor (int i = 1; i < a.Length; i++)\n{\n    if (a[i] > max)\n    {\n        max = a[i];\n    }\n}',
      cols: ['i', 'a[i]', 'max'], rows: [[1, 1, 4], [2, 6, 6], [3, 3, 6], [4, 8, 8]], askCol: 2,
      explain: 'max משתנה רק כשמגיעים לערך גדול ממנו.' },
    { id: 'S-r1', type: 'trace', topic: T.strings, prompt: 'מלאו את ערכה של <code>r</code> בסוף כל סיבוב:',
      code: 'string s = "dog";\nstring r = "";\nfor (int i = s.Length - 1; i >= 0; i--)\n{\n    r = r + s[i];\n}',
      cols: ['i', 's[i]', 'r'], rows: [[2, 'g', 'g'], [1, 'o', 'go'], [0, 'd', 'god']], askCol: 2,
      explain: 'בכל סיבוב מוסיפים תו אחד לסוף של r.' },

    /* ===== התאמה ===== */
    { id: 'A-x1', type: 'match', topic: T.arrays, prompt: 'התאימו כל קוד למה שהוא אומר:',
      pairs: [['a.Length', 'מספר התאים'], ['a[0]', 'התא הראשון'], ['a[a.Length - 1]', 'התא האחרון'], ['new int[5]', '5 תאים עם 0'], ['a[i]', 'הערך בתא שבאינדקס i']],
      explain: 'אלה חמשת הביטויים הכי נפוצים בעבודה עם מערכים.' },
    { id: 'A-x2', type: 'match', topic: T.arrays, prompt: 'התאימו כל טעות לתוצאה שלה:',
      pairs: [['a[a.Length]', 'קריסה בזמן ריצה'], ['sum / a.Length', 'השבר הולך לאיבוד'], ['int max = 0;', 'שגוי כשהכול שלילי'], ['i <= a.Length', 'סיבוב אחד יותר מדי']],
      explain: 'אלה ארבע הטעויות הכי נפוצות במטלה.' },
    { id: 'S-x1', type: 'match', topic: T.strings, prompt: 'התאימו כל קוד למה שהוא אומר:',
      pairs: [['s.Length', 'מספר התווים'], ['s[0]', 'התו הראשון'], ["'a'", 'תו (char)'], ['"a"', 'מחרוזת באורך 1'], ['r = r + s[i]', 'הוספת תו לסוף']],
      explain: 'תו כותבים בגרש אחד, ומחרוזת במירכאות.' }
  ];

  /* ---------- כרטיסיות חזרה ---------- */
  const cards = [
    { topic: T.arrays, front: 'איך יוצרים מערך של 5 מספרים שלמים?', back: 'כל התאים מתחילים מ־0.', code: 'int[] a = new int[5];' },
    { topic: T.arrays, front: 'מה האינדקס של התא הראשון? ושל האחרון?', back: 'הראשון 0, האחרון a.Length - 1.', code: 'a[0]\na[a.Length - 1]' },
    { topic: T.arrays, front: 'איך מקבלים את מספר התאים?', back: 'Length, בלי סוגריים.', code: 'a.Length' },
    { topic: T.arrays, front: 'לולאה שעוברת על כל התאים', back: 'מ־0, וכל עוד קטן מ־Length.', code: 'for (int i = 0; i < a.Length; i++)' },
    { topic: T.arrays, front: 'מה ההבדל בין i לבין a[i]?', back: 'i הוא האינדקס (המקום). a[i] הוא הערך שבתא.' },
    { topic: T.arrays, front: 'מה קורה כשניגשים לאינדקס שלא קיים?', back: 'הקוד מתקמפל, אבל בזמן ריצה נזרקת IndexOutOfRangeException.' },
    { topic: T.arrays, front: 'איך מחשבים ממוצע עם שבר?', back: 'ממירים את הסכום ל־double לפני החילוק.', code: 'double avg = (double)sum / a.Length;' },
    { topic: T.arrays, front: 'מאיזה ערך מתחיל max?', back: 'מהתא הראשון, לא מ־0.', code: 'int max = a[0];' },
    { topic: T.arrays, front: 'מה הסימן המוסכם ל"לא נמצא" בחיפוש?', back: '‎-1, כי אין אינדקס שלילי.' },
    { topic: T.arrays, front: 'מה זה מערך מונים?', back: 'מערך שבו הערך הנספר הוא האינדקס.', code: 'count[d]++;' },
    { topic: T.strings, front: 'מה הסוג של s[i]?', back: 'char, תו אחד.' },
    { topic: T.strings, front: 'אפשר לשנות תו במחרוזת?', back: 'לא. s[0] = \'x\' היא שגיאת קומפילציה. בונים מחרוזת חדשה.' },
    { topic: T.strings, front: 'מה מדפיס \'a\' + \'b\'?', back: '195. תו ועוד תו הם מספרים.' },
    { topic: T.strings, front: 'איך משווים תו?', back: 'לתו בגרש אחד.', code: "if (s[i] == 'a')" }
  ];

  /* ---------- מחוללי תרגול אינסופי ---------- */
  const rnd = (a, b) => a + Math.floor(Math.random() * (b - a + 1));
  const arr = (n, a, b) => Array.from({ length: n }, () => rnd(a, b));
  const lit = (v) => '{' + v.join(', ') + '}';
  const pick = (xs) => xs[Math.floor(Math.random() * xs.length)];

  const generators = [
    { id: 'g-sum', title: 'סכום', make() {
      const v = arr(rnd(4, 6), 1, 20); const s = v.reduce((x, y) => x + y, 0);
      return { type: 'output', topic: T.arrays, code: `int[] a = ${lit(v)};\nint sum = 0;\nfor (int i = 0; i < a.Length; i++)\n{\n    sum = sum + a[i];\n}\nConsole.WriteLine(sum);`, answer: String(s), explain: `${v.join(' + ')} = ${s}` };
    } },
    { id: 'g-two', title: 'גישה לתאים', make() {
      const v = arr(rnd(4, 6), 1, 15); const i = rnd(0, v.length - 1); let j = rnd(0, v.length - 1); if (j === i) j = (i + 1) % v.length;
      const op = pick(['+', '-', '*']); const r = op === '+' ? v[i] + v[j] : op === '-' ? v[i] - v[j] : v[i] * v[j];
      return { type: 'output', topic: T.arrays, code: `int[] a = ${lit(v)};\nConsole.WriteLine(a[${i}] ${op} a[${j}]);`, answer: String(r), explain: `a[${i}] = ${v[i]}, a[${j}] = ${v[j]}` };
    } },
    { id: 'g-count', title: 'מונה', make() {
      const v = arr(rnd(5, 7), 1, 20); const x = rnd(5, 15); const op = pick(['>', '>=', '<']);
      const ok = (y) => op === '>' ? y > x : op === '>=' ? y >= x : y < x; const c = v.filter(ok).length;
      return { type: 'output', topic: T.arrays, code: `int[] a = ${lit(v)};\nint count = 0;\nfor (int i = 0; i < a.Length; i++)\n{\n    if (a[i] ${op} ${x})\n    {\n        count++;\n    }\n}\nConsole.WriteLine(count);`, answer: String(c), explain: `הערכים שעומדים בתנאי: ${v.filter(ok).join(', ') || 'אין'}` };
    } },
    { id: 'g-fill', title: 'מילוי בלולאה', make() {
      const n = rnd(4, 6), k = rnd(2, 5), c = rnd(0, 4); const fin = Array.from({ length: n }, (_, i) => i * k + c); const ask = rnd(1, n - 1);
      return { type: 'cell', topic: T.arrays, mode: 'value', name: 'a', start: Array(n).fill(0), ask, final: fin,
        code: `int[] a = new int[${n}];\nfor (int i = 0; i < a.Length; i++)\n{\n    a[i] = i * ${k} + ${c};\n}`, explain: `${ask} × ${k} + ${c} = ${fin[ask]}` };
    } },
    { id: 'g-place', title: 'מקום המקסימום', make() {
      const v = arr(rnd(5, 6), 1, 9); let m = v[0], p = 0; for (let i = 1; i < v.length; i++) if (v[i] > m) { m = v[i]; p = i; }
      return { type: 'cell', topic: T.arrays, mode: 'tap', name: 'a', start: v, answer: p, prompt: 'על איזה תא יצביע <code>place</code> בסוף?',
        code: 'int max = a[0];\nint place = 0;\nfor (int i = 1; i < a.Length; i++)\n{\n    if (a[i] > max)\n    {\n        max = a[i];\n        place = i;\n    }\n}', explain: `המקסימום הוא ${m}, והמופע הראשון שלו באינדקס ${p}.` };
    } },
    { id: 'g-trace', title: 'מעקב מקסימום', make() {
      const v = arr(5, 1, 20); let m = v[0]; const rows = []; for (let i = 1; i < v.length; i++) { if (v[i] > m) m = v[i]; rows.push([i, v[i], m]); }
      return { type: 'trace', topic: T.arrays, prompt: 'מלאו את ערכו של <code>max</code> בסוף כל סיבוב:', code: `int[] a = ${lit(v)};\nint max = a[0];\nfor (int i = 1; i < a.Length; i++)\n{\n    if (a[i] > max)\n    {\n        max = a[i];\n    }\n}`,
        cols: ['i', 'a[i]', 'max'], rows, askCol: 2, explain: 'max משתנה רק כשמגיעים לערך גדול ממנו.' };
    } },
    { id: 'g-rev', title: 'הדפסה הפוכה', make() {
      const v = arr(rnd(4, 5), 1, 30);
      return { type: 'output', topic: T.arrays, hint: 'הקלידו בדיוק, כולל הפסיקים.', code: `int[] a = ${lit(v)};\nfor (int i = a.Length - 1; i >= 0; i--)\n{\n    Console.Write(a[i] + ",");\n}`, answer: v.slice().reverse().join(',') + ',', explain: 'מהאינדקס האחרון אל 0.' };
    } },
    { id: 'g-avg', title: 'ממוצע', make() {
      const v = arr(4, 50, 100); const s = v.reduce((x, y) => x + y, 0); const cast = Math.random() < 0.6;
      const r = cast ? s / 4 : Math.trunc(s / 4);
      return { type: 'output', topic: T.arrays, code: `int[] a = ${lit(v)};\nint sum = 0;\nfor (int i = 0; i < a.Length; i++)\n{\n    sum = sum + a[i];\n}\ndouble avg = ${cast ? '(double)sum' : 'sum'} / a.Length;\nConsole.WriteLine(avg);`, answer: String(r),
        explain: cast ? `${s} / 4 = ${r}` : `בלי (double) זה חילוק שלם: ${s} / 4 = ${r}` };
    } },
    { id: 'g-last', title: 'מהסוף', make() {
      const v = arr(rnd(4, 6), 1, 40); const k = rnd(1, 3);
      return { type: 'output', topic: T.arrays, code: `int[] a = ${lit(v)};\nConsole.WriteLine(a[a.Length - ${k}]);`, answer: String(v[v.length - k]), explain: `a.Length הוא ${v.length}, ולכן זה a[${v.length - k}].` };
    } },
    { id: 'g-digits', title: 'מערך מונים', make() {
      const n = rnd(1000, 99999); const ds = String(n).split(''); const d = +pick(ds); const c = ds.filter((x) => +x === d).length;
      return { type: 'output', topic: T.arrays, code: `int[] count = new int[10];\nint n = ${n};\nwhile (n > 0)\n{\n    count[n % 10]++;\n    n = n / 10;\n}\nConsole.WriteLine(count[${d}]);`, answer: String(c), explain: `הספרה ${d} מופיעה ב־${n} ${c === 1 ? 'פעם אחת' : c + ' פעמים'}.` };
    } },
    { id: 'g-revstr', title: 'היפוך מחרוזת', make() {
      const w = pick(['code', 'array', 'loop', 'index', 'level', 'stats', 'drawer', 'pixel', 'robot', 'tiger']);
      return { type: 'output', topic: T.strings, code: `string s = "${w}";\nstring r = "";\nfor (int i = s.Length - 1; i >= 0; i--)\n{\n    r = r + s[i];\n}\nConsole.WriteLine(r);`, answer: w.split('').reverse().join(''), explain: 'מוסיפים את התווים מהסוף להתחלה.' };
    } },
    { id: 'g-char', title: 'ספירת תו', make() {
      const w = pick(['banana', 'mississippi', 'abracadabra', 'programming', 'letter', 'assessment', 'coffee', 'lemon']);
      const ch = pick(Array.from(new Set(w.split('')))); const c = w.split('').filter((x) => x === ch).length;
      return { type: 'output', topic: T.strings, code: `string s = "${w}";\nint count = 0;\nfor (int i = 0; i < s.Length; i++)\n{\n    if (s[i] == '${ch}')\n    {\n        count++;\n    }\n}\nConsole.WriteLine(count);`, answer: String(c), explain: `ב־${w} התו ${ch} מופיע ${c} פעמים.` };
    } },
    { id: 'g-idx', title: 'תו באינדקס', make() {
      const w = pick(['StudyMode', 'Arrays', 'Console', 'Program', 'Lemon', 'string']); const i = rnd(0, w.length - 1);
      return { type: 'output', topic: T.strings, code: `string s = "${w}";\nConsole.WriteLine(s[${i}]);`, answer: w[i], explain: `ספירה מ־0: האינדקס ${i} הוא ${w[i]}.` };
    } }
  ];

  const TYPE_NAMES = {
    mcq: 'אמריקאית', tf: 'נכון / לא נכון', order: 'פאזל: סידור קוד', output: 'מה יודפס?', fill: 'השלמת קוד',
    cell: 'מה יש בתא?', bug: 'ציד באגים', trace: 'מעקב צעד אחר צעד', match: 'התאמה'
  };

  window.STUDY_CONTENT = { unit: { id: 'cs10', title: 'מדעי המחשב י׳', subtitle: 'מערכים ומחרוזות ב־C#' }, lessons, questions, cards, generators, TYPE_NAMES };
})();
