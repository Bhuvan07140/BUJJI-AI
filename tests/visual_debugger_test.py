import time

from core.brain import BujjiBrain
from vision.visual_debugger import VisualDebugger

brain = BujjiBrain()
debugger = VisualDebugger(brain)

print("\n=== BUJJI VISUAL DEBUGGING TEST ===")
print("Switch to the terminal containing an error.")
print("Analysis starts in 5 seconds.")

time.sleep(5)

result = debugger.analyze()

if result.get("success"):

    print("\n=== ERROR ANALYSIS ===")
    print(result["analysis"])

    print("\n=== PERFORMANCE ===")
    print("Time:", result["duration_seconds"])
    print("Automatic execution:",
          result["automatic_execution"])

else:

    print("[ERROR]", result)
