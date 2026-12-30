from core.brain import BujjiBrain
from core.emotional_intelligence import EmotionalIntelligence

brain = BujjiBrain()

emotion = EmotionalIntelligence(brain)

tests = [
    (
        "Bujji, my project is finally successful!",
        "Wow Ram! That's wonderful news. Congratulations!"
    ),
    (
        "Bujji, I had a difficult day.",
        "I'm sorry today was difficult, Ram. Would you like to talk about it?"
    ),
    (
        "Bujji, tell me a funny joke.",
        "Why do programmers prefer dark mode? Because light attracts bugs!"
    ),
    (
        "My Python code has an error.",
        "Ram, let's identify the error and fix it carefully."
    ),
    (
        "My laptop battery is at two percent.",
        "Ram, please connect your charger and save your work."
    ),
    (
        "Good morning Bujji.",
        "Good morning, Ram! I hope you have a wonderful day."
    )
]

for request, response in tests:

    print("\n" + "=" * 50)

    print("Ram:", request)

    print("Bujji:", response)

    result = emotion.speak(
        request,
        response
    )

    print("Result:", result)

    input("\nPress Enter for the next test...")

print("\nBUJJI automatic emotional intelligence test completed.")
