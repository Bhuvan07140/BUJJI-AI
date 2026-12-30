import re

from core.brain import BujjiBrain
from core.speech_engine import SpeechEngine
from core.emotional_intelligence import EmotionalIntelligence


class VoiceConversation:

    def __init__(self):

        self.brain = BujjiBrain()
        self.speech = SpeechEngine()
        self.emotion = EmotionalIntelligence(self.brain)

        self.running = True
        self.auto_voice = False

    def speak(self, request, response):

        if not isinstance(response, str):
            return

        if not response.strip():
            return

        result = self.emotion.speak(request, response)

        if not result.get("success"):
            print("[VOICE ERROR]", result.get("error"))

    def speak_result(self, request, response, route):

        if not isinstance(response, str) or not response.strip():
            return

        if route == "desktop":

            calculation = re.fullmatch(
                r"[-+*/.0-9\s]+ = ([-+.,0-9]+)\. "
                r"I verified the result in Calculator\.",
                response.strip()
            )

            if calculation:

                self.speak(
                    "Verified calculation",
                    "Ram, the answer is " + calculation.group(1)
                )

                return

            if response.strip() == (
                "Windows accepted the launch request for calculator."
            ):

                self.speak(
                    "Calculator launch",
                    "I've requested Windows to open Calculator."
                )

                return

        if route == "conversation":

            if self.auto_voice:

                self.speak(request, response)

            else:

                approval = input(
                    "Speak response online? [y/N]: "
                ).strip().casefold()

                if approval in {"y", "yes"}:
                    self.speak(request, response)

            return

        if route == "natural_message":

            if response.startswith("WhatsApp recipient:"):

                self.speak(
                    "Message preparation",
                    "Your WhatsApp draft is ready. "
                    "Please review it before sending."
                )

                return

            if response.startswith("Multiple matching conversations"):

                self.speak(
                    "Contact ambiguity",
                    "Ram, I found multiple matching conversations. "
                    "I haven't sent the message."
                )

                return

            if response.startswith("Your message to "):

                self.speak(
                    "Message appearance",
                    "The message is now visible in WhatsApp. "
                    "Delivery has not been verified."
                )

                return

        if route == "email":

            self.speak(
                "Private email operation",
                "Ram, please review your email result on the screen."
            )

            return

        self.speak(
            "Operation result",
            "Ram, please check the result on your screen."
        )

    def start(self):

        print("=" * 50)
        print("          BUJJI VOICE INTELLIGENCE")
        print("              Developed by Ram")
        print("=" * 50)

        print("/auto on  - Automatically speak conversation replies")
        print("/auto off - Ask before speaking private text")
        print("/exit     - Close voice mode")

        self.speak(
            "Startup greeting",
            "Hey Ram! Bujji is online. "
            "I am ready whenever you are."
        )

        while self.running:

            try:

                command = input(
                    "\nPress Enter to speak or type a command: "
                ).strip()

                if command.casefold() == "/exit":
                    break

                if command.casefold() == "/auto on":

                    approval = input(
                        "Conversation replies will be sent to "
                        "online TTS. Enable? [y/N]: "
                    ).strip().casefold()

                    if approval in {"y", "yes"}:

                        self.auto_voice = True
                        print("Automatic conversation voice enabled.")

                    continue

                if command.casefold() == "/auto off":

                    self.auto_voice = False
                    print("Automatic conversation voice disabled.")
                    continue

                if not command:

                    result = self.speech.listen(duration=5)

                    if not result.get("success"):

                        print("[MICROPHONE]", result.get("error"))
                        continue

                    command = result["text"].strip()

                clean = re.sub(
                    r"^(?:(?:hey|hi)\s+)?buj+i+[,!:\s]+",
                    "",
                    command,
                    flags=re.IGNORECASE
                ).strip()

                normalized = clean.casefold().rstrip(".!?")

                print("\nRam:", clean)

                if normalized in {
                    "goodbye",
                    "exit bujji",
                    "stop listening",
                    "stop conversation"
                }:
                    break

                if not clean:

                    self.speak(
                        "Greeting",
                        "Yes Ram! I am listening."
                    )

                    continue

                routing = self.brain.router.classify(clean)
                route = routing.get("route")

                if route not in {"conversation", "clarify"}:

                    approval = input(
                        "Execute this command? [y/N]: "
                    ).strip().casefold()

                    if approval not in {"y", "yes"}:

                        print("Command cancelled.")
                        continue

                response = self.brain.respond(
                    clean,
                    routing=routing
                )

                if response:

                    self.speak_result(
                        clean,
                        response,
                        route
                    )

            except KeyboardInterrupt:

                break

            except Exception as error:

                print("[VOICE ERROR]", str(error))

        self.running = False

        self.speak(
            "Goodbye",
            "Goodbye Ram! See you soon."
        )


if __name__ == "__main__":

    VoiceConversation().start()
