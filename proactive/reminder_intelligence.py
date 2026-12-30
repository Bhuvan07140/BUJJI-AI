import re
import time

from datetime import datetime, timedelta
from proactive.reminder_engine import ReminderEngine


class ReminderIntelligence:

    def __init__(self):

        self.engine = ReminderEngine()

        print("[REMINDER INTELLIGENCE] Ready.")

    def seconds(self, amount, unit):

        factors = {
            "second": 1,
            "minute": 60,
            "hour": 3600
        }

        return amount * factors[unit.rstrip("s")]

    def clock_time(self, hour, minute, period):

        hour = int(hour)
        minute = int(minute or 0)

        if not 1 <= hour <= 12 or not 0 <= minute <= 59:
            raise ValueError("Invalid time.")

        hour = hour % 12

        if period == "pm":
            hour += 12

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

    def save(self, title, due_at, kind):

        reminder_id = self.engine.create(
            title,
            due_at,
            kind
        )

        scheduled = self.engine.format_time(due_at)

        print("[REMINDER SAVED]", reminder_id)
        print("[TASK]", title)
        print("[DUE]", scheduled)

        return (
            f"Ram, your {kind} number {reminder_id} "
            f"is scheduled for {scheduled}."
        )

    def handle(self, request):

        text = request.strip().rstrip(".!?")
        text = " ".join(text.split())
        text = text.casefold()

        text = re.sub(
            r"^(?:hey\s+)?bujji[,\s]+",
            "",
            text
        )



        # NATURAL TIME NORMALIZATION

        text = re.sub(
            r"\b([ap])\s*\.?\s*m\b\.?",
            lambda match: match.group(1) + "m",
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
            "twenty": "20",
            "thirty": "30",
            "forty": "40",
            "forty five": "45",
            "sixty": "60"
        }

        for word, digit in numbers.items():

            text = re.sub(
                rf"\b{word}\b(?=\s+(?:seconds?|minutes?|hours?|am|pm)\b)",
                digit,
                text
            )

        text = re.sub(
            r"\ban?\s+(minute|hour|second)\b",
            r"1 \1",
            text
        )

        print("[REMINDER NORMALIZED]", text)

        try:

            match = re.fullmatch(
                r"remind me to (.+?) in "
                r"(\d+) (seconds?|minutes?|hours?)",
                text
            )

            if match:

                title, amount, unit = match.groups()

                delay = self.seconds(
                    int(amount), unit
                )

                return self.save(
                    title,
                    time.time() + delay,
                    "reminder"
                )

            match = re.fullmatch(
                r"(?:set a timer for|set timer for) "
                r"(\d+) (seconds?|minutes?|hours?)",
                text
            )

            if match:

                amount, unit = match.groups()

                delay = self.seconds(
                    int(amount), unit
                )

                return self.save(
                    f"{amount} {unit} timer",
                    time.time() + delay,
                    "timer"
                )

            match = re.fullmatch(
                r"remind me to (.+?) at "
                r"(\d{1,2})(?::(\d{2}))?\s*(am|pm)",
                text
            )

            if match:

                title, hour, minute, period = match.groups()

                return self.save(
                    title,
                    self.clock_time(hour, minute, period),
                    "reminder"
                )

            match = re.fullmatch(
                r"set (?:an )?alarm for "
                r"(\d{1,2})(?::(\d{2}))?\s*(am|pm)",
                text
            )

            if match:

                hour, minute, period = match.groups()

                return self.save(
                    "Alarm",
                    self.clock_time(hour, minute, period),
                    "alarm"
                )

            if text in {
                "show my reminders",
                "list reminders",
                "show reminders",
                "show my alarms",
                "show my timers"
            }:

                records = self.engine.pending()

                if text == "show my alarms":
                    records = [
                        r for r in records
                        if r["kind"] == "alarm"
                    ]

                if text == "show my timers":
                    records = [
                        r for r in records
                        if r["kind"] == "timer"
                    ]

                print("\n=== PENDING REMINDERS ===")

                for record in records:

                    print(
                        record["id"],
                        "|", record["kind"],
                        "|", record["title"],
                        "|", self.engine.format_time(
                            record["due_at"]
                        )
                    )

                return (
                    f"Ram, you have {len(records)} "
                    "matching pending items."
                )

            match = re.fullmatch(
                r"cancel (?:reminder|timer|alarm) (\d+)",
                text
            )

            if match:

                reminder_id = int(match.group(1))

                if self.engine.cancel(reminder_id):

                    return (
                        f"Ram, item {reminder_id} "
                        "has been cancelled."
                    )

                return "No matching pending item was found."



            if text.startswith((
                "remind me",
                "set a reminder",
                "set reminder",
                "set an alarm",
                "set alarm",
                "set a timer",
                "set timer",
                "cancel reminder",
                "cancel alarm",
                "cancel timer"
            )):

                return (
                    "Ram, I have not saved anything yet. "
                    "Please specify a valid time or duration."
                )

            return None


        except Exception as error:

            print("[REMINDER ERROR]", str(error))

            return (
                "Sorry Ram, I couldn't process "
                "that reminder."
            )

    def deliver(self, speak):

        for record in self.engine.due():

            if record["kind"] == "timer":

                message = (
                    f"Ram, your {record['title']} is complete."
                )

            elif record["kind"] == "alarm":

                message = "Ram, your scheduled alarm is due."

            else:

                message = (
                    f"Ram, this is your reminder to "
                    f"{record['title']}."
                )

            print("[REMINDER DUE]", record["id"])
            print("Bujji:", message)

            try:

                speak(message, "caring")

                self.engine.complete(record["id"])

            except Exception as error:

                print("[REMINDER DELIVERY ERROR]", str(error))
