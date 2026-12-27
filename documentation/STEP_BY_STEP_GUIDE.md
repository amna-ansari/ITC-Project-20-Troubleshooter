# Project 20 — Intelligent Computer Troubleshooting Assistant
## Complete step-by-step guide (what to do, what each part means, what evidence to collect)

> **Golden rule of this course:** the marks are for *understanding and integrating technology* (ITC concepts 20%, stack 20%, viva 20%), not for fancy code. Everyone in the group must be able to explain **every** part in the viva. Read Part 9 (viva answers) last, after you have run the project yourself.

---
# PART 0 — What the project does (one paragraph for your proposal)

Users often cannot tell whether a slow computer, a dead Wi-Fi connection or a blue screen is a **hardware**, **operating-system**, **software** or **network** problem. Our web application lets a user register, describe the problem in plain English, and instantly receive (1) the most likely problem, (2) the component involved (CPU, RAM, storage, network interface…), (3) step-by-step fixes, and (4) a saved **support ticket** whose status can be tracked. Serious tickets (or tickets where data is at risk) are **escalated** to a human technician automatically using Boolean logic.

**AI used:** a *knowledge-based AI* (also called an *expert system*): human experts' knowledge is stored as rules in `knowledge_base.json`, and an inference engine matches the user's words to those rules and ranks them. This is a legitimate AI technique that needs no internet and no API key. (Limitation: it only knows what is in the knowledge base — see Part 6.)

---
# PART 1 — Set up and run (Week 1)

