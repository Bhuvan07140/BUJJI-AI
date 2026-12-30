import time


class ProactiveAlerts:

    def __init__(self):

        self.last_alerts = {}
        self.previous_charging = None
        self.high_cpu_samples = 0

        print("[PROACTIVE ALERTS] Ready.")

    def evaluate(self, data):

        alerts = []

        def notify(key, message, cooldown=600):

            now = time.monotonic()

            previous = self.last_alerts.get(
                key, float("-inf")
            )

            if now - previous >= cooldown:

                alerts.append(message)
                self.last_alerts[key] = now

        battery = data.get("battery")

        if battery:

            percent = battery["percent"]
            plugged = battery["plugged"]

            if not plugged:

                if percent <= 10:

                    notify(
                        "critical_battery",
                        f"Ram, your battery is at {percent:.0f} percent. "
                        "Please connect your charger.",
                        300
                    )

                elif percent <= 20:

                    notify(
                        "low_battery",
                        f"Ram, your battery is running low. "
                        f"It is at {percent:.0f} percent."
                    )

            elif percent >= 100:

                notify(
                    "full_battery",
                    "Ram, your battery is fully charged.",
                    3600
                )

            if self.previous_charging is not None:

                if plugged != self.previous_charging:

                    if plugged:
                        alerts.append(
                            "Ram, your charger is connected."
                        )
                    else:
                        alerts.append(
                            "Ram, your charger is disconnected."
                        )

            self.previous_charging = plugged

        cpu = data["cpu"]["usage"]

        if cpu >= 90:
            self.high_cpu_samples += 1
        else:
            self.high_cpu_samples = 0

        if self.high_cpu_samples >= 3:

            notify(
                "high_cpu",
                "Ram, your CPU usage has remained unusually high."
            )

        if data["ram"]["usage"] >= 90:

            notify(
                "high_ram",
                "Ram, your laptop is running low on available memory."
            )

        if data["disk"]["free_gb"] <= 10:

            notify(
                "low_storage",
                "Ram, your system drive has less than "
                "or approximately ten gigabytes of free space.",
                3600
            )

        return alerts
