import os
import sqlite3
from collections.abc import Generator
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "students.db"


def get_db_path() -> str:
    """Return the SQLite database file path."""
    return os.getenv("DATABASE_PATH", str(DEFAULT_DB_PATH))


def get_connection(db_path: str | None = None) -> sqlite3.Connection:
    """Create a SQLite connection configured with Row factory."""
    target_path = db_path or get_db_path()
    conn = sqlite3.connect(target_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str | None = None) -> None:
    """Initialize the students table if it does not already exist."""
    conn = get_connection(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                age INTEGER NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def get_db() -> Generator[sqlite3.Connection, None, None]:
    """FastAPI dependency that yields a SQLite connection and closes it afterward."""
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()
