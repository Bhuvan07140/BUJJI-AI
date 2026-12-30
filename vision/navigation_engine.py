import time
import pyautogui
import win32gui
import win32process
import psutil


class NavigationEngine:

    def __init__(self):

        pyautogui.FAILSAFE = True

        print("[NAVIGATION] Ready.")

    def execute(self, action):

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

            process = psutil.Process(pid).name().casefold()

            browsers = {
                "chrome.exe",
                "msedge.exe",
                "firefox.exe",
                "brave.exe",
                "opera.exe"
            }

            scroll_actions = {
                "scroll_down": -3,
                "scroll_up": 3,
                "scroll_down_slow": -1,
                "scroll_up_slow": 1,
                "scroll_down_fast": -8,
                "scroll_up_fast": 8
            }

            keyboard_actions = {
                "top": ("ctrl", "home"),
                "bottom": ("ctrl", "end"),
                "page_down": ("pagedown",),
                "page_up": ("pageup",),
                "next_tab": ("ctrl", "tab"),
                "previous_tab": ("ctrl", "shift", "tab"),
                "refresh": ("ctrl", "r")
            }

            if action not in scroll_actions and action not in keyboard_actions:
                return {
                    "success": False,
                    "error": "Unsupported navigation action."
                }

            if action in {
                "next_tab",
                "previous_tab",
                "refresh"
            } and process not in browsers:

                return {
                    "success": False,
                    "error": "No supported browser is active."
                }

            print("[NAVIGATION WINDOW]", title)
            print("[NAVIGATION ACTION]", action)

            if win32gui.GetForegroundWindow() != hwnd:
                return {
                    "success": False,
                    "error": "Active window changed."
                }

            if action in scroll_actions:

                x, y = pyautogui.position()

                target = win32gui.WindowFromPoint((x, y))

                root = win32gui.GetAncestor(target, 2)

                if root != hwnd:
                    return {
                        "success": False,
                        "error": (
                            "Mouse pointer is outside "
                            "the active window."
                        )
                    }

                pyautogui.scroll(
                    scroll_actions[action]
                )

            else:

                keys = keyboard_actions[action]

                if len(keys) == 1:
                    pyautogui.press(keys[0])
                else:
                    pyautogui.hotkey(*keys)

            time.sleep(0.2)

            return {
                "success": True,
                "action": action,
                "window": title,
                "input_dispatched": True,
                "outcome_verified": False
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }
