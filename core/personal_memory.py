import sqlite3

from pathlib import Path
from datetime import datetime, timezone
from contextlib import closing


class PersonalMemory:

    def __init__(self):

        self.path = (
            Path(__file__).resolve().parents[1]
            / "memory"
            / "personal_memory.db"
        )

        self.path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.initialize()

        print("[MEMORY] Permanent local memory ready.")

    def connect(self):

        return sqlite3.connect(
            self.path,
            timeout=10
        )

    def timestamp(self):

        return datetime.now(
            timezone.utc
        ).isoformat()

    def initialize(self):

        with closing(self.connect()) as db, db:

            db.executescript("""
                CREATE TABLE IF NOT EXISTS personal_facts (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request TEXT NOT NULL,
                    response TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS operations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    operation TEXT NOT NULL,
                    status TEXT NOT NULL,
                    result TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
            """)

    def remember(self, key, value):

        key = key.strip().casefold()
        value = value.strip()

        if not key or not value:
            raise ValueError("Memory cannot be empty.")

        with closing(self.connect()) as db, db:

            db.execute("""
                INSERT INTO personal_facts
                (key, value, updated_at)
                VALUES (?, ?, ?)

                ON CONFLICT(key) DO UPDATE SET
                    value = excluded.value,
                    updated_at = excluded.updated_at
            """, (
                key,
                value,
                self.timestamp()
            ))

        return True

    def recall(self, key):

        with closing(self.connect()) as db:

            row = db.execute("""
                SELECT value
                FROM personal_facts
                WHERE key = ?
            """, (
                key.strip().casefold(),
            )).fetchone()

        return row[0] if row else None

    def forget(self, key):

        with closing(self.connect()) as db, db:

            result = db.execute("""
                DELETE FROM personal_facts
                WHERE key = ?
            """, (
                key.strip().casefold(),
            ))

            return result.rowcount > 0

    def list_facts(self):

        with closing(self.connect()) as db:

            rows = db.execute("""
                SELECT key, value
                FROM personal_facts
                ORDER BY updated_at DESC
            """).fetchall()

        return dict(rows)

    def save_conversation(self, request, response):

        with closing(self.connect()) as db, db:

            db.execute("""
                INSERT INTO conversations
                (request, response, created_at)
                VALUES (?, ?, ?)
            """, (
                request,
                response,
                self.timestamp()
            ))

    def recent_conversations(self, limit=10):

        limit = max(1, min(int(limit), 50))

        with closing(self.connect()) as db:

            rows = db.execute("""
                SELECT request, response
                FROM conversations
                ORDER BY id DESC
                LIMIT ?
            """, (limit,)).fetchall()

        return [
            {
                "request": request,
                "response": response
            }
            for request, response in reversed(rows)
        ]

    def save_operation(
        self, operation, status, result
    ):

        with closing(self.connect()) as db, db:

            db.execute("""
                INSERT INTO operations
                (operation, status, result, created_at)
                VALUES (?, ?, ?, ?)
            """, (
                operation,
                status,
                result,
                self.timestamp()
            ))

    def last_operation(self):

        with closing(self.connect()) as db:

            row = db.execute("""
                SELECT operation, status, result
                FROM operations
                ORDER BY id DESC
                LIMIT 1
            """).fetchone()

        if not row:
            return None

        return {
            "operation": row[0],
            "status": row[1],
            "result": row[2]
        }

    def stats(self):

        with closing(self.connect()) as db:

            return {
                "personal_facts": db.execute(
                    "SELECT COUNT(*) FROM personal_facts"
                ).fetchone()[0],

                "conversations": db.execute(
                    "SELECT COUNT(*) FROM conversations"
                ).fetchone()[0],

                "operations": db.execute(
                    "SELECT COUNT(*) FROM operations"
                ).fetchone()[0],

                "database_size": self.path.stat().st_size
            }
