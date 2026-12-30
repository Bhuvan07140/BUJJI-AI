import re
from pathlib import Path

from vision.screen_capture import ScreenCapture
from vision.screen_ocr import ScreenOCR
from vision.application_awareness import ApplicationAwareness
from vision.visual_reasoning import VisualReasoning
from vision.visual_debugger import VisualDebugger


class HandsFreeVision:

    def __init__(self, brain):

        self.brain = brain
        self.capture = ScreenCapture()
        self.applications = ApplicationAwareness()

        self.ocr = None
        self.visual = None
        self.debugger = None

        print("[HANDSFREE VISION] Ready.")

    def handle(self, request):

        text = request.casefold().strip().rstrip(".!?")

        text = re.sub(
            r"^(?:hey\s+)?bujji[,\s]+",
            "",
            text
        )


        # FLEXIBLE VISION COMMAND ROUTING

        text = " ".join(text.split())

        # REMOVE EXACT REPEATED COMMANDS

        words = text.split()

        for size in range(1, len(words) // 2 + 1):

            if len(words) % size != 0:
                continue

            phrase = words[:size]

            if phrase * (len(words) // size) == words:

                corrected = " ".join(phrase)

                print("[VOICE CORRECTION]", text, "->", corrected)

                text = corrected
                break



        aliases = {
            "which application i am using":
                "which application am i using",

            "which app i am using":
                "which application am i using",

            "which app am i using":
                "which application am i using",

            "what app am i using":
                "which application am i using",

            "what app i am using":
                "which application am i using",

            "which application is running":
                "which application is open",

            "what are you seeing":
                "what can you see",

            "look at the screen":
                "look at my screen",

            "see my screen":
                "look at my screen",

            "read what is on my screen":
                "read my screen",

            "which apps are open":
                "what applications are open",

            "what apps are open":
                "what applications are open"
        }

        original_text = text

        text = aliases.get(text, text)

        if original_text != text:
            print("[VISION INTENT]", original_text, "->", text)





        # WINDOW SPELLING NORMALIZATION

        text = text.replace("minimise", "minimize")
        text = text.replace("maximise", "maximize")







        # SHORT CALCULATOR COMMANDS

        short_button = re.fullmatch(
            r"(click|press|find|locate)\s+"
            r"(?:the\s+)?"
            r"([0-9]|zero|one|two|three|four|five|"
            r"six|seven|eight|nine|plus|minus|"
            r"equals|equal|clear|multiply|divide)",
            text
        )

        if short_button:

            text = (
                short_button.group(1)
                + " the "
                + short_button.group(2)
                + " button"
            )

            print("[BUTTON COMMAND]", text)

        # INTELLIGENT BUTTON CONTROL

        from vision.button_intelligence import ButtonIntelligence

        if re.match(
            r"^(click|press|find|locate)\s+",
            text
        ) and text.endswith(" button"):

            if not hasattr(self, "buttons"):
                self.buttons = ButtonIntelligence()

            response = self.buttons.handle(text)

            if response is not None:
                return response

        # UI ELEMENT DISCOVERY

        ui_commands = {
            "show available buttons": "Button",
            "show buttons": "Button",
            "show text boxes": "Edit",
            "show available menus": "MenuItem",
            "scan this application": None,
            "scan interface": None,
            "show interactive elements": None
        }

        if text in ui_commands:

            from vision.ui_discovery import UIElementDiscovery

            result = UIElementDiscovery().scan(
                control_type=ui_commands[text]
            )

            if not result.get("success"):

                print("[UI ERROR]", result)

                return "Ram, I couldn't scan this application."

            print("\n=== INTERACTIVE ELEMENTS ===")

            for index, element in enumerate(
                result["elements"], 1
            ):

                print(
                    index,
                    element["type"],
                    "|",
                    element["name"]
                )

            return (
                f"Ram, I found {result['count']} "
                "matching interface controls. "
                "The details are on your screen."
            )



        # HANDSFREE NAVIGATION

        from vision.navigation_intelligence import NavigationIntelligence

        if not hasattr(self, "navigation"):
            self.navigation = NavigationIntelligence()

        navigation_response = self.navigation.handle(text)

        if navigation_response is not None:
            return navigation_response

        # VERIFIED WINDOW CONTROL

        window_commands = {
            "maximize this window": "maximize",
            "maximize window": "maximize",
            "minimize this window": "minimize",
            "minimize window": "minimize",
            "restore this window": "restore",
            "restore window": "restore"
        }

        if text in window_commands:

            from vision.window_control import WindowControl

            action = window_commands[text]

            result = WindowControl().execute(action)

            print("[WINDOW RESULT]", result)

            if result.get("success"):

                replies = {
                    "maximize": "Window maximized, Ram.",
                    "minimize": "Window minimized, Ram.",
                    "restore": "Window restored, Ram."
                }

                return replies[action]

            return (
                "Sorry Ram, I couldn't verify "
                "the requested window operation."
            )

        try:

            if text in {
                "which application am i using",
                "which application is open",
                "which window is active",
                "what application am i using"
            }:

                result = self.applications.active_window()

                if not result.get("success"):
                    return "Ram, I couldn't identify the active application."

                window = result["window"]

                name = self.applications.application_name(
                    window["application"]
                )

                print("[ACTIVE WINDOW]", window)

                return "Ram, you are currently using " + name + "."

            if text in {
                "what applications are open",
                "show open applications",
                "list open windows"
            }:

                result = self.applications.open_windows()

                if not result.get("success"):
                    return "I couldn't retrieve your open windows."

                print("\n=== OPEN APPLICATIONS ===")

                for window in result["windows"]:

                    print(
                        self.applications.application_name(
                            window["application"]
                        ),
                        "|",
                        window["title"]
                    )

                return (
                    f"Ram, I found {result['count']} visible windows. "
                    "The list is displayed on your screen."
                )

            if text in {
                "take a screenshot",
                "capture my screen",
                "take screenshot"
            }:

                result = self.capture.capture()

                if not result.get("success"):
                    return "Sorry Ram, screenshot capture failed."

                print("[SAVED SCREENSHOT]", result["path"])

                return "Ram, your screenshot has been saved locally."

            if text in {
                "read my screen",
                "read the screen",
                "extract screen text"
            }:

                if self.ocr is None:
                    self.ocr = ScreenOCR()

                result = self.capture.capture()

                if not result.get("success"):
                    return "I couldn't capture your screen."

                path = Path(result["path"])

                try:

                    output = self.ocr.read(str(path))

                    if not output.get("success"):
                        return "I couldn't extract readable text."

                    print("\n=== SCREEN TEXT ===")
                    print(output["text"])

                    return (
                        "Ram, I extracted the visible text. "
                        "You can read it in the terminal."
                    )

                finally:
                    path.unlink(missing_ok=True)

            if text in {
                "explain this error",
                "help me fix this error",
                "what error is showing",
                "debug my screen",
                "check my screen for errors",
                "what is wrong with my code"
            }:

                if self.debugger is None:
                    self.debugger = VisualDebugger(self.brain)

                return self.debugger.handle(text)

            questions = {
                "look at my screen":
                    "Describe the visible screen accurately.",

                "what can you see":
                    "Describe the visible objects and interface.",

                "what is on my screen":
                    "Explain the visible application and content.",

                "explain my screen":
                    "Explain the information visible on the screen.",

                "explain this diagram":
                    "Explain the visible diagram. Mention uncertainty.",

                "explain this code":
                    "Explain the visible code without inventing missing lines."
            }

            if text in questions:

                if self.visual is None:
                    self.visual = VisualReasoning(self.brain)

                result = self.visual.analyze(questions[text])

                if not result.get("success"):

                    print("[VISION ERROR]", result)

                    return "Sorry Ram, I couldn't analyze your screen."

                print("\n=== BUJJI VISUAL ANALYSIS ===")
                print(result["answer"])

                print(
                    "[VISION TIME]",
                    result.get("duration_seconds")
                )

                return (
                    "Ram, I have analyzed your screen. "
                    "My explanation is displayed in the terminal."
                )

            return None

        except Exception as error:

            print("[HANDSFREE VISION ERROR]", str(error))

            return "Sorry Ram, the visual operation failed."
