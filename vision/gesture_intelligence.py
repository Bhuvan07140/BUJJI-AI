import cv2
import time
import mediapipe as mp

from pathlib import Path
from vision.camera_engine import CameraEngine

from mediapipe.tasks import python
from mediapipe.tasks.python import vision


class GestureIntelligence:

    def __init__(self):

        model_path = (
            Path(__file__).resolve().parents[1]
            / "models"
            / "gesture_recognizer.task"
        )

        if not model_path.is_file():
            raise FileNotFoundError(
                "Gesture recognition model missing."
            )

        options = vision.GestureRecognizerOptions(
            base_options=python.BaseOptions(
                model_asset_path=str(model_path)
            ),
            running_mode=vision.RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=0.5,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )

        self.recognizer = (
            vision.GestureRecognizer.create_from_options(
                options
            )
        )

        self.camera = CameraEngine()

        self.last_timestamp = -1

        self.previous_gesture = None
        self.stable_frames = 0
        self.last_reported = None

        print("[GESTURE AI] Ready.")
        print("[MODEL] MediaPipe Gesture Recognizer")

    def recognize(self, frame):

        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        timestamp = max(
            time.monotonic_ns() // 1000000,
            self.last_timestamp + 1
        )

        self.last_timestamp = timestamp

        result = self.recognizer.recognize_for_video(
            image,
            timestamp
        )

        gesture = "No hand"
        confidence = 0.0

        if result.gestures:

            category = result.gestures[0][0]

            confidence = float(category.score)

            if confidence >= 0.65:

                gesture = category.category_name

            else:

                gesture = "Uncertain"

        if gesture == self.previous_gesture:

            self.stable_frames += 1

        else:

            self.previous_gesture = gesture
            self.stable_frames = 1

        stable = self.stable_frames >= 5

        if stable and gesture != self.last_reported:

            self.last_reported = gesture

            print(
                "[GESTURE]",
                gesture,
                "| Confidence:",
                round(confidence, 3)
            )

        height, width = frame.shape[:2]

        for hand in result.hand_landmarks:

            points = [
                (
                    int(point.x * width),
                    int(point.y * height)
                )
                for point in hand
            ]

            connections = [
                (0,1),(1,2),(2,3),(3,4),
                (0,5),(5,6),(6,7),(7,8),
                (5,9),(9,10),(10,11),(11,12),
                (9,13),(13,14),(14,15),(15,16),
                (13,17),(0,17),(17,18),
                (18,19),(19,20)
            ]

            for a, b in connections:

                cv2.line(
                    frame,
                    points[a],
                    points[b],
                    (0, 255, 255),
                    2
                )

            for point in points:

                cv2.circle(
                    frame,
                    point,
                    4,
                    (0, 255, 0),
                    -1
                )

        return {
            "gesture": gesture,
            "confidence": confidence,
            "stable": stable,
            "frame": frame
        }

    def preview(self):

        try:

            if not self.camera.start():
                return False

            print("[GESTURE AI] Camera activated.")
            print("[GESTURE AI] Press Q or ESC to stop.")

            while True:

                frame = self.camera.read()

                if frame is None:
                    return False

                result = self.recognize(frame)

                image = result["frame"]

                cv2.putText(
                    image,
                    "BUJJI GESTURE INTELLIGENCE",
                    (15, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 0),
                    2
                )

                label = (
                    f"{result['gesture']} | "
                    f"{result['confidence']:.0%}"
                )

                cv2.putText(
                    image,
                    label,
                    (15, 65),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )

                cv2.imshow(
                    "BUJJI Gesture Intelligence",
                    image
                )

                key = cv2.waitKey(1) & 0xFF

                if key in (ord("q"), 27):
                    break

                if cv2.getWindowProperty(
                    "BUJJI Gesture Intelligence",
                    cv2.WND_PROP_VISIBLE
                ) < 1:
                    break

            return True

        except Exception as error:

            print("[GESTURE ERROR]", str(error))
            return False

        finally:

            self.camera.stop()
            self.recognizer.close()
            cv2.destroyAllWindows()
