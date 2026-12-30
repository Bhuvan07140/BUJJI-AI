import os
import time
import ctypes
import string
from pathlib import Path


class FolderDiscovery:

    def __init__(self):

        self.cache = {}

        self.excluded = {
            "windows",
            "program files",
            "program files (x86)",
            "programdata",
            "appdata",
            "node_modules",
            ".git",
            ".venv",
            "__pycache__",
            "$recycle.bin",
            "system volume information"
        }

    def normalize(self, text):

        return "".join(
            c for c in text.casefold()
            if c.isalnum()
        )

    def roots(self):

        roots = [Path.home()]

        for letter in string.ascii_uppercase:

            root = letter + ":\\"

            if ctypes.windll.kernel32.GetDriveTypeW(root) == 3:

                roots.append(Path(root))

        return roots

    def find(self, name):

        target = self.normalize(name)

        if not target:
            return {"success": False, "error": "Missing folder name."}

        matches = {}
        started = time.monotonic()
        truncated = False

        for root in self.roots():

            for current, dirs, files in os.walk(
                root,
                followlinks=False
            ):

                if time.monotonic() - started > 20:

                    truncated = True
                    break

                dirs[:] = [
                    d for d in dirs
                    if d.casefold() not in self.excluded
                    and not d.startswith(".")
                    and not os.path.islink(os.path.join(current, d))
                    and not os.path.isjunction(os.path.join(current, d))
                ]

                for directory in dirs:

                    if self.normalize(directory) == target:

                        path = Path(current) / directory

                        matches[str(path).casefold()] = str(path)

            if truncated:
                break

        return {
            "success": True,
            "matches": list(matches.values()),
            "search_truncated": truncated
        }

    def open_folder(self, name):

        print("[FOLDER SEARCH]", name)

        result = self.find(name)

        if not result.get("success"):
            return result

        matches = result["matches"]

        if len(matches) != 1 or result["search_truncated"]:

            return {
                "success": False,
                "matches": matches,
                "error": (
                    "Folder missing, ambiguous, "
                    "or search incomplete."
                )
            }

        path = matches[0]

        if not os.path.isdir(path):

            return {
                "success": False,
                "error": "Folder no longer exists."
            }

        os.startfile(path)

        return {
            "success": True,
            "path": path,
            "name": Path(path).name
        }
