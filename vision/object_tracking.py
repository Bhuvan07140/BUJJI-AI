import cv2
import torch
import time

from collections import Counter, deque
from ultralytics import YOLO
from vision.camera_engine import CameraEngine


class ObjectTracking:

    def __init__(self):

        self.device = (
            0 if torch.cuda.is_available()
            else "cpu"
        )

        self.model = YOLO("yolo11n.pt")
        self.camera = CameraEngine()

        self.history = {}
        self.last_seen = {}
        self.frame_number = 0

        print("[TRACKING] Object tracking ready.")
        print("[MODEL] YOLO11n")
        print("[TRACKER] ByteTrack")
        print("[DEVICE]", self.device)

    def track(self, frame):

        self.frame_number += 1

        result = self.model.track(
            source=frame,
            persist=True,
            tracker="bytetrack.yaml",
            conf=0.35,
            imgsz=320 if self.device == "cpu" else 640,
            device=self.device,
            verbose=False
        )[0]

        annotated = result.plot()
        objects = []

        if result.boxes is not None:

            for box in result.boxes:

                if box.id is None:
                    continue

                track_id = int(box.id.item())
                class_id = int(box.cls.item())

                x1, y1, x2, y2 = [
                    int(v)
                    for v in box.xyxy[0].tolist()
                ]

                center = (
                    (x1 + x2) // 2,
                    (y1 + y2) // 2
                )

                if track_id not in self.history:

                    self.history[track_id] = deque(
                        maxlen=30
                    )

                self.history[track_id].append(center)
                self.last_seen[track_id] = self.frame_number

                points = list(self.history[track_id])

                for i in range(1, len(points)):

                    cv2.line(
                        annotated,
                        points[i - 1],
                        points[i],
                        (0, 255, 255),
                        2
                    )

                direction = "stationary"

                if len(points) >= 5:

                    dx = points[-1][0] - points[0][0]
                    dy = points[-1][1] - points[0][1]

                    if abs(dx) > 15 or abs(dy) > 15:

                        if abs(dx) >= abs(dy):

                            direction = (
                                "right" if dx > 0 else "left"
                            )

                        else:

                            direction = (
                                "down" if dy > 0 else "up"
                            )

                objects.append({
                    "id": track_id,
                    "name": result.names[class_id],
                    "confidence": round(
                        float(box.conf.item()), 3
                    ),
                    "center": center,
                    "direction": direction
                })

                cv2.putText(
                    annotated,
                    direction,
                    (x1, min(y2 + 20, frame.shape[0] - 5)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 255, 255),
                    1
                )

        expired = [
            track_id
            for track_id, seen in self.last_seen.items()
            if self.frame_number - seen > 90
        ]

        for track_id in expired:

            self.history.pop(track_id, None)
            self.last_seen.pop(track_id, None)

        return {
            "success": True,
            "objects": objects,
            "counts": dict(Counter(
                item["name"] for item in objects
            )),
            "total": len(objects),
            "annotated_frame": annotated
        }

    def preview(self):

        try:

            if not self.camera.start():
                return False

            print("[TRACKING] Live tracking started.")
            print("[TRACKING] Press Q or ESC to stop.")

            while True:

                started = time.perf_counter()

                frame = self.camera.read()

                if frame is None:
                    return False

                result = self.track(frame)

                image = result["annotated_frame"]

                fps = 1 / max(
                    time.perf_counter() - started,
                    0.001
                )

                cv2.putText(
                    image,
                    "BUJJI OBJECT TRACKING",
                    (15, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 0),
                    2
                )

                cv2.putText(
                    image,
                    f"Tracked: {result['total']} | FPS: {fps:.1f}",
                    (15, 60),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )

                cv2.imshow(
                    "BUJJI Object Tracking",
                    image
                )

                key = cv2.waitKey(1) & 0xFF

                if key in (ord("q"), 27):
                    break

                if cv2.getWindowProperty(
                    "BUJJI Object Tracking",
                    cv2.WND_PROP_VISIBLE
                ) < 1:
                    break

            return True

        except Exception as error:

            print("[TRACKING ERROR]", str(error))
            return False

        finally:

            self.camera.stop()
            self.history.clear()
            self.last_seen.clear()

            cv2.destroyAllWindows()
