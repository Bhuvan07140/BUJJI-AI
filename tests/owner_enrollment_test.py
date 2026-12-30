from security.owner_enrollment import OwnerEnrollment

print("======================================")
print("       BUJJI SECURITY INTELLIGENCE")
print("            Developed by Ram")
print("======================================")

print("This process saves face samples locally.")

approval = input(
    "Enroll your face? [y/N]: "
).strip().casefold()

if approval != "y":
    raise SystemExit("Enrollment cancelled.")

engine = OwnerEnrollment()

result = engine.enroll(target=30)

print("\nEnrollment completed:", result)
