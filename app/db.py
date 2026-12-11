"""SQLite connection helper."""
import os
import sqlite3
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "database" / "wiremit.db"


def connect():
    """Open the EXISTING database. mode=rw stops SQLite creating an empty file."""
    path = Path(os.getenv("DATABASE_PATH") or DEFAULT_PATH).resolve()
    connection = sqlite3.connect(f"{path.as_uri()}?mode=rw", uri=True)
    connection.row_factory = sqlite3.Row  # read columns by name
    connection.execute("PRAGMA foreign_keys = ON")  # needed on every connection
    return connection
