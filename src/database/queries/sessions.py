from src.database.db import create_conn
from src.database.sql.load_sql import load_sql


CREATE_SESSION = load_sql("create_session.sql")
DELETE_SESSION = load_sql("delete_session.sql")
DELETE_EXPIRED_SESSIONS = load_sql("delete_expired_sessions.sql")


# Returns the id of the new session
def create_session(user_id):
    with create_conn() as conn:
        with conn.cursor() as cur:
            # Nothing else cleans the table, so each log in removes the old sessions of all users
            cur.execute(DELETE_EXPIRED_SESSIONS)
            cur.execute(CREATE_SESSION, (user_id,))
            return cur.fetchone()["id"]


def delete_session(session_id):
    with create_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(DELETE_SESSION, (session_id,))
