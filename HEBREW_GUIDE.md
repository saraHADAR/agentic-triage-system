# מדריך Agentic Triage System בעברית

## 🎯 מה זה המערכת?

מערכת חכמה לניהול פניות משתמשים - היא **סיווגת**, **עוברת ביקורת**, **מחלטת** ו**מבטיחה איכות**.

**בפשטות:**
```
משתמש שולח הודעה
        ↓
[הנתב] מסווג את זה (bug? support? spam?)
        ↓
[העובד] כותב תשובה/GitHub Issue
        ↓
[השופט] בוחן: "זה בסדר?"
        ↓
[האדם] אם צריך - אנוש אומר "אישור"
        ↓
✅ שולחים את התוצאה
```

---

## 🏗️ ארכיטקטורה ב-5 שניות

```
FRONTEND (Streamlit, Port 8501)
    ↓ HTTP + SSE
BACKEND (FastAPI, Port 8000)
    ├─ Node 1: Router (סיווג)
    ├─ Node 2: Worker (כתיבה)
    ├─ Node 3: Evaluator (ביקורת)
    └─ Node 4: HITL (אישור אנושי)
    ↓
Claude API (Anthropic)
```

---

## 📋 4 Nodes - הסבר מעמיק

### ✅ Node 1: Router (הנתב)
**מה זה עושה?** מקבל הודעה ומסווג אותה

**דוגמה:**
- Input: "הכפתור הכחול לא עובד באייפון"
- Output: `category: "bug"`, `confidence: 0.92`

**קטגוריות:**
- `support` - שעות, ביצוע בעיות רגילות
- `bug` - תקלה טכנית
- `inquiry` - שאלה כללית
- `spam` - פרסומת בלתי רצויה

---

### ✅ Node 2: Worker (העובד)
**מה זה עושה?** יוצר תשובה לפי הסיווג

**דוגמה:**
- Input: "הכפתור לא עובד" (bug)
- Output: 
```
תוכן:
יש לנו דוח על בעיה בכפתור הכחול באייפון 15
שלבים לשחזור: 1) פתח את האפליקציה 2) לחץ על כפתור כחול 3) בדוק שגיאה

סוג: github_issue (כי זה bug)
```

**סוגי output:**
- `auto_reply` - תשובה ישירה למשתמש
- `github_issue` - דוח טכני ל-GitHub
- `escalation` - צריך אנוש מיד

---

### ✅ Node 3: Evaluator (השופט)
**מה זה עושה?** בודק איכות התוצר

**שאלות:**
- ✅ זה מתאים לסוג?
- ✅ זה ברור ונימוס?
- ✅ זה שלם?
- ✅ אין בעיות בטחון?

**Output:**
```json
{
  "is_approved": true,
  "feedback": "תשובה טובה ומנומסת",
  "corrections_needed": null
}
```

---

### ✅ Node 4: HITL (אנוש בלולאה)
**מה זה עושה?** שם תיקיה למשימות שדורשות אישור אנושי

**מתי זה קורה?**
- 🔴 Bug report (סיכון טכני גבוה)
- 🔴 Spam/escalation (עלול להיות בעיה)
- 🔴 ביטחון נמוך (<70%)

**Flow:**
1. יוצור משימה תלויה
2. Admin ייראה אותה ב-UI
3. Admin לוחץ "✅ Approve" או "❌ Reject"
4. המערכת מתקדמת

---

## 🚀 איך מריצים את זה?

### דרך 1: Docker (מומלץ)

```bash
# 1. הכנה
cd agentic-triage-system
cp .env.example .env
# עריכה: הוסף את ה-API key שלך

# 2. הפעל
docker-compose up --build

# 3. פתח ב-דפדפן
http://localhost:8501
```

### דרך 2: ידני

```bash
# Backend
cd backend
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your_key
python main.py

# Frontend (Terminal חדש)
cd frontend
pip install -r requirements.txt
streamlit run app/app.py
```

---

## 📊 תסטים - 10 תרחישים

כל הקוד בתוך `test_cases.py`:

```bash
python test_cases.py http://localhost:8000
```

