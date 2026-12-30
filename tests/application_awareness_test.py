import time

from vision.application_awareness import ApplicationAwareness

vision = ApplicationAwareness()

print("\nSwitch to another application.")
print("Detecting active window in 5 seconds...")

time.sleep(5)

print("\n=== ACTIVE APPLICATION ===")

result = vision.active_window()

if result["success"]:

    window = result["window"]

    print(
        "Application:",
        vision.application_name(window["application"])
    )

    print("Window title:", window["title"])
    print("Process ID:", window["pid"])
    print("Position:", window["position"])
    print("Size:", window["size"])

else:

    print(result["error"])

print("\n=== OPEN WINDOWS ===")

result = vision.open_windows()

for index, window in enumerate(
    result["windows"], 1
):

    print(
        index,
        vision.application_name(
            window["application"]
        ),
        "|",
        window["title"]
    )

print("\nTotal windows:", result["count"])
print("Application awareness test completed.")
