import atexit
import re

from proactive.proactive_service import ProactiveService


class ProactiveIntelligence:

    def __init__(self, speak):

        self.speak = speak
        self.service = ProactiveService(interval=15)

        self.enabled = True

        self.service.start()

        atexit.register(self.service.stop)

        print("[PROACTIVE INTELLIGENCE] Ready.")

    def deliver(self):

        if not self.enabled:
            self.service.pending()
            return

        messages = self.service.pending()

        if not messages:
            return

        for message in messages:

            print("[PROACTIVE NOTIFICATION]", message)

        combined = " ".join(messages)

        try:

            self.speak(combined, "caring")

        except Exception as error:

            print("[PROACTIVE VOICE ERROR]", str(error))

    def handle(self, request):

        text = request.casefold().strip().rstrip(".!?")

        text = re.sub(
            r"^(?:hey\s+)?bujji[,\s]+",
            "",
            text
        )

        text = " ".join(text.split())

        if text in {
            "enable proactive monitoring",
            "start system monitoring",
            "enable notifications"
        }:

            self.enabled = True
            self.service.start()

            return "System monitoring is enabled, Ram."

        if text in {
            "disable proactive monitoring",
            "stop system monitoring",
            "disable notifications"
        }:

            self.enabled = False

            stopped = self.service.stop()

            self.service.pending()

            if stopped:
                return "System monitoring is disabled, Ram."

            return "Notifications are muted, but monitoring has not stopped yet."

        if text in {
            "monitoring status",
            "notification status"
        }:

            running = bool(
                self.service.worker
                and self.service.worker.is_alive()
            )

            return (
                f"Ram, monitoring is "
                f"{'running' if running else 'stopped'}, "
                f"and notifications are "
                f"{'enabled' if self.enabled else 'disabled'}."
            )

        if text in {
            "system status",
            "check system status",
            "how is my laptop",
            "check laptop performance",
            "system health"
        }:

            try:

                data = self.service.monitor.snapshot()

                cpu = data["cpu"]["usage"]
                ram = data["ram"]["usage"]
                disk = data["disk"]["free_gb"]
                battery = data.get("battery")

                print("\n=== SYSTEM STATUS ===")
                print(data)

                response = (
                    f"Ram, CPU usage is {cpu:.0f} percent, "
                    f"memory usage is {ram:.0f} percent, "
                    f"and your system drive has "
                    f"{disk:.1f} gigabytes free."
                )

                if battery:

                    response += (
                        f" Your battery is at "
                        f"{battery['percent']:.0f} percent."
                    )

                    if battery["plugged"]:
                        response += " Your charger is connected."

                return response

            except Exception as error:

                print("[SYSTEM ERROR]", str(error))

                return "Sorry Ram, system information is unavailable."

        if text in {
            "gpu status",
            "check gpu",
            "gpu temperature",
            "check graphics card"
        }:

            result = self.service.monitor.gpu_status()

            print("[GPU STATUS]", result)

            if not result.get("success"):

                return "Ram, GPU information is unavailable."

            replies = []

            for gpu in result["devices"]:

                replies.append(
                    f"Your {gpu['name']} reports "
                    f"{gpu['usage_percent']} percent utilization, "
                    f"a temperature of {gpu['temperature_c']} "
                    f"degrees Celsius, and "
                    f"{gpu['memory_used_mb']} megabytes of "
                    f"graphics memory in use."
                )

            return " ".join(replies)

        return None
