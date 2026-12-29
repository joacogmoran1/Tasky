from flask import jsonify, redirect, request
from flask_login import UserMixin, LoginManager, login_url

# Queries
from src.database.queries.auth import fetch_user_by_session_id


login_manager = LoginManager()
login_manager.login_view = "auth.login" 


class User(UserMixin):
    def __init__(self, id, name, mail, session_id):
        self.id = id
        self.name = name
        self.mail = mail
        self.session_id = session_id

    # What Flask-Login stores in the cookie. Unlike the user id, it can be replaced to close the sessions
    def get_id(self):
        return str(self.session_id)


@login_manager.user_loader
def load_user(session_id):
    row = fetch_user_by_session_id(session_id)
    if row is None:
        return None

    return User(row["id"], row["name"], row["mail"], row["session_id"])


@login_manager.unauthorized_handler
def handle_unauthorized():
    # The API answers with JSON, the pages redirect to the login
    if request.path.startswith("/api/"):
        message = "Your session has expired. Please log in again."
        return jsonify({"state": False, "error": message, "message": message}), 401

    return redirect(login_url(login_manager.login_view, request.url))
