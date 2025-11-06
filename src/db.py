import os
import sqlite3
from contextlib import contextmanager


DB_PATH = os.environ.get("SAFEVAULT_DB", os.path.join(os.path.dirname(os.path.dirname(__file__)), "safevault.db"))
SCHEMA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database.sql")


def initialize_database() -> None:
    if not os.path.exists(DB_PATH):
        # Ensure file exists
        open(DB_PATH, "a").close()
    # Apply schema idempotently
    if os.path.exists(SCHEMA_PATH):
        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            schema_sql = f.read()
        with sqlite3.connect(DB_PATH) as conn:
            conn.executescript(schema_sql)


@contextmanager
def get_db_connection():
    initialize_database()
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.row_factory = sqlite3.Row
        yield conn
        conn.commit()
    finally:
        conn.close()


def execute_write(query: str, params: tuple = ()) -> int:
    with get_db_connection() as conn:
        cur = conn.execute(query, params)
        return cur.lastrowid


def fetchone(query: str, params: tuple = ()):  # Returns Row or None
    with get_db_connection() as conn:
        cur = conn.execute(query, params)
        return cur.fetchone()


def fetchall(query: str, params: tuple = ()):  # Returns list[Row]
    with get_db_connection() as conn:
        cur = conn.execute(query, params)
        return cur.fetchall()


