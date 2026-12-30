import time
import re
from copy import deepcopy


class ConfirmationEngine:

    APPROVE = {
        "yes",
        "yes proceed",
        "proceed",
        "approve",
        "approve plan",
        "confirm",
        "execute the plan",
        "go ahead"
    }

    CANCEL = {
        "no",
        "cancel",
        "cancel plan",
        "stop",
        "do not proceed",
        "dont proceed"
    }

    def __init__(self, timeout=60):

        self.timeout = timeout
        self.pending = None
        self.created_at = None

        print("[CONFIRMATION ENGINE] Ready.")

    def normalize(self, text):

        text = text.casefold().strip()
        text = text.replace("'", "")
        text = re.sub(r"[,.!?]", "", text)

        return " ".join(text.split())

    def request(self, plan):

        if self.has_pending():
            raise RuntimeError(
                "Another plan is awaiting confirmation."
            )

        if not plan.get("success"):
            raise ValueError("Cannot approve an invalid plan.")

        tasks = plan.get("tasks", [])

        if not tasks:
            raise ValueError("Plan has no tasks.")

        if not all(
            task.get("allowed") is True
            and task.get("status") == "pending"
            for task in tasks
        ):
            raise ValueError("Plan contains unsupported tasks.")

        self.pending = deepcopy(plan)
        self.pending["confirmed"] = False
        self.created_at = time.monotonic()

        commands = [
            task["command"] for task in tasks
        ]

        return (
            "Ram, I have prepared "
            + str(len(commands))
            + " tasks. "
            + "; then ".join(commands)
            + ". Shall I proceed?"
        )

    def has_pending(self):

        if self.pending is None:
            return False

        elapsed = (
            time.monotonic() - self.created_at
        )

        if elapsed >= self.timeout:

            self.clear()
            print("[CONFIRMATION] Expired.")

            return False

        return True

    def handle(self, command):

        if not self.has_pending():

            return {
                "handled": False,
                "status": "no_pending_plan"
            }

        text = self.normalize(command)

        if text in self.APPROVE:

            plan = deepcopy(self.pending)
            plan["confirmed"] = True

            self.clear()

            print("[CONFIRMATION] Approved.")

            return {
                "handled": True,
                "status": "approved",
                "plan": plan
            }

        if text in self.CANCEL:

            self.clear()

            print("[CONFIRMATION] Cancelled.")

            return {
                "handled": True,
                "status": "cancelled",
                "reply": (
                    "Okay Ram. Plan cancelled. "
                    "No actions were executed."
                )
            }

        return {
            "handled": True,
            "status": "waiting",
            "reply": (
                "Ram, please say proceed or cancel."
            )
        }

    def clear(self):

        self.pending = None
        self.created_at = None
