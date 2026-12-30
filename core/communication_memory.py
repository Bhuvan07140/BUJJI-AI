import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from contextlib import closing


class CommunicationMemory:

    def __init__(self):

        self.path = (
            Path(__file__).resolve().parents[1]
            / "memory"
            / "communication.db"
        )

        self.path.parent.mkdir(
            parents=True, exist_ok=True
        )

        with closing(self.connect()) as db, db:

            db.execute("""
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    platform TEXT NOT NULL,
                    operation TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

        print("[COMMUNICATION MEMORY] Ready.")

    def connect(self):

        return sqlite3.connect(self.path, timeout=10)

    def record(self, platform, operation, status):

        allowed = {
            "success", "failed", "cancelled",
            "requested", "uncertain", "partial"
        }

        if status not in allowed:
            raise ValueError("Invalid operation status.")

        with closing(self.connect()) as db, db:

            db.execute("""
                INSERT INTO history
                (platform, operation, status, created_at)
                VALUES (?, ?, ?, ?)
            """, (
                platform,
                operation,
                status,
                datetime.now(timezone.utc).isoformat()
            ))

        print("[COMMUNICATION SAVED]", platform, status)

    def recent(self, limit=5):

        limit = max(1, min(int(limit), 50))

        with closing(self.connect()) as db:

            db.row_factory = sqlite3.Row

            rows = db.execute("""
                SELECT * FROM history
                ORDER BY id DESC
                LIMIT ?
            """, (limit,)).fetchall()

        return [dict(row) for row in rows]

    def last(self):

        records = self.recent(1)

        return records[0] if records else None

    def clear(self):

        with closing(self.connect()) as db, db:
            db.execute("DELETE FROM history")
