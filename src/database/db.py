import os

# Context manager
from contextlib import contextmanager

# Database
from psycopg2.extras import RealDictCursor
from psycopg2.pool import ThreadedConnectionPool


# Opening a connection is slow, so the pool keeps 2 open to reuse them and allows up to 10 at once
pool = ThreadedConnectionPool(
    2, 10,
    host=os.getenv("DB_HOST"), dbname=os.getenv("DB_NAME"), user=os.getenv("DB_USER"),
    password=os.getenv("DB_PWD"), port=os.getenv("DB_PORT"),
    cursor_factory=RealDictCursor,
)


# Borrows a connection from the pool and returns it at the end
@contextmanager
def create_conn():
    conn = pool.getconn()
    try:
        # Commit if everything went well, rollback if there was an error
        with conn:
            yield conn
    finally:
        # Does not close it: it goes back to the pool, which discards it if it is broken
        pool.putconn(conn)


def init_db():
    
    with create_conn() as connection:
        with connection.cursor() as cur:

            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    name VARCHAR(255) NOT NULL,
                    mail VARCHAR(255) NOT NULL UNIQUE,
                    password VARCHAR(255) NOT NULL
                )
            """)

            # One row per device. The cookie stores the id, so deleting the row closes that session
            cur.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    user_id UUID NOT NULL REFERENCES users (id),
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)

            # Added apart so that existing tables get it too
            cur.execute("""
                ALTER TABLE sessions ADD COLUMN IF NOT EXISTS
                    device VARCHAR(255) NOT NULL DEFAULT 'Unknown device'
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    user_id UUID NOT NULL,
                    name VARCHAR(255) NOT NULL,
                    description VARCHAR(255) NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    CONSTRAINT fk_user_expense FOREIGN KEY (user_id) REFERENCES users (id)
                )
            """)


if __name__ == "__main__":
    init_db()