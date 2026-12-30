import re

from vision.ui_button_control import UIButtonControl


class ButtonIntelligence:

    def __init__(self):

        self.controller = UIButtonControl()

        print("[BUTTON INTELLIGENCE] Ready.")

    def handle(self, request):

        text = request.casefold().strip().rstrip(".!?")

        text = " ".join(text.split())

        match = re.fullmatch(
            r"(click|press|find|locate)\s+"
            r"(?:the\s+)?(.+?)\s+button",
            text
        )

        if not match:
            return None

        action = match.group(1)
        name = match.group(2)

        aliases = {
            "0": "zero",
            "1": "one",
            "2": "two",
            "3": "three",
            "4": "four",
            "5": "five",
            "6": "six",
            "7": "seven",
            "8": "eight",
            "9": "nine",
            "equal": "equals",
            "add": "plus",
            "subtract": "minus",
            "multiply": "multiply by",
            "divide": "divide by"
        }

        name = aliases.get(name, name)

        result = self.controller.execute(
            name,
            invoke=action in {"click", "press"}
        )

        print("[BUTTON RESULT]", result)

        if not result.get("success"):

            return (
                "Sorry Ram, "
                + result.get("error", "Button operation failed.")
            )

        if result.get("invoked"):

            return (
                "Ram, I invoked the "
                + result["button"]
                + " button."
            )

        return (
            "Ram, I found the "
            + result["button"]
            + " button."
        )
