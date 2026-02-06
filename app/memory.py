from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable, List, Tuple


@dataclass(frozen=True)
class MemoryRecord:
    role: str
    content: str
    created_at: str


class MemoryStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS summaries (
                    user_id TEXT PRIMARY KEY,
                    summary TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS outbox (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    to_name TEXT NOT NULL,
                    content TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    sent_at TEXT
                )
                """
            )

    def add_message(self, user_id: str, role: str, content: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO messages (user_id, role, content, created_at) VALUES (?, ?, ?, ?)",
                (user_id, role, content, datetime.utcnow().isoformat()),
            )

    def get_recent_messages(self, user_id: str, limit: int = 8) -> List[MemoryRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT role, content, created_at
                FROM messages
                WHERE user_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (user_id, limit),
            ).fetchall()
        rows.reverse()
        return [MemoryRecord(*row) for row in rows]

    def get_summary(self, user_id: str) -> str:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT summary FROM summaries WHERE user_id = ?",
                (user_id,),
            ).fetchone()
        return row[0] if row else ""

    def update_summary(self, user_id: str, summary: str) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO summaries (user_id, summary, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET summary = excluded.summary, updated_at = excluded.updated_at
                """,
                (user_id, summary, datetime.utcnow().isoformat()),
            )

    def enqueue_outbox(self, to_name: str, content: str) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO outbox (to_name, content, status, created_at)
                VALUES (?, ?, 'pending', ?)
                """,
                (to_name, content, datetime.utcnow().isoformat()),
            )

    def fetch_pending_outbox(self, limit: int = 5) -> Iterable[Tuple[int, str, str]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, to_name, content
                FROM outbox
                WHERE status = 'pending'
                ORDER BY id ASC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return rows

    def mark_outbox_sent(self, outbox_id: int) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE outbox
                SET status = 'sent', sent_at = ?
                WHERE id = ?
                """,
                (datetime.utcnow().isoformat(), outbox_id),
            )
