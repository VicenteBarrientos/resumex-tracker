import os
from cs50 import SQL
from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or os.urandom(32)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
app.config["SESSION_USE_SIGNER"] = True
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
Session(app)

db = SQL("sqlite:///resumex.db")

ALLOWED_STATUSES = {"Saved", "Applied", "Interview", "Offer", "Rejected"}


@app.after_request
def after_request(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated


@app.route("/")
@login_required
def index():
    apps = db.execute(
        "SELECT * FROM applications WHERE user_id = ? ORDER BY created_at DESC",
        session["user_id"]
    )
    stats = {
        "total": len(apps),
        "applied": sum(1 for a in apps if a["status"] == "Applied"),
        "interview": sum(1 for a in apps if a["status"] == "Interview"),
        "offer": sum(1 for a in apps if a["status"] == "Offer"),
        "rejected": sum(1 for a in apps if a["status"] == "Rejected"),
    }
    return render_template("index.html", applications=apps, stats=stats)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirmation = request.form.get("confirmation", "")
        if not username:
            flash("Username required.", "danger")
            return render_template("register.html")
        if not password:
            flash("Password required.", "danger")
            return render_template("register.html")
        if password != confirmation:
            flash("Passwords do not match.", "danger")
            return render_template("register.html")
        try:
            db.execute("INSERT INTO users (username, hash) VALUES (?, ?)",
                       username, generate_password_hash(password))
        except ValueError:
            flash("Username already taken.", "danger")
            return render_template("register.html")
        rows = db.execute("SELECT * FROM users WHERE username = ?", username)
        session["user_id"] = rows[0]["id"]
        session["username"] = rows[0]["username"]
        flash("Welcome to ResumeX Tracker!", "success")
        return redirect("/")
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    session.clear()
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not username or not password:
            flash("Username and password required.", "danger")
            return render_template("login.html")
        rows = db.execute("SELECT * FROM users WHERE username = ?", username)
        if len(rows) != 1 or not check_password_hash(rows[0]["hash"], password):
            flash("Invalid username or password.", "danger")
            return render_template("login.html")
        session["user_id"] = rows[0]["id"]
        session["username"] = rows[0]["username"]
        return redirect("/")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.route("/add", methods=["GET", "POST"])
@login_required
def add():
    if request.method == "POST":
        company = request.form.get("company", "").strip()
        role = request.form.get("role", "").strip()
        job_url = request.form.get("job_url", "").strip()
        status = request.form.get("status", "Applied")
        match_score = request.form.get("match_score", "").strip()
        notes = request.form.get("notes", "").strip()
        if not company or not role:
            flash("Company and role are required.", "danger")
            return render_template("add.html")
        if status not in ALLOWED_STATUSES:
            flash("Invalid application status.", "danger")
            return render_template("add.html")
        score = None
        if match_score:
            try:
                score = int(match_score)
                if score < 0 or score > 100:
                    raise ValueError
            except ValueError:
                flash("Match score must be a number between 0 and 100.", "danger")
                return render_template("add.html")
        db.execute(
            "INSERT INTO applications (user_id, company, role, job_url, status, match_score, notes) VALUES (?, ?, ?, ?, ?, ?, ?)",
            session["user_id"], company, role, job_url, status, score, notes
        )
        flash(f"Added {role} at {company}.", "success")
        return redirect("/")
    return render_template("add.html")


@app.route("/application/<int:app_id>", methods=["GET", "POST"])
@login_required
def detail(app_id):
    row = db.execute(
        "SELECT * FROM applications WHERE id = ? AND user_id = ?",
        app_id, session["user_id"]
    )
    if not row:
        flash("Application not found.", "danger")
        return redirect("/")
    application = row[0]
    if request.method == "POST":
        company = request.form.get("company", "").strip()
        role = request.form.get("role", "").strip()
        job_url = request.form.get("job_url", "").strip()
        status = request.form.get("status", "Applied")
        match_score = request.form.get("match_score", "").strip()
        notes = request.form.get("notes", "").strip()
        if not company or not role:
            flash("Company and role are required.", "danger")
            return render_template("detail.html", application=application)
        if status not in ALLOWED_STATUSES:
            flash("Invalid application status.", "danger")
            return render_template("detail.html", application=application)
        score = None
        if match_score:
            try:
                score = int(match_score)
                if score < 0 or score > 100:
                    raise ValueError
            except ValueError:
                flash("Match score must be 0-100.", "danger")
                return render_template("detail.html", application=application)
        db.execute(
            "UPDATE applications SET company=?, role=?, job_url=?, status=?, match_score=?, notes=? WHERE id=? AND user_id=?",
            company, role, job_url, status, score, notes, app_id, session["user_id"]
        )
        flash("Application updated.", "success")
        return redirect(f"/application/{app_id}")
    return render_template("detail.html", application=application)


@app.route("/delete/<int:app_id>", methods=["POST"])
@login_required
def delete(app_id):
    db.execute(
        "DELETE FROM applications WHERE id = ? AND user_id = ?",
        app_id, session["user_id"]
    )
    flash("Application deleted.", "success")
    return redirect("/")
