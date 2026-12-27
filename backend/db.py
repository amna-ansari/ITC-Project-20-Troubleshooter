"""Database helpers: connection handling and first-time setup."""
import os
import sqlite3
from flask import current_app, g
from werkzeug.security import generate_password_hash

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA = os.path.join(BASE, "database", "schema.sql")
DEFAULT_DB = os.path.join(BASE, "database", "troubleshooter.db")


def get_db():
    """One connection per web request, stored in Flask's `g` object."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row                 # rows behave like dictionaries
        g.db.execute("PRAGMA foreign_keys = ON")       # enforce foreign keys
    return g.db


def close_db(exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


SAMPLE_USERS = [("Ali Khan", "ali@example.com"), ("Sara Ahmed", "sara@example.com"), ("Demo Student", "demo@example.com")]
SAMPLE_TICKETS = [  # (user_idx, title, description, category, component, severity, status, risk)
    (0, "Laptop very slow", "My laptop is very slow and freezes when I open Chrome", "Performance", "RAM / CPU", "Medium", "Open", 0),
    (0, "No Wi-Fi in hostel", "Cannot connect to wifi, it says limited connectivity", "Networking", "Network interface", "Medium", "In Progress", 0),
    (1, "PC will not turn on", "Computer won't turn on after power cut, no lights", "Hardware", "Power supply / Motherboard", "High", "Open", 0),
    (1, "Blue screen error", "Blue screen with stop code MEMORY_MANAGEMENT every day", "Operating System", "OS / Drivers / RAM", "High", "Open", 1),
    (2, "Printer offline", "Printer shows offline and cannot print assignments", "Peripheral", "Input/Output device", "Low", "Resolved", 0),
    (2, "Hard drive clicking", "Hard drive makes clicking noise and files are corrupted", "Storage", "Secondary storage", "High", "Open", 1),
    (0, "No sound", "No sound from speakers after update", "Peripheral", "Audio device / Driver", "Low", "Resolved", 0),
    (1, "Laptop overheating", "Laptop is too hot and the fan is very loud then it shuts down", "Hardware", "CPU / Cooling", "High", "In Progress", 0),
    (2, "Disk almost full", "C drive full, low disk space warning", "Storage", "Secondary storage", "Low", "Open", 0),
    (0, "Pop-ups everywhere", "Browser shows pop-ups and ads everywhere, maybe a virus", "Security", "Operating system / Software", "High", "Open", 0),
    (1, "Mouse not moving", "Wireless mouse not working, cursor frozen", "Peripheral", "Input device / USB", "Low", "Resolved", 0),
    (2, "Slow internet", "Slow internet and video buffering at night", "Networking", "Network interface / Router", "Low", "Open", 0),
]


def init_db(path=DEFAULT_DB, seed=True):
    """Create tables (and optionally insert synthetic sample data)."""
    from logic import should_escalate
    con = sqlite3.connect(path)
    con.execute("PRAGMA foreign_keys = ON")
    with open(SCHEMA, encoding="utf-8") as f:
        con.executescript(f.read())
    if seed and con.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        pw = generate_password_hash("Demo@1234")   # synthetic password for demo only
        for name, email in SAMPLE_USERS:
            con.execute("INSERT INTO users (name, email, password_hash) VALUES (?,?,?)", (name, email, pw))
        for u, title, desc, cat, comp, sev, status, risk in SAMPLE_TICKETS:
            esc = int(should_escalate(sev == "High", risk, status == "Resolved"))
            con.execute("""INSERT INTO tickets (user_id,title,description,category,component,severity,status,data_at_risk,escalated)
                           VALUES (?,?,?,?,?,?,?,?,?)""", (u + 1, title, desc, cat, comp, sev, status, risk, esc))
    con.commit()
    con.close()


if __name__ == "__main__":
    init_db()
    print("Database created at", DEFAULT_DB)
