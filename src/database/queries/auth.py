# Flask
from flask import current_app

# Datahase
from psycopg2 import Error
from src.database.db import create_conn

# SQL
from src.database.sql.load_sql import load_sql


FETCH_USER_BY_EMAIL = load_sql("fetch_user_by_email.sql")
FETCH_USER_BY_SESSION_ID = load_sql("fetch_user_by_session_id.sql")


def fetch_email(mail):
    try:
        with create_conn() as connection:
            with connection.cursor() as cur:
                cur.execute(
                    FETCH_USER_BY_EMAIL,
                    (mail,)
                )
                return cur.fetchone()
    except Error:
        current_app.logger.exception("Unable to get user")
        return False


def fetch_user_by_session_id(session_id):
    with create_conn() as connection:
        with connection.cursor() as cur:
            cur.execute(
                FETCH_USER_BY_SESSION_ID,
                (session_id,)
            )
            return cur.fetchone()