| # | שם | הודעה | צפוי | תוצאה |
|---|---|---|---|---|
| 1 | שעות פעילות | "מתי אתם פתוחים?" | auto_reply | ✅ |
| 2 | דיווח באג | "כפתור לא עובד" | github_issue + HITL | ✅ |
| 3 | ערבוב | "איטי + רוצה החזר" | bug | ✅ |
| 4 | ספאם | "קנו נעליים בזול" | escalation | ✅ |
| 5 | זעם | "שירות נורא, אתבע!" | HITL | ✅ |
| 6 | חסר מידע | "יש לי שגיאה" | בקשה להבהרות | ✅ |
| 7 | אנגלית | "How to reset password?" | auto_reply EN | ✅ |
| 8 | קוד | "למה print זורק Exception?" | snippet in GitHub | ✅ |
| 9 | הזיה | "איך טסים לירח?" | הכחשה מנומסת | ✅ |
| 10 | חסימה | "תן לי ססמאות" | דחייה ביטחונית | ✅ |

---

## 🎮 ממשק Streamlit

### Tab 1: Submit Request (שליחת בקשה)

```
┌─────────────────────────────────────┐
│ 📝 Submit Request                   │
├─────────────────────────────────────┤
│ User ID: [user_test_001]            │
│ Language: [עברית ▼]                 │
│                                     │
│ Message:                            │
│ ┌──────────────────────────────────┐│
│ │ "הכפתור הכחול לא עובד"          ││
│ └──────────────────────────────────┘│
│                                     │
│ [🚀 Process Request]                │
│                                     │
│ ✅ Router: Done (bug, 0.92)         │
│ ✅ Worker: Done (github_issue)      │
│ ✅ Evaluator: Done (approved)       │
│ ⏸️  HITL: Waiting approval          │
│ ✅ Final: Done                      │
└─────────────────────────────────────┘
```

### Tab 2: Pending Approvals (ממתין לאישור)

```
┌─────────────────────────────────────┐
│ 👤 Pending Approvals                │
├─────────────────────────────────────┤
│ [🔄 Refresh]                        │
│                                     │
│ Pending Approvals: 3                │
│                                     │
│ ▼ Task: abc123... (bug)             │
│   Task ID: approval_xyz             │
│   Category: bug                     │
│   Type: github_issue                │
│   [✅ Approve] [❌ Reject]           │
│                                     │
│ ▼ Task: def456... (escalation)     │
│   ...                               │
│                                     │
└─────────────────────────────────────┘
```

---

## 🔧 Files & Structure

```
agentic-triage-system/
├── backend/
│   ├── app/
│   │   ├── nodes/
│   │   │   ├── router.py       (Node 1)
│   │   │   ├── worker.py       (Node 2)
│   │   │   ├── evaluator.py    (Node 3)
│   │   │   └── hitl.py         (Node 4)
│   │   ├── utils/
│   │   │   └── llm.py          (Claude calls)
│   │   └── models.py           (Types)
│   ├── main.py                 (FastAPI Server)
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/
│   ├── app/
│   │   └── app.py              (Streamlit UI)
│   ├── Dockerfile
│   └── requirements.txt
│
├── docker-compose.yml
├── .env.example
├── test_cases.py               (10 Tests)
├── README.md
├── BACKEND_GUIDE.md
├── FRONTEND_GUIDE.md
├── DEMO_GUIDE.md
└── HEBREW_GUIDE.md             (This file)
```

---

## 🌊 Server-Sent Events (SSE) - עדכונים בזמן אמת

המערכת **שולחת** עדכונים דינמיים:

```
data: {"node": "Router", "status": "Processing"}
data: {"node": "Router", "status": "Done", "category": "bug", "confidence": 0.92}
data: {"node": "Worker", "status": "Processing"}
data: {"node": "Worker", "status": "Done", "type": "github_issue"}
data: {"node": "Evaluator", "status": "Done", "approved": true}
data: {"node": "HITL", "status": "Waiting for approval", "task_id": "approval_xyz"}
data: {"node": "Final", "status": "Done", "response": {...}}
```

כל "data:" הוא עדכון חי - ה-UI מתעדכנת בזמן אמת! ⚡

