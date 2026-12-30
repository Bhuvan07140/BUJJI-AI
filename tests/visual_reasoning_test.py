import time

from core.brain import BujjiBrain
from vision.visual_reasoning import VisualReasoning

brain = BujjiBrain()
visual = VisualReasoning(brain)

print("\n=== BUJJI VISUAL REASONING TEST ===")

print("Switch to a non-sensitive application.")
print("Screen analysis begins in 5 seconds.")

time.sleep(5)

result = visual.analyze(
    "What application is open? "
    "What information is visible? "
    "Explain what the user appears to be doing."
)

if result.get("success"):

    print("\n=== BUJJI ANALYSIS ===")
    print(result["answer"])

    print("\n=== PERFORMANCE ===")
    print("OCR:", result["ocr_available"])
    print("Vision:", result["vision_available"])
    print("Time:", result["duration_seconds"], "seconds")

    print("\n=== APPLICATION ===")
    print(result["application"])

else:

    print("[ERROR]", result)
