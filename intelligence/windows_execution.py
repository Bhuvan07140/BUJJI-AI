import os
import time
import subprocess
import psutil

from datetime import datetime
from intelligence.intent_engine import IntentEngine


class WindowsExecutionAdapter:

    APPLICATIONS = {
        "chrome": {
            "launch": "chrome.exe",
            "processes": {"chrome.exe"}
        },
        "calculator": {
            "launch": "calc.exe",
            "processes": {
                "calculatorapp.exe",
                "calculator.exe",
                "calc.exe"
            }
        },
        "notepad": {
            "launch": "notepad.exe",
            "processes": {"notepad.exe"}
        }
    }

    def __init__(self):

        self.intent = IntentEngine()

        print("[WINDOWS EXECUTION ADAPTER] Ready.")

    def running(self, names):

        for process in psutil.process_iter(["name"]):

            try:

                name = process.info["name"] or ""

                if name.casefold() in names:
                    return True

            except (
                psutil.NoSuchProcess,
                psutil.AccessDenied
            ):
                continue

        return False

    def open_application(self, name):

        config = self.APPLICATIONS.get(name)

        if config is None:

            return {
                "status": "failed",
                "message": "Unsupported application."
            }

        if self.running(config["processes"]):

            return {
                "status": "verified",
                "target": name,
                "message": (
                    name + " is already running."
                )
            }

        try:

            os.startfile(config["launch"])

        except OSError as error:

            return {
                "status": "failed",
                "message": str(error)
            }

        deadline = time.monotonic() + 8

        while time.monotonic() < deadline:

            if self.running(config["processes"]):

                return {
                    "status": "verified",
                    "target": name,
                    "message": (
                        name + " process detected."
                    )
                }

            time.sleep(0.25)

        return {
            "status": "uncertain",
            "target": name,
            "message": (
                "Launch requested, but the "
                "application process was not verified."
            )
        }

    def execute(self, command, intent):

        text = self.intent.normalize(command)

        classification = self.intent.classify(command)

        if intent == "application":

            if classification["intent"] != "application":

                return {
                    "status": "failed",
                    "message": "Invalid application command."
                }

            name = text.removeprefix("open ").strip()

            return self.open_application(name)

        if intent == "clock":

            if classification["intent"] != "clock":

                return {
                    "status": "failed",
                    "message": "Invalid clock command."
                }

            now = datetime.now().astimezone()

            return {
                "status": "verified",
                "value": now.isoformat(),
                "message": now.strftime("%I:%M %p")
            }

        if intent == "battery":

            if text not in {
                "check battery",
                "check my battery",
                "battery percentage",
                "check battery percentage",
                "check my battery percentage"
            }:

                return {
                    "status": "failed",
                    "message": "Invalid battery command."
                }

            battery = psutil.sensors_battery()

            if battery is None:

                return {
                    "status": "uncertain",
                    "message": "Battery sensor unavailable."
                }

            return {
                "status": "verified",
                "percent": battery.percent,
                "plugged": battery.power_plugged,
                "message": (
                    f"Battery is at {battery.percent:.0f} percent."
                )
            }

        if intent == "identity":

            answers = {
                "who created you":
                    "I was developed by Ram.",
                "what is your name":
                    "My name is Bujji.",
                "who are you":
                    "I am Bujji, your personal AI assistant."
            }

            if text in answers:

                return {
                    "status": "verified",
                    "message": answers[text]
                }

        return {
            "status": "failed",
            "message": "Operation is not permitted."
        }
