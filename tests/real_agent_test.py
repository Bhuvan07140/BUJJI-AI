from intelligence.task_planner import TaskPlanner
from intelligence.dependency_engine import DependencyEngine
from intelligence.confirmation_engine import ConfirmationEngine
from intelligence.sequential_executor import SequentialExecutor
from intelligence.windows_execution import WindowsExecutionAdapter

planner = TaskPlanner()
dependencies = DependencyEngine()
confirmation = ConfirmationEngine()
windows = WindowsExecutionAdapter()

executor = SequentialExecutor(windows.execute)

request = (
    "Open Calculator, open Notepad "
    "and check my battery percentage"
)

plan = dependencies.prepare(
    planner.create_plan(request)
)

print("\n=== BUJJI REAL TASK PLAN ===")
print(planner.preview(plan))

if not plan.get("success"):
    raise SystemExit("Unsupported task plan.")

print("\n" + confirmation.request(plan))

try:
    decision = input("\nRam: ")
except (EOFError, KeyboardInterrupt):
    confirmation.clear()
    raise SystemExit("\nPlan cancelled.")

approval = confirmation.handle(decision)

if approval["status"] != "approved":
    confirmation.clear()
    raise SystemExit(
        "Plan not approved. No actions executed."
    )

result = executor.execute(approval["plan"])

print("\n" + executor.report(result))

print("\n=== VERIFIED DETAILS ===")

for task in result.get("tasks", []):
    print(task["command"], "->", task["result"])

print("\nReal Windows execution test completed.")
