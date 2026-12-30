from datetime import datetime, timedelta
from contextlib import closing

from proactive.system_monitor import SystemMonitor
from proactive.reminder_engine import ReminderEngine
from proactive.schedule_engine import ScheduleEngine


class DailyBriefing:

    def __init__(self):

        self.monitor = SystemMonitor()
        self.reminders = ReminderEngine()
        self.schedules = ScheduleEngine()

        print("[DAILY BRIEFING] Ready.")

    def greeting(self):

        hour = datetime.now().hour

        if hour < 12:
            return "Good morning"

        if hour < 17:
            return "Good afternoon"

        if hour < 21:
            return "Good evening"

        return "Hello"

    def agenda(self, day_offset=0):

        day = datetime.now().date() + timedelta(
            days=day_offset
        )

        start = datetime.combine(
            day, datetime.min.time()
        )

        end = start + timedelta(days=1)

        items = []

        for record in self.reminders.pending():

            due = datetime.fromtimestamp(
                record["due_at"]
            )

            if start <= due < end:

                items.append({
                    "title": record["title"],
                    "time": due,
                    "type": record["kind"]
                })

        for record in self.schedules.list_tasks():

            if record["status"] != "active":
                continue

            if record["mode"] == "daily":

                due = start.replace(
                    hour=record["hour"],
                    minute=record["minute"]
                )

                next_run = datetime.fromtimestamp(
                    record["next_run"]
                )

                if due < next_run:
                    continue

            else:

                due = datetime.fromtimestamp(
                    record["next_run"]
                )

                interval = timedelta(
                    seconds=record["interval_seconds"]
                )

                if due < start:

                    steps = (start - due) // interval

                    due += interval * steps

                    if due < start:
                        due += interval

            if start <= due < end:

                items.append({
                    "title": record["title"],
                    "time": due,
                    "type": "recurring"
                })

        return sorted(
            items,
            key=lambda item: item["time"]
        )

    def completed_today(self):

        now = datetime.now()

        start = now.replace(
            hour=0,
            minute=0,
            second=0,
            microsecond=0
        )

        with closing(self.reminders.connect()) as db:

            row = db.execute("""
                SELECT COUNT(*) AS total
                FROM reminders
                WHERE status = 'completed'
                AND due_at >= ?
                AND due_at <= ?
            """, (
                start.timestamp(),
                now.timestamp()
            )).fetchone()

        return row["total"]

    def system_summary(self):

        data = self.monitor.snapshot()

        battery = data.get("battery")

        response = (
            f"CPU usage is {data['cpu']['usage']:.0f} percent, "
            f"memory usage is {data['ram']['usage']:.0f} percent, "
            f"and your system drive has "
            f"{data['disk']['free_gb']:.1f} gigabytes free."
        )

        if battery:

            response += (
                f" Your battery is at "
                f"{battery['percent']:.0f} percent."
            )

            if battery["plugged"]:
                response += " Your charger is connected."

        return response

    def print_agenda(self, items):

        print("\n=== BUJJI AGENDA ===")

        if not items:
            print("No scheduled items found.")

        for item in items:

            print(
                item["time"].strftime("%I:%M %p"),
                "|", item["title"],
                "|", item["type"]
            )

    def briefing(self, mode="daily"):

        items = self.agenda()

        self.print_agenda(items)

        if mode == "morning":
            greeting = "Good morning"

        elif mode == "evening":
            greeting = "Good evening"

        else:
            greeting = self.greeting()

        response = (
            f"{greeting}, Ram. "
            f"Today is {datetime.now().strftime('%A, %d %B')}. "
        )

        if items:

            response += (
                f"You have {len(items)} upcoming "
                "agenda entries today. "
            )

        else:

            response += (
                "You have no upcoming scheduled "
                "items today. "
            )

        if mode == "evening":

            response += (
                f"{self.completed_today()} reminders "
                "due today have been completed. "
            )

        response += self.system_summary()

        response += (
            " Your detailed agenda is displayed "
            "in the terminal."
        )

        return response
