import sys
import os
import ctypes
import subprocess

from pathlib import Path


def show_error(message):

    ctypes.windll.user32.MessageBoxW(
        None,
        message,
        "BUJJI",
        0x10
    )


def main():

    root = (
        Path(__file__).resolve().parent
        if not getattr(sys, "frozen", False)
        else Path(sys.executable).resolve().parent
    )

    if not (root / "bujji_premium.py").exists():
        root = root.parent

    python = (
        root / ".venv" / "Scripts" / "pythonw.exe"
    )

    application = root / "bujji_premium.py"

    if not python.is_file():

        show_error("BUJJI Python environment is missing.")
        return

    if not application.is_file():

        show_error("BUJJI application is missing.")
        return

    try:

        subprocess.Popen(
            [str(python), str(application)],
            cwd=str(root),
            creationflags=subprocess.CREATE_NO_WINDOW
        )

    except Exception as error:

        show_error(str(error))


if __name__ == "__main__":
    main()
