import re

from core.personal_memory import PersonalMemory


class MemoryIntelligence:

    def __init__(self):

        self.memory = PersonalMemory()

    def normalize_key(self, key):

        key = key.casefold().strip()

        key = re.sub(
            r"^(my|the)\s+",
            "",
            key
        )

        return key.rstrip(".!?").strip()

    def sensitive(self, text):

        return bool(re.search(
            r"\b(password|passcode|otp|pin|"
            r"api key|access token|secret key|"
            r"credit card|cvv|private key)\b",
            text,
            flags=re.IGNORECASE
        ))

    def handle(self, request):

        text = request.strip().rstrip(".!?")

        text = re.sub(
            r"^(?:hey\s+)?bujji[,\s]+",
            "",
            text,
            flags=re.IGNORECASE
        )

        normalized = text.casefold()

        remember = re.fullmatch(
            r"remember(?: that)?\s+"
            r"(?:my\s+)?(.+?)\s+is\s+(.+)",
            text,
            flags=re.IGNORECASE
        )

        if remember:

            key = self.normalize_key(
                remember.group(1)
            )

            value = remember.group(2).strip()

            if self.sensitive(key + " " + value):

                return (
                    "Ram, I cannot store passwords "
                    "or other security credentials."
                )

            if len(key) > 100 or len(value) > 500:

                return "That memory is too long."

            self.memory.remember(key, value)

            print("[MEMORY SAVED]", key)

            return (
                "Of course, Ram! "
                "I've saved that in my memory."
            )

        if normalized in {
            "what do you remember about me",
            "show my memories",
            "show personal memory",
            "what have you remembered"
        }:

            facts = self.memory.list_facts()

            if not facts:

                return (
                    "Ram, you haven't asked me "
                    "to remember anything yet."
                )

            print("\n=== PERSONAL MEMORY ===")

            for key, value in facts.items():

                print(key + ": " + value)

            return (
                f"Ram, I have {len(facts)} saved facts. "
                "You can view them on your screen."
            )

        forget = re.fullmatch(
            r"forget(?: that)?\s+(.+)",
            text,
            flags=re.IGNORECASE
        )

        if forget:

            key = self.normalize_key(
                forget.group(1)
            )

            if self.memory.forget(key):

                return (
                    "Okay Ram! I've removed "
                    "that fact from my active memory."
                )

            return "I couldn't find that saved fact."

        recall = re.fullmatch(
            r"(?:what is|what's|do you remember)"
            r"\s+my\s+(.+)",
            text,
            flags=re.IGNORECASE
        )

        if recall:

            key = self.normalize_key(
                recall.group(1)
            )

            value = self.memory.recall(key)

            if value is not None:

                print("[MEMORY RECALLED]", key)

                return (
                    "Ram, your " + key
                    + " is " + value + "."
                )

        if normalized in {
            "memory statistics",
            "check memory",
            "memory status"
        }:

            stats = self.memory.stats()

            print("[MEMORY STATISTICS]", stats)

            return (
                "My local memory contains "
                + str(stats["personal_facts"])
                + " saved personal facts."
            )

        return None
