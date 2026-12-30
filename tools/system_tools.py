
import os
import time
import shutil
import psutil
import subprocess

from datetime import datetime
from pathlib import Path


APPLICATIONS = {
    "calculator": "calc.exe",
    "notepad": "notepad.exe",
    "paint": "mspaint.exe",
    "file explorer": "explorer.exe",
    "task manager": "taskmgr.exe"
}


def find_browser(name):

    locations = [
        os.getenv("PROGRAMFILES"),
        os.getenv("PROGRAMFILES(X86)"),
        os.getenv("LOCALAPPDATA")
    ]

    browser_paths = {
        "chrome": "Google/Chrome/Application/chrome.exe",
        "edge": "Microsoft/Edge/Application/msedge.exe",
        "firefox": "Mozilla Firefox/firefox.exe"
    }

    relative = browser_paths.get(name)

    if not relative:
        return None

    for location in locations:

        if not location:
            continue

        path = Path(location) / relative

        if path.is_file():
            return str(path)

    return shutil.which(name + ".exe")


def open_application(name):

    name = name.lower().strip()

    if name in APPLICATIONS:

        executable = str(
            Path(os.environ["SystemRoot"])
            / "System32"
            / APPLICATIONS[name]
        )

        if name == "file explorer":

            executable = str(
                Path(os.environ["SystemRoot"])
                / "explorer.exe"
            )

    elif name in {"chrome", "edge", "firefox"}:

        executable = find_browser(name)

    else:

        return {
            "success": False,
            "error": "Application is not supported yet.",
            "application": name
        }

    if not executable or not Path(executable).is_file():

        return {
            "success": False,
            "error": "Application executable not found.",
            "application": name
        }

    try:

        process = subprocess.Popen(
            [executable],
            shell=False
        )

        time.sleep(0.3)

        return {
            "success": True,
            "application": name,
            "launch_requested": True,
            "process_id": process.pid,
            "window_verified": False,
            "message": "Windows accepted the launch request."
        }

    except OSError as error:

        return {
            "success": False,
            "error": str(error)
        }


def get_battery():

    battery = psutil.sensors_battery()

    if battery is None:

        return {
            "success": False,
            "error": "Battery information unavailable."
        }

    return {
        "success": True,
        "percentage": battery.percent,
        "charging": battery.power_plugged
    }


def get_system_status():

    memory = psutil.virtual_memory()

    return {
        "success": True,
        "cpu_percent": psutil.cpu_percent(interval=0.2),
        "ram_percent": memory.percent,
        "total_ram_gb": round(
            memory.total / 1024**3, 2
        ),
        "available_ram_gb": round(
            memory.available / 1024**3, 2
        ),
        "bujji_ram_mb": round(
            psutil.Process().memory_info().rss
            / 1024**2, 2
        )
    }


def get_datetime():

    now = datetime.now().astimezone()

    return {
        "success": True,
        "date": now.strftime("%d %B %Y"),
        "day": now.strftime("%A"),
        "time": now.strftime("%I:%M:%S %p")
    }
