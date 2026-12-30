import time

from vision.screen_capture import ScreenCapture
from vision.screen_ocr import ScreenOCR

capture = ScreenCapture()
ocr = ScreenOCR()

print("Open Notepad with some sample text.")
print("Capturing your screen in 5 seconds...")

time.sleep(5)

result = capture.capture()

if not result.get("success"):

    print("[CAPTURE ERROR]", result)
    raise SystemExit(1)

output = ocr.read(result["path"])

if output.get("success"):

    print("\n=== BUJJI SCREEN READING ===")
    print(output["text"])

    print("\n=== OCR STATISTICS ===")
    print("Characters:", output["characters"])
    print("Lines:", output["lines"])

else:

    print("[OCR ERROR]", output)
