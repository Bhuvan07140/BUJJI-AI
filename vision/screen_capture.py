import mss

from PIL import Image
from pathlib import Path
from datetime import datetime
from uuid import uuid4


class ScreenCapture:

    def __init__(self):

        self.directory = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "screenshots"
        )

        self.directory.mkdir(
            parents=True,
            exist_ok=True
        )

        print("[VISION] Screen capture ready.")

    def capture(self, monitor=1):

        try:

            with mss.mss() as screen:

                if monitor < 1 or monitor >= len(screen.monitors):

                    return {
                        "success": False,
                        "error": "Invalid monitor number."
                    }

                screenshot = screen.grab(
                    screen.monitors[monitor]
                )

                image = Image.frombytes(
                    "RGB",
                    screenshot.size,
                    screenshot.rgb
                )

                stamp = datetime.now().strftime(
                    "%Y%m%d_%H%M%S"
                )

                path = self.directory / (
                    f"screen_{stamp}_{uuid4().hex[:6]}.png"
                )

                image.save(path)

                with Image.open(path) as saved:
                    saved.verify()

                result = {
                    "success": True,
                    "path": str(path),
                    "width": image.width,
                    "height": image.height,
                    "size_bytes": path.stat().st_size
                }

                print("[SCREEN CAPTURE]", result)

                return result

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }

    def monitors(self):

        with mss.mss() as screen:

            return [
                dict(monitor)
                for monitor in screen.monitors[1:]
            ]
