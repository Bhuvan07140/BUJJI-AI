from vision.multimodal_gesture import MultimodalGestureControl

print("======================================")
print("       BUJJI MULTIMODAL CONTROL")
print("          Developed by Ram")
print("======================================")

controller = MultimodalGestureControl()

result = controller.run()

print("Session completed:", result)
