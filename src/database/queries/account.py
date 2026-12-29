from src.database.db import create_conn
from src.database.sql.load_sql import load_sql


UPDATE_PASSWORD = load_sql("update_password.sql")
CREATE_SESSION = load_sql("create_session.sql")
DELETE_USER_SESSIONS = load_sql("delete_user_sessions.sql")
DELETE_USER_TASKS = load_sql("delete_user_tasks.sql")
DELETE_USER = load_sql("delete_user.sql")


# Closes every session of the user and opens a new one for the current device.
# Returns the id of the new session, or None if the user does not exist
def update_password(user_id, hashed_pwd, device):
    # One transaction: the password never changes without closing the sessions
    with create_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                UPDATE_PASSWORD,
                (hashed_pwd, user_id)
            )
            if cur.rowcount == 0:
                return None

            cur.execute(DELETE_USER_SESSIONS, (user_id,))
            cur.execute(CREATE_SESSION, (user_id, device))
            return cur.fetchone()["id"]


def delete_user(user_id):
    # One transaction: if any DELETE fails, none of them is applied
    with create_conn() as conn:
        with conn.cursor() as cur:
            # Sessions and tasks go first, because they reference the user
            cur.execute(DELETE_USER_SESSIONS, (user_id,))
            cur.execute(DELETE_USER_TASKS, (user_id,))
            cur.execute(DELETE_USER, (user_id,))
            return cur.rowcount == 1
