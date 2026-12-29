from src.database.db import create_conn
from src.database.sql.load_sql import load_sql


UPDATE_PASSWORD = load_sql("update_password.sql")
DELETE_USER_TASKS = load_sql("delete_user_tasks.sql")
DELETE_USER = load_sql("delete_user.sql")


# Returns the new session id, or None if the user does not exist.
# Replacing it closes every open session of the user
def update_password(user_id, hashed_pwd):
    with create_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                UPDATE_PASSWORD,
                (hashed_pwd, user_id)
            )
            row = cur.fetchone()
            return row["session_id"] if row else None


def delete_user(user_id):
    # One transaction: if any DELETE fails, none of them is applied
    with create_conn() as conn:
        with conn.cursor() as cur:
            # Movements go first, because they reference the user
            cur.execute(DELETE_USER_TASKS, (user_id,))
            cur.execute(DELETE_USER, (user_id,))
            return cur.rowcount == 1
