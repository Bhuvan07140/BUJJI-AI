from copy import deepcopy
from time import perf_counter

from intelligence.dependency_engine import DependencyEngine


class SequentialExecutor:

    ALLOWED_INTENTS = {
        "application",
        "clock",
        "identity",
        "battery"
    }

    def __init__(self, execute_task):

        self.execute_task = execute_task
        self.dependencies = DependencyEngine()

        print("[SEQUENTIAL EXECUTOR] Ready.")

    def execute(self, plan):

        if not plan.get("success"):
            return {
                "success": False,
                "error": "Invalid task plan."
            }

        if plan.get("confirmed") is not True:
            return {
                "success": False,
                "error": "User confirmation required."
            }

        tasks = plan.get("tasks", [])

        if not tasks or len(tasks) > 8:
            return {
                "success": False,
                "error": "Invalid task count."
            }

        for task in tasks:

            if (
                task.get("intent") not in self.ALLOWED_INTENTS
                or task.get("allowed") is not True
                or task.get("status") != "pending"
            ):

                return {
                    "success": False,
                    "error": "Unsupported task detected."
                }

        started = perf_counter()

        # Consume this approved plan before executing.
        plan["confirmed"] = False

        working = deepcopy(plan)
        working["confirmed"] = True

        print("\n=== BUJJI TASK EXECUTION ===")

        while True:

            ready = self.dependencies.ready_tasks(
                working
            )

            if not ready:
                break

            task = ready[0]
            task_id = task["id"]

            self.dependencies.start_task(
                working,
                task_id
            )

            print(
                "[TASK START]",
                task_id,
                task["command"]
            )

            task_started = perf_counter()

            try:

                result = self.execute_task(
                    task["command"],
                    task["intent"]
                )

                if not isinstance(result, dict):
                    raise TypeError(
                        "Invalid executor response."
                    )

                status = result.get(
                    "status", "uncertain"
                )

                if status not in {
                    "verified",
                    "failed",
                    "uncertain"
                }:
                    status = "uncertain"

            except Exception as error:

                status = "failed"

                result = {
                    "error": str(error)
                }

            result["duration_seconds"] = round(
                perf_counter() - task_started,
                3
            )

            self.dependencies.complete_task(
                working,
                task_id,
                status,
                result
            )

            print(
                "[TASK RESULT]",
                task_id,
                status.upper()
            )

            if status != "verified":
                print("[EXECUTION STOPPED]")
                break

        # RECOVERY INTEGRATION

        from intelligence.recovery_engine import RecoveryEngine

        recovery_engine = RecoveryEngine()

        recoveries = recovery_engine.analyze_plan(
            {"tasks": working["tasks"]}
        )

        if recoveries:
            print(recovery_engine.report(recoveries))

        summary = self.dependencies.summary(
            working
        )

        return {
            "success": summary["success"],
            "plan_id": working.get("plan_id"),
            "summary": summary,
            "tasks": working["tasks"],
            "recoveries": recoveries,
            "duration_seconds": round(
                perf_counter() - started,
                3
            )
        }

    def report(self, result):

        if "summary" not in result:
            return result.get(
                "error", "Execution unavailable."
            )

        summary = result["summary"]

        lines = [
            "BUJJI EXECUTION REPORT",
            "-" * 40
        ]

        for task in result["tasks"]:

            lines.append(
                f"{task['id']}. "
                f"{task['command']} | "
                f"{task['status'].upper()}"
            )

        lines.extend([
            "",
            f"Total: {summary['total']}",
            f"Verified: {summary['verified']}",
            f"Failed: {summary['failed']}",
            f"Blocked: {summary['blocked']}",
            f"Uncertain: {summary['uncertain']}",
            f"Time: {result['duration_seconds']} seconds"
        ])

        return "\n".join(lines)
