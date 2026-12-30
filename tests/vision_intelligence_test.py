import time

from vision.screen_intelligence import ScreenIntelligence

screen = ScreenIntelligence()

print("\n=== BUJJI VISUAL INTELLIGENCE TEST ===")

print("Open Calculator, Notepad or another safe application.")
print("Screen capture begins in 5 seconds.")

time.sleep(5)

result = screen.understand(
    "What application is visible and what is shown "
    "on the screen? Describe it accurately."
)

if result.get("success"):

    print("\n=== VISUAL UNDERSTANDING ===")
    print(result["answer"])

    print("\n=== PERFORMANCE ===")
    print("Model:", result["model"])
    print("Time:", result["duration_seconds"], "seconds")

    print("\n=== APPLICATION INFORMATION ===")
    print(result["application"])

else:

    print("[VISION ERROR]", result)
