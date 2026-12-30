import win32gui
import win32process

from pywinauto import Desktop


class UIButtonControl:

    def __init__(self):

        print("[UI CONTROL] Ready.")

    def normalize(self, text):

        return " ".join(text.casefold().split())

    def execute(self, name, invoke=False):

        try:

            hwnd = win32gui.GetForegroundWindow()

            if not hwnd or not win32gui.IsWindow(hwnd):

                return {
                    "success": False,
                    "error": "No active window."
                }

            title = win32gui.GetWindowText(hwnd)

            _, pid = win32process.GetWindowThreadProcessId(
                hwnd
            )

            window = Desktop(
                backend="uia"
            ).window(handle=hwnd)

            target = self.normalize(name)

            matches = []

            for control in window.descendants(
                control_type="Button"
            ):

                try:

                    if not control.is_visible():
                        continue

                    if self.normalize(
                        control.element_info.name or ""
                    ) == target:

                        matches.append(control)

                except Exception:
                    continue

            print("[UI TARGET]", name)
            print("[UI MATCHES]", len(matches))

            if len(matches) != 1:

                return {
                    "success": False,
                    "error": "No unique matching button.",
                    "matches": len(matches)
                }

            button = matches[0]

            if not button.is_enabled():

                return {
                    "success": False,
                    "error": "The button is disabled."
                }

            if win32gui.GetForegroundWindow() != hwnd:

                return {
                    "success": False,
                    "error": "Active window changed."
                }

            result = {
                "success": True,
                "window": title,
                "button": button.element_info.name,
                "automation_id":
                    button.element_info.automation_id,
                "invoked": False
            }

            if not invoke:
                return result

            # Initial testing is restricted to Calculator.
            import psutil

            # VERIFY CALCULATOR CONTROL OWNER

            process = psutil.Process(pid).name().casefold()

            button_pid = button.element_info.process_id

            button_process = psutil.Process(
                button_pid
            ).name().casefold()

            print("[WINDOW PROCESS]", process)
            print("[BUTTON PROCESS]", button_process)

            calculator_processes = {
                "calculatorapp.exe",
                "calculator.exe"
            }

            verified_calculator = (
                title.casefold().strip() == "calculator"
                and button_process in calculator_processes
            )

            if not verified_calculator:

                return {
                    "success": False,
                    "error": "Calculator identity could not be verified.",
                    "window_process": process,
                    "button_process": button_process
                }

            allowed = {
                "zero", "one", "two", "three",
                "four", "five", "six", "seven",
                "eight", "nine", "plus", "minus",
                "multiply by", "divide by",
                "equals", "clear", "clear entry",
                "decimal separator", "backspace"
            }

            if target not in allowed:

                return {
                    "success": False,
                    "error": "Button is not in the allowed test set."
                }

            if win32gui.GetForegroundWindow() != hwnd:

                return {
                    "success": False,
                    "error": "Active window changed."
                }

            button.invoke()

            result["invoked"] = True
            result["outcome_verified"] = False

            return result

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }
