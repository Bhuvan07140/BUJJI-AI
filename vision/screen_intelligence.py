from vision.screen_capture import ScreenCapture
from vision.vision_intelligence import VisionIntelligence
from vision.application_awareness import ApplicationAwareness


class ScreenIntelligence:

    def __init__(self):

        self.capture = ScreenCapture()
        self.vision = VisionIntelligence()
        self.applications = ApplicationAwareness()

        print("[SCREEN AI] Intelligence ready.")

    def understand(self, question=None):

        application = self.applications.active_window()

        screenshot = self.capture.capture()

        if not screenshot.get("success"):

            return screenshot

        if not question:

            question = (
                "Describe what is visible on this "
                "computer screen. Identify the "
                "application and its visible content."
            )

        result = self.vision.analyze(
            screenshot["path"],
            question
        )

        result["application"] = application

        return result
