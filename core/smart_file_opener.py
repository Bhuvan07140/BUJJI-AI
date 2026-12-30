import os
import re
import winreg

from pathlib import Path


class SmartFileOpener:

    TYPES = {
        "pdf": {".pdf"},
        "word": {".docx", ".doc"},
        "excel": {".xlsx", ".xls"},
        "powerpoint": {".pptx", ".ppt"},
        "image": {".png", ".jpg", ".jpeg"},
        "video": {".mp4", ".mkv", ".avi"},
        "text": {".txt"}
    }

    def __init__(self):

        print("[SMART FILE OPENER] Ready.")

    def downloads(self):

        try:

            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders"
            ) as key:

                value, _ = winreg.QueryValueEx(
                    key,
                    "{374DE290-123F-4565-9164-39C4925E467B}"
                )

                return Path(os.path.expandvars(value))

        except OSError:

            return Path.home() / "Downloads"

    def handle(self, command):

        text = command.casefold().strip()
        text = text.rstrip(".!?")

        match = re.fullmatch(
            r"open\s+(?:the\s+)?"
            r"(?:(latest|newest|most recent)\s+)?"
            r"(pdf|word|excel|powerpoint|image|video|text)"
            r"(?:\s+file)?"
            r"(?:\s+(?:in|from)\s+(?:the\s+)?"
            r"(downloads|desktop|documents)"
            r"(?:\s+folder)?)?",
            text
        )

        if not match:
            return None

        latest, kind, location = match.groups()

        if not latest:

            return (
                f"Ram, which {kind} file should I open? "
                "You can ask me to open the latest one."
            )

        folders = {
            "downloads": self.downloads(),
            "desktop": Path.home() / "Desktop",
            "documents": Path.home() / "Documents"
        }

        folder = folders[location or "downloads"]

        print("[FILE SEARCH]", folder)
        print("[FILE TYPE]", kind)

        if not folder.is_dir():

            return "Ram, the requested folder is unavailable."

        try:

            files = [
                file for file in folder.iterdir()
                if file.is_file()
                and not file.name.startswith("~$")
                and file.suffix.casefold() in self.TYPES[kind]
            ]

            if not files:

                return (
                    f"Ram, I couldn't find any {kind} "
                    f"files in {folder.name}."
                )

            selected = max(
                files,
                key=lambda file: (
                    file.stat().st_mtime,
                    file.name.casefold()
                )
            )

            print("[SELECTED FILE]", selected)

            os.startfile(str(selected))

            return (
                "Ram, I have requested Windows to open "
                + selected.name
            )

        except OSError as error:

            print("[FILE OPEN ERROR]", str(error))

            return (
                "Sorry Ram, I couldn't open the requested file."
            )
