from flask import request
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_login import current_user


# The counters live in memory: they reset on restart and each process has its own
limiter = Limiter(
    key_func=get_remote_address,
    storage_uri="memory://",
    strategy="moving-window",
)


# Not by email alone: anyone could lock another user out of their account
def login_key():
    data = request.get_json(silent=True)
    mail = data.get("email") if isinstance(data, dict) else None
    mail = mail.strip().lower() if isinstance(mail, str) else ""
    return f"{get_remote_address()} {mail}"


def user_key():
    if current_user.is_authenticated:
        return str(current_user.id)
    return get_remote_address()


# Shared: changing the password and deleting the account use the same counter,
# and only wrong passwords (403) count
limit_password = limiter.shared_limit(
    "5 per 15 minutes",
    scope="password",
    key_func=user_key,
    deduct_when=lambda response: response.status_code == 403,
)

# Shared by creating, editing and deleting tasks
limit_tasks = limiter.shared_limit("60 per minute", scope="tasks", key_func=user_key)
