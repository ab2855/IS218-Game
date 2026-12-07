"""PanicType: a local Flask + SQLite classroom application."""
import os
import mimetypes
import re
import secrets
import sqlite3
import time
from pathlib import Path

from flask import Flask, abort, flash, g, jsonify, redirect, render_template, request, session, url_for
from flask_login import LoginManager, UserMixin, current_user, login_required, login_user, logout_user
from flask_wtf.csrf import CSRFError, CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash

from .rules import PASSAGES, PACER_WPM, TIME_LIMIT, score

# DATABASE TABLES — users, expiring sessions and owned race results.
SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
 id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, display_name TEXT NOT NULL,
 password_hash TEXT NOT NULL, scares INTEGER NOT NULL DEFAULT 0, sound INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS login_sessions (
 id TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
 expires REAL NOT NULL, revoked INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS races (
 id TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
 passage_id TEXT NOT NULL, started REAL NOT NULL, status TEXT NOT NULL DEFAULT 'started',
 finished REAL, wpm REAL, accuracy REAL, mistakes INTEGER, correct INTEGER,
 attempts INTEGER, elapsed_ms INTEGER, outcome TEXT
);
CREATE INDEX IF NOT EXISTS races_owner ON races(user_id, status, started);
"""


# APP SETUP — configuration, database connections and security helpers.
def create_app(test_config=None):
    # Windows file associations can otherwise label WebP as octet-stream.
    mimetypes.add_type("image/webp", ".webp")
    app = Flask(__name__, instance_relative_config=True)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    app.config.from_mapping(
        DATABASE=os.environ.get("PANICTYPE_DATABASE", str(Path(app.instance_path) / "panictype.sqlite")),
        SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("PANICTYPE_HTTPS") == "1",
        SESSION_SECONDS=1800, NOW=time.time, MAX_CONTENT_LENGTH=512 * 1024,
        WTF_CSRF_TIME_LIMIT=1800,
    )
    if test_config:
        app.config.update(test_config)
    if not app.config.get("SECRET_KEY"):
        key = os.environ.get("PANICTYPE_SECRET_KEY")
        if not key:
            key_file = Path(app.instance_path) / "secret.key"
            try:
                with key_file.open("x", encoding="utf-8") as output:
                    output.write(secrets.token_hex(32))
            except FileExistsError:
                pass
            key = key_file.read_text(encoding="utf-8")
        app.config["SECRET_KEY"] = key

    def now():
        return app.config["NOW"]()

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"], timeout=10)
            g.db.row_factory = sqlite3.Row
            g.db.execute("PRAGMA foreign_keys = ON")
        return g.db

    app.db = db

    @app.teardown_appcontext
    def close_db(error=None):
        connection = g.pop("db", None)
        if connection is not None:
            connection.close()

    with app.app_context():
        db().executescript(SCHEMA)
        db().commit()

    login_manager = LoginManager(app)
    CSRFProtect(app)

    class User(UserMixin):
        def __init__(self, row, login_id):
            self.id = login_id
            self.user_id = row["id"]
            self.username = row["username"]
            self.display_name = row["display_name"]
            self.scares = bool(row["scares"])
            self.sound = bool(row["sound"])

    @login_manager.user_loader
    def load_user(login_id):
        row = db().execute(
            "SELECT u.* FROM users u JOIN login_sessions s ON u.id=s.user_id "
            "WHERE s.id=? AND s.revoked=0 AND s.expires>?", (login_id, now())
        ).fetchone()
        return User(row, login_id) if row else None

    @login_manager.unauthorized_handler
    def unauthorized():
        if request.path.startswith("/api/"):
            return jsonify(error="Your session ended. Sign in again."), 401
        flash("Please sign in. Your session may have ended.")
        return redirect(url_for("login"))

    @app.errorhandler(CSRFError)
    def csrf_error(error):
        if request.path.startswith("/api/"):
            return jsonify(error="Security token expired or missing. Reload and sign in again."), 400
        return render_template("error.html", message="Your form expired. Reload the page and try again."), 400

    @app.after_request
    def response_headers(response):
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "img-src 'self' data:; connect-src 'self'; object-src 'none'; "
            "base-uri 'self'; form-action 'self'; frame-ancestors 'none'"
        )
        return response

    @app.get("/")
    def index():
        return redirect(url_for("dashboard") if current_user.is_authenticated else url_for("login"))

    # ACCOUNT ACCESS — registration, sign-in and sign-out.
    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            username = request.form.get("username", "").strip().lower()
            display = request.form.get("display_name", "").strip()
            password = request.form.get("password", "")
            if not re.fullmatch(r"[a-z0-9_]{3,30}", username):
                flash("Use 3–30 letters, numbers or underscores for your username.")
                return render_template("auth.html", registering=True), 400
            if not 1 <= len(display) <= 40 or not 12 <= len(password) <= 128:
                flash("Use a display name of 1–40 characters and a password of 12–128 characters.")
                return render_template("auth.html", registering=True), 400
            try:
                db().execute("INSERT INTO users(username,display_name,password_hash) VALUES(?,?,?)",
                             (username, display, generate_password_hash(password)))
                db().commit()
            except sqlite3.IntegrityError:
                db().rollback()
                flash("That username is already taken.")
                return render_template("auth.html", registering=True), 409
            flash("Account created. Sign in to start your first race.")
            return redirect(url_for("login"))
        return render_template("auth.html", registering=True)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            username = request.form.get("username", "").strip().lower()
            password = request.form.get("password", "")
            row = db().execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
            if not row or len(password) > 128 or not check_password_hash(row["password_hash"], password):
                flash("Incorrect username or password.")
                return render_template("auth.html", registering=False), 401
            if current_user.is_authenticated:
                db().execute("UPDATE login_sessions SET revoked=1 WHERE id=?", (current_user.id,))
            session.clear()
            login_id = secrets.token_urlsafe(32)
            db().execute("INSERT INTO login_sessions(id,user_id,expires) VALUES(?,?,?)",
                         (login_id, row["id"], now() + app.config["SESSION_SECONDS"]))
            db().commit()
            login_user(User(row, login_id), remember=False)
            return redirect(url_for("dashboard"))
        return render_template("auth.html", registering=False)

    @app.post("/logout")
    @login_required
    def logout():
        db().execute("UPDATE login_sessions SET revoked=1 WHERE id=?", (current_user.id,))
        db().commit()
        logout_user()
        session.clear()
        flash("Signed out.")
        return redirect(url_for("login"))

    # PRIVATE HISTORY — only load completed races belonging to the signed-in user.
    @app.get("/dashboard")
    @login_required
    def dashboard():
        rows = db().execute(
            "SELECT * FROM races WHERE user_id=? AND status='completed' ORDER BY finished DESC LIMIT 30",
            (current_user.user_id,)
        ).fetchall()
        stats = db().execute(
            "SELECT COUNT(*) AS total, COALESCE(MAX(wpm),0) AS best, COALESCE(AVG(accuracy),0) AS average "
            "FROM races WHERE user_id=? AND status='completed'", (current_user.user_id,)
        ).fetchone()
        return render_template("dashboard.html", races=rows, stats=stats)

    # ACCOUNT UPDATES — profile preferences and current-password-checked password changes.
    @app.route("/account", methods=["GET", "POST"])
    @login_required
    def account():
        if request.method == "POST":
            if request.form.get("action") == "password":
                row = db().execute("SELECT * FROM users WHERE id=?", (current_user.user_id,)).fetchone()
                old = request.form.get("current_password", "")
                new = request.form.get("new_password", "")
                if len(old) > 128 or not check_password_hash(row["password_hash"], old):
                    flash("Current password is incorrect.")
                    return render_template("account.html"), 400
                if not 12 <= len(new) <= 128:
                    flash("New password must have 12–128 characters.")
                    return render_template("account.html"), 400
                db().execute("UPDATE users SET password_hash=? WHERE id=?",
                             (generate_password_hash(new), current_user.user_id))
                db().execute("UPDATE login_sessions SET revoked=1 WHERE user_id=?", (current_user.user_id,))
                db().commit()
                logout_user()
                session.clear()
                flash("Password updated. All sessions ended. Sign in with your new password.")
                return redirect(url_for("login"))
            if request.form.get("action") != "profile":
                abort(400)
            display = request.form.get("display_name", "").strip()
            if not 1 <= len(display) <= 40:
                flash("Display name must have 1–40 characters.")
                return render_template("account.html"), 400
            db().execute("UPDATE users SET display_name=?,scares=?,sound=? WHERE id=?",
                         (display, int(request.form.get("scares") == "on"),
                          int(request.form.get("sound") == "on"), current_user.user_id))
            db().commit()
            flash("Profile and preferences saved.")
            return redirect(url_for("account"))
        return render_template("account.html")

    # RACE PAGES — guest practice is temporary; signed-in play can save results.
    @app.get("/guest")
    def guest():
        # Practice is browser-only: no account or result rows are created.
        return render_template("race.html", passages=PASSAGES, pacer=PACER_WPM, limit=TIME_LIMIT, guest=True)

    @app.get("/race")
    @login_required
    def race():
        return render_template("race.html", passages=PASSAGES, pacer=PACER_WPM, limit=TIME_LIMIT)

    # OWNERSHIP CHECK — never trust a race ID without also checking the current user.
    def owned_race(race_id):
        row = db().execute("SELECT * FROM races WHERE id=? AND user_id=?",
                           (race_id, current_user.user_id)).fetchone()
        if row is None:
            abort(404)
        return row

    # START A RACE — save its owner, passage and server start time.
    @app.post("/api/races")
    @login_required
    def start():
        data = request.get_json(silent=True)
        if (not isinstance(data, dict) or not isinstance(data.get("passage_id"), str)
                or data["passage_id"] not in PASSAGES):
            return jsonify(error="Choose a valid passage."), 400
        race_id = secrets.token_urlsafe(24)
        db().execute("INSERT INTO races(id,user_id,passage_id,started) VALUES(?,?,?,?)",
                     (race_id, current_user.user_id, data["passage_id"], now()))
        db().commit()
        return jsonify(id=race_id, passage=PASSAGES[data["passage_id"]], pacer=PACER_WPM), 201

    # VALIDATE AND SAVE — replay typing events, calculate metrics, save once even on retries.
    @app.post("/api/races/<race_id>/finish")
    @login_required
    def finish(race_id):
        # Acquire the write lock before reading state: retries/concurrent submissions save once.
        connection = db()
        connection.execute("BEGIN IMMEDIATE")
        try:
            row = owned_race(race_id)
            if row["status"] == "completed":
                connection.rollback()
                return jsonify(id=race_id, duplicate=True, url=url_for("result", race_id=race_id)), 200
            if row["status"] != "started":
                connection.rollback()
                return jsonify(error="This race was canceled."), 409
            data = request.get_json(silent=True)
            if not isinstance(data, dict):
                raise ValueError("Submit typing evidence.")
            elapsed_ms = round((now() - row["started"]) * 1000)
            values = score(PASSAGES[row["passage_id"]], data.get("events"), elapsed_ms)
            connection.execute(
                "UPDATE races SET status='completed',finished=?,wpm=?,accuracy=?,mistakes=?,correct=?,"
                "attempts=?,elapsed_ms=?,outcome=? WHERE id=?",
                (now(), values["wpm"], values["accuracy"], values["mistakes"], values["correct"],
                 values["attempts"], values["elapsed_ms"], values["outcome"], race_id)
            )
            connection.commit()
        except ValueError as error:
            connection.rollback()
            return jsonify(error=str(error)), 400
        except Exception:
            connection.rollback()
            raise
        return jsonify(id=race_id, duplicate=False, url=url_for("result", race_id=race_id)), 201

    # CANCEL OR READ A RACE — canceled attempts never become completed results.
    @app.post("/api/races/<race_id>/cancel")
    @login_required
    def cancel(race_id):
        owned_race(race_id)
        db().execute("UPDATE races SET status='canceled' WHERE id=? AND status='started'", (race_id,))
        db().commit()
        return jsonify(canceled=True)

    @app.get("/results/<race_id>")
    @login_required
    def result(race_id):
        row = owned_race(race_id)
        if row["status"] != "completed":
            abort(404)
        return render_template("result.html", race=row)

    return app