1. **Install Python 3.10+** from python.org (tick *"Add Python to PATH"*). Check: `python --version`.
2. **Install VS Code** and the *Python* extension.
3. **Unzip** the project folder `Semester_Project`, open it in VS Code (*File → Open Folder*).
4. Open the VS Code terminal (*Ctrl+`*) and run:
   ```bash
   python -m venv venv                 # virtual environment = private box of libraries for this project
   venv\Scripts\activate               # Windows. (Mac/Linux: source venv/bin/activate)
   pip install -r requirements.txt     # installs Flask
   copy .env.example .env              # create your private config (Mac/Linux: cp)
   python backend/app.py               # start the server
   ```
5. Open **http://127.0.0.1:5000** in Chrome. Log in with `demo@example.com` / `Demo@1234`.
6. Run the tests: `python -m unittest discover -s tests -v` → you should see `OK`.

**What each command means**
| Item | Explanation |
|---|---|
| `venv` | Virtual environment: keeps this project's libraries separate from other projects. |
| `pip` | Python's package installer; `requirements.txt` lists needed libraries. |
| `.env` | Private settings (like the secret key). **Never upload to GitHub** (it is in `.gitignore`). |
| `127.0.0.1` / **localhost** | Your *own* computer. Server and browser run on the same machine. |
| `5000` | **Port number**: like an apartment number. The IP finds the computer; the port finds the program (Flask) on it. |

---
# PART 2 — Project structure and what every file does (Section 8)

```
Semester_Project/
├── frontend/
│   ├── templates/   base.html, login.html, register.html, dashboard.html,
│   │                report.html, tickets.html, ticket_detail.html, tools.html
│   └── static/style.css
├── backend/
│   ├── app.py            ← ENTRY POINT (execution begins here), all routes
│   ├── db.py             ← connects to SQLite, creates tables, inserts sample data
│   ├── logic.py          ← the two Boolean decisions (AND / OR / NOT)
│   └── number_systems.py ← decimal→binary/octal/hex, IPv4→binary, bytes→KB/MB/GB
├── ai_module/
│   ├── knowledge_base.json ← 15 expert rules (problems, keywords, fix steps)
│   └── engine.py           ← the AI: tokenizes text, scores rules, ranks matches
├── database/schema.sql     ← table definitions (SQL)
├── tests/test_app.py       ← 21 automated tests
├── documentation/          ← this guide, diagrams, report
├── requirements.txt  .env.example  .gitignore  README.md
```
**Entry point:** `python backend/app.py` → the last lines call `create_app().run(...)`, which starts the web server on port 5000.

**How a request flows (memorize this — viva Q4, Q5, Q6, Q29):**
1. User types a problem on `/report` and clicks **Diagnose** (frontend, JavaScript).
2. JavaScript sends an **HTTP POST** request to `/api/diagnose` with **JSON** data `{"description": "..."}`.
3. Flask (backend) receives it, **validates** it (length), checks login + CSRF token.
4. Backend calls the **AI module** (`engine.diagnose`) which scores each rule in the knowledge base.
5. Backend returns a **JSON response** with the top matches.
6. JavaScript draws the results on screen. If the user clicks **Save as ticket**, a normal form POST goes to `/tickets/create`, the backend asks the AI again (never trust the browser), applies Boolean logic for escalation and **INSERTs** a row into the **SQLite database** on the hard disk.

---
# PART 3 — Mandatory requirement 4.1 – 4.3 (hardware, software, number systems)

## 4.1 Hardware requirements table (copy into report, adjust to your PCs)

| Component | Role in OUR application | Minimum needed |
|---|---|---|
| **CPU** | Executes Python instructions: routing, AI keyword scoring, password hashing | Any dual-core |
| **GPU** | *Not used* by our rule-based AI (no heavy maths). Would matter for deep-learning image models. | Integrated is enough |
| **RAM** | Holds the running Python program, the knowledge base (loaded in memory), and the current request data — all lost when the app closes | 4 GB |
| **Secondary storage (SSD/HDD)** | Stores Python, the project files and the **SQLite database file** (persistent) | ~200 MB |
| **Input/Output devices** | Keyboard/mouse = input of problem; screen = output of diagnosis | — |
| **Network interface** | Browser ↔ server communication (even on localhost it uses the network software stack) | Not needed for localhost; needed for LAN/cloud |

**Observed CPU/RAM evidence (do this yourself):**
1. Open **Task Manager** (Ctrl+Shift+Esc) → *Performance* tab.
2. Note CPU % and RAM used **before** starting the app, **after** starting, and **while** pressing Diagnose repeatedly.
3. Under *Processes* find `python.exe` and note its memory (usually ~30–60 MB). Take screenshots.
4. Write: "Idle Flask server used ≈ X MB RAM and ≈ 0–1 % CPU; during diagnosis CPU rose briefly to Y %."

## 4.2 Software inventory (fill in real versions: `python --version`, `pip show flask`)

| Software | Category | Purpose |
|---|---|---|
| Windows 10/11 | Operating system (system software) | Execution environment; manages CPU, RAM, files |
| Python 3.x | Programming language + interpreter/runtime | Application logic |
| Flask | Framework (library of ready-made web tools) | Routes, sessions, templates |
| SQLite | Database technology (DBMS) | Persistent records |
| HTML/CSS/JavaScript | Languages | Interface and browser logic |
| VS Code | Development tool | Writing and managing code |
| Git / GitHub | Version control | Track changes, collaboration |
| Chrome | End-user application | Display interface, DevTools |
| Task Manager | System utility | Monitor CPU/RAM |
| Logisim Evolution | Simulation tool | Draw logic circuits |

**Key difference (viva Q26):** a **language** (Python) is the vocabulary and grammar you write in. A **framework** (Flask) is a pre-built structure written *in* that language that already solves common problems (handling web requests) so you fill in the details. An **interpreter** runs Python line by line; a **compiler** translates all code to machine code first.
**System software** = OS, drivers (run the computer). **Application software** = programs for users (Chrome, our app).

## 4.3 Number systems — three worked examples (all verifiable in the app’s **Number Tools** page)

**Example 1 — Decimal 255**
- Binary: 255 = 128+64+32+16+8+4+2+1 → `11111111`
- Octal: group bits in 3s from the right: `011 111 111` → 3,7,7 → `377`
- Hex: group in 4s: `1111 1111` → F,F → `FF`

**Example 2 — IPv4 address 192.168.1.1** (networking uses binary!) 
Each of the 4 numbers is one **byte** (8 bits): 192 → `11000000`, 168 → `10101000`, 1 → `00000001`, 1 → `00000001`. Full: `11000000.10101000.00000001.00000001` = 32 bits = 4 bytes.

**Example 3 — Storage of an image / text**
- A 100 × 100 RGB image: 100×100 = 10,000 pixels × 3 colours × 8 bits (1 byte) = **30,000 bytes ≈ 29.3 KB** (30,000 ÷ 1024).
- Text: the letter `A` is ASCII 65 = binary `01000001` = hex `41` = 1 byte. The ticket text "Laptop slow" (11 characters incl. space) = 11 bytes in ASCII.
- Units: 1 byte = 8 bits; 1 KB = 1024 bytes; 1 MB = 1024 KB; 1 GB = 1024 MB.
- In the app: every ticket page shows its **ticket ID in binary and hex**.

**Why computers use binary:** electronic switches (transistors) have two states, ON (1) and OFF (0). Everything — text, numbers, images, sound — is encoded as patterns of 0/1. **Hex** is a shorthand because one hex digit = exactly 4 bits.

---
# PART 4 — Boolean logic and gates (4.4)

Computers make decisions with logic gates. Our code uses the same logic in `backend/logic.py`.

## Decision 1 — Login (file `logic.py → can_login`, used in `app.py → login`)
- **A** = user exists, **B** = password correct, **C** = account active
- **Expression:** `Y = A · B · C` (A AND B AND C)

| A | B | C | Y |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 0 |
| 0 | 1 | 0 | 0 |
| 0 | 1 | 1 | 0 |
| 1 | 0 | 0 | 0 |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 0 |
| 1 | 1 | 1 | **1** |

**Gate diagram:** `A,B → AND#1 → (AB)`, then `(AB),C → AND#2 → Y`.
**Code behavior:** `if can_login(A, B, C):` → session created, user enters. Otherwise one generic error message.

## Decision 2 — Escalate ticket to technician (`logic.py → should_escalate`)
- **A** = severity is High, **B** = user's data is at risk, **C** = ticket already Resolved
- **Expression:** `Y = (A + B) · C'`  i.e. (A OR B) AND (NOT C)

| A | B | C | Y |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 0 |
| 0 | 1 | 0 | **1** |
| 0 | 1 | 1 | 0 |
| 1 | 0 | 0 | **1** |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | **1** |
| 1 | 1 | 1 | 0 |

**Gate diagram:** `A,B → OR gate → X`; `C → NOT gate → C'`; `X,C' → AND gate → Y`.
**Code behavior:** on ticket creation/update, `esc = should_escalate(...)` is stored in the `escalated` column and shown as ⚠️.

**Print the tables from code:** `python backend/logic.py` (output matches the tables above — great evidence).

## Draw the circuits in Logisim Evolution (step by step)
1. Download **Logisim Evolution** (github.com/logisim-evolution) and open it.
2. Add **Input pins** (hand tool → *Wiring → Pin*), A, B, C. Add one **Output pin** Y (set *Output?* = Yes).
3. *Gates* folder → place **AND** gates (Decision 1) or **OR + NOT + AND** (Decision 2). Set *Number of inputs* = 2.
4. Connect with wires (drag from connector to connector).
5. Use the hand tool to click inputs 0/1 and verify Y matches your table. Or *Project → Analyze Circuit* auto-generates the truth table.
6. Screenshot each circuit for the report.

---
# PART 5 — Frontend, backend, programming concepts (4.5, 4.6)

## 4.5 Frontend — screens (take a screenshot of each + write purpose)
| Screen | URL | Purpose | Validation / output |
|---|---|---|---|
| Login / Register | `/login`, `/register` | Authentication | Email format, password ≥ 8 chars + digit, duplicate email check |
| Dashboard | `/dashboard` | Statistics by status/component, recent tickets | Counts from DB queries |
| Report Problem | `/report` | Describe problem → AI diagnosis | Empty/too long text rejected, results rendered live |
| Tickets | `/tickets` | List, **search**, filter by status | — |
| Ticket detail | `/tickets/<id>` | Read / **update** / **delete** | Status must be valid |
| Number Tools | `/tools` | Binary/hex/IP/size conversion | Invalid IP / negative numbers rejected |

**Technologies:** **HTML** = structure, **CSS** = appearance, **JavaScript** = behavior in the browser (the `fetch()` call), **Jinja2 templates** = Flask fills HTML with data before sending it (e.g. `{{ t.title }}`).
**Frontend vs backend (viva Q3):** frontend runs in the user's *browser* and handles what the user sees; backend runs on the *server*, holds secrets, makes decisions, and talks to the database.

## 4.6 Five (here more) programming concepts with excerpts

| Concept | Where | Excerpt & explanation |
|---|---|---|
| **Variables & data types** | `app.py` | `title = request.form.get("title", "").strip()` → a *string*; `risk = 1 if ... else 0` → an *integer* used as a boolean flag |
| **Operators** | `engine.py` | `score += weight` (arithmetic); `confidence = min(100, round(100*score/total*4))`; `==`, `in`, `>=` comparisons |
| **Conditionals** | `app.py` register | `if not (2 <= len(name) <= 50): flash(...) elif not EMAIL_RE.match(email): ...` → decisions |
| **Loops** | `engine.py` | `for entry in kb:` and `for kw in entry["keywords"]:` → process every rule and keyword |
| **Functions** | `engine.py` | `def diagnose(text, kb=None, top_n=3):` reusable; called from the API and ticket creation |
| **Lists/arrays & dictionaries** | `engine.py` | `results = []` then `results.append({...})`; `results.sort(key=..., reverse=True)` |
| **Boolean logic** | `logic.py` | `return bool((high_severity or data_at_risk) and not resolved)` |
| **File I/O + JSON** | `engine.py` | `json.load(f)` turns the knowledge-base file into Python lists/dicts |

---
# PART 6 — AI integration (4.9)

**Type:** Knowledge-based AI / expert system (NLP-style keyword matching). **Service:** our own engine (`ai_module/engine.py`) + knowledge base. No external API.

**How it works (explain in 6 steps):**
1. **Input:** text such as "my laptop is very slow and keeps freezing".
2. **Tokenize:** lowercase and split into words with a regular expression.
3. **Stem:** crude suffix removal (`crashes → crash`, `freezing → freez`) so word forms match.
4. **Score:** for every problem in the knowledge base: +1 point per matching single keyword, +3 per matching phrase (phrases are more specific).
5. **Rank:** sort by score; keep top 3. **Confidence** = a heuristic percentage (NOT a statistical probability).
6. **Output:** problem title, likely component, severity, fix steps, matched keywords.

**Limitations (viva Q21 — yes, it can be wrong!):** only knows 15 problems; cannot understand meaning/context ("not slow" still matches "slow"); spelling mistakes are missed; no learning from data; some steps (BIOS, thermal paste) are risky for beginners. The UI therefore shows a **warning** that suggestions may be wrong, and critical cases are escalated to humans.

**Five test inputs with observed outputs (verified by running the engine):**
| # | Input | Output (top match) |
|---|---|---|
| 1 | laptop is very slow and freezing | Computer running slowly (RAM / CPU) |
| 2 | blue screen stop code | Blue screen / system crash |
| 3 | no sound from speakers | No sound from computer |
| 4 | printer offline cannot print | Printer not working |
| 5 | browser pop-ups maybe a virus | Possible virus or malware infection |
| 6 (no match) | zzz qqq xxx | No matches → message to add detail |

**Optional upgrade for extra marks (only if you have time):** replace/augment `engine.diagnose` with a call to a generative AI API (e.g. Claude/OpenAI). Keep the key in `.env`, call it **from the backend only** (never from JavaScript), and keep the knowledge-base engine as the offline fallback.

---
# PART 7 — Database / Information system (4.7)

**Definitions you must know**
- **Database:** organized collection of stored data (file `troubleshooter.db`).
- **DBMS:** software that manages the database (**SQLite**).
- **Table** = like a spreadsheet sheet; **field/column** = one attribute; **record/row** = one entry; **data type** = kind of value (INTEGER, TEXT).
- **Primary key (PK):** uniquely identifies each row (`user_id`, `ticket_id`).
- **Foreign key (FK):** column pointing to another table’s PK (`tickets.user_id → users.user_id`) → creates the relationship, prevents "orphan" tickets.
- **Query:** a question to the database in SQL.
- **Information management system:** the *whole* system = database + **people** (users, technicians) + **procedures** (how tickets are created/escalated/resolved) + **reports** (dashboard).

**ERD (draw in draw.io or on paper):**
```
 ┌───────────────┐ 1                  many ┌────────────────────┐
 │    users      │─────────────────────────│      tickets       │
 ├───────────────┤                         ├────────────────────┤
 │ user_id  (PK) │                         │ ticket_id   (PK)   │
 │ name          │                         │ user_id     (FK)   │
 │ email (UNIQUE)│                         │ title, description │
 │ password_hash │                         │ category,component │
 │ is_active     │                         │ severity, status   │
 │ created_at    │                         │ data_at_risk       │
 └───────────────┘                         │ escalated          │
                                           │ diagnosis          │
                                           │ created_at/updated │
                                           └────────────────────┘
```
One user has **many** tickets; each ticket belongs to **one** user.

**Sample records:** the file `db.py` inserts 3 users and **12 tickets** (≥ 10 required) — synthetic data only.

**CRUD in the app (demonstrate in the viva):**
| Operation | SQL | Where in UI |
|---|---|---|
| **C**reate | `INSERT INTO tickets ...` | Report Problem → Save as ticket |
| **R**ead | `SELECT * FROM tickets WHERE user_id=?` | Tickets page, detail page |
| **U**pdate | `UPDATE tickets SET status=? ...` | Ticket detail → Save changes |
| **D**elete | `DELETE FROM tickets WHERE ticket_id=?` | Ticket detail → Delete |
| Search/filter | `... WHERE title LIKE ? AND status=?` | Tickets page |

**Run a basic query yourself** (needed in 7.2). Install *DB Browser for SQLite* (free), open `database/troubleshooter.db`, *Execute SQL*:
```sql
SELECT status, COUNT(*) FROM tickets GROUP BY status;
SELECT u.name, t.title FROM tickets t JOIN users u ON t.user_id = u.user_id WHERE t.severity='High';
```
**Persistence proof (viva Q11):** create a ticket → stop the server (Ctrl+C) → start again → the ticket is still there, because it was written to the **hard disk**, not RAM.

---
# PART 8 — Networking (4.8), security (4.10), architecture (4.11), testing (4.12)

## 4.8 Networking concepts
| Term | Meaning in our project |
|---|---|
| **Client–server** | Browser (client) asks, Flask (server) answers |
| **IP address** | Address of a computer; `127.0.0.1` = this computer (**localhost**) |
| **Port** | Door number of a program: Flask uses 5000 (HTTP normally 80, HTTPS 443) |
| **HTTP** | Language of requests/responses (`GET` fetch a page, `POST` send data). **HTTPS** = encrypted HTTP |
| **URL** | `http://127.0.0.1:5000/api/diagnose` = protocol + host + port + path |
| **API** | A defined way for programs to talk — our `/api/diagnose` endpoint |
| **JSON** | Lightweight text format `{"key": "value"}` that both JavaScript and Python understand |
| **LAN access** | Change `host="127.0.0.1"` to `"0.0.0.0"` to let phones on the same Wi-Fi open `http://<your-PC-IP>:5000` (find IP with `ipconfig`) |

**Communication diagram:**
```
 Browser (client) ──HTTP request (JSON)──►  Flask backend  ──SQL query──►  SQLite file
      ▲                                          │  ▲                         │
      └────────HTTP response (JSON/HTML)─────────┘  └──── rows ───────────────┘
                                                 │
                                                 └─► AI module (function call, same machine)
```
**Real request/response captured from the running app:**
```
POST /api/diagnose HTTP/1.1
Content-Type: application/json
X-CSRF-Token: <session token>

{"description":"my laptop is very slow and keeps freezing"}

HTTP/1.1 200 OK
Content-Type: application/json
{"matches":[{"id":"slow_pc","title":"Computer running slowly","component":"RAM / CPU",
 "severity":"Medium","confidence":35,"matched":["slow","freezing"],"steps":[ ... ]}],
 "warning":"Suggestions come from a rule-based knowledge base and may be wrong. ..."}
```
**To capture your own:** Chrome → F12 → **Network** tab → press Diagnose → click `diagnose` → see *Headers*, *Payload*, *Response*. Screenshot it.
**Offline behavior (viva Q18):** works fully offline on localhost (no external API). Only needs internet if deployed to the cloud or if you add an online AI API.

## 4.10 Security assessment (CIA: Confidentiality, Integrity, Availability)
- **Confidentiality** – only the owner sees their tickets (login + ownership check; passwords hashed).
- **Integrity** – data can't be altered illegally (validation, CSRF token, SQL constraints).
- **Availability** – system/data stay usable (backups, error handling).

| # | Risk | Impact | Protection in our app | Evidence |
|---|---|---|---|---|
| 1 | Password theft from DB | Account takeover | **Password hashing** (`generate_password_hash`) — DB stores a scrambled hash, not the password | DB Browser shows `pbkdf2:...` / `scrypt:...` |
| 2 | SQL injection | Data leak/loss | **Parameterized queries** (`WHERE id=?`) | Test TC-14 |
| 3 | Cross-site request forgery | Forged actions | **CSRF token** on every POST | Test TC-12 (returns 400) |
| 4 | Unauthorized access to others' tickets | Disclosure | **Login + ownership check** (`get_own_ticket`) | Test TC-11, TC-13 |
| 5 | Invalid/malicious input | Wrong behavior | **Input validation** server-side + client-side | Tests TC-04, TC-06, TC-15 |
| 6 | Cross-site scripting (XSS) | Script injection | Jinja auto-escaping + `esc()` function in JS | Type `<b>hi</b>` into a title: shows as text |
| 7 | Secret key exposed | Session forgery | Key in `.env`, excluded by `.gitignore` | `.env.example` only on GitHub |
| 8 | Data loss | Lost tickets | **Backup**: copy `troubleshooter.db` regularly | Backup file screenshot |
| 9 | Incorrect AI output | Misleading advice | Warning banner + human escalation + "back up data" step | Screenshot of warning |

**Demonstrate ≥3:** (1) hashed passwords in DB, (2) wrong password is denied / CSRF returns 400, (3) SQL injection text `' OR '1'='1` returns nothing. **Privacy/ethics:** only synthetic data, no personal info beyond name/email, user can delete own tickets.

## 4.11 Architecture diagram (draw in draw.io; must match this)
```
 USER (keyboard/mouse input, screen output)
   │  types problem
   ▼
 FRONTEND  — Chrome: HTML + CSS + JavaScript
   │  HTTP request / JSON response  (localhost:5000)
   ▼
 BACKEND / APPLICATION LOGIC — Python + Flask (validation, login, Boolean decisions)
   │                                   │
   ▼                                   ▼
 DATABASE: SQLite file          AI MODULE: knowledge base (JSON) + engine.py
 (users, tickets)               (input text → scored matches)
   │
   ▼
 SUPPORTING ENVIRONMENT: Windows OS ► Python runtime ► CPU, RAM, SSD, network interface
```
**Journey of information** (explain in prose): keystrokes → browser → HTTP/JSON → Flask validates → AI scores → DB stores → JSON/HTML back → rendered on screen.

## 4.12 Testing — 21 automated tests + manual cases
Run `python -m unittest discover -s tests -v` and screenshot the output. Present a table like:

| ID | Function | Input | Expected | Actual |
|---|---|---|---|---|
| TC-01 | Registration | Valid details | Account created | Pass |
| TC-02 | Login | Wrong password | Access denied | Pass |
| TC-03 | Login | Valid demo user | Dashboard | Pass |
| TC-04 | Validation | Weak password | Error message | Pass |
| TC-05 | AI | "wifi not working…" | Wi-Fi problem returned | Pass |
| TC-06 | AI | Empty text | HTTP 400 error | Pass |
| TC-07 | Create ticket | Valid problem | Ticket saved with component | Pass |
| TC-08 | Search | "Printer" | Only matching ticket | Pass |
| TC-09 | Update | Status → Resolved | Status changes | Pass |
| TC-10 | Delete | Delete ticket | Ticket gone (404) | Pass |
| TC-11 | Access control | Open another user's ticket | 404 | Pass |
| TC-12 | CSRF | POST without token | 400 | Pass |
| TC-13 | Auth | `/tickets` logged out | Redirect to login | Pass |
| TC-14 | SQL injection | `' OR '1'='1` | No data leaked | Pass |
| TC-15 | Network tool | IP `999.1.1.1` | Error shown | Pass |
Also do **manual** tests with screenshots: server stopped while pressing Diagnose (shows "Cannot reach the server"), and an empty form.

**Three technical problems (document what YOU really hit; here is how to write them):**
1. *Real problem from our build:* app crashed with `AttributeError: module 'numbers' has no attribute 'Number'`. **Investigation:** read the traceback bottom-up; it pointed into Python's own `decimal` module. **Cause:** our file `numbers.py` had the same name as Python's built-in `numbers` module, so Python imported ours by mistake (*name shadowing*). **Fix:** renamed it `number_systems.py`.
2. *Typical:* POST requests fail with "400 Invalid CSRF token" → the JavaScript `fetch` didn't send the `X-CSRF-Token` header → add the header.
3. *Typical:* "no such table: tickets" → database file existed but was empty → delete it and run `python backend/db.py`.
(Replace #2/#3 with problems you genuinely encounter; examiners ask in viva Q27.)

---
# PART 9 — Git, deployment, report, plan, viva

## Git & GitHub (Section 9) — need ≥ 5 meaningful commits
```bash
git init
git add .gitignore README.md requirements.txt
git commit -m "Initial project structure and README"
git add database ai_module
git commit -m "Add database schema and knowledge-based AI engine"
git add backend
git commit -m "Add Flask backend, authentication and Boolean logic"
git add frontend
git commit -m "Add frontend templates and styling"
git add tests documentation
git commit -m "Add automated tests and documentation"
git branch -M main
git remote add origin https://github.com/<your-username>/<repo>.git
git push -u origin main
```
Check `git status` shows no `.env` or `.db`. Each team member should make at least one commit (use `git config user.name`). **Repository** = project + full history; **commit** = saved snapshot with message; **README** = how to run.

## Deployment (Section 10)
- **Development:** your PC, `debug=True`. **Local:** `localhost`. **Local network:** `host="0.0.0.0"`. **Production/cloud (optional):** e.g. Render — set `debug=False`, run with `gunicorn`, set `SECRET_KEY` as an environment variable, use HTTPS.

## 7.2 Integration demonstration checklist (practice before the viva)
- [ ] Run the app; show where `app.py`, templates, `.env.example` are.
- [ ] Open the DB in DB Browser and run a query.
- [ ] Open DevTools → Network → show the `/api/diagnose` request and JSON.
- [ ] Change a small thing, e.g. in `logic.py` flip `and not resolved`, or change a title/colour in `style.css`, or add a new keyword to `knowledge_base.json` — restart & show effect (viva Q28).
- [ ] Show Task Manager CPU/RAM while the app runs.

## Technology stack inventory (Section 7.1) with justification & alternatives
| Layer | Technology | Purpose | Why | Alternative |
|---|---|---|---|---|
| Frontend | HTML/CSS/JS | Interface | Runs in any browser, no install | React, Flutter |
| Backend | Python + Flask | Logic & API | Simple, readable, lightweight | FastAPI, Node.js |
| Database | SQLite | Storage | File-based, no server to install, relational | MySQL, PostgreSQL |
| AI | Rule-based expert system | Diagnosis | Offline, explainable, no API cost | Hugging Face NLP, generative AI API |
| Data exchange | REST + JSON | Communication | Standard, human-readable | XML, GraphQL |
| Dev | VS Code, Git | Coding, history | Free, popular | PyCharm, GitLab |
**Fundamental differences:** SQLite is *embedded* (a file in your app) vs MySQL is a *separate server* that many clients connect to. Flask is *lightweight* (you choose parts) vs Django *batteries-included*. Rule-based AI is *explainable and deterministic* vs machine learning that *learns patterns* but is a black box.

## Report (Section 12): 22 sections — map them like this
1 Introduction, 2 Problem (Part 0) · 3 Objectives · 4 Solution · 5 Functional requirements (register, diagnose, tickets CRUD, search, escalate, tools) · 6 Hardware/software (Part 3) · 7 Stack (above) · 8 Architecture (4.11) · 9 Number systems · 10 Boolean · 11 Frontend · 12 Backend · 13 Database · 14 Networking · 15 AI · 16 Security · 17 Testing · 18 Deployment · 19 Challenges · 20 **Individual contributions** (who did what) · 21 Conclusion/future work (e.g. add generative AI API, more rules, email notifications, technician role) · 22 References (Python, Flask, SQLite docs).

## 4-week plan for a group of 5–6
| Week | Tasks | Who |
|---|---|---|
| 1 | Proposal, install tools, run this project, understand it | All |
| 2 | Hardware/software tables, number systems, Logisim circuits, ERD, architecture diagram | Members 1–3 · 4–5 write knowledge-base extra rules |
| 3 | Integration, screenshots, Task Manager evidence, tests, security demo, Git commits | All |
| 4 | Report, slides, viva rehearsal | All |
**Roles:** (1) Frontend, (2) Backend, (3) Database, (4) AI/knowledge base, (5) Security & testing, (6) Documentation & Git.
**IMPORTANT:** the viva is **individual** and covers the *whole* system. Every member must run and modify the project once.

## Make it your own (examiners may ask what is original)
Add 5+ more problems to `knowledge_base.json` (e.g., "Bluetooth not pairing", "USB flash drive not detected", "Windows update stuck") — copy an existing entry, give it a new `id`, keywords, steps. Restart the app; it works immediately.

---
# PART 10 — Viva answers (short model answers)
1. **Problem:** users can't tell what is wrong with their computer; we diagnose, suggest fixes, track tickets.
2. **Technologies:** Python/Flask (backend), HTML/CSS/JS (frontend), SQLite (DB), JSON knowledge base (AI) — simple, free, offline.
3. **Frontend vs backend:** frontend = what the user sees in browser; backend = server logic, security, database.
4. **Execution begins:** `backend/app.py` → `create_app().run()`.
5. **Button click:** JS `fetch` → HTTP POST → Flask route → AI → JSON → page updates.
6. **Data to backend:** as HTTP request body (JSON or form data) over TCP/IP to port 5000.
7. **API:** agreed interface for programs to communicate; ours is `/api/diagnose`.
8. **JSON:** text format of key-value pairs; lightweight and readable by many languages.
9. **Database:** permanent storage of users and tickets.
10. **Relation:** `tickets.user_id` (FK) references `users.user_id` (PK): one user, many tickets.
11. **After closing:** data stays on disk in the `.db` file (persistent); variables in RAM are lost.
12. **Digital representation:** everything is bits; text via ASCII/Unicode, numbers in binary, IPs as 32-bit values.
13. **Boolean logic:** `logic.py` (login AND, escalation OR/AND/NOT).
14. **Gate diagram:** explain login: two AND gates in series.
15. **RAM:** fast temporary memory for running programs/data; cleared at shutdown.
16. **Processing vs storage:** CPU processes (runs code); disk stores (keeps data permanently).
17. **OS:** loads Python into RAM, schedules CPU time, manages files/network sockets, provides Task Manager.
18. **No internet:** works on localhost; only cloud/online-API features need internet.
19. **AI:** our own rule-based knowledge engine (expert system).
20. **AI input:** the user's text description.
21. **Incorrect results:** yes — limited rules, no context understanding; so warnings + escalation.
22. **Sensitive data:** hashed passwords, CSRF token, access control, `.env` secrets, synthetic data.
23. **Localhost:** the computer itself, IP 127.0.0.1.
24. **Port:** identifies which program on the computer receives the traffic (Flask = 5000).
25. **Libraries:** Flask (web), Werkzeug (password hashing), sqlite3/json/re (built-in: DB, JSON, text matching).
26. **Language vs framework:** see Part 3.
27. **Problems:** the `numbers.py` shadowing bug and others you hit.
28. **Modify:** practice the changes in the 7.2 checklist.
29. **Information flow:** Part 2 steps 1–6.
