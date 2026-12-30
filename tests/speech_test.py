from core.speech_engine import SpeechEngine

speech = SpeechEngine()

print("=" * 50)
print("BUJJI MICROPHONE INTELLIGENCE")
print("=" * 50)

while True:

    command = input(
        "\nPress Enter to speak or type exit: "
    ).strip().lower()

    if command == "exit":
        break

    result = speech.listen(duration=5)

    if result.get("success"):

        print("\nRam said:", result["text"])
        print("Recognition time:", result["time"])

    else:

        print("Error:", result.get("error"))

print("BUJJI microphone test completed.")