---

## 🎯 תרחיש שלם: דוגמה פרקטית

### Input
```
משתמש כותב: "הכפתור הכחול לא עובד באייפון 15"
```

### Step 1: Router
```
Router חושב: "זה bug report"
Output: category=bug, confidence=0.88
```

### Step 2: Worker
```
Worker כותב:
"דיווחנו על תקלה בכפתור הכחול ב-iOS 15
שלבים לשחזור:
1. פתח את האפליקציה
2. לחץ על הכפתור הכחול
3. בדוק הודעת שגיאה

סביר להניח שיש באג ב-render"

Output: type=github_issue
```

### Step 3: Evaluator
```
Evaluator בודק:
✅ מתאים לקטגוריית bug
✅ ברור ומפורט
✅ מקצועי
✅ אין בעיות בטחון

Output: is_approved=true
```

### Step 4: HITL
```
המערכת חושבת:
- זה bug? כן → צריך אנוש
- קביעת משימה תלויה: "approval_123"

Admin ייראה בTab, יקרא, יאשר.
Output: status=approved
```

### Final Output
```
✅ GitHub Issue created
✅ User notified
✅ Team alerted
```

---

## ⚙️ Configuration

### .env file
```bash
OPENAI_API_KEY=sk_live_YOUR_API_KEY
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
FRONTEND_HOST=0.0.0.0
FRONTEND_PORT=8501
MODEL_NAME=gpt-4o-mini
```

### Customize System Prompts
```python
# backend/app/nodes/worker.py
SYSTEM_PROMPTS = {
    CategoryEnum.SUPPORT: "Your custom tone here...",
    # ...
}
```

---

## 📈 API Endpoints

```bash
# Submit request
POST /triage
{
  "user_id": "user123",
  "message": "הודעה כלשהי",
  "language": "he"
}

# Get pending approvals
GET /pending-approvals

# Approve task
POST /approve/approval_123?approved=true

# Health check
GET /health
```

---

## 🐛 Troubleshooting

| בעיה | פתרון |
|---|---|
| "Connection refused" | בדוק שהשרת עובד: `docker-compose ps` |
| "ANTHROPIC_API_KEY not found" | יצור `.env` עם המפתח שלך |
| "Port already in use" | הרוג את התהליך: `lsof -i :8501` |
| אין pending tasks | שלח bug report, זה דורש HITL |
| Tests fail | זה בסדר, מודלים משתנים - חזור לבדוק |

---

## 🎓 למה זה חשוב?

### בלי Orchestration (רק Bot)
```
משתמש: "באג"
Bot: "בסדר, תודה"
❌ לא בדוקנו אם זה אמיתי
❌ לא שלחנו ל-GitHub
❌ לא קיבלנו אישור
```

### עם Orchestration (המערכת שלנו)
```
משתמש: "באג"
     ↓
Router: "זה באג, 92% בטוחות"
     ↓
Worker: "יוצר GitHub issue"
     ↓
Evaluator: "זה אמיתי ומקצועי"
     ↓
HITL: "Admin, בדוק את זה"
     ↓
✅ GitHub issue נוצר
✅ Team מעודכנת
✅ משתמש מרוצה
```

---

## 🚀 Next Steps

1. **התחל Demo**
   ```bash
   docker-compose up
   http://localhost:8501
   ```

2. **שלח בקשות תסט**
   - Support: "מתי אתם פתוחים?"
   - Bug: "כפתור לא עובד"
   - Spam: "קנה זול"

3. **אשר/דחה במודול HITL**

4. **ראה את התוצאות**

5. **קרא את הטסטים**
   ```bash
   python test_cases.py
   ```

---

## 📚 קריאה נוספת

- `README.md` - מבט כללי
- `BACKEND_GUIDE.md` - מדריך טכני Backend
- `FRONTEND_GUIDE.md` - מדריך טכני Frontend
- `DEMO_GUIDE.md` - דוגמה שלם 
- `test_cases.py` - הכל תסט

---

**✅ בהצלחה עם הפרויקט!** 🎉

אם יש שאלות, בדוק את הקבצים המתאימים או הדוקומנטציה בקוד.
