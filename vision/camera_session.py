import sys
import subprocess

from pathlib import Path


class CameraSessionManager:

    def __init__(self):

        self.process = None
        self.mode = None

        self.root = Path(
            __file__
        ).resolve().parents[1]

        self.modules = {
            "preview": "tests.camera_test",
            "detection": "tests.object_detection_test",
            "tracking": "tests.object_tracking_test",
            "gestures": "tests.gesture_test",
            "gesture_control": "tests.multimodal_gesture_test"
        }

        print("[CAMERA SESSION] Ready.")

    def active(self):

        if self.process is None:
            return False

        if self.process.poll() is not None:

            self.process = None
            self.mode = None

            return False

        return True

    def start(self, mode):

        if mode not in self.modules:

            return {
                "success": False,
                "error": "Unsupported camera mode."
            }

        if self.active():

            return {
                "success": False,
                "error": (
                    "A camera session is already running. "
                    "Stop it before starting another."
                )
            }

        try:

            self.process = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    self.modules[mode]
                ],
                cwd=str(self.root),
                creationflags=subprocess.CREATE_NEW_CONSOLE
            )

            self.mode = mode

            return {
                "success": True,
                "mode": mode,
                "pid": self.process.pid,
                "camera_verified": False
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }

    def stop(self):

        if not self.active():

            return {
                "success": True,
                "already_stopped": True
            }

        try:

            self.process.terminate()

            self.process.wait(timeout=5)

            self.process = None
            self.mode = None

            return {
                "success": True,
                "stopped": True
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }

    def status(self):

        running = self.active()

        return {
            "active": running,
            "mode": self.mode if running else None,
            "pid": self.process.pid if running else None
        }
