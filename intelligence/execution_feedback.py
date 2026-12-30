from collections import deque
from datetime import datetime


class ExecutionFeedback:

    VALID_STATES = {
        "requested",
        "verified",
        "failed",
        "uncertain"
    }

    def __init__(self, central):

        self.central = central
        self.history = deque(maxlen=100)

        print("[EXECUTION FEEDBACK] Ready.")

    def record(
        self,
        operation,
        target,
        status,
        details=""
    ):

        if status not in self.VALID_STATES:
            raise ValueError("Invalid execution status")

        result = {
            "operation": operation,
            "target": target,
            "status": status,
            "details": details,
            "timestamp": datetime.now().astimezone().isoformat()
        }

        self.history.append(result)

        if status == "verified":

            if operation == "open_application":

                self.central.remember_verified(
                    "application",
                    target,
                    True
                )

            elif operation == "open_file":

                self.central.remember_verified(
                    "file",
                    target,
                    True
                )

            elif operation == "explain_topic":

                self.central.remember_verified(
                    "topic",
                    target,
                    True
                )

        print(
            "[EXECUTION FEEDBACK]",
            operation,
            "|",
            target,
            "|",
            status
        )

        return result

    def latest(self):

        if not self.history:
            return None

        return dict(self.history[-1])

    def recent(self, limit=10):

        limit = max(1, min(int(limit), 100))

        return [
            dict(record)
            for record in list(self.history)[-limit:]
        ]

    def clear(self):

        self.history.clear()
        self.central.clear()
