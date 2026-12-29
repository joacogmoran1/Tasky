from src.database.db import create_conn
from src.database.sql.load_sql import load_sql


FETCH_TASKS = load_sql("fetch_tasks.sql")
CREATE_TASK = load_sql("create_task.sql")
UPDATE_TASK = load_sql("update_task.sql")
DELETE_TASK = load_sql("delete_tasks.sql")


def fetch_tasks(user_id):
    with create_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(FETCH_TASKS, (user_id,))
            return cur.fetchall()


def create_new_task(user_id, name, description):
    with create_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(CREATE_TASK, (user_id, name, description))
            return cur.fetchone()


# Returns None if the task does not exist or belongs to another user
def update_task(user_id, task_id, name, description):
    with create_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(UPDATE_TASK, (name, description, task_id, user_id))
            return cur.fetchone()


def delete_task(user_id, task_id):
    with create_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(DELETE_TASK, (task_id, user_id))
            return cur.rowcount == 1
