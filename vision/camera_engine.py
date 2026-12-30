import cv2
import time

from pathlib import Path
from datetime import datetime
from uuid import uuid4


class CameraEngine:

    def __init__(self, camera_index=0):

        self.camera_index = camera_index
        self.camera = None

        self.directory = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "camera"
        )

        self.directory.mkdir(
            parents=True,
            exist_ok=True
        )

        print("[CAMERA] Intelligence ready.")

    def start(self):

        if self.camera is not None:

            if self.camera.isOpened():
                return True

            self.stop()

        self.camera = cv2.VideoCapture(
            self.camera_index,
            cv2.CAP_DSHOW
        )

        if not self.camera.isOpened():

            self.stop()

            self.camera = cv2.VideoCapture(
                self.camera_index
            )

        if not self.camera.isOpened():

            self.stop()

            print("[CAMERA ERROR] Camera unavailable.")

            return False

        self.camera.set(
            cv2.CAP_PROP_FRAME_WIDTH, 1280
        )

        self.camera.set(
            cv2.CAP_PROP_FRAME_HEIGHT, 720
        )

        print("[CAMERA] Camera activated.")

        return True

    def read(self):

        if self.camera is None:
            return None

        success, frame = self.camera.read()

        if not success:
            return None

        return frame

    def capture(self):

        try:

            if not self.start():

                return {
                    "success": False,
                    "error": "Camera unavailable."
                }

            frame = None

            for _ in range(10):

                frame = self.read()

                time.sleep(0.05)

            if frame is None:

                return {
                    "success": False,
                    "error": "No camera frame received."
                }

            stamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S"
            )

            path = self.directory / (
                f"camera_{stamp}_{uuid4().hex[:6]}.jpg"
            )

            saved = cv2.imwrite(str(path), frame)

            if not saved or not path.is_file():

                return {
                    "success": False,
                    "error": "Image could not be saved."
                }

            height, width = frame.shape[:2]

            return {
                "success": True,
                "path": str(path),
                "width": width,
                "height": height,
                "size_bytes": path.stat().st_size
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }

        finally:

            self.stop()

    def preview(self):

        try:

            if not self.start():
                return False

            print("[CAMERA] Press Q or ESC to stop.")

            while True:

                frame = self.read()

                if frame is None:
                    print("[CAMERA ERROR] Frame unavailable.")
                    return False

                cv2.putText(
                    frame,
                    "BUJJI LIVE VISION",
                    (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (255, 255, 0),
                    2
                )

                cv2.putText(
                    frame,
                    "Developed by Ram",
                    (20, 65),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (255, 255, 255),
                    1
                )

                cv2.imshow(
                    "BUJJI Camera Intelligence",
                    frame
                )

                key = cv2.waitKey(1) & 0xFF

                if key in (ord("q"), 27):
                    break

                if cv2.getWindowProperty(
                    "BUJJI Camera Intelligence",
                    cv2.WND_PROP_VISIBLE
                ) < 1:
                    break

            return True

        finally:

            self.stop()
            cv2.destroyAllWindows()

    def stop(self):

        if self.camera is not None:

            self.camera.release()

            self.camera = None

            print("[CAMERA] Camera released.")
