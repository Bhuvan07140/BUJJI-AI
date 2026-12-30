import win32gui

from pywinauto import Desktop


class UIElementDiscovery:

    def __init__(self):

        print("[UI DISCOVERY] Ready.")

    def scan(self, control_type=None, limit=100):

        try:

            hwnd = win32gui.GetForegroundWindow()

            if not hwnd or not win32gui.IsWindow(hwnd):

                return {
                    "success": False,
                    "error": "No active window."
                }

            window = Desktop(
                backend="uia"
            ).window(handle=hwnd)

            title = win32gui.GetWindowText(hwnd)

            print("[UI WINDOW]", title)

            elements = []

            for control in window.descendants():

                try:

                    if not control.is_visible():
                        continue

                    info = control.element_info

                    name = info.name or ""
                    kind = info.control_type or ""

                    if control_type and kind != control_type:
                        continue

                    if kind not in {
                        "Button",
                        "Edit",
                        "MenuItem",
                        "CheckBox",
                        "RadioButton",
                        "ComboBox",
                        "TabItem",
                        "Hyperlink",
                        "ListItem",
                        "Slider",
                        "TreeItem"
                    }:
                        continue

                    rectangle = control.rectangle()

                    elements.append({
                        "name": name,
                        "type": kind,
                        "automation_id": info.automation_id or "",
                        "enabled": control.is_enabled(),
                        "position": {
                            "left": rectangle.left,
                            "top": rectangle.top,
                            "right": rectangle.right,
                            "bottom": rectangle.bottom
                        }
                    })

                    if len(elements) >= limit:
                        break

                except Exception:
                    continue

            if win32gui.GetForegroundWindow() != hwnd:

                return {
                    "success": False,
                    "error": "Active window changed during scan."
                }

            return {
                "success": True,
                "window": title,
                "handle": hwnd,
                "count": len(elements),
                "elements": elements
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }

    def find(self, name, control_type=None):

        result = self.scan(
            control_type=control_type,
            limit=300
        )

        if not result.get("success"):
            return result

        target = name.casefold().strip()

        matches = [
            element
            for element in result["elements"]
            if element["name"].casefold().strip() == target
        ]

        return {
            "success": True,
            "window": result["window"],
            "matches": matches,
            "count": len(matches),
            "unique": len(matches) == 1
        }
