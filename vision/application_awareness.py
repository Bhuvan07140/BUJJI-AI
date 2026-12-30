import win32gui
import win32process
import psutil


class ApplicationAwareness:

    def __init__(self):

        print("[VISION] Application awareness ready.")

    def inspect_window(self, hwnd):

        try:

            if not hwnd or not win32gui.IsWindow(hwnd):
                return None

            title = win32gui.GetWindowText(hwnd)

            _, pid = win32process.GetWindowThreadProcessId(
                hwnd
            )

            process = psutil.Process(pid)

            left, top, right, bottom = (
                win32gui.GetWindowRect(hwnd)
            )

            return {
                "handle": hwnd,
                "title": title,
                "application": process.name(),
                "pid": pid,
                "minimized": bool(
                    win32gui.IsIconic(hwnd)
                ),
                "position": {
                    "x": left,
                    "y": top
                },
                "size": {
                    "width": right - left,
                    "height": bottom - top
                }
            }

        except Exception:

            return None

    def active_window(self):

        hwnd = win32gui.GetForegroundWindow()

        result = self.inspect_window(hwnd)

        if result is None:

            return {
                "success": False,
                "error": "Active window unavailable."
            }

        return {
            "success": True,
            "window": result
        }

    def open_windows(self):

        windows = []

        def callback(hwnd, extra):

            if not win32gui.IsWindowVisible(hwnd):
                return True

            if not win32gui.GetWindowText(hwnd).strip():
                return True

            result = self.inspect_window(hwnd)

            if result:

                windows.append(result)

            return True

        win32gui.EnumWindows(callback, None)

        return {
            "success": True,
            "count": len(windows),
            "windows": windows
        }

    def application_name(self, executable):

        names = {
            "chrome.exe": "Google Chrome",
            "msedge.exe": "Microsoft Edge",
            "code.exe": "Visual Studio Code",
            "notepad.exe": "Notepad",
            "calculatorapp.exe": "Calculator",
            "explorer.exe": "File Explorer",
            "winword.exe": "Microsoft Word",
            "powerpnt.exe": "Microsoft PowerPoint",
            "excel.exe": "Microsoft Excel",
            "windowsterminal.exe": "Windows Terminal",
            "powershell.exe": "PowerShell",
            "taskmgr.exe": "Task Manager",
            "firefox.exe": "Firefox"
        }

        return names.get(
            executable.casefold(),
            executable
        )
