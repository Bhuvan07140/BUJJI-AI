from vision.navigation_engine import NavigationEngine


class NavigationIntelligence:

    def __init__(self):

        self.engine = NavigationEngine()

        print("[NAVIGATION INTELLIGENCE] Ready.")

    def handle(self, request):

        text = request.casefold().strip().rstrip(".!?")

        text = " ".join(text.split())

        commands = {
            "scroll down": "scroll_down",
            "scroll up": "scroll_up",

            "scroll down slowly": "scroll_down_slow",
            "scroll up slowly": "scroll_up_slow",

            "scroll down fast": "scroll_down_fast",
            "scroll up fast": "scroll_up_fast",

            "go to the top": "top",
            "go to top": "top",
            "scroll to the top": "top",

            "go to the bottom": "bottom",
            "go to bottom": "bottom",
            "scroll to the bottom": "bottom",

            "page down": "page_down",
            "page up": "page_up",

            "next tab": "next_tab",
            "switch to next tab": "next_tab",

            "previous tab": "previous_tab",
            "switch to previous tab": "previous_tab",

            "refresh this page": "refresh",
            "refresh page": "refresh",
            "reload page": "refresh"
        }

        action = commands.get(text)

        if action is None:
            return None

        result = self.engine.execute(action)

        print("[NAVIGATION RESULT]", result)

        if not result.get("success"):

            return (
                "Sorry Ram, "
                + result.get(
                    "error",
                    "Navigation failed."
                )
            )

        replies = {
            "scroll_down": "Scrolling down, Ram.",
            "scroll_up": "Scrolling up, Ram.",
            "scroll_down_slow": "Scrolling down slowly.",
            "scroll_up_slow": "Scrolling up slowly.",
            "scroll_down_fast": "Scrolling down quickly.",
            "scroll_up_fast": "Scrolling up quickly.",
            "top": "Requested navigation to the top.",
            "bottom": "Requested navigation to the bottom.",
            "page_down": "Page down.",
            "page_up": "Page up.",
            "next_tab": "Requested the next tab.",
            "previous_tab": "Requested the previous tab.",
            "refresh": "Refresh requested."
        }

        return replies[action]
