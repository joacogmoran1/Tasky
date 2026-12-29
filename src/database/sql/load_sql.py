from pathlib import Path

SQL_DIR = Path(__file__).parent


def load_sql(path):
    return (SQL_DIR / path).read_text(encoding="utf-8")
