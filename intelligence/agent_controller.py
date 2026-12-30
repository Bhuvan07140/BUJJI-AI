import re

from intelligence.task_planner import TaskPlanner
from intelligence.dependency_engine import DependencyEngine
from intelligence.confirmation_engine import ConfirmationEngine
from intelligence.sequential_executor import SequentialExecutor
from intelligence.windows_execution import WindowsExecutionAdapter


class AgentController:

    def __init__(self):

        self.planner = TaskPlanner()
        self.dependencies = DependencyEngine()
        self.confirmation = ConfirmationEngine(timeout=60)

        self.adapter = WindowsExecutionAdapter()

        self.executor = SequentialExecutor(
            self.adapter.execute
        )

        print("[BUJJI AGENT CONTROLLER] Ready.")

    def clear(self):

        self.confirmation.clear()

    def handle(self, command):

        text = command.strip()

        normalized = self.confirmation.normalize(text)

        if normalized in {
            "go to sleep",
            "shutdown bujji",
            "exit bujji",
            "stop hands-free",
            "ok bye"
        }:

            self.clear()
            return None

        if self.confirmation.has_pending():

            decision = self.confirmation.handle(text)

            if decision["status"] == "approved":

                result = self.executor.execute(
                    decision["plan"]
                )

                print(self.executor.report(result))

                summary = result.get("summary", {})

                replies = []

                for task in result.get("tasks", []):

                    details = task.get("result") or {}

                    if not isinstance(details, dict):
                        continue

                    message = details.get("message")

                    if message:
                        replies.append(str(message))

                if result.get("success"):

                    return (
                        "Ram, all "
                        + str(summary.get("verified", 0))
                        + " tasks completed. "
                        + " ".join(replies)
                    )

                recovery = result.get("recoveries", [])

                suggestion = ""

                if recovery:
                    suggestion = recovery[0].get(
                        "suggestion", ""
                    )

                return (
                    "Ram, execution stopped. "
                    + str(summary.get("verified", 0))
                    + " tasks were verified. "
                    + " ".join(replies)
                    + " "
                    + suggestion
                ).strip()

            return decision.get(
                "reply",
                "Please create a new plan."
            )

        explicit = re.match(
            r"^(?:agent mode|create a task plan|"
            r"perform these tasks)[,:\s]+",
            text,
            flags=re.IGNORECASE
        )

        if explicit:
            text = text[explicit.end():].strip()

        elif not re.match(
            r"^open\s+",
            text,
            flags=re.IGNORECASE
        ):
            return None

        elif not re.search(
            r",|\band\b|\bthen\b",
            text,
            flags=re.IGNORECASE
        ):
            return None

        plan = self.planner.create_plan(text)

        if not plan.get("success"):

            return (
                "Ram, this task plan contains unsupported "
                "operations. Please use supported application "
                "commands, clock or battery queries."
            )

        if len(plan.get("tasks", [])) < 2:

            if explicit:
                return "Ram, please specify multiple tasks."

            return None

        plan = self.dependencies.prepare(plan)

        print(self.planner.preview(plan))

        return self.confirmation.request(plan)
