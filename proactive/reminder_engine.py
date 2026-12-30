import sqlite3
import time

from pathlib import Path
from datetime import datetime
from contextlib import closing


class ReminderEngine:

    def __init__(self, database=None):

        self.path = Path(database) if database else (
            Path(__file__).resolve().parents[1]
            / "memory"
            / "reminders.db"
        )

        self.path.parent.mkdir(
            parents=True, exist_ok=True
        )

        with closing(self.connect()) as db, db:

            db.execute("""
                CREATE TABLE IF NOT EXISTS reminders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    due_at REAL NOT NULL,
                    kind TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    created_at REAL NOT NULL
                )
            """)

        print("[REMINDER ENGINE] Ready.")

    def connect(self):

        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row

        return db

    def create(self, title, due_at, kind="reminder"):

        title = title.strip()

        if not title:
            raise ValueError("Reminder title is empty.")

        if due_at <= time.time():
            raise ValueError("Reminder must be in the future.")

        if kind not in {"reminder", "timer", "alarm"}:
            raise ValueError("Invalid reminder type.")

        with closing(self.connect()) as db, db:

            cursor = db.execute("""
                INSERT INTO reminders
                (title, due_at, kind, status, created_at)
                VALUES (?, ?, ?, 'pending', ?)
            """, (
                title,
                due_at,
                kind,
                time.time()
            ))

            reminder_id = cursor.lastrowid

        return reminder_id

    def pending(self):

        with closing(self.connect()) as db:

            rows = db.execute("""
                SELECT * FROM reminders
                WHERE status = 'pending'
                ORDER BY due_at
            """).fetchall()

        return [dict(row) for row in rows]

    def due(self):

        with closing(self.connect()) as db:

            rows = db.execute("""
                SELECT * FROM reminders
                WHERE status = 'pending'
                AND due_at <= ?
                ORDER BY due_at
            """, (time.time(),)).fetchall()

        return [dict(row) for row in rows]

    def complete(self, reminder_id):

        with closing(self.connect()) as db, db:

            cursor = db.execute("""
                UPDATE reminders
                SET status = 'completed'
                WHERE id = ?
                AND status = 'pending'
            """, (reminder_id,))

            return cursor.rowcount == 1

    def cancel(self, reminder_id):

        with closing(self.connect()) as db, db:

            cursor = db.execute("""
                UPDATE reminders
                SET status = 'cancelled'
                WHERE id = ?
                AND status = 'pending'
            """, (reminder_id,))

            return cursor.rowcount == 1

    def format_time(self, timestamp):

        return datetime.fromtimestamp(
            timestamp
        ).strftime("%d %b %Y, %I:%M %p")
