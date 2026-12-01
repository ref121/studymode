# StudyMode

אתר תרגול עצמי (PWA) לתלמידי מדעי המחשב: https://studymode.co.il
אין התחברות, אין שרת ואין איסוף מידע. ההתקדמות נשמרת רק במכשיר. התלמיד מקליד קוד כיתה ומתרגל.

```bash
python3 tools/authoring/grade8.py         # בונה את מאגר כיתה ח' (וכך grade10.py)
python3 tools/verify.py --strict          # בודק כל שאלה (Python, Turtle, dotnet) ובונה את site/content/
python3 -m unittest discover -s tests     # תשובות שגויות חייבות להיכשל
python3 tests/e2e_phone.py                # בדיקה בגודל טלפון + צילומי מסך (Playwright)
python3 -m http.server -d site 8000       # להריץ מקומית (אחרי verify)
```

- הוספת כיתה: קובץ חדש ב־`content/`.
- הגרסה הקודמת של האתר (C#, P07) נמצאת ב־`legacy/` עד שהתוכן שלה יעבור לפלטפורמה.
- פרטים: [`docs/CONTEXT.md`](docs/CONTEXT.md).
