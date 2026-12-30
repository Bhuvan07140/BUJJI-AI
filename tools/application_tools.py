import os
import json
import time
import subprocess
import unicodedata

from difflib import SequenceMatcher


APP_CACHE = []
CACHE_TIME = 0
CACHE_SECONDS = 300


def normalize(text):

    text = unicodedata.normalize(
        "NFKC", str(text)
    ).casefold()

    return " ".join(
        "".join(
            c if c.isalnum() else " "
            for c in text
        ).split()
    )


def discover_applications(refresh=False):

    global APP_CACHE, CACHE_TIME

    if (
        not refresh
        and APP_CACHE
        and time.monotonic() - CACHE_TIME
        < CACHE_SECONDS
    ):
        return APP_CACHE

    command = (
        "Get-StartApps | "
        "Select-Object Name,AppID | "
        "ConvertTo-Json -Compress"
    )

    result = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            "[Console]::OutputEncoding = "
            "[System.Text.Encoding]::UTF8; "
            + command
        ],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=20,
        creationflags=subprocess.CREATE_NO_WINDOW
    )

    if result.returncode != 0:
        raise RuntimeError(
            "Windows application discovery failed."
        )

    data = json.loads(
        result.stdout.strip() or "[]"
    )

    if isinstance(data, dict):
        data = [data]

    apps = []

    for item in data:

        name = item.get("Name")
        app_id = item.get("AppID")

        if name and app_id:

            apps.append({
                "name": name,
                "app_id": app_id
            })

    APP_CACHE = apps
    CACHE_TIME = time.monotonic()

    return apps


def list_installed_apps(limit=30):

    try:

        limit = max(1, min(int(limit), 100))

        apps = sorted(
            discover_applications(),
            key=lambda item: item["name"].casefold()
        )

        return {
            "success": True,
            "total_discovered": len(apps),
            "applications": [
                app["name"]
                for app in apps[:limit]
            ],
            "truncated": len(apps) > limit
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }


def search_applications(query, limit=5):

    try:

        query = normalize(query)

        if not query:
            raise ValueError("Application name required.")

        apps = discover_applications()

        matches = []

        for app in apps:

            name = normalize(app["name"])

            if query == name:

                score = 1.0

            elif query in name:

                score = 0.90

            elif all(
                word in name.split()
                for word in query.split()
            ):

                score = 0.85

            else:

                score = SequenceMatcher(
                    None, query, name
                ).ratio()

            if score >= 0.55:

                matches.append({
                    "name": app["name"],
                    "app_id": app["app_id"],
                    "score": round(score, 3)
                })

        matches.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        return {
            "success": True,
            "matches": matches[
                :max(1, min(int(limit), 10))
            ]
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }


def launch_discovered_app(query):

    try:

        apps = discover_applications()

        query_normalized = normalize(query)

        exact = [
            app for app in apps
            if normalize(app["name"])
            == query_normalized
        ]

        if len(exact) == 1:

            selected = exact[0]

        else:

            result = search_applications(query)

            if not result.get("success"):
                return result

            matches = result.get("matches", [])

            if not matches:

                return {
                    "success": False,
                    "error": "Application not found."
                }

            # Do not launch an uncertain fuzzy match.
            return {
                "success": False,
                "error": (
                    "Please confirm the exact "
                    "application name."
                ),
                "suggestions": [
                    item["name"]
                    for item in matches
                ]
            }

        target = (
            "shell:AppsFolder\\"
            + selected["app_id"]
        )

        os.startfile(target)

        return {
            "success": True,
            "application": selected["name"],
            "launch_requested": True,
            "window_verified": False
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }
