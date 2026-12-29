from src.database.db import create_conn
from src.database.sql.load_sql import load_sql


CREATE_SESSION = load_sql("create_session.sql")
FETCH_SESSIONS = load_sql("fetch_sessions.sql")
CLOSE_SESSION = load_sql("close_session.sql")
DELETE_SESSION = load_sql("delete_session.sql")
DELETE_EXPIRED_SESSIONS = load_sql("delete_expired_sessions.sql")


# Returns the id of the new session
def create_session(user_id, device):
    with create_conn() as conn:
        with conn.cursor() as cur:
            # Nothing else cleans the table, so each log in removes the old sessions of all users
            cur.execute(DELETE_EXPIRED_SESSIONS)
            cur.execute(CREATE_SESSION, (user_id, device))
            return cur.fetchone()["id"]


def fetch_sessions(user_id):
    with create_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(FETCH_SESSIONS, (user_id,))
            return cur.fetchall()


# For an id that comes from the request. Returns False if the session
# does not exist or belongs to another user
def close_session(user_id, session_id):
    with create_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(CLOSE_SESSION, (session_id, user_id))
            return cur.rowcount == 1


# Only for the current session, whose id comes from the signed cookie
def delete_session(session_id):
    with create_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(DELETE_SESSION, (session_id,))
