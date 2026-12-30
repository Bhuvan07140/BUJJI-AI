import cv2
import torch
import time

from collections import Counter
from ultralytics import YOLO
from vision.camera_engine import CameraEngine


class ObjectDetection:

    def __init__(self):

        self.device = (
            0 if torch.cuda.is_available()
            else "cpu"
        )

        self.model = YOLO("yolo11n.pt")
        self.camera = CameraEngine()

        print("[OBJECT DETECTION] Ready.")
        print("[MODEL] YOLO11n")
        print("[DEVICE]", self.device)

    def detect(self, frame):

        result = self.model.predict(
            source=frame,
            conf=0.50,
            imgsz=320 if self.device == "cpu" else 640,
            device=self.device,
            verbose=False
        )[0]

        objects = []

        for box in result.boxes:

            class_id = int(box.cls.item())

            objects.append({
                "name": result.names[class_id],
                "confidence": round(
                    float(box.conf.item()), 3
                ),
                "box": [
                    int(v)
                    for v in box.xyxy[0].tolist()
                ]
            })

        return {
            "success": True,
            "objects": objects,
            "counts": dict(Counter(
                obj["name"] for obj in objects
            )),
            "total": len(objects),
            "annotated_frame": result.plot()
        }

    def preview(self):

        try:

            if not self.camera.start():
                return False

            print("[DETECTION] Live detection started.")
            print("[DETECTION] Press Q or ESC to stop.")

            while True:

                started = time.perf_counter()

                frame = self.camera.read()

                if frame is None:
                    print("[ERROR] Camera frame unavailable.")
                    return False

                result = self.detect(frame)

                image = result["annotated_frame"]

                fps = 1 / max(
                    time.perf_counter() - started,
                    0.001
                )

                cv2.putText(
                    image,
                    "BUJJI OBJECT INTELLIGENCE",
                    (15, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 0),
                    2
                )

                cv2.putText(
                    image,
                    f"Objects: {result['total']} | FPS: {fps:.1f}",
                    (15, 60),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )

                cv2.imshow(
                    "BUJJI Object Detection",
                    image
                )

                key = cv2.waitKey(1) & 0xFF

                if key in (ord("q"), 27):
                    break

                if cv2.getWindowProperty(
                    "BUJJI Object Detection",
                    cv2.WND_PROP_VISIBLE
                ) < 1:
                    break

            return True

        except Exception as error:

            print("[DETECTION ERROR]", str(error))
            return False

        finally:

            self.camera.stop()
            cv2.destroyAllWindows()
