import base64
import json
import urllib.request

from pathlib import Path
from io import BytesIO
from PIL import Image


class VisionIntelligence:

    def __init__(self):

        self.model = "moondream"

        self.endpoint = (
            "http://127.0.0.1:11434/api/generate"
        )

        print("[VISION AI] Local vision intelligence ready.")
        print("[VISION MODEL]", self.model)

    def prepare_image(self, image_path):

        with Image.open(image_path) as original:

            image = original.convert("RGB")

            image.thumbnail((1280, 1280))

            buffer = BytesIO()

            image.save(
                buffer,
                format="JPEG",
                quality=90
            )

            return base64.b64encode(
                buffer.getvalue()
            ).decode("utf-8")

    def analyze(self, image_path, question=None):

        try:

            path = Path(image_path)

            if not path.is_file():

                return {
                    "success": False,
                    "error": "Image not found."
                }

            if not question:

                question = (
                    "Describe this image accurately. "
                    "Identify visible objects, text "
                    "and important details."
                )

            image_data = self.prepare_image(path)

            payload = {
                "model": self.model,
                "prompt": question,
                "images": [image_data],
                "stream": False,
                "keep_alive": 0,
                "options": {
                    "temperature": 0.1,
                    "num_predict": 250
                }
            }

            request = urllib.request.Request(
                self.endpoint,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json"
                },
                method="POST"
            )

            print("[VISION AI] Analyzing image...")

            with urllib.request.urlopen(
                request,
                timeout=180
            ) as response:

                result = json.loads(
                    response.read().decode("utf-8")
                )

            answer = result.get(
                "response", ""
            ).strip()

            if not answer:

                return {
                    "success": False,
                    "error": "Empty vision response."
                }

            return {
                "success": True,
                "model": self.model,
                "answer": answer,
                "image": str(path),
                "duration_seconds": round(
                    result.get("total_duration", 0)
                    / 1_000_000_000,
                    2
                )
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }
