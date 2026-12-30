import threading
import queue

from proactive.system_monitor import SystemMonitor
from proactive.alert_engine import ProactiveAlerts


class ProactiveService:

    def __init__(self, interval=15):

        self.interval = max(5, interval)

        self.monitor = SystemMonitor()
        self.alerts = ProactiveAlerts()

        self.notifications = queue.Queue(maxsize=20)

        self.stop_event = threading.Event()
        self.worker = None

        print("[PROACTIVE SERVICE] Ready.")

    def run(self):

        while not self.stop_event.is_set():

            try:

                data = self.monitor.snapshot()

                messages = self.alerts.evaluate(data)

                for message in messages:

                    try:

                        self.notifications.put_nowait(message)

                    except queue.Full:

                        print("[PROACTIVE] Notification queue full.")

            except Exception as error:

                print("[MONITOR ERROR]", str(error))

            self.stop_event.wait(self.interval)

    def start(self):

        if self.worker and self.worker.is_alive():
            return False

        self.stop_event.clear()

        self.worker = threading.Thread(
            target=self.run,
            daemon=True
        )

        self.worker.start()

        print("[PROACTIVE] Monitoring started.")

        return True

    def pending(self):

        messages = []

        while True:

            try:
                messages.append(
                    self.notifications.get_nowait()
                )
            except queue.Empty:
                break

        return messages

    def stop(self):

        self.stop_event.set()

        if self.worker:
            self.worker.join(timeout=5)

        stopped = (
            self.worker is None
            or not self.worker.is_alive()
        )

        print("[PROACTIVE] Monitoring stopped:", stopped)

        return stopped
