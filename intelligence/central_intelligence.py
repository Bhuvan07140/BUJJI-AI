from intelligence.intent_engine import IntentEngine
from intelligence.context_engine import ContextEngine


class CentralIntelligence:

    def __init__(self):

        self.intent = IntentEngine()
        self.context = ContextEngine(timeout=300)

        print("[BUJJI 2.0 CENTRAL INTELLIGENCE] Ready.")

    def understand(self, command):

        command = command.strip()

        if not command:

            return {
                "success": False,
                "reply": "Ram, please give me a command."
            }

        resolved = self.context.resolve(command)

        if not resolved.get("success"):

            return {
                "success": False,
                "reply": resolved.get(
                    "reply",
                    "Ram, could you clarify?"
                )
            }

        if resolved.get("intent") == "reopen_file":

            return {
                "success": False,
                "reply": (
                    "Ram, reopening a remembered file "
                    "requires verified file integration."
                )
            }

        final_command = resolved.get(
            "command", command
        )

        classification = self.intent.classify(
            final_command
        )

        result = {
            "success": True,
            "original": command,
            "command": final_command,
            "intent": classification["intent"],
            "resolved": resolved.get("resolved", False),
            "method": classification["method"]
        }

        print("[CENTRAL INTENT]", result["intent"])

        if result["resolved"]:

            print(
                "[CONTEXT RESOLVED]",
                command,
                "->",
                final_command
            )

        return result

    def remember_verified(self, kind, target, success):

        self.context.remember(
            kind,
            target,
            success=success
        )

    def clear(self):

        self.context.clear()

        print("[CENTRAL CONTEXT] Cleared.")
