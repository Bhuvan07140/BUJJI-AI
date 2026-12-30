import re
import unicodedata


class IntentEngine:

    def __init__(self):

        self.rules = {
            "clock": [
                r"(?:what is|whats|tell me) (?:the )?(?:current )?time(?: now)?",
                r"what time is it(?: now)?",
                r"(?:current )?time(?: now)?"
            ],
            "identity": [
                r"who created you",
                r"what is your name",
                r"who are you"
            ],
            "conversation": [
                r"tell me about .+",
                r"tell about .+",
                r"explain .+",
                r"who is .+"
            ],
            "file_open": [
                r"open (?:the )?(?:latest |newest )?(?:pdf|word|excel|powerpoint)(?: .+)?"
            ],
            "application": [
                r"open (?:chrome|calculator|notepad|paint)"
            ],
            "music": [
                r"play .+"
            ],
            "reminder": [
                r"remind me .+",
                r"set (?:a |an )?(?:timer|alarm) .+"
            ],
            "vision": [
                r"look at my screen",
                r"what can you see",
                r"analyze my screen"
            ],
            "messaging": [
                r"send (?:a )?message to .+",
                r"send .+ to .+",
                r"tell (?!me\b|about\b)\S+ .+"
            ]
        }

        print("[BUJJI 2.0 INTENT ENGINE] Ready.")

    def normalize(self, command):

        text = unicodedata.normalize(
            "NFKC", command
        ).casefold().strip()

        text = text.replace("'", "")

        text = re.sub(
            r"[,.!?]+$", "", text
        )

        text = re.sub(
            r"^(?:hey\s+)?(?:bujji|buddy)[,:\s]+",
            "",
            text
        )

        return " ".join(text.split())

    def classify(self, command):

        text = self.normalize(command)

        for intent, patterns in self.rules.items():

            for pattern in patterns:

                if re.fullmatch(pattern, text):

                    return {
                        "intent": intent,
                        "command": text,
                        "matched": True,
                        "method": "local_rule"
                    }

        return {
            "intent": "unknown",
            "command": text,
            "matched": False,
            "method": "existing_router"
        }
