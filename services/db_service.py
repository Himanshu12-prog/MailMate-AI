import sqlite3
from datetime import datetime
from typing import List, Dict
from config.settings import settings


def _get_connection() -> sqlite3.Connection:
    """Opens a SQLite connection and ensures the data directory exists."""
    settings.DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(settings.DATABASE_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Creates the email_history table if it does not already exist."""
    with _get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS email_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email_type TEXT NOT NULL,
                recipient TEXT,
                tone TEXT,
                raw_input TEXT,
                subject TEXT NOT NULL,
                body TEXT NOT NULL,
                gmail_draft_id TEXT,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def save_email_record(
    email_type: str,
    subject: str,
    body: str,
    tone: str = "Professional",
    recipient: str = "",
    raw_input: str = "",
    gmail_draft_id: str = "",
) -> int:
    """Saves a generated email or reply into SQLite using parameterized queries."""
    init_db()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with _get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO email_history
                (email_type, recipient, tone, raw_input, subject, body, gmail_draft_id, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                email_type,
                recipient.strip(),
                tone,
                raw_input.strip(),
                subject.strip(),
                body.strip(),
                gmail_draft_id,
                timestamp,
            ),
        )
        conn.commit()
        return cursor.lastrowid


def fetch_email_history(search_query: str = "", limit: int = 50) -> List[Dict]:
    """Returns saved email records, newest first, with optional keyword search."""
    init_db()
    with _get_connection() as conn:
        if search_query and search_query.strip():
            like = f"%{search_query.strip()}%"
            rows = conn.execute(
                """
                SELECT * FROM email_history
                WHERE subject LIKE ? OR body LIKE ? OR recipient LIKE ? OR raw_input LIKE ?
                ORDER BY id DESC LIMIT ?
                """,
                (like, like, like, like, limit),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM email_history ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]


def delete_email_record(record_id: int) -> None:
    """Deletes a single history record by ID."""
    init_db()
    with _get_connection() as conn:
        conn.execute("DELETE FROM email_history WHERE id = ?", (record_id,))
        conn.commit()
