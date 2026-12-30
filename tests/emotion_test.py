from core.emotional_voice import EmotionalVoice

voice = EmotionalVoice()

samples = [
    ("happy", "Hey Ram! That's wonderful news!"),
    ("caring", "I'm here for you, Ram. Tell me what happened."),
    ("excited", "Wow Ram! Our project is finally working!"),
    ("gentle", "I'm sorry to hear that, Ram."),
    ("playful", "Haha! Nice try, Ram!"),
    ("serious", "Ram, we need to fix this error before continuing."),
    ("calm", "Everything is ready. What shall we do next?"),
    ("concerned", "Ram, your laptop battery is running low.")
]

for emotion, text in samples:

    print("\n=== EMOTION:", emotion.upper(), "===")

    print(voice.speak(text, emotion))

    input("Press Enter for the next emotion...")

print("\nBUJJI emotional voice testing completed.")
