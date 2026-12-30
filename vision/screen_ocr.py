import shutil
import pytesseract

from pathlib import Path
from PIL import Image, ImageOps, ImageEnhance


class ScreenOCR:

    def __init__(self):

        executable = shutil.which("tesseract")

        if not executable:

            executable = Path(
                r"C:\Program Files\Tesseract-OCR\tesseract.exe"
            )

        if not Path(executable).is_file():

            raise RuntimeError(
                "Tesseract OCR installation not found."
            )

        pytesseract.pytesseract.tesseract_cmd = str(
            executable
        )

        print("[OCR] Local text recognition ready.")

    def preprocess(self, image):

        image = ImageOps.grayscale(image)

        image = ImageEnhance.Contrast(
            image
        ).enhance(1.5)

        return image

    def read(self, image_path):

        try:

            path = Path(image_path)

            if not path.is_file():

                return {
                    "success": False,
                    "error": "Screenshot not found."
                }

            with Image.open(path) as original:

                image = self.preprocess(original)

                text = pytesseract.image_to_string(
                    image,
                    lang="eng",
                    config="--oem 3 --psm 11",
                    timeout=30
                ).strip()

            if not text:

                return {
                    "success": False,
                    "error": "No readable text detected."
                }

            return {
                "success": True,
                "text": text,
                "characters": len(text),
                "lines": len(text.splitlines())
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }
