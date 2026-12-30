
import ctypes
from ctypes import wintypes

user32 = ctypes.WinDLL("user32", use_last_error=True)

user32.IsZoomed.argtypes = [wintypes.HWND]
user32.IsZoomed.restype = wintypes.BOOL

import time
import win32gui
import win32con


class WindowControl:

    def __init__(self):

        print("[WINDOW CONTROL] Ready.")

    def execute(self, action):

        commands = {
            "maximize": win32con.SW_MAXIMIZE,
            "minimize": win32con.SW_MINIMIZE,
            "restore": win32con.SW_RESTORE
        }

        if action not in commands:
            return {
                "success": False,
                "error": "Unsupported window action."
            }

        hwnd = win32gui.GetForegroundWindow()

        if not hwnd or not win32gui.IsWindow(hwnd):
            return {
                "success": False,
                "error": "No active window."
            }

        title = win32gui.GetWindowText(hwnd)

        if not title.strip():
            return {
                "success": False,
                "error": "Active window has no identifiable title."
            }

        if win32gui.GetForegroundWindow() != hwnd:
            return {
                "success": False,
                "error": "Active window changed."
            }

        try:

            win32gui.ShowWindow(
                hwnd,
                commands[action]
            )

            time.sleep(0.5)

            if action == "maximize":
                verified = bool(user32.IsZoomed(hwnd))

            elif action == "minimize":
                verified = bool(win32gui.IsIconic(hwnd))

            else:
                verified = (
                    not user32.IsZoomed(hwnd)
                    and not win32gui.IsIconic(hwnd)
                )

            return {
                "success": verified,
                "action": action,
                "title": title,
                "verified": verified
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }
