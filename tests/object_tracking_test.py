from vision.object_tracking import ObjectTracking

print("======================================")
print("       BUJJI OBJECT TRACKING")
print("          Developed by Ram")
print("======================================")

tracker = ObjectTracking()

result = tracker.preview()

print("\nTracking completed:", result)
