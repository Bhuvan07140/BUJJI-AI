from copy import deepcopy


class DependencyEngine:

    TERMINAL_STATES = {
        "verified",
        "failed",
        "blocked",
        "cancelled",
        "uncertain"
    }

    def __init__(self):

        print("[TASK DEPENDENCY ENGINE] Ready.")

    def prepare(self, plan):

        plan = deepcopy(plan)

        if not plan.get("success"):
            return plan

        tasks = plan.get("tasks", [])

        if not tasks:
            raise ValueError("Plan contains no tasks.")

        ids = [task["id"] for task in tasks]

        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate task IDs.")

        previous = None

        for task in tasks:

            task["depends_on"] = (
                [] if previous is None
                else [previous]
            )

            task["status"] = "pending"
            task["result"] = None

            previous = task["id"]

        plan["execution_mode"] = "sequential"
        plan["confirmed"] = False

        return plan

    def ready_tasks(self, plan):

        if not plan.get("success"):
            return []

        if not plan.get("confirmed"):
            return []

        tasks = plan["tasks"]

        states = {
            task["id"]: task["status"]
            for task in tasks
        }

        if "running" in states.values():
            return []

        ready = []

        for task in tasks:

            if task["status"] != "pending":
                continue

            dependencies = task["depends_on"]

            if all(
                states.get(dep) == "verified"
                for dep in dependencies
            ):
                ready.append(task)

        return ready[:1]

    def start_task(self, plan, task_id):

        ready = self.ready_tasks(plan)

        if not any(
            task["id"] == task_id
            for task in ready
        ):
            raise RuntimeError("Task is not ready.")

        for task in plan["tasks"]:

            if task["id"] == task_id:

                task["status"] = "running"
                return

    def complete_task(
        self, plan, task_id, status, result=None
    ):

        if status not in {
            "verified", "failed", "uncertain"
        }:
            raise ValueError("Invalid result status.")

        task = next(
            (
                item for item in plan["tasks"]
                if item["id"] == task_id
            ),
            None
        )

        if task is None:
            raise ValueError("Unknown task.")

        if task["status"] != "running":
            raise RuntimeError("Task is not running.")

        task["status"] = status
        task["result"] = result

        if status != "verified":

            for item in plan["tasks"]:

                if item["status"] == "pending":

                    item["status"] = "blocked"

                    item["result"] = (
                        "Previous task was not verified."
                    )

    def summary(self, plan):

        tasks = plan.get("tasks", [])

        verified = sum(
            task["status"] == "verified"
            for task in tasks
        )

        return {
            "total": len(tasks),
            "verified": verified,
            "failed": sum(
                task["status"] == "failed"
                for task in tasks
            ),
            "blocked": sum(
                task["status"] == "blocked"
                for task in tasks
            ),
            "uncertain": sum(
                task["status"] == "uncertain"
                for task in tasks
            ),
            "finished": bool(tasks) and all(
                task["status"] in self.TERMINAL_STATES
                for task in tasks
            ),
            "success": bool(tasks) and verified == len(tasks)
        }
