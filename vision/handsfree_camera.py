import re
import atexit

from vision.camera_session import CameraSessionManager


class HandsFreeCamera:

    def __init__(self, brain):

        self.brain = brain
        self.sessions = CameraSessionManager()

        self.reasoning = None

        atexit.register(self.sessions.stop)

        print("[HANDSFREE CAMERA] Ready.")

    def handle(self, request):

        text = request.casefold().strip().rstrip(".!?")

        text = re.sub(
            r"^(?:hey\s+)?bujji[,\s]+",
            "",
            text
        )

        text = " ".join(text.split())



        # HANDSFREE GESTURE CONTROL

        if text in {
            "activate gesture control",
            "start gesture control",
            "enable gesture control",
            "enable hand control",
            "start hand control"
        }:

            result = self.sessions.start(
                "gesture_control"
            )

            print("[GESTURE SESSION]", result)

            if not result.get("success"):

                return (
                    "Sorry Ram, "
                    + result.get(
                        "error",
                        "Gesture control failed."
                    )
                )

            return (
                "Ram, I have launched gesture control. "
                "Show your open palm to enable actions."
            )

        if text in {
            "stop gesture control",
            "disable gesture control",
            "disable hand control",
            "stop hand control"
        }:

            status = self.sessions.status()

            if not status["active"]:
                return "Gesture control is already stopped."

            if status["mode"] != "gesture_control":
                return "No gesture control session is active."

            result = self.sessions.stop()

            print("[GESTURE STOP]", result)

            if result.get("success"):
                return "Gesture control stopped, Ram."

            return "I couldn't verify that gesture control stopped."

        if text in {
            "gesture control status",
            "hand control status"
        }:

            status = self.sessions.status()

            if (
                status["active"]
                and status["mode"] == "gesture_control"
            ):

                return (
                    "Ram, the gesture control process is running. "
                    "Check the preview for its enabled status."
                )

            return "Gesture control is inactive, Ram."

        start_commands = {
            "open your eyes": "preview",
            "open camera": "preview",
            "start camera": "preview",
            "start object detection": "detection",
            "activate object detection": "detection",
            "start object tracking": "tracking",
            "activate object tracking": "tracking",
            "activate gesture recognition": "gestures",
            "start gesture recognition": "gestures"
        }

        if text in start_commands:

            result = self.sessions.start(
                start_commands[text]
            )

            print("[CAMERA RESULT]", result)

            if not result.get("success"):

                return (
                    "Sorry Ram, "
                    + result.get("error", "Camera failed.")
                )

            return (
                "Ram, I have launched the "
                + result["mode"]
                + " session. Check the camera window."
            )

        if text in {
            "close your eyes",
            "stop camera",
            "close camera",
            "stop object detection",
            "stop object tracking",
            "stop gesture recognition"
        }:

            result = self.sessions.stop()

            print("[CAMERA STOP]", result)

            if result.get("success"):

                return "My camera session is stopped, Ram."

            return "Sorry Ram, I couldn't stop the camera session."

        if text in {
            "camera status",
            "is your camera active"
        }:

            result = self.sessions.status()

            print("[CAMERA STATUS]", result)

            if result["active"]:

                return (
                    "Ram, the "
                    + result["mode"]
                    + " camera process is running."
                )

            return "My camera session is inactive, Ram."

        if text in {
            "take a photo",
            "capture a photo",
            "take a picture"
        }:

            if self.sessions.active():

                return (
                    "Ram, stop the active camera "
                    "session before taking a photo."
                )

            from vision.camera_engine import CameraEngine

            result = CameraEngine().capture()

            print("[PHOTO RESULT]", result)

            if result.get("success"):

                return "Ram, your photograph is saved locally."

            return "Sorry Ram, photograph capture failed."

        questions = {
            "what can you see through my camera",
            "what can you see in front of me",
            "describe my surroundings",
            "how many people can you see",
            "what am i holding",
            "what colour is my shirt",
            "what color is my shirt"
        }

        visual_question = (
            text in questions
            or text.startswith("can you see a ")
            or text.startswith("can you see my ")
        )

        if visual_question:

            if self.sessions.active():

                return (
                    "Ram, please stop the current "
                    "camera session before asking "
                    "a visual question."
                )

            try:

                if self.reasoning is None:

                    from vision.camera_reasoning import CameraReasoning

                    self.reasoning = CameraReasoning(
                        self.brain
                    )

                result = self.reasoning.analyze(text)

                if not result.get("success"):

                    print("[CAMERA AI ERROR]", result)

                    return "Sorry Ram, I couldn't analyze the camera image."

                print("\n=== CAMERA ANALYSIS ===")
                print(result["answer"])

                print("[OBJECTS]", result["objects"])
                print("[CAMERA TIME]", result["duration_seconds"])

                return (
                    "Ram, I have analyzed the camera image. "
                    "My answer is displayed in the terminal."
                )

            except Exception as error:

                print("[CAMERA ERROR]", str(error))

                return "Sorry Ram, camera analysis failed."

        return None
