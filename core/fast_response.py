import re
import random
import psutil

from datetime import datetime


class FastResponse:

    def __init__(self):

        self.responses = {
            "hello": [
                "Hello Ram!",
                "Hey Ram! How can I help?"
            ],
            "hi": [
                "Hi Ram!",
                "Hello Ram!"
            ],
            "how are you": [
                "I'm ready to assist you, Ram.",
                "All ready, Ram!"
            ],
            "are you there": [
                "Yes Ram, I'm here."
            ],
            "what is your name": [
                "My name is Bujji."
            ],
            "who are you": [
                "I am Bujji, your personal AI assistant."
            ],
            "who created you": [
                "I was developed by you, Ram."
            ],
            "who developed you": [
                "I was developed by Ram."
            ],
            "thank you": [
                "You're welcome, Ram!",
                "Anytime, Ram."
            ],
            "thanks": [
                "You're welcome!"
            ],
            "excellent": [
                "Thank you, Ram!"
            ],
            "fantastic": [
                "Glad that helped, Ram!"
            ],
            "well done": [
                "Thank you, Ram!"
            ],
            "good job": [
                "Glad I could help!"
            ]
        }

        print("[FAST RESPONSE] Ready.")

    def handle(self, request):

        text = request.casefold().strip()

        text = re.sub(
            r"[,.!?]+",
            " ",
            text
        )

        text = " ".join(text.split())

        text = re.sub(
            r"^(?:hey )?bujji\s+",
            "",
            text
        )

        text = re.sub(
            r"\s+bujji$",
            "",
            text
        )

        if text in self.responses:

            return random.choice(
                self.responses[text]
            )

        if text in {
            "what is the time",
            "what time is it",
            "current time",
            "tell me the time"
        }:

            current = datetime.now().strftime(
                "%I:%M %p"
            )

            return f"Ram, it is {current}."

        if text in {
            "what is today's date",
            "what is today s date",
            "today's date",
            "current date",
            "tell me the date",
            "what is the date today"
        }:

            today = datetime.now().strftime(
                "%A, %d %B %Y"
            )

            return f"Today is {today}, Ram."

        if text in {
            "battery percentage",
            "battery status",
            "check battery",
            "how much battery is left"
        }:

            battery = psutil.sensors_battery()

            if battery is None:
                return "Battery information is unavailable."

            response = (
                f"Ram, your battery is at "
                f"{battery.percent:.0f} percent."
            )

            if battery.power_plugged:
                response += " Your charger is connected."

            return response

        return None
