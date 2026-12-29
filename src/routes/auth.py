import secrets

from flask import Blueprint, current_app, request, render_template, redirect, url_for, jsonify
from flask_login import current_user, login_user, logout_user
from src.session import User
from src.limiter import limiter, login_key

# Database
from src.database.db import create_conn
from psycopg2 import Error, errors

# Third party
from argon2 import PasswordHasher, exceptions

# Queries
from src.database.queries.auth import fetch_email
from src.database.queries.sessions import create_session, delete_session

# Utils
from src.utils.getDevice import getDevice
from src.utils.validateEmail import validateEmail
from src.utils.validateName import validateName
from src.utils.validatePwd import validatePwd



auth_bp = Blueprint("auth", __name__)

# Hash of a random password that nobody knows, used when the email does not exist
DUMMY_HASH = PasswordHasher().hash(secrets.token_hex(32))

@auth_bp.route("/signup", methods=["GET", "POST"])
# Counts created accounts and repeated emails, but not typing mistakes (400)
@limiter.limit("5 per hour", methods=["POST"], deduct_when=lambda response: response.status_code in (200, 409))
def signup():

    if request.method == "POST":
        # Get data - claude code gave me this recomendation
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            data = {}

        # Extract data
        name = data.get("name")
        mail = data.get("email")
        pwd = data.get("pwd")

        # Sanitized data - claude code gave me this recomendation
        name = name.strip() if isinstance(name, str) else name
        mail = mail.strip().lower() if isinstance(mail, str) else mail
        pwd = pwd.strip() if isinstance(pwd, str) else pwd

        # check inputs, with utilites
        if not validateName(name):
            return jsonify({ "state": False, "message": "Name must be between 3 and 255 characters." }), 400
        if not validateEmail(mail):
            return jsonify({ "state": False, "message": "Invalid email address." }), 400
        if not validatePwd(pwd):
            return jsonify({ "state": False, "message": "Password must be between 8 and 255 characters." }), 400

        # hash password and create user
        ph = PasswordHasher()
        hashedPwd = ph.hash(pwd)

        try:
            with create_conn() as connection:
                with connection.cursor() as cur:
                    cur.execute(
                        "INSERT INTO users (name, mail, password) VALUES (%s, %s, %s)",
                        (name, mail, hashedPwd)
                    )
            return jsonify({ "state": True, "message": "User created successfully!" }), 200
        except errors.UniqueViolation:
            return jsonify({ "state": False, "message": "The user already exists" }), 409
        except Error:
            current_app.logger.exception("Unable to create user")
            return jsonify({ "state": False, "message": "Oops! An error occurred" }), 500

    return render_template("pages/signup.html")


@auth_bp.route("/login", methods=["GET", "POST"])
@limiter.limit("20 per minute", methods=["POST"])
# Only failed attempts count
@limiter.limit("5 per 15 minutes", methods=["POST"], key_func=login_key, deduct_when=lambda response: response.status_code == 401)
def login():

    if request.method == "POST":
        ph = PasswordHasher()

        # Get data - claude code gave me this recomendation
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            data = {}

        # extract data
        mail = data.get("email")
        pwd = data.get("pwd")

        # Sanitized data - claude code gave me this recomendation
        mail = mail.strip().lower() if isinstance(mail, str) else mail
        pwd = pwd.strip() if isinstance(pwd, str) else pwd

        # check inputs, with utilites
        if not validateEmail(mail) or not validatePwd(pwd):
            return jsonify({ "state": False, "message": "Invalid Credentials" }), 401

        # fetch_email returns False if the database failed, None if the user does not exist
        result = fetch_email(mail)
        if result is False:
            return jsonify({ "state": False, "message": "Oops! An error occurred" }), 500

        try:
            # verify raises VerifyMismatchError if the password is wrong. Without a user it checks the
            # dummy hash, so the time of the answer does not reveal if the email has an account
            ph.verify(result["password"] if result else DUMMY_HASH, pwd)

            # This browser is replacing its session, so do not leave the previous one open
            if current_user.is_authenticated:
                delete_session(current_user.session_id)

            session_id = create_session(result["id"], getDevice(request.user_agent.string))
            user = User(result["id"], result["name"], result["mail"], session_id)
            login_user(user)

            return jsonify({ "state": True, "redirect": "/" }), 200
        except exceptions.VerifyMismatchError:
            return jsonify({ "state": False, "message": "Invalid Credentials" }), 401
        except Exception:
            current_app.logger.exception("Unable to log in")
            return jsonify({ "state": False, "message": "Oops! An error occurred" }), 500

    return render_template("pages/login.html")


@auth_bp.route("/logout", methods=["POST"])
def logout():
    # Deleting the cookie is not enough: a copy of it would still work
    if current_user.is_authenticated:
        delete_session(current_user.session_id)

    logout_user()
    return redirect(url_for("auth.login"))