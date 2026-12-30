from tools.browser_tools import BrowserEngine
from core.emotional_voice import EmotionalVoice

browser = BrowserEngine()
voice = EmotionalVoice()

try:

    print("\n=== BEFORE BROWSER ===")

    print(voice.speak(
        "Hey Ram! I am ready.",
        "happy"
    ))

    print("\n=== BROWSER OPERATION ===")

    print(browser.search_youtube(
        "Python artificial intelligence tutorials"
    ))

    print("\n=== VOICE AFTER BROWSER ===")

    print(voice.speak(
        "Ram, your YouTube search is ready!",
        "excited"
    ))

    print("\n=== SECOND VOICE RESPONSE ===")

    print(voice.speak(
        "What shall we do next?",
        "playful"
    ))

finally:

    browser.close()

print("\nBUJJI browser and voice test completed.")
