import win32gui
import win32con

from pywinauto import Desktop


def list_windows():

    windows = []

    def callback(hwnd, _):

        if not win32gui.IsWindowVisible(hwnd):
            return

        title = win32gui.GetWindowText(hwnd).strip()

        if not title:
            return

        windows.append({
            "window_id": hwnd,
            "title": title,
            "minimized": bool(
                win32gui.IsIconic(hwnd)
            )
        })

    win32gui.EnumWindows(callback, None)

    return {
        "success": True,
        "count": len(windows),
        "windows": windows[:50]
    }


def get_active_window():

    hwnd = win32gui.GetForegroundWindow()

    if not hwnd:

        return {
            "success": False,
            "error": "No active window found."
        }

    return {
        "success": True,
        "window_id": hwnd,
        "title": win32gui.GetWindowText(hwnd)
    }


def find_window(query):

    query = query.strip().casefold()

    if not query:

        return {
            "success": False,
            "error": "Window name required."
        }

    windows = list_windows()["windows"]

    matches = [
        window for window in windows
        if query in window["title"].casefold()
    ]

    return {
        "success": bool(matches),
        "matches": matches
    }


def focus_window(query):

    result = find_window(query)

    matches = result["matches"] if "matches" in result else []

    if not matches:

        return {
            "success": False,
            "error": "Matching window not found."
        }

    if len(matches) != 1:

        return {
            "success": False,
            "error": "Multiple windows matched.",
            "matches": matches
        }

    hwnd = matches[0]["window_id"]

    try:

        if win32gui.IsIconic(hwnd):

            win32gui.ShowWindow(
                hwnd,
                win32con.SW_RESTORE
            )

        window = Desktop(
            backend="win32"
        ).window(handle=hwnd)

        window.set_focus()

        verified = (
            win32gui.GetForegroundWindow() == hwnd
        )

        return {
            "success": verified,
            "title": matches[0]["title"],
            "foreground_verified": verified
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }


def inspect_window(query, limit=30):

    result = find_window(query)

    matches = result.get("matches", [])

    if len(matches) != 1:

        return {
            "success": False,
            "error": "Select one matching window.",
            "matches": matches
        }

    hwnd = matches[0]["window_id"]

    limit = max(1, min(int(limit), 50))

    try:

        window = Desktop(
            backend="uia"
        ).window(handle=hwnd)

        elements = []
        queue = [window.wrapper_object()]
        visited = 0

        while queue and len(elements) < limit:

            control = queue.pop(0)

            visited += 1

            if visited > 150:
                break

            info = control.element_info

            control_type = info.control_type

            if control_type in {
                "Button",
                "Edit",
                "MenuItem",
                "CheckBox",
                "ComboBox",
                "TabItem",
                "Hyperlink",
                "Text",
                "ListItem"
            }:

                # Do not retrieve text field values.

                name = (
                    "[Editable field]"
                    if control_type == "Edit"
                    else str(info.name or "")[:150]
                )

                elements.append({
                    "name": name,
                    "type": control_type,
                    "automation_id": str(
                        info.automation_id or ""
                    )[:100]
                })

            if control_type != "Edit":

                children = control.children()

                queue.extend(
                    children[:max(0, 150-len(queue))]
                )

        return {
            "success": True,
            "window": matches[0]["title"],
            "elements": elements,
            "count": len(elements),
            "inspection_limited": bool(queue)
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }

