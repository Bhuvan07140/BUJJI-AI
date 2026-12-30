from core.wake_word import WakeWordEngine
from core.adaptive_listener import AdaptiveListener
from core.emotional_voice import EmotionalVoice

wake = WakeWordEngine()
listener = AdaptiveListener()
voice = EmotionalVoice()

print("=" * 50)
print("       BUJJI ADAPTIVE LISTENING")
print("           Developed by Ram")
print("=" * 50)

try:

    while True:

        if wake.wait_for_wake_word():

            voice.speak(
                "Yes Ram! I am listening.",
                "happy"
            )

            result = listener.listen()

            if result.get("success"):

                print("\nRam:", result["text"])

                voice.speak(
                    "I heard your request, Ram!",
                    "happy"
                )

            else:

                print(result.get("error"))

                voice.speak(
                    "Sorry Ram, I couldn't hear you clearly.",
                    "gentle"
                )

except KeyboardInterrupt:

    print("\nBUJJI listening stopped.")
