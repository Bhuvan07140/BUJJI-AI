import re
from uuid import uuid4
from intelligence.intent_engine import IntentEngine


class TaskPlanner:

    MAX_TASKS = 8

    ALLOWED_INTENTS = {
        "application",
        "clock",
        "identity"
    }

    def __init__(self):

        self.intent = IntentEngine()

        print("[BUJJI TASK PLANNER] Ready.")

    def classify_task(self, command):

        normalized = self.intent.normalize(command)

        if normalized in {
            "check battery",
            "check my battery",
            "battery percentage",
            "check battery percentage",
            "check my battery percentage"
        }:
            return "battery"

        return self.intent.classify(command)["intent"]

    def create_plan(self, request):

        request = request.strip()

        if not request:
            return {
                "success": False,
                "error": "Empty request."
            }

        parts = re.split(
            r"\s*(?:,|\band then\b|\bthen\b|\band\b)\s*",
            request,
            flags=re.IGNORECASE
        )

        parts = [
            part.strip()
            for part in parts
            if part.strip()
        ]

        if len(parts) > self.MAX_TASKS:
            return {
                "success": False,
                "error": "Too many tasks in one request."
            }

        tasks = []

        for index, command in enumerate(parts, 1):

            intent = self.classify_task(command)

            allowed = (
                intent in self.ALLOWED_INTENTS
                or intent == "battery"
            )

            tasks.append({
                "id": index,
                "command": command,
                "intent": intent,
                "allowed": allowed,
                "status": "pending"
            })

        blocked = [
            task for task in tasks
            if not task["allowed"]
        ]

        return {
            "success": not blocked,
            "plan_id": uuid4().hex[:8],
            "original_request": request,
            "task_count": len(tasks),
            "tasks": tasks,
            "requires_confirmation": True,
            "blocked_tasks": blocked
        }

    def preview(self, plan):

        if "tasks" not in plan:
            return plan.get("error", "Invalid plan.")

        lines = [
            "BUJJI TASK PLAN",
            "-" * 40
        ]

        for task in plan["tasks"]:

            status = (
                "Ready"
                if task["allowed"]
                else "Requires clarification"
            )

            lines.append(
                f"{task['id']}. "
                f"{task['command']} | {status}"
            )

        if not plan["success"]:
            lines.append(
                "Plan blocked: unsupported tasks."
            )
        else:
            lines.append(
                "Waiting for user confirmation."
            )

        return "\n".join(lines)
