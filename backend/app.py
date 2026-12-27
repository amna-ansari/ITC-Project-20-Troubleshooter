"""Intelligent Computer Troubleshooting Assistant - Flask backend.

Run:  python backend/app.py      then open http://127.0.0.1:5000
"""
import os
import re
import secrets
import sys
from functools import wraps

from flask import (Flask, abort, flash, jsonify, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)                          # so we can import our own modules
sys.path.insert(0, os.path.join(ROOT, "ai_module"))

import db as dbm                                  # noqa: E402
import engine                                     # noqa: E402  (AI module)
from logic import can_login, should_escalate      # noqa: E402
from number_systems import convert_decimal, format_size, ipv4_to_binary  # noqa: E402

STATUSES = ("Open", "In Progress", "Resolved")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def load_env():
    """Read KEY=VALUE lines from a .env file (kept out of Git) into os.environ."""
    path = os.path.join(ROOT, ".env")
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            if "=" in line and not line.startswith("#"):
                k, v = line.strip().split("=", 1)
                os.environ.setdefault(k, v)


def create_app(database=None):
    load_env()
    app = Flask(__name__, template_folder=os.path.join(ROOT, "frontend", "templates"),
                static_folder=os.path.join(ROOT, "frontend", "static"))
    # SECURITY: the secret key signs the session cookie. Never hard-code a real one.
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")
    app.config["DATABASE"] = database or os.environ.get("DATABASE", dbm.DEFAULT_DB)
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    if not os.path.exists(app.config["DATABASE"]):
        dbm.init_db(app.config["DATABASE"])
    app.teardown_appcontext(dbm.close_db)
    kb = engine.load_kb()

    # ---------- security helpers ----------
    @app.before_request
    def csrf_protect():
        """Reject POST requests that do not carry our secret per-session token."""
        if "csrf" not in session:
            session["csrf"] = secrets.token_hex(16)
        if request.method == "POST":
            sent = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token")
            if not sent or not secrets.compare_digest(sent, session["csrf"]):
                abort(400, "Invalid CSRF token")

    @app.context_processor
    def inject():
        return {"csrf_token": session.get("csrf", ""), "user_name": session.get("user_name")}

    def login_required(view):
        @wraps(view)
        def wrapped(*a, **kw):
            if "user_id" not in session:
                flash("Please log in first.", "warn")
                return redirect(url_for("login"))
            return view(*a, **kw)
        return wrapped

    def get_own_ticket(ticket_id):
        """Access control: a user can only touch their own tickets."""
        row = dbm.get_db().execute("SELECT * FROM tickets WHERE ticket_id=? AND user_id=?",
                                   (ticket_id, session["user_id"])).fetchone()
        if row is None:
            abort(404)
        return row

    def build_diagnosis(text):
        """Run the AI engine and summarise the best match for storing in the DB."""
        matches = engine.diagnose(text, kb)
        if not matches:
            return None, "No matching problem found. Describe symptoms in more detail or ask a technician."
        best = matches[0]
        summary = best["title"] + "\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(best["steps"], 1))
        return best, summary

    # ---------- authentication ----------
    @app.route("/")
    def index():
        return redirect(url_for("dashboard" if "user_id" in session else "login"))

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            if not (2 <= len(name) <= 50):
                flash("Name must be 2-50 characters.", "error")
            elif not EMAIL_RE.match(email):
                flash("Enter a valid email address.", "error")
            elif len(password) < 8 or not re.search(r"\d", password):
                flash("Password needs at least 8 characters and one digit.", "error")
            else:
                db = dbm.get_db()
                if db.execute("SELECT 1 FROM users WHERE email=?", (email,)).fetchone():
                    flash("That email is already registered.", "error")
                else:
                    db.execute("INSERT INTO users (name,email,password_hash) VALUES (?,?,?)",
                               (name, email, generate_password_hash(password)))
                    db.commit()
                    flash("Account created. Please log in.", "ok")
                    return redirect(url_for("login"))
        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            user = dbm.get_db().execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
            # Three Boolean inputs -> AND gate (Decision 1)
            A = user is not None
            B = A and check_password_hash(user["password_hash"], password)
            C = A and bool(user["is_active"])
            if can_login(A, B, C):
                session.clear()
                session.update(user_id=user["user_id"], user_name=user["name"], csrf=secrets.token_hex(16))
                return redirect(url_for("dashboard"))
            flash("Invalid credentials or inactive account.", "error")  # same message: no hints to attackers
        return render_template("login.html")

    @app.route("/logout", methods=["POST"])
    def logout():
        session.clear()
        return redirect(url_for("login"))

    # ---------- screens ----------
    @app.route("/dashboard")
    @login_required
    def dashboard():
        db, uid = dbm.get_db(), session["user_id"]
        by_status = {s: 0 for s in STATUSES}
        for r in db.execute("SELECT status, COUNT(*) c FROM tickets WHERE user_id=? GROUP BY status", (uid,)):
            by_status[r["status"]] = r["c"]
        by_component = db.execute("""SELECT component, COUNT(*) c FROM tickets WHERE user_id=?
                                     GROUP BY component ORDER BY c DESC""", (uid,)).fetchall()
        recent = db.execute("SELECT * FROM tickets WHERE user_id=? ORDER BY ticket_id DESC LIMIT 5", (uid,)).fetchall()
        escalated = db.execute("SELECT COUNT(*) FROM tickets WHERE user_id=? AND escalated=1", (uid,)).fetchone()[0]
        return render_template("dashboard.html", by_status=by_status, by_component=by_component,
                               recent=recent, escalated=escalated)

    @app.route("/report")
    @login_required
    def report():
        return render_template("report.html")

    @app.route("/api/diagnose", methods=["POST"])
    @login_required
    def api_diagnose():
        """JSON API: browser sends {"description": "..."} and gets AI matches back."""
        data = request.get_json(silent=True) or {}
        text = str(data.get("description", "")).strip()
        if len(text) < 5:
            return jsonify(error="Please describe the problem (at least 5 characters)."), 400
        if len(text) > 1000:
            return jsonify(error="Description is too long (max 1000 characters)."), 400
        return jsonify(matches=engine.diagnose(text, kb),
                       warning="Suggestions come from a rule-based knowledge base and may be wrong. "
                               "Back up data before risky steps.")

    @app.route("/tickets", methods=["GET"])
    @login_required
    def tickets():
        q = request.args.get("q", "").strip()
        status = request.args.get("status", "")
        sql, params = "SELECT * FROM tickets WHERE user_id=?", [session["user_id"]]
        if q:
            sql += " AND (title LIKE ? OR description LIKE ? OR component LIKE ?)"
            params += [f"%{q}%"] * 3
        if status in STATUSES:
            sql += " AND status=?"
            params.append(status)
        rows = dbm.get_db().execute(sql + " ORDER BY ticket_id DESC", params).fetchall()   # parameterised: no SQL injection
        return render_template("tickets.html", tickets=rows, q=q, status=status, statuses=STATUSES)

    @app.route("/tickets/create", methods=["POST"])
    @login_required
    def create_ticket():
        title = request.form.get("title", "").strip()
        desc = request.form.get("description", "").strip()
        risk = 1 if request.form.get("data_at_risk") else 0
        if not (3 <= len(title) <= 100) or not (5 <= len(desc) <= 1000):
            flash("Title (3-100 chars) and description (5-1000 chars) are required.", "error")
            return redirect(url_for("report"))
        best, summary = build_diagnosis(title + " " + desc)
        severity = best["severity"] if best else "Low"
        esc = int(should_escalate(severity == "High", risk, False))     # Decision 2
        db = dbm.get_db()
        cur = db.execute("""INSERT INTO tickets (user_id,title,description,category,component,severity,
                            data_at_risk,escalated,diagnosis) VALUES (?,?,?,?,?,?,?,?,?)""",
                         (session["user_id"], title, desc, best["category"] if best else "Unknown",
                          best["component"] if best else "Unknown", severity, risk, esc, summary))
        db.commit()
        flash("Ticket created." + (" It was escalated to a technician." if esc else ""), "ok")
        return redirect(url_for("ticket_detail", ticket_id=cur.lastrowid))

    @app.route("/tickets/<int:ticket_id>")
    @login_required
    def ticket_detail(ticket_id):
        t = get_own_ticket(ticket_id)
        return render_template("ticket_detail.html", t=t, statuses=STATUSES,
                               id_binary=bin(t["ticket_id"])[2:], id_hex=hex(t["ticket_id"])[2:].upper())

    @app.route("/tickets/<int:ticket_id>/update", methods=["POST"])
    @login_required
    def update_ticket(ticket_id):
        t = get_own_ticket(ticket_id)
        status = request.form.get("status", "")
        desc = request.form.get("description", "").strip()
        risk = 1 if request.form.get("data_at_risk") else 0
        if status not in STATUSES or not (5 <= len(desc) <= 1000):
            flash("Invalid status or description.", "error")
            return redirect(url_for("ticket_detail", ticket_id=ticket_id))
        esc = int(should_escalate(t["severity"] == "High", risk, status == "Resolved"))
        db = dbm.get_db()
        db.execute("""UPDATE tickets SET status=?, description=?, data_at_risk=?, escalated=?,
                      updated_at=CURRENT_TIMESTAMP WHERE ticket_id=?""", (status, desc, risk, esc, ticket_id))
        db.commit()
        flash("Ticket updated.", "ok")
        return redirect(url_for("ticket_detail", ticket_id=ticket_id))

    @app.route("/tickets/<int:ticket_id>/delete", methods=["POST"])
    @login_required
    def delete_ticket(ticket_id):
        get_own_ticket(ticket_id)
        db = dbm.get_db()
        db.execute("DELETE FROM tickets WHERE ticket_id=?", (ticket_id,))
        db.commit()
        flash("Ticket deleted.", "ok")
        return redirect(url_for("tickets"))

    @app.route("/tools", methods=["GET", "POST"])
    @login_required
    def tools():
        """Number-system tool: shows how computers represent numbers and IP addresses."""
        result, error = {}, None
        if request.method == "POST":
            kind, value = request.form.get("kind"), request.form.get("value", "").strip()
            try:
                if kind == "decimal":
                    result["decimal"] = convert_decimal(int(value))
                elif kind == "ip":
                    result["ip"] = ipv4_to_binary(value)
                elif kind == "size":
                    result["size"] = format_size(int(value))
                else:
                    error = "Choose a tool."
            except ValueError as e:
                error = str(e) if "Enter" in str(e) or "negative" in str(e) else "Please enter a valid whole number."
        return render_template("tools.html", result=result, error=error)

    return app


if __name__ == "__main__":
    # debug=True is for development only; never use it in production.
    create_app().run(host="127.0.0.1", port=5000, debug=True)