def click_control(query, control_name):

    # Initially restrict interaction to Calculator.
    if query.strip().casefold() != "calculator":
        return {
            "success": False,
            "error": "Button interaction currently supports Calculator only."
        }

    result = find_window(query)
    matches = result.get("matches", [])

    if len(matches) != 1:
        return {
            "success": False,
            "error": "Select one matching window."
        }

    hwnd = matches[0]["window_id"]

    try:

        window = Desktop(
            backend="uia"
        ).window(handle=hwnd)

        controls = window.descendants(
            control_type="Button"
        )

        number_names = {
            "0": "zero",
            "1": "one",
            "2": "two",
            "3": "three",
            "4": "four",
            "5": "five",
            "6": "six",
            "7": "seven",
            "8": "eight",
            "9": "nine"
        }

        requested = control_name.strip().casefold()

        aliases = {requested}

        for digit, word in number_names.items():

            if requested in {digit, word, "num" + digit + "button"}:

                aliases.update({
                    digit,
                    word,
                    "num" + digit + "button"
                })

        matching = []

        for control in controls:

            if not control.is_visible():
                continue

            if not control.is_enabled():
                continue

            info = control.element_info

            name = str(info.name or "").strip().casefold()

            automation_id = str(
                info.automation_id or ""
            ).strip().casefold()

            if name in aliases or automation_id in aliases:
                matching.append(control)

        if len(matching) != 1:
            return {
                "success": False,
                "error": "Button missing or ambiguous.",
                "available_buttons": [
                    c.element_info.name
                    for c in controls[:50]
                ]
            }

        focused = focus_window(query)

        if not focused.get("success"):
            return focused

        matching[0].invoke()

        return {
            "success": True,
            "window": matches[0]["title"],
            "control": control_name,
            "invocation_completed": True,
            "effect_verified": False
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }


def type_text(query, text):

    import time
    from pywinauto.keyboard import send_keys

    if query.strip().casefold() != "notepad":
        return {
            "success": False,
            "error": "Text entry currently supports Notepad only."
        }

    if not isinstance(text, str) or not text or len(text) > 5000:
        return {
            "success": False,
            "error": "Invalid text or text too long."
        }

    if any(ord(c) < 32 for c in text):
        return {
            "success": False,
            "error": "Only single-line text is supported in this test."
        }

    result = find_window(query)
    matches = result.get("matches", [])

    if len(matches) != 1:
        return {
            "success": False,
            "error": "Select one matching Notepad window."
        }

    hwnd = matches[0]["window_id"]

    try:

        window = Desktop(
            backend="uia"
        ).window(handle=hwnd)

        editors = [
            c for c in window.descendants()
            if c.element_info.control_type
            in {"Edit", "Document"}
            and c.is_visible()
            and c.is_enabled()
        ]

        if len(editors) != 1:
            return {
                "success": False,
                "error": "A unique editor could not be identified."
            }

        editor = editors[0]

        def read_text():

            try:
                return editor.iface_value.CurrentValue
            except Exception:
                pass

            try:
                return editor.iface_text.DocumentRange.GetText(-1)
            except Exception:
                pass

            try:
                return editor.get_value()
            except Exception:
                return None

        before = read_text()

        if before is None:
            return {
                "success": False,
                "error": "Cannot safely verify editor contents."
            }

        if before.rstrip("\r\n"):
            return {
                "success": False,
                "error": "Please use an empty Notepad document."
            }

        focused = focus_window(query)

        if not focused.get("success"):
            return focused

        editor.set_focus()

        if win32gui.GetForegroundWindow() != hwnd:
            return {
                "success": False,
                "error": "Notepad is not the foreground window."
            }

        if not editor.has_keyboard_focus():
            return {
                "success": False,
                "error": "Editor focus could not be verified."
            }


        import win32clipboard

        clipboard_open = False

        try:
            win32clipboard.OpenClipboard()
            clipboard_open = True

            win32clipboard.EmptyClipboard()

            win32clipboard.SetClipboardText(
                text,
                win32con.CF_UNICODETEXT
            )

        finally:
            if clipboard_open:
                win32clipboard.CloseClipboard()

        if win32gui.GetForegroundWindow() != hwnd:
            return {
                "success": False,
                "error": "Notepad lost foreground focus."
            }

        if not editor.has_keyboard_focus():
            return {
                "success": False,
                "error": "Editor lost keyboard focus."
            }

        send_keys("^v", pause=0.1)

        time.sleep(0.5)

        after = read_text()

        verified = (
            after is not None
            and after.rstrip("\r\n") == text
        )

        return {
            "success": verified,
            "window": matches[0]["title"],
            "method": "unicode_clipboard",
            "characters": len(text),
            "text_verified": verified,
            "error": None if verified else
                "Text entry could not be verified."
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }
