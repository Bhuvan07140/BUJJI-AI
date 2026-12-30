from core.brain import BujjiBrain
from vision.camera_reasoning import CameraReasoning

brain = BujjiBrain()
camera = CameraReasoning(brain)

print("\n======================================")
print("      BUJJI CAMERA INTELLIGENCE")
print("           Developed by Ram")
print("======================================")

while True:

    question = input(
        "\nAsk a visual question or exit: "
    ).strip()

    if question.casefold() == "exit":
        break

    if not question:
        continue

    result = camera.analyze(question)

    if result.get("success"):

        print("\nBujji:", result["answer"])

        print("\n=== DETECTED OBJECTS ===")

        for name, count in result["objects"].items():

            print(name, ":", count)

        print("\n=== PERFORMANCE ===")
        print("Objects:", result["total"])
        print("Vision:", result["vision_available"])
        print("Time:", result["duration_seconds"], "seconds")

    else:

        print("[ERROR]", result)

print("\nBUJJI camera intelligence stopped.")
