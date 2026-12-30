import time

from vision.ui_discovery import UIElementDiscovery

discovery = UIElementDiscovery()

print("\n=== BUJJI UI DISCOVERY TEST ===")
print("Open Calculator and switch to it.")
print("Scanning active window in 5 seconds...")

time.sleep(5)

result = discovery.scan()

if result.get("success"):

    print("\nApplication:", result["window"])

    print("\n=== INTERACTIVE ELEMENTS ===")

    for index, element in enumerate(
        result["elements"], 1
    ):

        print(
            index,
            "|", element["type"],
            "|", element["name"],
            "| Enabled:", element["enabled"]
        )

    print("\nTotal elements:", result["count"])

else:

    print("[UI ERROR]", result["error"])
