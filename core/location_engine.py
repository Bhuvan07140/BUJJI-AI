import os
import re
from pathlib import Path


def open_location(request):

    text = request.casefold().strip().rstrip(".!?")

    folders = {
        "open downloads": "Downloads",
        "open download files": "Downloads",
        "open downloads folder": "Downloads",
        "open download folder": "Downloads",
        "open documents": "Documents",
        "open documents folder": "Documents",
        "open desktop": "Desktop",
        "open pictures": "Pictures",
        "open videos": "Videos",
        "open music": "Music"
    }

    drive = re.fullmatch(
        r"open\s+(?:the\s+)?([a-z])\s*:?\s*drive",
        text
    )

    if drive:

        name = drive.group(1).upper() + " drive"
        path = Path(drive.group(1).upper() + ":\\")

    elif text in folders:

        name = folders[text]
        path = Path.home() / name

    else:

        return None

    if not path.is_dir():

        return {
            "success": False,
            "error": name + " could not be located."
        }

    try:

        os.startfile(str(path))

        return {
            "success": True,
            "name": name,
            "path": str(path)
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }
