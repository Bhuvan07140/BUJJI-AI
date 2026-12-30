import re
import time


class ContextEngine:

    def __init__(self, timeout=300):

        self.timeout = timeout
        self.context = {}

        print("[BUJJI 2.0 CONTEXT ENGINE] Ready.")

    def remember(self, kind, target, success=True):

        if not success or not target:
            return

        self.context[kind] = {
            "target": target,
            "timestamp": time.monotonic()
        }

    def recall(self, kind):

        record = self.context.get(kind)

        if not record:
            return None

        age = time.monotonic() - record["timestamp"]

        if age > self.timeout:

            self.context.pop(kind, None)
            return None

        return record["target"]

    def clear(self):

        self.context.clear()

    def resolve(self, command):

        text = " ".join(
            command.casefold().strip().rstrip(".!?").split()
        )

        if text in {
            "tell me more",
            "explain more",
            "explain it further",
            "give more details"
        }:

            topic = self.recall("topic")

            if topic:

                return {
                    "success": True,
                    "resolved": True,
                    "command": f"Explain {topic} in more detail"
                }

            return {
                "success": False,
                "reply": "Ram, which topic should I explain?"
            }

        match = re.fullmatch(
            r"(close|minimize|maximize|restore) (it|that)",
            text
        )

        if match:

            action = match.group(1)
            target = self.recall("application")

            if target:

                return {
                    "success": True,
                    "resolved": True,
                    "command": f"{action} {target}"
                }

            return {
                "success": False,
                "reply": "Ram, which application do you mean?"
            }

        if text in {
            "open it again",
            "reopen it"
        }:

            target = self.recall("file")

            if target:

                return {
                    "success": True,
                    "resolved": True,
                    "intent": "reopen_file",
                    "target": target
                }

            return {
                "success": False,
                "reply": "Ram, which file should I reopen?"
            }

        if text in {"open it", "open that"}:

            return {
                "success": False,
                "reply": "Ram, which item should I open?"
            }

        return {
            "success": True,
            "resolved": False,
            "command": command
        }
