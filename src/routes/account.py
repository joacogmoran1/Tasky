# Flask
from flask import Blueprint, current_app, request, render_template, jsonify
from flask_login import login_required, current_user, login_user, logout_user
from src.session import User

# Third party
from argon2 import PasswordHasher, exceptions

# Rate limits
from src.limiter import limit_password

# Queries
from src.database.queries.auth import fetch_email
from src.database.queries.account import update_password, delete_user

# Utils
from src.utils.validatePwd import validatePwd


account_bp = Blueprint("account", __name__)


@account_bp.route("/config")
@login_required
def config():
    return render_template(
        "pages/config.html",
        name=current_user.name,
    )


@account_bp.route("/api/account/change-password", methods=["POST"])
@login_required
@limit_password
def change_password():
    try:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            data = {}

        current_pwd = data.get("current_pwd")
        new_pwd = data.get("new_pwd")

        # Same strip as in signup and login, so the passwords match
        current_pwd = current_pwd.strip() if isinstance(current_pwd, str) else current_pwd
        new_pwd = new_pwd.strip() if isinstance(new_pwd, str) else new_pwd

        if not validatePwd(current_pwd):
            return jsonify({"state": False, "message": "Current password is incorrect"}), 403

        if not validatePwd(new_pwd):
            return jsonify({"state": False, "message": "Password must be between 8 and 255 characters."}), 400

        # current_user does not store the hash, so get it from the database
        user = fetch_email(current_user.mail)
        if not user:
            return jsonify({"state": False, "message": "Unable to change password"}), 500

        ph = PasswordHasher()
        try:
            # verify raises VerifyMismatchError if the password is wrong
            ph.verify(user["password"], current_pwd)
        except exceptions.VerifyMismatchError:
            return jsonify({"state": False, "message": "Current password is incorrect"}), 403

        session_id = update_password(current_user.id, ph.hash(new_pwd))
        if session_id is None:
            return jsonify({"state": False, "message": "Unable to change password"}), 500

        # The change closed every session, so log in again on this device only
        login_user(User(user["id"], user["name"], user["mail"], session_id))

        return jsonify({"state": True, "message": "Password changed successfully"}), 200
    except Exception:
        current_app.logger.exception("Unable to change password")
        return jsonify({"state": False, "message": "Unable to change password"}), 500


@account_bp.route("/api/account/delete", methods=["DELETE"])
@login_required
@limit_password
def delete_account():
    try:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            data = {}

        pwd = data.get("pwd")
        pwd = pwd.strip() if isinstance(pwd, str) else pwd

        if not validatePwd(pwd):
            return jsonify({"state": False, "message": "Password is incorrect"}), 403

        user = fetch_email(current_user.mail)
        if not user:
            return jsonify({"state": False, "message": "Unable to delete account"}), 500

        # Deleting cannot be undone, so confirm the password first
        try:
            PasswordHasher().verify(user["password"], pwd)
        except exceptions.VerifyMismatchError:
            return jsonify({"state": False, "message": "Password is incorrect"}), 403

        if not delete_user(current_user.id):
            return jsonify({"state": False, "message": "Unable to delete account"}), 500

        logout_user()
        return jsonify({"state": True, "message": "Account deleted successfully"}), 200
    except Exception:
        current_app.logger.exception("Unable to delete account")
        return jsonify({"state": False, "message": "Unable to delete account"}), 500
