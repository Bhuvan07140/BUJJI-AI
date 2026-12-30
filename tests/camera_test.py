from vision.camera_engine import CameraEngine

camera = CameraEngine()

print("\n====================================")
print("       BUJJI LIVE CAMERA TEST")
print("          Developed by Ram")
print("====================================")

result = camera.preview()

print("\nPreview completed:", result)
