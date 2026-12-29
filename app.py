import os
from datetime import timedelta

# Flask
from flask import Flask, abort, jsonify, redirect, render_template, request, url_for
from flask_login import login_required, current_user
from flask_wtf.csrf import CSRFError, CSRFProtect

# env
from dotenv import load_dotenv
load_dotenv()

# Database
from src.database.db import init_db

# Session
from src.session import login_manager

# Rate limits
from src.limiter import limiter

# Routes
from src.routes.auth import auth_bp
from src.routes.account import account_bp
from src.routes.tasks import tasks_bp


# Anyone who guesses the key can forge a session, so do not start with a weak one
SECRET_KEY = os.getenv("SECRET_KEY", "")
if len(SECRET_KEY) < 32:
    raise RuntimeError(
        "SECRET_KEY must have at least 32 characters. Generate one with: "
        'python -c "import secrets; print(secrets.token_hex(32))"'
    )

# true when the site is served over HTTPS
HTTPS = os.getenv("HTTPS", "").strip().lower() == "true"

# Only files of this site can be loaded: no inline scripts or styles, and no other site can frame it
CONTENT_SECURITY_POLICY = (
    "default-src 'self'; object-src 'none'; base-uri 'none'; "
    "form-action 'self'; frame-ancestors 'none'"
)

app = Flask(__name__, template_folder="src/templates", static_folder="src/static")
app.secret_key = SECRET_KEY
app.config.update(
    # Other sites cannot send the cookie in their POST requests
    SESSION_COOKIE_SAMESITE="Lax",
    # When true, the browser only sends the cookie over HTTPS
    SESSION_COOKIE_SECURE=HTTPS,
    # Also the maximum age that Flask accepts for the signed cookie
    PERMANENT_SESSION_LIFETIME=timedelta(days=7),
    # 16 KB, enough for every form
    MAX_CONTENT_LENGTH=16 * 1024,
    # The CSRF token lasts as long as the session, so a tab left open keeps working
    WTF_CSRF_TIME_LIMIT=None,
)

login_manager.init_app(app)
# Every POST, PUT and DELETE needs a valid token
CSRFProtect(app)
limiter.init_app(app)
init_db()

app.register_blueprint(auth_bp)
app.register_blueprint(account_bp)
app.register_blueprint(tasks_bp)


# Checked here because the routes catch every exception and would answer 500
@app.before_request
def check_request_size():
    if (request.content_length or 0) > app.config["MAX_CONTENT_LENGTH"]:
        abort(413)


@app.after_request
def add_security_headers(response):
    response.headers["Content-Security-Policy"] = CONTENT_SECURITY_POLICY
    response.headers["X-Content-Type-Options"] = "nosniff"
    # Not "no-referrer": Flask-WTF checks the referrer over HTTPS
    response.headers["Referrer-Policy"] = "same-origin"

    # Pages and API answers have private data, so the browser must not save them
    if request.endpoint != "static":
        response.headers["Cache-Control"] = "no-store"

    # The browser will use only HTTPS with this site for a year
    if HTTPS:
        response.headers["Strict-Transport-Security"] = "max-age=31536000"

    return response


@app.route("/", methods=["GET"])
@login_required
def home():
    return render_template("pages/home.html")


@app.errorhandler(404)
def page_not_found(error):
    return render_template("pages/404.html"), 404


@app.errorhandler(CSRFError)
def invalid_csrf_token(error):
    # Log out is a plain form, so it needs a page. Home redirects to the login if there is no session
    if request.path == url_for("auth.logout"):
        return redirect(url_for("home"))

    return jsonify({"state": False, "message": "Your session has expired. Please reload the page."}), 400


@app.errorhandler(413)
def request_too_large(error):
    return jsonify({"state": False, "message": "The request is too large."}), 413


@app.errorhandler(429)
def too_many_requests(error):
    app.logger.warning("Rate limit reached: %s %s from %s", request.method, request.path, request.remote_addr)
    return jsonify({"state": False, "message": "Too many attempts. Please try again later."}), 429


if __name__ == "__main__":
    app.run()