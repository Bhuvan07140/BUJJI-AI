class RecoveryEngine:

    def __init__(self):

        print("[BUJJI RECOVERY ENGINE] Ready.")

    def analyze(self, task):

        result = task.get("result") or {}

        if not isinstance(result, dict):
            result = {"message": str(result)}

        status = task.get("status", "uncertain")

        message = str(
            result.get("error")
            or result.get("message")
            or "Unknown error"
        )

        text = message.casefold()

        recovery = {
            "task_id": task.get("id"),
            "command": task.get("command"),
            "status": status,
            "original_error": message,
            "category": "unknown",
            "suggestion": (
                "Check the operation manually before retrying."
            ),
            "automatic_retry": False,
            "requires_confirmation": True
        }

        if status == "verified":

            recovery["category"] = "success"
            recovery["suggestion"] = "No recovery needed."
            recovery["requires_confirmation"] = False

        elif status == "blocked":

            recovery["category"] = "dependency"
            recovery["suggestion"] = (
                "Resolve the previous failed task first."
            )

        elif any(word in text for word in (
            "permission",
            "access denied",
            "access is denied",
            "winerror 5"
        )):

            recovery["category"] = "permission"
            recovery["suggestion"] = (
                "Check the required application permissions."
            )

        elif any(word in text for word in (
            "not found",
            "cannot find",
            "no such file",
            "winerror 2"
        )):

            recovery["category"] = "missing_resource"
            recovery["suggestion"] = (
                "Check whether the application or file exists."
            )

        elif "battery sensor" in text:

            recovery["category"] = "sensor_unavailable"
            recovery["suggestion"] = (
                "Check Windows battery information."
            )

        elif any(word in text for word in (
            "not verified",
            "timeout",
            "timed out"
        )):

            recovery["category"] = "verification_timeout"
            recovery["suggestion"] = (
                "Check whether the operation already completed "
                "before attempting it again."
            )

        elif any(word in text for word in (
            "network",
            "connection",
            "internet"
        )):

            recovery["category"] = "network"
            recovery["suggestion"] = (
                "Check your network connection."
            )

        elif any(word in text for word in (
            "unsupported",
            "not permitted",
            "invalid command"
        )):

            recovery["category"] = "unsupported"
            recovery["suggestion"] = (
                "Use a supported command or clarify the request."
            )

        print(
            "[RECOVERY]",
            recovery["category"],
            "|",
            recovery["command"]
        )

        return recovery

    def analyze_plan(self, execution_result):

        recoveries = []

        for task in execution_result.get("tasks", []):

            if task.get("status") != "verified":

                recoveries.append(
                    self.analyze(task)
                )

        return recoveries

    def report(self, recoveries):

        if not recoveries:
            return "All tasks completed. No recovery required."

        lines = ["BUJJI RECOVERY REPORT", "-" * 40]

        for item in recoveries:

            lines.extend([
                "",
                "Task: " + str(item["command"]),
                "Status: " + item["status"],
                "Category: " + item["category"],
                "Suggestion: " + item["suggestion"]
            ])

        lines.append(
            "\nNo automatic retries were performed."
        )

        return "\n".join(lines)
