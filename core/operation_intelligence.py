import re

from core.personal_memory import PersonalMemory


class OperationIntelligence:

    def __init__(self, memory=None):

        self.memory = memory or PersonalMemory()

        print("[OPERATION MEMORY] Ready.")

    def record(self, operation, status, result):

        if status not in {
            "success",
            "failed",
            "partial",
            "unknown",
            "requested"
        }:
            status = "unknown"

        self.memory.save_operation(
            str(operation)[:500],
            status,
            str(result)[:1500]
        )

        print("[OPERATION SAVED]", status)

    def handle(self, request):

        text = request.casefold().strip().rstrip(".!?")

        text = re.sub(
            r",?\s+(bujji|buddy|budgie)$",
            "",
            text
        ).strip()

        queries = {
            "what happened",
            "what happened to you",
            "what happened to my task",
            "what happened to my research pdf",
            "what was my last task",
            "what did you just do",
            "what did you do",
            "did you complete my task",
            "did it work",
            "why did it fail",
            "last operation",
            "last task",
            "show last operation"
        }

        if text not in queries:
            return None

        result = self.memory.last_operation()

        if not result:
            return "Ram, I have no recorded operation yet."

        print("\n=== LAST OPERATION ===")
        print("Task:", result["operation"])
        print("Status:", result["status"])
        print("Result:", result["result"])

        return (
            "Ram, your last recorded task has status "
            + result["status"]
            + ". "
            + result["result"]
        )
