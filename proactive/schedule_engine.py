import sqlite3
import time
import math

from pathlib import Path
from datetime import datetime, timedelta
from contextlib import closing


class ScheduleEngine:

    def __init__(self, database=None):

        self.path = Path(database) if database else (
            Path(__file__).resolve().parents[1]
            / "memory"
            / "schedules.db"
        )

        self.path.parent.mkdir(
            parents=True, exist_ok=True
        )

        with closing(self.connect()) as db, db:

            db.execute("""
                CREATE TABLE IF NOT EXISTS schedules (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    mode TEXT NOT NULL,
                    interval_seconds INTEGER,
                    hour INTEGER,
                    minute INTEGER,
                    next_run REAL NOT NULL,
                    status TEXT NOT NULL DEFAULT 'active'
                )
            """)

        print("[SCHEDULE ENGINE] Ready.")

    def connect(self):

        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        return db

    def next_daily(self, hour, minute):

        now = datetime.now()

        target = now.replace(
            hour=hour,
            minute=minute,
            second=0,
            microsecond=0
        )

        if target <= now:
            target += timedelta(days=1)

        return target.timestamp()

    def create_daily(self, title, hour, minute):

        due = self.next_daily(hour, minute)

        with closing(self.connect()) as db, db:

            cursor = db.execute("""
                INSERT INTO schedules
                (title, mode, hour, minute, next_run)
                VALUES (?, 'daily', ?, ?, ?)
            """, (title, hour, minute, due))

            return cursor.lastrowid

    def create_interval(self, title, seconds):

        if seconds < 60:
            raise ValueError(
                "Recurring interval must be at least one minute."
            )

        with closing(self.connect()) as db, db:

            cursor = db.execute("""
                INSERT INTO schedules
                (title, mode, interval_seconds, next_run)
                VALUES (?, 'interval', ?, ?)
            """, (
                title,
                seconds,
                time.time() + seconds
            ))

            return cursor.lastrowid

    def list_tasks(self):

        with closing(self.connect()) as db:

            rows = db.execute("""
                SELECT * FROM schedules
                WHERE status != 'cancelled'
                ORDER BY next_run
            """).fetchall()

        return [dict(row) for row in rows]

    def due(self):

        with closing(self.connect()) as db:

            rows = db.execute("""
                SELECT * FROM schedules
                WHERE status = 'active'
                AND next_run <= ?
                ORDER BY next_run
            """, (time.time(),)).fetchall()

        return [dict(row) for row in rows]

    def advance(self, record):

        if record["mode"] == "daily":

            next_run = self.next_daily(
                record["hour"],
                record["minute"]
            )

        else:

            interval = record["interval_seconds"]
            now = time.time()

            steps = max(
                1,
                math.floor(
                    (now - record["next_run"]) / interval
                ) + 1
            )

            next_run = (
                record["next_run"] + steps * interval
            )

        with closing(self.connect()) as db, db:

            db.execute("""
                UPDATE schedules
                SET next_run = ?
                WHERE id = ?
                AND status = 'active'
            """, (next_run, record["id"]))

    def change_status(self, schedule_id, status):

        if status not in {
            "active", "paused", "cancelled"
        }:
            raise ValueError("Invalid schedule status.")

        with closing(self.connect()) as db, db:

            record = db.execute("""
                SELECT * FROM schedules
                WHERE id = ?
                AND status != 'cancelled'
            """, (schedule_id,)).fetchone()

            if record is None:
                return False

            next_run = record["next_run"]

            if status == "active" and record["status"] == "paused":

                if record["mode"] == "daily":

                    next_run = self.next_daily(
                        record["hour"],
                        record["minute"]
                    )

                else:

                    next_run = (
                        time.time()
                        + record["interval_seconds"]
                    )

            db.execute("""
                UPDATE schedules
                SET status = ?, next_run = ?
                WHERE id = ?
            """, (status, next_run, schedule_id))

            return True
