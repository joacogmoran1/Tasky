import os

# Flask
from flask import Flask, render_template
from flask_login import login_required, current_user

# env
from dotenv import load_dotenv
load_dotenv()

# Database
from src.database.db import init_db

# Session
from src.session import login_manager

# Routes
from src.routes.auth import auth_bp
from src.routes.account import account_bp
from src.routes.tasks import tasks_bp


app = Flask(__name__, template_folder="src/templates", static_folder="src/static")
app.secret_key = os.getenv("SECRET_KEY")
app.config.update(
    # Other sites cannot send the cookie in their POST requests
    SESSION_COOKIE_SAMESITE="Lax",
    # When true, the browser only sends the cookie over HTTPS
    SESSION_COOKIE_SECURE=os.getenv("HTTPS", "").strip().lower() == "true",
)
login_manager.init_app(app)
init_db()

app.register_blueprint(auth_bp)
app.register_blueprint(account_bp)
app.register_blueprint(tasks_bp)


@app.route("/", methods=["GET"])
@login_required
def home():
    return render_template("pages/home.html")


@app.errorhandler(404)
def page_not_found(error):
    return render_template("pages/404.html"), 404

if __name__ == "__main__":
    app.run()