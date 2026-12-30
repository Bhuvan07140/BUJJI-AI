import re

from core.math_parser import extract_expression


class HandsFreePermissions:

    ALLOWED_TOOLS = {
        "open_application",
        "launch_discovered_app",
        "search_applications",
        "list_installed_apps",
        "calculate_in_app",
        "get_datetime",
        "get_battery",
        "list_windows",
        "get_active_window",
        "internet_search",
        "youtube_search",
        "open_website",
        "website_links",
        "read_webpage",
        "close_browser"
    }

    def check_plan(self, request, plan):

        if plan.get("mode") != "action":
            return False

        actions = plan.get("actions", [])

        if not actions or len(actions) > 6:
            return False

        for action in actions:

            tool = action.get("tool")

            if tool not in self.ALLOWED_TOOLS:
                return False

            # BLOCK UNVERIFIED VIDEO URLS

            if tool == "open_website":

                from urllib.parse import urlparse

                url = str(
                    action.get("arguments", {}).get("url", "")
                )

                parsed = urlparse(url)
                host = (parsed.hostname or "").casefold()

                youtube_video = (
                    host == "youtu.be"
                    or (
                        (
                            host == "youtube.com"
                            or host.endswith(".youtube.com")
                        )
                        and parsed.path.startswith(
                            ("/watch", "/shorts/", "/live/", "/embed/")
                        )
                    )
                )

                if youtube_video and url not in request:

                    print("[BLOCKED] Unverified YouTube video URL.")

                    return False

            if tool == "calculate_in_app":

                expected = extract_expression(request)

                actual = action.get(
                    "arguments", {}
                ).get("expression")

                if expected is None or actual != expected:
                    return False

        return True

    def email_read_allowed(self, request):

        text = request.casefold().strip()

        return bool(
            re.match(
                r"^(show|read|check|list|find|search|get)\b",
                text
            )
            and re.search(
                r"\b(email|emails|gmail|inbox)\b",
                text
            )
            and not re.search(
                r"\b(send|delete|forward|reply|compose|archive)\b",
                text
            )
        )
