from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Generator

from .config import get_settings


def get_connection() -> sqlite3.Connection:
    settings = get_settings()
    db_path: Path = settings.database_path
    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    # Ensure schema exists for every new connection (idempotent).
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            received_at TEXT NOT NULL,
            ip_address TEXT,
            secret_valid INTEGER NOT NULL,
            payload TEXT NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def init_db() -> None:
    # Calling get_connection() is enough because it ensures schema creation.
    conn = get_connection()
    conn.close()


def get_db() -> Generator[sqlite3.Connection, None, None]:
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

