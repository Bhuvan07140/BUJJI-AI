from core.wake_word import WakeWordEngine
from core.emotional_voice import EmotionalVoice

wake = WakeWordEngine()
voice = EmotionalVoice()

print("=" * 50)
print("       BUJJI HANDS-FREE INTELLIGENCE")
print("             Developed by Ram")
print("=" * 50)

try:

    while True:

        if wake.wait_for_wake_word():

            voice.speak(
                "Yes Ram! I am listening.",
                "happy"
            )

except KeyboardInterrupt:

    print("\nBUJJI standby stopped.")
