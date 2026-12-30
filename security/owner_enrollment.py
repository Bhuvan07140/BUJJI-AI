import cv2
import time

from pathlib import Path
from uuid import uuid4
from vision.camera_engine import CameraEngine


class OwnerEnrollment:

    def __init__(self):

        self.camera = CameraEngine()

        self.directory = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "security"
            / "owner_faces"
        )

        self.directory.mkdir(
            parents=True,
            exist_ok=True
        )

        cascade_path = (
            cv2.data.haarcascades
            + "haarcascade_frontalface_default.xml"
        )

        self.detector = cv2.CascadeClassifier(
            cascade_path
        )

        if self.detector.empty():
            raise RuntimeError(
                "Face detector could not be loaded."
            )

        print("[SECURITY] Owner enrollment ready.")

    def enroll(self, target=30):

        saved = 0
        last_capture = 0

        session = uuid4().hex[:8]

        try:

            if not self.camera.start():
                return False

            print("[ENROLLMENT] Camera activated.")
            print("[ENROLLMENT] Only your face should be visible.")
            print("[ENROLLMENT] Press Q or ESC to cancel.")

            while saved < target:

                frame = self.camera.read()

                if frame is None:
                    return False

                gray = cv2.cvtColor(
                    frame,
                    cv2.COLOR_BGR2GRAY
                )

                faces = self.detector.detectMultiScale(
                    gray,
                    scaleFactor=1.1,
                    minNeighbors=5,
                    minSize=(120, 120)
                )

                status = "Position your face"

                if len(faces) == 1:

                    x, y, w, h = faces[0]

                    face = gray[y:y+h, x:x+w]

                    sharpness = cv2.Laplacian(
                        face,
                        cv2.CV_64F
                    ).var()

                    cv2.rectangle(
                        frame,
                        (x, y),
                        (x+w, y+h),
                        (0, 255, 0),
                        2
                    )

                    status = "Face detected"

                    if sharpness < 70:

                        status = "Image blurry"

                    elif time.monotonic() - last_capture >= 0.8:

                        face = cv2.resize(
                            face,
                            (200, 200)
                        )

                        path = self.directory / (
                            f"owner_{session}_{saved+1:03d}.png"
                        )

                        if cv2.imwrite(str(path), face):

                            saved += 1
                            last_capture = time.monotonic()

                            print(
                                "[SAMPLE]",
                                saved,
                                "/",
                                target
                            )

                elif len(faces) > 1:

                    status = "Multiple faces - capture paused"

                cv2.putText(
                    frame,
                    "BUJJI OWNER ENROLLMENT",
                    (15, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 0),
                    2
                )

                cv2.putText(
                    frame,
                    f"Samples: {saved}/{target}",
                    (15, 65),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )

                cv2.putText(
                    frame,
                    status,
                    (15, 100),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (255, 255, 255),
                    2
                )

                cv2.imshow(
                    "BUJJI Owner Enrollment",
                    frame
                )

                key = cv2.waitKey(1) & 0xFF

                if key in (ord("q"), 27):
                    break

                if cv2.getWindowProperty(
                    "BUJJI Owner Enrollment",
                    cv2.WND_PROP_VISIBLE
                ) < 1:
                    break

            print("[ENROLLMENT] Samples saved:", saved)

            return saved == target

        finally:

            self.camera.stop()
            cv2.destroyAllWindows()
