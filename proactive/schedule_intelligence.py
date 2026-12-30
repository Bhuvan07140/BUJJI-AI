import re

from datetime import datetime
from proactive.schedule_engine import ScheduleEngine


class ScheduleIntelligence:

    def __init__(self):

        self.engine = ScheduleEngine()

        print("[SCHEDULE INTELLIGENCE] Ready.")

    def normalize(self, request):

        text = request.casefold().strip().rstrip(".!?")
        text = " ".join(text.split())

        text = re.sub(
            r"^(?:hey\s+)?bujji[,\s]+",
            "",
            text
        )

        text = re.sub(
            r"\b([ap])\s*\.?\s*m\b\.?",
            lambda m: m.group(1) + "m",
            text
        )

        numbers = {
            "one": "1",
            "two": "2",
            "three": "3",
            "four": "4",
            "five": "5",
            "six": "6",
            "seven": "7",
            "eight": "8",
            "nine": "9",
            "ten": "10",
            "fifteen": "15",
            "thirty": "30"
        }

        for word, digit in numbers.items():

            text = re.sub(
                rf"\b{word}\b(?=\s+(?:minutes?|hours?|am|pm)\b)",
                digit,
                text
            )

        return text

    def handle(self, request):

        text = self.normalize(request)

        try:

            match = re.fullmatch(
                r"remind me to (.+?) "
                r"(?:every day|daily|every morning|every evening) at "
                r"(\d{1,2})(?::(\d{2}))?\s*(am|pm)",
                text
            )

            if match:

                title, hour, minute, period = match.groups()

                hour = int(hour)
                minute = int(minute or 0)

                if not 1 <= hour <= 12 or not 0 <= minute <= 59:
                    return "Ram, that time is invalid."

                hour = hour % 12

                if period == "pm":
                    hour += 12

                schedule_id = self.engine.create_daily(
                    title, hour, minute
                )

                print("[DAILY SCHEDULE SAVED]", schedule_id)

                return (
                    f"Ram, your daily reminder to {title} "
                    f"has been saved as schedule {schedule_id}."
                )

            match = re.fullmatch(
                r"remind me to (.+?) every "
                r"(\d+) (minutes?|hours?)",
                text
            )

            if match:

                title, amount, unit = match.groups()

                seconds = int(amount) * (
                    60 if unit.startswith("minute")
                    else 3600
                )

                schedule_id = self.engine.create_interval(
                    title, seconds
                )

                print("[RECURRING SCHEDULE SAVED]", schedule_id)

                return (
                    f"Ram, I will remind you to {title} "
                    f"every {amount} {unit}. "
                    f"Schedule number {schedule_id}."
                )

            if text in {
                "show my scheduled tasks",
                "show schedules",
                "list schedules",
                "show recurring reminders"
            }:

                records = self.engine.list_tasks()

                print("\n=== SCHEDULED TASKS ===")

                for record in records:

                    due = datetime.fromtimestamp(
                        record["next_run"]
                    ).strftime("%d %b %Y, %I:%M %p")

                    print(
                        record["id"],
                        "|", record["title"],
                        "|", record["mode"],
                        "|", record["status"],
                        "| Next:", due
                    )

                return (
                    f"Ram, you have {len(records)} "
                    "saved schedules."
                )

            match = re.fullmatch(
                r"(pause|resume|cancel) schedule (\d+)",
                text
            )

            if match:

                action, schedule_id = match.groups()

                statuses = {
                    "pause": "paused",
                    "resume": "active",
                    "cancel": "cancelled"
                }

                success = self.engine.change_status(
                    int(schedule_id),
                    statuses[action]
                )

                if success:

                    return (
                        f"Ram, schedule {schedule_id} "
                        f"is now {statuses[action]}."
                    )

                return "Ram, that schedule was not found."

            if (
                text.startswith("remind me")
                and (" every " in text or " daily " in text)
            ):

                return (
                    "Ram, I couldn't understand the recurring time. "
                    "No schedule has been saved."
                )

            return None

        except Exception as error:

            print("[SCHEDULE ERROR]", str(error))

            return "Sorry Ram, the schedule operation failed."

    def deliver(self, speak):

        for record in self.engine.due():

            message = (
                f"Ram, this is your scheduled reminder "
                f"to {record['title']}."
            )

            print("[SCHEDULE DUE]", record["id"])
            print("Bujji:", message)

            try:

                speak(message, "caring")

                self.engine.advance(record)

            except Exception as error:

                print("[SCHEDULE DELIVERY ERROR]", str(error))
