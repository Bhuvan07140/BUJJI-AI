import cv2

from vision.gesture_intelligence import GestureIntelligence
from vision.gesture_actions import GestureActions


class MultimodalGestureControl:

    def __init__(self):

        self.recognizer = GestureIntelligence()
        self.actions = GestureActions()

        print("[MULTIMODAL GESTURE] Ready.")

    def run(self):

        message = "Show open palm to enable controls"

        try:

            if not self.recognizer.camera.start():
                return False

            print("[GESTURE CONTROL] Camera active.")
            print("[GESTURE CONTROL] Press Q or ESC to exit.")

            while True:

                frame = self.recognizer.camera.read()

                if frame is None:
                    return False

                result = self.recognizer.recognize(frame)

                response = self.actions.handle(
                    result["gesture"],
                    result["confidence"],
                    result["stable"]
                )

                if response and response != message:

                    message = response

                    print("Bujji:", message)

                image = result["frame"]

                status = (
                    "ENABLED"
                    if self.actions.enabled
                    else "DISABLED"
                )

                color = (
                    (0, 255, 0)
                    if self.actions.enabled
                    else (0, 0, 255)
                )

                cv2.putText(
                    image,
                    "BUJJI MULTIMODAL CONTROL",
                    (15, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 0),
                    2
                )

                cv2.putText(
                    image,
                    "Control: " + status,
                    (15, 60),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    color,
                    2
                )

                cv2.putText(
                    image,
                    result["gesture"],
                    (15, 90),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2
                )

                cv2.putText(
                    image,
                    message[:70],
                    (15, 120),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255, 255, 255),
                    1
                )

                cv2.imshow(
                    "BUJJI Gesture Control",
                    image
                )

                key = cv2.waitKey(1) & 0xFF

                if key in (ord("q"), 27):
                    break

                if cv2.getWindowProperty(
                    "BUJJI Gesture Control",
                    cv2.WND_PROP_VISIBLE
                ) < 1:
                    break

            return True

        finally:

            self.actions.enabled = False
            self.recognizer.camera.stop()
            self.recognizer.recognizer.close()

            cv2.destroyAllWindows()

            print("[GESTURE CONTROL] Stopped.")
