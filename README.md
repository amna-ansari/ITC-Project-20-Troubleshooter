# Intelligent Computer Troubleshooting Assistant (Project 20)

A web app where users report computer problems, receive AI (knowledge-based) troubleshooting steps,
see the likely faulty component, and track support tickets.

## Run it (Windows / macOS / Linux)
```bash
python -m venv venv
venv\Scripts\activate          # Windows   (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env         # macOS/Linux: cp .env.example .env   then edit SECRET_KEY
python backend/db.py           # creates database + 12 sample tickets (optional: app does it automatically)
python backend/app.py
```
Open http://127.0.0.1:5000  — demo login: `demo@example.com` / `Demo@1234` (synthetic data).

## Run the tests
```bash
python -m unittest discover -s tests -v
```

## Folders
| Folder | Contents |
|---|---|
| `frontend/` | HTML templates + CSS (user interface) |
| `backend/` | `app.py` (routes), `db.py` (database), `logic.py` (Boolean decisions), `number_systems.py` |
| `ai_module/` | `knowledge_base.json` (expert rules) + `engine.py` (matching/scoring) |
| `database/` | `schema.sql`, SQLite file (auto-created, not in Git) |
| `tests/` | 21 automated tests |
| `documentation/` | Step-by-step guide, report material |
